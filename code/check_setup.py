"""Check keys and model names before a long run.

    python code/check_setup.py
Lists Gemini models available to your key and sends one tiny request to each
configured provider. Prints no secrets.
"""
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import PROVIDERS  # noqa: E402  (also loads code/.env)

gk = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if gk:
    r = requests.get("https://generativelanguage.googleapis.com/v1beta/models", headers={"x-goog-api-key": gk}, timeout=60)
    if r.ok:
        names = [m["name"].split("/")[-1] for m in r.json().get("models", [])
                 if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"]]
        print("Gemini flash models for your key:", ", ".join(names[:15]))
    else:
        print("Gemini model list failed:", r.status_code, r.text[:200])
else:
    print("GEMINI_API_KEY not set")
print("GROQ_API_KEY set:", bool(os.environ.get("GROQ_API_KEY")))

for name in [p.strip() for p in os.environ.get("LLM_PROVIDERS", "gemini,groq").split(",") if p.strip()]:
    prov = PROVIDERS[name]()
    if prov.exhausted:
        print(f"{name}: no key, skipped")
        continue
    models = getattr(prov, "models", [prov.model])
    for m in models:
        if hasattr(prov, "_generate"):
            try:
                res = prov._generate(m, "Reply with JSON only.", [{"type": "text", "text": 'Return {"ok": true}'}], 500, True)
                print(f"  {name} {m}: OK -> {res['text'].strip()[:40]}")
            except Exception as e:
                print(f"  {name} {m}: FAILED -> {str(e)[:150]}")
    if hasattr(prov, "_generate"):
        continue
    try:
        res = prov.generate("Reply with JSON only.", [{"type": "text", "text": 'Return {"ok": true}'}], 500, True)
        print(f"{name} ({prov.model}): OK -> {res['text'].strip()[:60]} | tokens in/out/thinking {res['input_tokens']}/{res['output_tokens']}/{res.get('thinking_tokens', 0)}")
    except Exception as e:
        print(f"{name} ({prov.model}): FAILED -> {e}")
