"""Build code.zip from a clean staging folder and check output.csv.

    python code/package_submission.py

Stages code/ into submission-stage/ (excluding .env, virtualenvs, bytecode,
caches, per-case result files and the dataset), zips the staged files directly
at the root of code.zip, then lists and re-checks the archive and output.csv.
"""
import csv
import json
import os
import shutil
import sys
import zipfile

CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
STAGE = os.path.join(ROOT, "submission-stage")
SKIP_DIRS = {"__pycache__", ".venv", "venv", "node_modules", ".git", "results", "cache", ".idea", ".vscode"}
SKIP_FILES = {".env", ".DS_Store", "Thumbs.db"}

# 1) stage
if os.path.exists(STAGE):
    shutil.rmtree(STAGE)
for d, dirs, files in os.walk(CODE):
    dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
    for f in files:
        if f in SKIP_FILES or f.endswith((".pyc", ".zip", ".bak")):
            continue
        src = os.path.join(d, f)
        dst = os.path.join(STAGE, os.path.relpath(src, CODE))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

# 2) zip (fresh archive, files at the root)
out = os.path.join(ROOT, "code.zip")
if os.path.exists(out):
    os.replace(out, out + ".old")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for d, _, files in os.walk(STAGE):
        for f in files:
            full = os.path.join(d, f)
            z.write(full, os.path.relpath(full, STAGE).replace(os.sep, "/"))

# 3) inspect
with zipfile.ZipFile(out) as z:
    names = z.namelist()
traces = sum(n.startswith("traces/") for n in names)
print(f"code.zip: {len(names)} files, {os.path.getsize(out) / 1e6:.1f} MB, traces: {traces}")
for need in ("README.md", "main.py", "requirements.txt", ".env.example", "evaluation/main.py",
             "evaluation/evaluation.md", "evaluation/usage_report.md", "prompts/agent_system.md"):
    print(("  ok      " if need in names else "  MISSING ") + need)
bad = [n for n in names if n.endswith(".env") or "/cache/" in n or n.startswith("cache/") or n.endswith(".zip")]
print("  forbidden files:", bad or "none")
for rpt in ("evaluation/evaluation.md", "evaluation/usage_report.md"):
    p = os.path.join(CODE, rpt)
    if not os.path.exists(p) or os.path.getsize(p) < 200:
        print(f"  WARNING: {rpt} looks empty. Run: python code/evaluation/main.py")

# 4) output.csv checks (read-only)
p = os.path.join(ROOT, "output.csv")
if os.path.exists(p):
    sys.path.insert(0, CODE)
    import tools
    import verify
    raw = open(p, "rb").read()
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    reqs = tools.load_requests()
    header_ok = open(p, encoding="utf-8").readline().strip() == ",".join(verify.COLUMNS)
    crlf = b"\r\n" in raw
    ids = [r["case_id"] for r in rows]
    print(f"output.csv: {len(rows)} records, header ok={header_ok}, CRLF={crlf}, "
          f"missing={len(set(reqs) - set(ids))}, extra={len(set(ids) - set(reqs))}, duplicates={len(ids) - len(set(ids))}")
    for r in rows:
        for c in verify.COLUMNS:
            if c.endswith("_json"):
                v = json.loads(r[c])
                assert isinstance(v, list) and all(isinstance(x, dict) for x in v), (r["case_id"], c)
    print("  every JSON cell is an array of objects")
else:
    print("output.csv not found at the repo root")
