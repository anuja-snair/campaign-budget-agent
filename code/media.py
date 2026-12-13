"""Creative inspection tool.

Images are sent to the vision model as-is (downscaled). Videos are sampled at one frame
per second (every 2 s past 40 s), each frame labelled with its timestamp from
the start of the original file, so the model can cite exact moments.
Each asset is described once and cached in code/cache/media/<name>.json; cases
reuse the cached description, which keeps per-case prompts small.
"""
from __future__ import annotations

import base64
import io
import json
import os
import shutil
import subprocess
import tempfile
import threading

from llm import LLM
from tools import DATA

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_CACHE = os.path.join(CODE_DIR, "cache", "media")
PROMPT = open(os.path.join(CODE_DIR, "prompts", "media_describe.md"), encoding="utf-8").read()
_locks: dict[str, threading.Lock] = {}
_glock = threading.Lock()


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg  # pip fallback that ships a static ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _duration(path: str) -> float:
    out = subprocess.run([_ffmpeg(), "-i", path], capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def _jpeg_b64(img_bytes: bytes, width: int = 512) -> str:
    from PIL import Image
    im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    if im.width > width:
        im = im.resize((width, int(im.height * width / im.width)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode()


def video_frames(path: str) -> list[tuple[float, str]]:
    dur = _duration(path)
    step = 1.0 if dur <= 40 else 2.0
    frames = []
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([_ffmpeg(), "-v", "error", "-i", path, "-vf", f"fps=1/{step},scale=384:-2",
                        os.path.join(td, "f_%04d.jpg")], check=True)
        for i, name in enumerate(sorted(os.listdir(td))):
            t = i * step  # fps filter emits the frame nearest each step boundary
            frames.append((t, _jpeg_b64(open(os.path.join(td, name), "rb").read(), 384)))
    return frames[:60]


def fmt_ts(sec: float) -> str:
    return f"{int(sec // 60):02d}:{int(sec % 60):02d}"


def describe(media_path: str, llm: LLM | None) -> dict | None:
    if not media_path:
        return None
    name = media_path.replace("/", "__")
    cache = os.path.join(MEDIA_CACHE, name + ".json")
    with _glock:
        lock = _locks.setdefault(name, threading.Lock())
    with lock:
        if os.path.exists(cache):
            return json.load(open(cache, encoding="utf-8"))
        if llm is None or llm.offline:
            return None
        full = os.path.join(DATA, media_path)
        if not os.path.exists(full):
            return {"media_path": media_path, "error": "file missing"}
        blocks = []
        if full.lower().endswith((".mp4", ".mov", ".webm")):
            dur = _duration(full)
            blocks.append({"type": "text", "text": f"VIDEO {media_path}, duration {dur:.1f}s. Frames follow, each labelled with its timestamp."})
            for t, b64 in video_frames(full):
                blocks.append({"type": "text", "text": f"[{fmt_ts(t)}]"})
                blocks.append({"type": "image", "mime": "image/jpeg", "data": b64})
            kind = "video"
        else:
            blocks.append({"type": "text", "text": f"IMAGE {media_path}"})
            blocks.append({"type": "image", "mime": "image/jpeg", "data": _jpeg_b64(open(full, "rb").read(), 768)})
            kind, dur = "image", None
        blocks.append({"type": "text", "text": "Describe this creative following the instructions. Return JSON only."})
        data, _, meta = llm.call_json(PROMPT, blocks, tag="media_describe", max_tokens=4000, need_images=True)
        if not isinstance(data, dict):
            data = {"summary": str(data)}
        data["_usage"] = {k: meta.get(k) for k in ("provider", "model", "input_tokens", "output_tokens", "thinking_tokens")}
        data.update({"media_path": media_path, "kind": kind, "duration_s": round(dur, 2) if dur else None})
        os.makedirs(MEDIA_CACHE, exist_ok=True)
        json.dump(data, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return data
