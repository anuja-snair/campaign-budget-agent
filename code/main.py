"""Run the campaign-planning agent over the marketing requests and write output.csv.

Usage (from the repository root):
    python code/main.py                       # full scored run -> ./output.csv
    python code/main.py --sample              # 37 sample requests -> ./sample_run_output.csv
    python code/main.py --cases case_01,case_02 --sample
    python code/main.py --offline             # no model calls (smoke test)

The run is resumable: each finished case is saved in code/results/<run>/<case>.json
and skipped next time. If the free tier's daily quota runs out, the run stops
cleanly; rerun the same command later to continue.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import agent  # noqa: E402
import media  # noqa: E402
import tools  # noqa: E402
from llm import LLM, USAGE, AllProvidersExhausted  # noqa: E402
from verify import COLUMNS  # noqa: E402

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE_DIR)


def write_csv(rows: list[dict], path: str):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([
                r["case_id"],
                json.dumps(r["allocations_json"], ensure_ascii=False, separators=(",", ":")),
                r["unallocated_budget_usd"],
                *[json.dumps(r[c], ensure_ascii=False, separators=(",", ":")) for c in COLUMNS[3:7]],
                r["rationale"],
            ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true", help="run dataset/sample_marketing_requests.csv")
    ap.add_argument("--requests", default=None, help="requests CSV inside dataset/")
    ap.add_argument("--out", default=None)
    ap.add_argument("--cases", default="", help="comma-separated case IDs")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=int(os.environ.get("WORKERS", "3")))
    ap.add_argument("--offline", action="store_true", help="no LLM calls; deterministic engine only")
    ap.add_argument("--redo", action="store_true", help="ignore saved per-case results")
    ap.add_argument("--fill-offline", action="store_true",
                    help="after quota runs out, finish remaining cases with the engine-only fallback")
    ap.add_argument("--skip-media", action="store_true")
    ap.add_argument("--recheck-exclusions", action="store_true",
                    help="redo only cases whose saved trace shows the model excluding ads (plan calls replay from cache)")
    args = ap.parse_args()

    req_file = args.requests or ("sample_marketing_requests.csv" if args.sample else "marketing_requests.csv")
    out_path = args.out or os.path.join(ROOT, "sample_run_output.csv" if args.sample else "output.csv")
    run_name = "sample" if args.sample else "scored"
    if args.offline:
        run_name += "_offline"
    res_dir = os.path.join(CODE_DIR, "results", run_name)
    os.makedirs(res_dir, exist_ok=True)

    reqs = tools.load_requests(req_file)
    ids = [c.strip() for c in args.cases.split(",") if c.strip()] or list(reqs)
    if args.limit:
        ids = ids[:args.limit]

    llm = LLM(["offline"]) if args.offline else LLM()
    print(f"Providers: {llm.describe()} | {len(ids)} cases from {req_file} | workers={args.workers}", flush=True)

    # ---- stage 1: describe every creative these cases can touch (cached once)
    media_desc: dict[str, dict] = {}
    paths = set()
    for cid in ids:
        req = reqs[cid]
        for a in tools.get_ads(req["campaign_id"]):
            paths.update(tools.media_list(a["media_path"]))
    paths = sorted(paths)
    print(f"Stage 1: {len(paths)} creatives to inspect", flush=True)
    def describe_one(p):
        if args.skip_media:
            return p, media.describe(p, None)
        try:
            return p, media.describe(p, llm)
        except AllProvidersExhausted:
            args.skip_media = True
            print("  media: no vision quota left; continuing with cached descriptions only", flush=True)
        except Exception as e:
            print(f"  media {p}: {str(e)[:200]}", flush=True)
        return p, media.describe(p, None)

    with cf.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        for i, (p, d) in enumerate(ex.map(describe_one, paths), 1):
            if d:
                media_desc[p] = d
            if i % 10 == 0:
                print(f"  {i}/{len(paths)} creatives", flush=True)
    print(f"  described: {len(media_desc)}/{len(paths)}", flush=True)

    # ---- stage 2: plan every case
    if args.recheck_exclusions:
        picked = []
        for c in ids:
            tp = os.path.join(CODE_DIR, "traces", f"{c}.json")
            if os.path.exists(tp):
                tr = json.load(open(tp, encoding="utf-8"))
                if any(st.get("step") == "llm:plan" and st.get("exclusions") for st in tr.get("steps", [])):
                    picked.append(c)
        print(f"Recheck: {len(picked)} cases had model exclusions", flush=True)
        for c in picked:
            p = os.path.join(res_dir, f"{c}.json")
            if os.path.exists(p):
                os.remove(p)
    todo = [c for c in ids if args.redo or not os.path.exists(os.path.join(res_dir, f"{c}.json"))]
    print(f"Stage 2: {len(ids) - len(todo)} already done, {len(todo)} to run", flush=True)
    stop = {"flag": False}
    fallback = LLM(["offline"])

    def work(cid):
        if stop["flag"]:
            return cid, "skipped"
        t0 = time.time()
        used = llm
        try:
            row, trace = agent.run_case(cid, reqs[cid], llm, media_desc)
        except AllProvidersExhausted:
            stop["flag"] = True
            if not args.fill_offline:
                return cid, "quota"
            used = fallback
            row, trace = agent.run_case(cid, reqs[cid], fallback, media_desc)
            trace["note"] = "model quota exhausted; engine-only fallback used"
        calls = [r for r in USAGE.rows if r.get("case_id") == cid]
        trace["usage"] = {"calls": len(calls),
                          "input_tokens": sum(r.get("input_tokens", 0) or 0 for r in calls),
                          "output_tokens": sum(r.get("output_tokens", 0) or 0 for r in calls),
                          "thinking_tokens": sum(r.get("thinking_tokens", 0) or 0 for r in calls),
                          "models": sorted({f"{r['provider']}:{r['model']}" for r in calls})}
        agent.save_trace(trace)
        json.dump({"row": row, "usage": trace["usage"], "fallback": used is fallback},
                  open(os.path.join(res_dir, f"{cid}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        v = next(s for s in trace["steps"] if s["step"] == "verify")
        return cid, f"ok {time.time() - t0:.1f}s alloc={len(row['allocations_json'])} errors={len(v['errors'])}"

    done = 0
    with cf.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        for cid, status in ex.map(work, todo):
            done += 1
            print(f"  [{done}/{len(todo)}] {cid}: {status}", flush=True)

    # ---- write CSV from saved results, in request order
    rows, missing = [], []
    for cid in ids:
        p = os.path.join(res_dir, f"{cid}.json")
        if os.path.exists(p):
            rows.append(json.load(open(p, encoding="utf-8"))["row"])
        else:
            missing.append(cid)
    write_csv(rows, out_path)
    print(f"Wrote {len(rows)} rows to {out_path}", flush=True)
    if missing:
        print(f"!! {len(missing)} cases not finished (quota). Rerun the same command later to resume. First few: {missing[:5]}")
    else:
        print("All cases complete.")


if __name__ == "__main__":
    main()
