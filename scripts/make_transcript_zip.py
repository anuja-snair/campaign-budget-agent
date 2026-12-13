"""Build agent-trace.zip and chat_transcript.zip (run from the repo root).

Usage:
    python scripts/make_transcript_zip.py --export "C:\\path\\to\\claude-data-export.zip" --match "Orchestrate"
    python scripts/make_transcript_zip.py --files "C:\\path\\to\\chat.pdf"        # readable export only

--export : the data-export ZIP (or its conversations.json) from claude.ai
           Settings > Privacy > Export data. Only conversations whose title or
           text contains --match are kept, so other chats stay private.
--files  : extra readable exports (PDF/HTML/MD) to include as-is.
Result:
    agent-trace/claude-ai/<conversation-uuid>.json (+ any --files)
    agent-trace.zip, then chat_transcript.zip = log.txt + agent-trace.zip at the root.
"""
import argparse
import json
import os
import shutil
import zipfile

ap = argparse.ArgumentParser()
ap.add_argument("--export", help="claude.ai data export .zip or conversations.json")
ap.add_argument("--match", default="Orchestrate", help="text that identifies this challenge's conversation(s)")
ap.add_argument("--files", nargs="*", default=[], help="readable exports to include")
args = ap.parse_args()

root = os.getcwd()
stage = os.path.join(root, "agent-trace", "claude-ai")
if os.path.exists(os.path.join(root, "agent-trace")):
    shutil.rmtree(os.path.join(root, "agent-trace"))
os.makedirs(stage)

kept = 0
if args.export:
    if args.export.lower().endswith(".zip"):
        with zipfile.ZipFile(args.export) as z:
            name = next(n for n in z.namelist() if n.endswith("conversations.json"))
            convs = json.loads(z.read(name).decode("utf-8"))
    else:
        convs = json.load(open(args.export, encoding="utf-8"))
    needle = args.match.lower()
    for c in convs:
        blob = (c.get("name") or "") + " " + json.dumps(c.get("chat_messages", []), ensure_ascii=False)[:2_000_000]
        if needle in blob.lower():
            uid = c.get("uuid", f"conversation_{kept}")
            json.dump(c, open(os.path.join(stage, f"{uid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            kept += 1
            print(f"kept: {c.get('name')!r} ({uid}), {len(c.get('chat_messages', []))} messages")
    print(f"{kept} conversation(s) matched {args.match!r} out of {len(convs)}")
for f in args.files:
    shutil.copy2(f, stage)
    print("included:", os.path.basename(f))

if not os.listdir(stage):
    raise SystemExit("Nothing staged. Pass --export and/or --files.")

with zipfile.ZipFile("agent-trace.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for d, _, files in os.walk(os.path.join(root, "agent-trace")):
        for f in files:
            full = os.path.join(d, f)
            z.write(full, os.path.relpath(full, root).replace(os.sep, "/"))
with zipfile.ZipFile("chat_transcript.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.write("log.txt", "log.txt")
    z.write("agent-trace.zip", "agent-trace.zip")
with zipfile.ZipFile("chat_transcript.zip") as z:
    print("chat_transcript.zip contains:", z.namelist())
