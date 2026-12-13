"""Deterministic verification shared by the agent (pre-write) and the evaluator.

Hard errors = a rule the client gave us is broken. Warnings = quality issues.
"""
from __future__ import annotations

import json

from tools import fnum

COLUMNS = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
           "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]


def _as_list(v):
    if isinstance(v, str):
        v = json.loads(v)
    return v


def check_row(row: dict, case: dict, req: dict) -> dict:
    errors, warnings = [], []
    budget = fnum(req["budget_usd"]) or 0.0
    allocs = _as_list(row["allocations_json"])
    cand = {(c["ad_id"], c["scope_id"]): c for c in case["candidates"]}
    scopes = {s["scope"]["scope_id"]: s["scope"] for s in case["scopes"]}

    for col in COLUMNS[1:]:
        if col.endswith("_json"):
            v = _as_list(row[col])
            if not isinstance(v, list) or any(not isinstance(x, dict) for x in v):
                errors.append(f"{col} is not an array of objects")

    total, per_scope = 0.0, {}
    for a in allocs:
        ad, sid, amt = a.get("ad_variant_id"), (a.get("scope") or {}).get("scope_id"), a.get("allocation_usd")
        if not isinstance(amt, (int, float)) or amt <= 0:
            errors.append(f"bad amount {amt} for {ad}@{sid}")
            continue
        total += amt
        per_scope[sid] = per_scope.get(sid, 0) + amt
        s = scopes.get(sid)
        if s is None:
            errors.append(f"{sid} is not a scope of {req['case_id']}")
            continue
        if not s["eligible"]:
            errors.append(f"{sid} is not eligible")
        c = cand.get((ad, sid))
        if c is None:
            errors.append(f"{ad} has no visible delivery evidence in {sid}")
            continue
        if c["primary_status"] != "confirmed":
            errors.append(f"{ad}@{sid} primary is {c['primary_status']}")
        if c["secondary_status"] != "confirmed" or c["meets_limit"] is not True:
            errors.append(f"{ad}@{sid} secondary {c['secondary_status']} meets={c['meets_limit']}")
        if c["ad_limit_usd"] is not None and amt > c["ad_limit_usd"] + 1e-6:
            errors.append(f"{ad}@{sid} ${amt} exceeds ad limit ${c['ad_limit_usd']}")
    for sid, amt in per_scope.items():
        cap = scopes.get(sid, {}).get("max_spend_usd")
        if cap is not None and amt > cap + 1e-6:
            errors.append(f"{sid} total ${amt} exceeds scope cap ${cap}")
    if total > budget + 1e-6:
        errors.append(f"allocations ${total} exceed budget ${budget}")
    un = row["unallocated_budget_usd"]
    if not isinstance(un, (int, float)) or abs((budget - total) - un) > 0.011:
        errors.append(f"unallocated {un} != budget {budget} - allocated {total}")

    for c in _as_list(row["comparisons_json"]):
        if c.get("status") not in ("analyzed", "proposed"):
            errors.append("comparison status must be analyzed or proposed")
        for k in ("arms", "varied", "held_fixed"):
            if not isinstance(c.get(k), list) or not all(isinstance(x, str) for x in c.get(k, [])):
                errors.append(f"comparison {k} must be a list of strings")
        if c.get("status") == "proposed":
            if c.get("comparison_id") is not None:
                errors.append("proposed comparison must have comparison_id null")
            if not c.get("decision_rule"):
                warnings.append("proposed comparison has no decision_rule")
        if c.get("status") == "analyzed" and not c.get("finding"):
            warnings.append(f"analyzed {c.get('comparison_id')} has no finding")

    refs = _as_list(row["evidence_refs_json"])
    if not refs:
        warnings.append("no evidence refs")
    if allocs:
        cited = {r.get("source_id") for r in refs}
        for a in allocs:
            sid = a["scope"]["scope_id"]
            if sid not in cited:
                warnings.append(f"funded scope {sid} not cited")
    if not str(row.get("rationale", "")).strip():
        errors.append("empty rationale")

    q = req["question"].lower()
    if any(w in q for w in ("propose", "test", "follow-up", "experiment")) and not _as_list(row["comparisons_json"]):
        warnings.append("question mentions a test but comparisons_json is empty")
    if any(w in q for w in ("timestamp", "opening", "creative", "copy", "image", "still", "video", "sentence")) \
            and not _as_list(row["creative_recommendations_json"]):
        warnings.append("question mentions creative but creative_recommendations_json is empty")
    return {"errors": errors, "warnings": warnings}
