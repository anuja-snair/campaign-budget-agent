"""Provider-agnostic LLM client with free-tier survival features.

Providers (set LLM_PROVIDERS, first one is primary, the rest are fallbacks):
  gemini  - Google AI Studio REST API (free tier, text + images). Needs GEMINI_API_KEY.
  groq    - Groq OpenAI-compatible API (free tier, text only). Needs GROQ_API_KEY.
  offline - no model; returns {} so the deterministic engine fills every field.
            Used only for local smoke tests (python main.py --offline).

Features
  * Disk cache keyed by the full request -> reruns are free and reproducible.
  * Client-side pacing (requests per minute) per provider.
  * 429 handling: waits for the server's retryDelay; a daily-quota error marks
    that provider exhausted and the call moves to the next provider.
  * Usage ledger (calls, tokens, cost) feeding evaluation/usage_report.md.
Keys are read from the environment or a local .env file that is never zipped.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time

import requests

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(CODE_DIR, "cache", "llm")


def _load_dotenv():
    for path in (os.path.join(CODE_DIR, ".env"), os.path.join(os.path.dirname(CODE_DIR), ".env")):
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()

# Free tiers cost $0. Paid list prices (USD / 1M tokens) are kept so the usage
# report can show what the same run would cost on a paid tier.
PAID_PRICE_REFERENCE = {
    "gemini": (0.30, 2.50),
    "groq": (0.15, 0.60),
}


class QuotaExhausted(Exception):
    pass


class AllProvidersExhausted(Exception):
    pass


class Overloaded(Exception):
    """Server busy (5xx) after a couple of quick retries."""


# --------------------------------------------------------------------------
# Usage ledger
# --------------------------------------------------------------------------
class Usage:
    def __init__(self):
        self.lock = threading.Lock()
        self.rows: list[dict] = []

    def add(self, **row):
        with self.lock:
            self.rows.append(row)

    def summary(self) -> dict:
        out: dict[str, dict] = {}
        for r in self.rows:
            key = f"{r['provider']}:{r['model']}"
            m = out.setdefault(key, {"calls": 0, "cached_calls": 0, "input_tokens": 0, "output_tokens": 0,
                                     "thinking_tokens": 0, "cost_usd": 0.0, "paid_equivalent_usd": 0.0})
            m["calls"] += 1
            m["cached_calls"] += int(r.get("from_cache", False))
            for k in ("input_tokens", "output_tokens", "thinking_tokens"):
                m[k] += r.get(k, 0) or 0
            p = PAID_PRICE_REFERENCE.get(r["provider"], (0, 0))
            m["paid_equivalent_usd"] += ((r.get("input_tokens", 0) or 0) * p[0]
                                         + ((r.get("output_tokens", 0) or 0) + (r.get("thinking_tokens", 0) or 0)) * p[1]) / 1e6
        return out


USAGE = Usage()


# --------------------------------------------------------------------------
# JSON extraction
# --------------------------------------------------------------------------
def extract_json(text: str):
    text = (text or "").strip()
    m = re.search(r"```(?:json)?\s*(\{.*\}|\[.*\])\s*```", text, re.S)
    if m:
        text = m.group(1)
    starts = [i for i in (text.find("{"), text.find("[")) if i >= 0]
    if not starts:
        raise ValueError("no JSON object in model output")
    start = min(starts)
    opener = text[start]
    closer = "}" if opener == "{" else "]"
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                return json.loads(text[start:i + 1])
    raise ValueError("unterminated JSON in model output")


# --------------------------------------------------------------------------
# Providers
# --------------------------------------------------------------------------
class Pacer:
    def __init__(self, rpm: float):
        self.gap = 60.0 / max(rpm, 0.1)
        self.lock = threading.Lock()
        self.next_t = 0.0

    def wait(self):
        with self.lock:
            now = time.time()
            t = max(now, self.next_t)
            self.next_t = t + self.gap
        if t > now:
            time.sleep(t - now)


def _retry_delay(body: str, default: float) -> float:
    m = re.search(r'"retryDelay":\s*"(\d+(?:\.\d+)?)s"', body) or re.search(r"try again in (\d+(?:\.\d+)?)s", body)
    return float(m.group(1)) + 1 if m else default


class GeminiProvider:
    name = "gemini"
    supports_images = True

    def __init__(self):
        self.key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        # Free-tier quotas are per model, so list several; when one hits its daily
        # quota the provider moves to the next.
        self.models = [m.strip() for m in os.environ.get(
            "GEMINI_MODELS", os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemini-flash-latest")
        ).split(",") if m.strip()]
        self.idx = 0
        self.mlock = threading.Lock()
        self.pacer = Pacer(float(os.environ.get("GEMINI_RPM", "8")))
        self.exhausted = not self.key

    @property
    def model(self):
        return self.models[min(self.idx, len(self.models) - 1)]

    def _next_model(self, used: str, why: str) -> bool:
        with self.mlock:
            if self.model == used and self.idx < len(self.models) - 1:
                self.idx += 1
                print(f"  ! gemini {used} daily quota used up; switching to {self.model}", flush=True)
                return True
            return self.model != used  # another thread already switched

    def _thinking_config(self):
        level = os.environ.get("GEMINI_THINKING", "low").lower()
        if level in ("", "default", "none"):
            return None
        if "2.5" in self.model or "gemma" in self.model:  # these take a token budget
            return {"thinkingBudget": {"off": 0, "low": 1024, "medium": 4096, "high": 8192}.get(level, 1024)}
        return {"thinkingLevel": level}  # 3.x models take a level

    def generate(self, system: str, blocks: list[dict], max_tokens: int, json_mode: bool) -> dict:
        busy_rounds = 0
        while True:
            model = self.model
            try:
                return self._generate(model, system, blocks, max_tokens, json_mode)
            except QuotaExhausted as e:
                if not self._next_model(model, str(e)):
                    raise
            except Overloaded:
                # primary model is busy: try the other models in the list for this call only
                for alt in self.models[self.idx + 1:]:
                    if alt in getattr(self, "_dead", set()):
                        continue
                    try:
                        print(f"  .. {model} busy; using {alt} for this call", flush=True)
                        return self._generate(alt, system, blocks, max_tokens, json_mode)
                    except QuotaExhausted:
                        self._dead = getattr(self, "_dead", set()) | {alt}
                    except Overloaded:
                        continue
                busy_rounds += 1
                if busy_rounds > 6:
                    raise RuntimeError("all Gemini models busy for several minutes")
                print(f"  .. all Gemini models busy; waiting {20 * busy_rounds}s", flush=True)
                time.sleep(20 * busy_rounds)

    def _generate(self, model: str, system: str, blocks: list[dict], max_tokens: int, json_mode: bool) -> dict:
        parts = []
        for b in blocks:
            if b["type"] == "text":
                parts.append({"text": b["text"]})
            elif b["type"] == "image":
                parts.append({"inline_data": {"mime_type": b["mime"], "data": b["data"]}})
        # thinking tokens share maxOutputTokens, so leave generous headroom
        gen = {"temperature": 0, "maxOutputTokens": max_tokens + 12000,
               **({"responseMimeType": "application/json"} if json_mode else {})}
        tc = self._thinking_config()
        if tc and model not in getattr(self, "_no_thinking_cfg", set()):
            gen["thinkingConfig"] = tc
        body = {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": parts}], "generationConfig": gen}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(8):
            self.pacer.wait()
            r = requests.post(url, json=body, headers={"x-goog-api-key": self.key}, timeout=300)
            if r.status_code == 200:
                j = r.json()
                cands = j.get("candidates") or []
                text = "".join(p.get("text", "") for c in cands for p in (c.get("content") or {}).get("parts", [])
                               if not p.get("thought"))
                u = j.get("usageMetadata", {})
                finish = cands[0].get("finishReason") if cands else (j.get("promptFeedback") or {}).get("blockReason")
                if not text.strip() and finish == "MAX_TOKENS" and attempt < 2:
                    gen["maxOutputTokens"] *= 2
                    continue
                return {"text": text, "model": model, "input_tokens": u.get("promptTokenCount", 0),
                        "output_tokens": u.get("candidatesTokenCount", 0),
                        "thinking_tokens": u.get("thoughtsTokenCount", 0), "stop_reason": finish}
            if r.status_code == 400 and "thinking" in r.text.lower() and "thinkingConfig" in gen:
                gen.pop("thinkingConfig")  # model does not accept this thinking setting
                self._no_thinking_cfg = getattr(self, "_no_thinking_cfg", set()) | {model}
                continue
            if r.status_code == 429:
                if "PerDay" in r.text or "per day" in r.text.lower() or "RequestsPerDay" in r.text:
                    raise QuotaExhausted(f"gemini daily quota ({model})")
                wait = _retry_delay(r.text, 20 * (attempt + 1))
                print(f"  .. gemini {model} per-minute limit; waiting {wait:.0f}s", flush=True)
                time.sleep(wait)
                continue
            if r.status_code in (500, 502, 503, 504):
                if attempt >= 1:
                    raise Overloaded(model)
                time.sleep(4)
                continue
            if r.status_code == 404:
                raise QuotaExhausted(f"model {model} not available for this key")
            raise RuntimeError(f"gemini HTTP {r.status_code}: {r.text[:500]}")
        raise QuotaExhausted("gemini kept rate-limiting")


class GroqProvider:
    name = "groq"
    supports_images = False

    def __init__(self):
        self.key = os.environ.get("GROQ_API_KEY")
        self.model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
        self.pacer = Pacer(float(os.environ.get("GROQ_RPM", "20")))
        self.exhausted = not self.key

    def generate(self, system: str, blocks: list[dict], max_tokens: int, json_mode: bool) -> dict:
        text = "\n".join(b["text"] for b in blocks if b["type"] == "text")
        body = {"model": self.model, "temperature": 0, "max_tokens": max_tokens + 4000,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]}
        if "gpt-oss" in self.model:
            body["reasoning_effort"] = os.environ.get("GROQ_REASONING", "low")
        # JSON is extracted from the reply text; Groq's strict json mode rejects long reasoning replies
        for attempt in range(8):
            self.pacer.wait()
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", json=body,
                              headers={"Authorization": f"Bearer {self.key}"}, timeout=300)
            if r.status_code == 200:
                j = r.json()
                u = j.get("usage", {})
                return {"text": j["choices"][0]["message"].get("content") or "",
                        "input_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0),
                        "thinking_tokens": 0, "stop_reason": j["choices"][0].get("finish_reason")}
            if r.status_code == 429:
                if "per day" in r.text.lower() or "(TPD)" in r.text or "(RPD)" in r.text:
                    raise QuotaExhausted(f"groq daily quota: {r.text[:300]}")
                wait = _retry_delay(r.text, 15 * (attempt + 1))
                print(f"  .. groq per-minute limit; waiting {wait:.0f}s", flush=True)
                time.sleep(wait)
                continue
            if r.status_code == 400 and "reasoning_effort" in r.text and "reasoning_effort" in body:
                body.pop("reasoning_effort")
                continue
            if r.status_code == 413 or "too large" in r.text.lower():
                raise QuotaExhausted(f"groq request too large for free tier: {r.text[:200]}")
            if r.status_code in (500, 502, 503, 504):
                time.sleep(10 * (attempt + 1))
                continue
            raise RuntimeError(f"groq HTTP {r.status_code}: {r.text[:500]}")
        raise QuotaExhausted("groq kept rate-limiting")


class OfflineProvider:
    name = "offline"
    supports_images = True
    model = "none"
    exhausted = False

    def generate(self, system, blocks, max_tokens, json_mode):
        return {"text": "{}", "input_tokens": 0, "output_tokens": 0, "thinking_tokens": 0, "stop_reason": "offline"}


PROVIDERS = {"gemini": GeminiProvider, "groq": GroqProvider, "offline": OfflineProvider}


# --------------------------------------------------------------------------
# Router
# --------------------------------------------------------------------------
class LLM:
    def __init__(self, providers: list[str] | None = None, use_cache: bool = True):
        names = providers or [p.strip() for p in os.environ.get("LLM_PROVIDERS", "gemini,groq").split(",") if p.strip()]
        self.providers = [PROVIDERS[n]() for n in names]
        self.use_cache = use_cache
        self.lock = threading.Lock()
        if all(p.exhausted for p in self.providers):
            raise RuntimeError("No usable provider. Set GEMINI_API_KEY and/or GROQ_API_KEY in code/.env, or use --offline.")

    @property
    def offline(self):
        return all(p.name == "offline" for p in self.providers)

    def describe(self) -> str:
        return ", ".join(f"{p.name}:{p.model}" + (" (no key)" if p.exhausted else "") for p in self.providers)

    def call(self, system: str, blocks: list[dict], *, tag: str, case_id: str | None = None,
             max_tokens: int = 6000, json_mode: bool = True, need_images: bool = False) -> tuple[str, dict]:
        has_img = any(b["type"] == "image" for b in blocks)
        for p in self.providers:
            if p.exhausted or ((has_img or need_images) and not p.supports_images):
                continue
            def key_for(model):
                payload = {"provider": p.name, "model": model, "system": system, "blocks": blocks,
                           "max_tokens": max_tokens, "json": json_mode}
                return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:32]
            key = key_for(p.model)
            path = os.path.join(CACHE_DIR, f"{key}.json")
            hit = None
            if self.use_cache:
                # an earlier answer from any model in this provider's rotation is reused
                for m in [p.model] + [x for x in getattr(p, "models", []) if x != p.model]:
                    cp = os.path.join(CACHE_DIR, f"{key_for(m)}.json")
                    if os.path.exists(cp):
                        hit = cp
                        break
            if hit:
                rec = json.load(open(hit, encoding="utf-8"))
                USAGE.add(provider=p.name, model=p.model, tag=tag, case_id=case_id, from_cache=True,
                          **{k: rec.get(k, 0) for k in ("input_tokens", "output_tokens", "thinking_tokens")})
                return rec["text"], {**rec, "provider": p.name, "model": p.model, "from_cache": True, "cache_key": key}
            try:
                t0 = time.time()
                res = p.generate(system, blocks, max_tokens, json_mode)
            except QuotaExhausted as e:
                with self.lock:
                    p.exhausted = True
                print(f"  ! {p.name} exhausted ({e}); trying next provider", flush=True)
                continue
            res["seconds"] = round(time.time() - t0, 2)
            used_model = res.get("model", p.model)
            USAGE.add(provider=p.name, model=used_model, tag=tag, case_id=case_id, from_cache=False,
                      **{k: res.get(k, 0) for k in ("input_tokens", "output_tokens", "thinking_tokens")})
            if p.name != "offline":
                os.makedirs(CACHE_DIR, exist_ok=True)
                json.dump(res, open(path, "w", encoding="utf-8"))
            return res["text"], {**res, "provider": p.name, "model": used_model, "from_cache": False, "cache_key": key}
        raise AllProvidersExhausted("every configured provider is out of quota (or cannot handle images)")

    def call_json(self, system, blocks, *, tag, case_id=None, max_tokens=6000, need_images=False):
        text, meta = self.call(system, blocks, tag=tag, case_id=case_id, max_tokens=max_tokens, need_images=need_images)
        try:
            return extract_json(text), text, meta
        except Exception as e:
            fix = [{"type": "text", "text": f"Your previous reply could not be parsed as JSON ({e}). "
                                             f"Reply again with ONLY the corrected JSON object.\n\nPrevious reply:\n{text[:15000]}"}]
            text2, meta2 = self.call(system, fix, tag=tag + ":json_fix", case_id=case_id, max_tokens=max_tokens)
            return extract_json(text2), text2, meta2
