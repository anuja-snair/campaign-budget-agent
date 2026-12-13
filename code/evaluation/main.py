"""Evaluator for the campaign-planning agent.

Reviews every case from evidence retrieval to the final decision, using the
agent's saved trace and the generated CSV row, and writes:
  evaluation/evaluation.md   - one verdict per case_id (+ summary)
  evaluation/usage_report.md - model calls, tokens and cost for the run

Checks
  Evidence  : trace shows brief/scopes/performance/limits/comparison retrieval;
              every cited source exists and was reported on or before as_of;
              funded scopes and the reports behind them are cited.
  Reasoning : decision metrics equal an independent recomputation from the
              raw tables; analyzed comparisons are visible at cutoff and their
              finding quotes the arm results; proposed tests name what varies,
              what is held fixed and a decision rule on primary + secondary;
              test cost/timing fields appear when the request prices a test;
              timestamps/copy are cited when the question asks for them.
  Decision  : allocations use eligible scopes and qualifying ads, respect
              scope caps, ad limits, budget and the secondary limit; the
              unallocated amount reconciles.
  Optional  : --expected compares to worked plans (sample run);
              --judge asks an LLM to grade rationale faithfulness (uses quota).

Usage (repo root):
    python code/evaluation/main.py                    # scored run (output.csv)
    python code/evaluation/main.py --sample           # sample run vs worked plans
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

EVAL_DIR = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(EVAL_DIR)
ROOT = os.path.dirname(CODE_DIR)
sys.path.insert(0, CODE_DIR)

import tools  # noqa: E402
import verify  # noqa: E402
from llm import PAID_PRICE_REFERENCE  # noqa: E402

REQUIRED_STEPS = ["tool:get_brief", "tool:get_scopes", "tool:query_performance", "tool:get_ad_limits",
                  "tool:get_comparisons", "engine:default_plan", "verify"]


def report_dates() -> dict:
    """source_id -> reported_on for every dated record."""
    d = {}
    for db, idcol in (("outcome_reports", "report_id"), ("secondary_reports", "report_id"),
                      ("ad_limits", "limit_id"), ("video_segment_metrics", "segment_report_id")):
        for r in tools.q(db, f"select {idcol} id, reported_on from {db}"):
            d[r["id"]] = r["reported_on"]
    for r in tools.q("ab_tests", "select comparison_id id, max(reported_on) reported_on from ab_tests group by 1"):
        d[r["id"]] = r["reported_on"]
    return d


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for c in verify.COLUMNS:
            if c.endswith("_json"):
                r[c] = json.loads(r[c])
        r["unallocated_budget_usd"] = float(r["unallocated_budget_usd"])
    return {r["case_id"]: r for r in rows}


def num_in(text: str, x) -> bool:
    if x is None:
        return True
    s = str(text)
    cands = {f"{x}", f"{round(float(x), 2)}", f"{round(float(x), 1)}", f"{int(round(float(x)))}"}
    return any(re.search(r"(?<![\d.])" + re.escape(c) + r"(?![\d])", s) for c in cands)


def evaluate_case(cid, req, row, trace, dates, expected=None):
    ev, rs, de, notes, warn_extra = [], [], [], [], []
    case = tools.build_case(cid, req)
    # ---------------- Evidence
    steps = [s["step"] for s in (trace or {}).get("steps", [])]
    miss = [s for s in REQUIRED_STEPS if s not in steps]
    if not trace:
        ev.append("no agent trace saved")
    elif miss:
        ev.append(f"trace missing steps {miss}")
    if trace and not trace.get("used_model"):
        notes.append("engine-only fallback (no model output)")
    for r in row["evidence_refs_json"]:
        sid = r.get("source_id")
        if sid in dates and dates[sid] > req["as_of"]:
            ev.append(f"cites {sid} reported {dates[sid]} after cutoff {req['as_of']}")
    cited = {r.get("source_id") for r in row["evidence_refs_json"]}
    for a in row["allocations_json"]:
        if a["scope"]["scope_id"] not in cited:
            ev.append(f"funded {a['scope']['scope_id']} not cited")
        c = next((c for c in case["candidates"] if c["ad_id"] == a["ad_variant_id"] and c["scope_id"] == a["scope"]["scope_id"]), None)
        if c:
            ids = set()
            for s in case["scopes"]:
                for d in s["deliveries"]:
                    if d["ad_id"] == c["ad_id"] and d["scope_id"] == c["scope_id"]:
                        ids |= {x["report_id"] for x in (d["outcome"], d["secondary"]) if x}
            if ids and not ids & cited:
                ev.append(f"no outcome/secondary report cited for funded {c['ad_id']}@{c['scope_id']}")
    # ---------------- Reasoning
    cmap = {(c["ad_id"], c["scope_id"]): c for c in case["candidates"]}
    bad_m = 0
    for m in row["decision_metrics_json"]:
        c = cmap.get((m["ad_variant_id"], m["scope"]["scope_id"]))
        if not c:
            bad_m += 1
            continue
        if req["objective"] != "net_value" or not (trace and any(s.get("value_overrides") for s in trace["steps"])):
            pv = m["primary"]["value"]
            if (pv is None) != (c["primary_value"] is None) or (pv is not None and abs(pv - c["primary_value"]) > 0.011):
                bad_m += 1
                continue
        sv = m["secondary"]["value"]
        if (sv is None) != (c["secondary_rate_pct"] is None) or (sv is not None and abs(sv - c["secondary_rate_pct"]) > 0.011):
            bad_m += 1
        if m["secondary"]["meets_limit"] != c["meets_limit"]:
            bad_m += 1
    if bad_m:
        rs.append(f"{bad_m} decision metrics differ from independent recomputation")
    q = req["question"].lower()
    comps = row["comparisons_json"]
    del_ids = [d["delivery_id"] for s in case["scopes"] for d in s["deliveries"]]
    visible = [c for c in tools.get_comparisons(del_ids, req["as_of"]) if c["visible"]]
    for c in comps:
        if c.get("status") == "analyzed":
            vc = next((v for v in visible if v["comparison_id"] == c.get("comparison_id")), None)
            if not vc:
                rs.append(f"analyzed {c.get('comparison_id')} not visible at cutoff")
                continue
            import packet
            arms = packet.arm_metrics(vc["rows"], req)
            for arm in arms:
                pv = arm["pooled"].get("primary_value")
                if pv is not None and not num_in(c.get("finding", ""), pv) and not num_in(c.get("finding", ""), arm["pooled"].get("qualifying_outcomes")):
                    rs.append(f"{c['comparison_id']} finding does not quote {arm['arm_id']} result ({pv})")
        elif c.get("status") == "proposed":
            if not c.get("varied") or not c.get("held_fixed"):
                rs.append("proposed test lacks varied/held_fixed")
            rule = str(c.get("decision_rule", "")).lower()
            if not rule:
                rs.append("proposed test lacks a decision rule")
            elif not (str(int(float(req["secondary_limit_pct"]))) in rule or req["secondary_metric"].replace("_", " ")[:8] in rule
                      or "limit" in rule):
                rs.append("decision rule does not mention the secondary limit")
    if visible and any(w in q for w in ("completed", "finished test", "comparison", "a/b", "the test", "credits")) \
            and not any(c.get("status") == "analyzed" for c in comps):
        rs.append(f"completed comparison {visible[0]['comparison_id']} available but not analyzed")
    # explicit requests for a new test (not mentions of a "proposed edit" or a "follow-up slot")
    ask_test = re.search(r"\b(propose|design|draft|recommend|suggest|plan|outline|specify|set up|give)\b[^.?]{0,60}\b(test|experiment|comparison|rerun)\b"
                         r"|\b(two-arm|controlled test|follow-up (?:creative )?test|future test|what (?:to|should we) test|test next)\b", q)
    conditional = re.search(r"\bonly if\b|\bif (?:it|the comparison) addresses\b|\bif needed\b|\bif warranted\b", q)
    if ask_test and not any(c.get("status") == "proposed" for c in comps):
        if conditional:
            warn_extra.append("conditional test request: no test proposed (check the condition)")
        else:
            rs.append("question asks for a test but none proposed")
    priced = re.search(r"\$\s?\d+[^.]*\b(per arm|each arm|fee)\b", req["question"], re.I)
    if priced:
        pc = [c for c in comps if c.get("status") == "proposed"]
        if pc and not any("estimated_cost_usd" in c and "fits_budget" in c for c in pc):
            rs.append("test is priced in the request but cost/fit fields are missing")
        for c in pc:
            if "available_for_test_usd" in c and abs(float(c["available_for_test_usd"]) - row["unallocated_budget_usd"]) > 0.011:
                rs.append("available_for_test_usd does not equal unallocated budget")
    if "timestamp" in q and not any(re.search(r"\d{1,2}:\d{2}", str(r.get("reference", "")) + str(r.get("proposed_change", "")))
                                    for r in row["creative_recommendations_json"]):
        rs.append("question asks for a timestamp but no creative recommendation cites one")
    # rationale must not contradict the plan's unallocated amount
    for m in re.finditer(r"\$\s?([\d,]+(?:\.\d+)?)\s+(?:stays |remains |left )?unallocated|unallocated[^.$]{0,25}\$\s?([\d,]+(?:\.\d+)?)",
                         row["rationale"], re.I):
        val = float((m.group(1) or m.group(2)).replace(",", ""))
        if abs(val - row["unallocated_budget_usd"]) > 0.011:
            rs.append(f"rationale states ${val:g} unallocated but the plan leaves ${row['unallocated_budget_usd']:g}")
            break
    # ---------------- Decision
    chk = verify.check_row(row, case, req)
    de += chk["errors"]
    warn = chk["warnings"] + warn_extra
    # ---------------- Expected (sample only)
    exp_info = None
    if expected:
        ga = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in row["allocations_json"])
        ea = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in expected["allocations_json"])
        exp_info = {"alloc_match": ga == ea, "unalloc_match": abs(row["unallocated_budget_usd"] - expected["unallocated_budget_usd"]) < 0.011,
                    "has_comparison_when_expected": bool(row["comparisons_json"]) or not expected["comparisons_json"],
                    "has_creative_when_expected": bool(row["creative_recommendations_json"]) or not expected["creative_recommendations_json"]}
        if not exp_info["alloc_match"]:
            de.append(f"allocation differs from worked plan: got {ga}, expected {ea}")
    if de:
        verdict = "FAIL"
    elif ev or rs:
        verdict = "PASS_WITH_ISSUES"
    else:
        verdict = "PASS"
    return {"case_id": cid, "verdict": verdict, "evidence": ev, "reasoning": rs, "decision": de, "warnings": warn,
            "notes": notes, "expected": exp_info,
            "steps": [s for s in steps if s.startswith(("llm", "engine"))]}


def usage_report(res_dir: str, run_label: str, n_requests: int, path: str):
    per_model, cases = {}, 0
    for f in sorted(os.listdir(res_dir)):
        if not f.endswith(".json"):
            continue
        cases += 1
        u = json.load(open(os.path.join(res_dir, f), encoding="utf-8")).get("usage") or {}
        model = ",".join(u.get("models") or ["none"])
        m = per_model.setdefault(model, {"calls": 0, "input": 0, "output": 0, "thinking": 0})
        m["calls"] += u.get("calls", 0)
        m["input"] += u.get("input_tokens", 0)
        m["output"] += u.get("output_tokens", 0)
        m["thinking"] += u.get("thinking_tokens", 0)
    media_dir = os.path.join(CODE_DIR, "cache", "media")
    if os.path.isdir(media_dir):
        for f in os.listdir(media_dir):
            u = json.load(open(os.path.join(media_dir, f), encoding="utf-8")).get("_usage") or {}
            if u.get("provider"):
                key = f"{u['provider']}:{u['model']} (creative inspection)"
                m = per_model.setdefault(key, {"calls": 0, "input": 0, "output": 0, "thinking": 0})
                m["calls"] += 1
                m["input"] += u.get("input_tokens") or 0
                m["output"] += u.get("output_tokens") or 0
                m["thinking"] += u.get("thinking_tokens") or 0
    L = [f"# Token usage and cost — {run_label}", "",
         f"Generated {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} from the per-case usage saved by the run that produced the CSV.", "",
         "Providers: Google Gemini API (free tier) as primary, Groq (free tier) as text-only fallback. "
         "Free tiers bill $0; the 'paid-equivalent' column shows what the same tokens would cost at paid list prices "
         f"(USD per 1M input/output tokens: {json.dumps(PAID_PRICE_REFERENCE)}).", "",
         "| Provider:model | Calls | Input tokens | Output tokens | Thinking tokens | Total tokens | Actual cost (USD) | Paid-equivalent (USD) |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    T = {"calls": 0, "input": 0, "output": 0, "thinking": 0, "paid": 0.0}
    for k, m in sorted(per_model.items()):
        prov = k.split(":")[0]
        p = PAID_PRICE_REFERENCE.get(prov, (0, 0))
        paid = (m["input"] * p[0] + (m["output"] + m["thinking"]) * p[1]) / 1e6
        tot = m["input"] + m["output"] + m["thinking"]
        L.append(f"| {k} | {m['calls']} | {m['input']:,} | {m['output']:,} | {m['thinking']:,} | {tot:,} | 0.00 | {paid:.2f} |")
        for kk in ("calls", "input", "output", "thinking"):
            T[kk] += m[kk]
        T["paid"] += paid
    tot = T["input"] + T["output"] + T["thinking"]
    L.append(f"| **Total** | **{T['calls']}** | **{T['input']:,}** | **{T['output']:,}** | **{T['thinking']:,}** | **{tot:,}** | **0.00** | **{T['paid']:.2f}** |")
    n = max(n_requests, 1)
    L += ["", f"- Requests in run: {n_requests} (cases with saved results: {cases})",
          f"- Average tokens per request: {tot / n:,.0f}",
          f"- Average model calls per request: {T['calls'] / n:.2f}",
          f"- Estimated total cost: $0.00 (free tier); paid-equivalent ${T['paid']:.2f}",
          f"- Estimated cost per request: $0.00; paid-equivalent ${T['paid'] / n:.4f}",
          "", "Notes: creative descriptions are generated once per media file and cached, so they are counted once for the whole run. "
              "Calls replayed from the on-disk response cache are counted with their original token usage. "
              "'none' rows are cases finished by the engine-only fallback (zero model tokens)."]
    open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    req_file = "sample_marketing_requests.csv" if args.sample else "marketing_requests.csv"
    out_csv = args.output or os.path.join(ROOT, "sample_run_output.csv" if args.sample else "output.csv")
    run = "sample" if args.sample else "scored"
    res_dir = os.path.join(CODE_DIR, "results", run)
    reqs = tools.load_requests(req_file)
    rows = load_rows(out_csv)
    expected = load_rows(os.path.join(tools.DATA, "sample_output.csv")) if args.sample else {}
    dates = report_dates()

    results = []
    for cid, req in reqs.items():
        tpath = os.path.join(CODE_DIR, "traces", f"{cid}.json")
        trace = json.load(open(tpath, encoding="utf-8")) if os.path.exists(tpath) else None
        if cid not in rows:
            results.append({"case_id": cid, "verdict": "FAIL", "evidence": [], "reasoning": [],
                            "decision": ["missing from output CSV"], "warnings": [], "notes": [], "expected": None, "steps": []})
            continue
        results.append(evaluate_case(cid, req, rows[cid], trace, dates, expected.get(cid)))

    hdr_ok = open(out_csv, encoding="utf-8").readline().strip() == ",".join(verify.COLUMNS)
    extra = sorted(set(rows) - set(reqs))
    counts = {v: sum(r["verdict"] == v for r in results) for v in ("PASS", "PASS_WITH_ISSUES", "FAIL")}
    L = [f"# Evaluation — {run} run", "",
         f"Generated {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} by `code/evaluation/main.py` over `{os.path.basename(out_csv)}` "
         f"and the agent traces in `traces/`.", "",
         "## Summary", "",
         f"- Cases: {len(results)} | PASS {counts['PASS']} | PASS_WITH_ISSUES {counts['PASS_WITH_ISSUES']} | FAIL {counts['FAIL']}",
         f"- Header matches contract: {hdr_ok} | rows in CSV: {len(rows)} | unexpected case IDs: {extra or 'none'}",
         f"- Engine-only fallback rows: {sum('engine-only fallback (no model output)' in r['notes'] for r in results)}"]
    if args.sample:
        ex = [r["expected"] for r in results if r["expected"]]
        L.append(f"- Worked-plan agreement: allocations {sum(e['alloc_match'] for e in ex)}/{len(ex)}, "
                 f"unallocated {sum(e['unalloc_match'] for e in ex)}/{len(ex)}, comparisons present when expected "
                 f"{sum(e['has_comparison_when_expected'] for e in ex)}/{len(ex)}, creative present when expected "
                 f"{sum(e['has_creative_when_expected'] for e in ex)}/{len(ex)}")
    issue_counts = {}
    for r in results:
        for k in ("evidence", "reasoning", "decision"):
            for msg in r[k]:
                key = f"{k}: " + re.sub(r"(case|scope|ad|delivery|outcome-report|secondary-report|ab-test|arm)_\d+", r"\1_N", msg)[:90]
                issue_counts[key] = issue_counts.get(key, 0) + 1
    if issue_counts:
        L += ["", "### Most common issues", ""] + [f"- {n} × {k}" for k, n in sorted(issue_counts.items(), key=lambda x: -x[1])[:15]]
    L += ["", "## Method", "",
          "Each case is re-derived from the raw tables, independent of the agent's own numbers: evidence (trace steps, citations, cutoff), "
          "reasoning (recomputed metrics, comparison findings, test design, cost and timing), and decision (eligibility, caps, ad limits, "
          "budget, secondary limit, reconciliation). Verdicts: PASS = no issues; PASS_WITH_ISSUES = decision valid but evidence or reasoning "
          "gaps; FAIL = a hard constraint is broken or the row is missing.", "",
          "## Verdicts", "", "| case_id | verdict | reason | relevant steps |", "|---|---|---|---|"]
    for r in results:
        issues = [f"E: {x}" for x in r["evidence"]] + [f"R: {x}" for x in r["reasoning"]] + [f"D: {x}" for x in r["decision"]]
        reason = "; ".join(issues) if issues else "Evidence, metrics, comparisons and constraints all check out."
        if r["notes"]:
            reason += " (" + "; ".join(r["notes"]) + ")"
        L.append(f"| {r['case_id']} | {r['verdict']} | {reason.replace('|', '/')} | {', '.join(r['steps'])} |")
    os.makedirs(EVAL_DIR, exist_ok=True)
    name = "evaluation_sample.md" if args.sample else "evaluation.md"
    open(os.path.join(EVAL_DIR, name), "w", encoding="utf-8").write("\n".join(L) + "\n")
    if os.path.isdir(res_dir):
        usage_report(res_dir, f"{run} run", len(reqs), os.path.join(EVAL_DIR, "usage_report_sample.md" if args.sample else "usage_report.md"))
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
