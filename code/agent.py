"""Campaign-planning agent: retrieve -> reason -> recompute -> verify -> assemble.

Per request:
  1. Tools retrieve the brief, scopes, deliveries, outcome/secondary reports,
     ad limits, comparisons, video segments, creatives and peers (cutoff-aware).
  2. The deterministic engine pools metrics and proposes a default plan.
  3. The LLM reads the question and the packet, decides exclusions / cap and
     value overrides, and writes creative, comparison, evidence and rationale.
  4. The engine recomputes allocations from the LLM's decisions. If the plan
     changed, the LLM rewrites the narrative against the final plan.
  5. Verifier checks every hard constraint and every cited ID; invalid pieces
     are dropped or repaired, and the trace records what happened.
"""
from __future__ import annotations

import json
import os
import re
import time

import media
import packet
import tools
import verify
from llm import LLM, AllProvidersExhausted
from tools import clean_num, fnum

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
SYSTEM = open(os.path.join(CODE_DIR, "prompts", "agent_system.md"), encoding="utf-8").read()
REVIEW = open(os.path.join(CODE_DIR, "prompts", "exclusion_review.md"), encoding="utf-8").read()
TRACE_DIR = os.path.join(CODE_DIR, "traces")


# --------------------------------------------------------------------------
def media_paths_for_case(case: dict, peers: list) -> list[str]:
    req = case["request"]
    paths = [m for a in tools.get_ads(req["campaign_id"]) if a["ad_source"] == "campaign" for m in tools.media_list(a["media_path"])]
    for p in peers:
        ad = tools.get_ad(p["ad_id"])
        if ad:
            paths += tools.media_list(ad["media_path"])
    return sorted(set(paths))


def decision_metrics(candidates: list[dict], req: dict, notes: list[dict]) -> list[dict]:
    pname, unit = tools.PRIMARY_NAME[req["objective"]]
    lim = fnum(req["secondary_limit_pct"])
    note_map: dict[tuple, dict] = {}
    for n in notes or []:
        if isinstance(n, dict) and n.get("ad_variant_id") and n.get("scope_id"):
            extra = {k: v for k, v in n.items() if k not in ("ad_variant_id", "scope_id", "scope")
                     and re.fullmatch(r"[a-z][a-z0-9_]{1,60}", str(k)) and isinstance(v, (int, float, str, bool, type(None)))}
            note_map.setdefault((n["ad_variant_id"], n["scope_id"]), {}).update(extra)
    out = []
    order = sorted(candidates, key=lambda c: (c["scope_id"], c["ad_id"]))
    for c in order:
        if not c["scope_eligible"]:
            continue
        item = {
            "ad_variant_id": c["ad_id"], "scope": {"scope_id": c["scope_id"]},
            "spend_usd": c["spend_usd"], "qualifying_outcomes": c["qualifying_outcomes"],
            "primary": {"name": pname, "unit": unit, "value": c["primary_value"],
                        "status": c["primary_status"] if c["primary_status"] != "partial_window" else "partial_window"},
            "secondary": {"name": req["secondary_metric"], "unit": "percent", "value": c["secondary_rate_pct"],
                          "status": c["secondary_status"], "limit": clean_num(lim),
                          "operator": req["secondary_operator"], "meets_limit": c["meets_limit"]},
        }
        if c["primary_status"] == "pending" and c["primary_pending_settles_on"]:
            item["primary"]["expected_on"] = c["primary_pending_settles_on"][-1]
        if c["secondary_status"] == "pending" and c["secondary_pending_settles_on"]:
            item["secondary"]["expected_on"] = c["secondary_pending_settles_on"][-1]
        extra = note_map.get((c["ad_id"], c["scope_id"]))
        if extra:
            item.update({k: v for k, v in extra.items() if k not in item})
        out.append(item)
    return out


def auto_refs(case: dict, allocations: list[dict]) -> list[dict]:
    """Citations the plan always needs, built from records (not from the model):
    the request, every eligible scope, binding ad limits, and the outcome and
    secondary reports behind every eligible ad that was compared."""
    req = case["request"]
    refs = [{"source_id": req["case_id"],
             "detail": f"Budget ${clean_num(fnum(req['budget_usd']))}, objective {req['objective']} on {req['success_event']}, "
                       f"{req['secondary_metric']} {req['secondary_operator']} {clean_num(fnum(req['secondary_limit_pct']))}%, cutoff {req['as_of']}."}]
    funded = {(a["ad_variant_id"], a["scope"]["scope_id"]) for a in allocations}
    cand = {(c["ad_id"], c["scope_id"]): c for c in case["candidates"]}
    for s in case["scopes"]:
        sc = s["scope"]
        if not sc["eligible"]:
            continue
        refs.append({"source_id": sc["scope_id"], "detail": f"{sc.get('region') or sc.get('country')} {sc['audience']} on {sc['channel']}: "
                                                         f"eligible, scope cap ${clean_num(sc['max_spend_usd']) if sc['max_spend_usd'] is not None else 'none'}."})
        for lm in s["active_ad_limits"]:
            if (lm["ad_id"], sc["scope_id"]) in funded or lm["max_spend_usd"] == 0:
                refs.append({"source_id": lm["limit_id"], "detail": f"{lm['ad_id']} in {sc['scope_id']} limited to ${clean_num(lm['max_spend_usd'])}: {lm['reason']}"})
        for d in s["deliveries"]:
            ad = d["ad_id"]
            o, sr = d["outcome"], d["secondary"]
            if o:
                refs.append({"source_id": o["report_id"], "detail": (
                    f"{ad} {d['delivery_id']}: {o['count']} {req['success_event']} on ${clean_num(d['spend_usd'])} spend."
                    if o["count"] is not None else f"{ad} {d['delivery_id']}: {req['success_event']} pending until {o['settles_on']}.")})
            if sr:
                refs.append({"source_id": sr["report_id"], "detail": (
                    f"{ad} {d['delivery_id']}: {req['secondary_metric']} {sr['numerator']}/{sr['denominator']} over {sr['window_days']} days."
                    if sr["numerator"] is not None else
                    f"{ad} {d['delivery_id']}: {req['secondary_metric']} pending (denominator {sr['denominator']}), expected {sr['settles_on']}.")})
    for k in funded:
        c = cand.get(k)
        if c and c["ad_limit_id"] and not any(r["source_id"] == c["ad_limit_id"] for r in refs):
            refs.append({"source_id": c["ad_limit_id"], "detail": f"{k[0]} in {k[1]} limited to ${clean_num(c['ad_limit_usd'])}: {c['ad_limit_reason']}"})
    return refs


def auto_comparison(cmp: dict, req: dict) -> dict:
    """Analyzed entry built from the comparison records when the model omitted one."""
    arms = packet.arm_metrics(cmp["rows"], req)
    pname = req["objective"].replace("_", " ")
    parts, passing = [], []
    for a in arms:
        m = a["pooled"]
        sec = (f"{m['secondary_rate_pct']}% {req['secondary_metric'].replace('_', ' ')} ({m['secondary_numerator']}/{m['secondary_denominator']})"
               if m.get("secondary_status") == "confirmed" else f"{req['secondary_metric'].replace('_', ' ')} {m.get('secondary_status')}")
        parts.append(f"{a['arm_id']} ({', '.join(a['ads'])}) spent ${m.get('spend_usd')} for {m.get('qualifying_outcomes')} qualifying outcomes, "
                     f"{pname} {m.get('primary_value')}, {sec}")
        if m.get("meets_limit"):
            passing.append(a["arm_id"])
    finding = "; ".join(parts) + f". Arms meeting the {req['secondary_operator']} {clean_num(fnum(req['secondary_limit_pct']))}% limit: {', '.join(passing) or 'none'}."
    first = cmp["rows"][0]
    return {"status": "analyzed", "comparison_id": cmp["comparison_id"], "arms": [a["arm_id"] for a in arms],
            "varied": [first["changed_element"].split(". ")[-1].strip()[:200]],
            "held_fixed": [first["held_fixed"].split(". ")[0].strip()[:200]], "finding": finding}


def merge_refs(model_refs: list, auto: list, known_ids: set) -> tuple[list, list]:
    out, seen, dropped = [], set(), []
    for r in (model_refs or []):
        if not isinstance(r, dict):
            continue
        sid = str(r.get("source_id", "")).strip()
        if sid not in known_ids:
            dropped.append(sid)
            continue
        key = (sid, str(r.get("detail", ""))[:40])
        if key in seen:
            continue
        seen.add(key)
        out.append({"source_id": sid, "detail": str(r.get("detail", "")).strip()})
    have = {r["source_id"] for r in out}
    for r in auto:
        if r["source_id"] not in have:
            out.append(r)
            have.add(r["source_id"])
    return out, dropped


def sanitize_comparisons(comps: list, case: dict, comparisons: list, avail_for_test) -> tuple[list, list]:
    visible = {c["comparison_id"]: c for c in comparisons if c["visible"]}
    out, issues = [], []
    for c in comps or []:
        if not isinstance(c, dict):
            continue
        st = c.get("status")
        for k in ("arms", "varied", "held_fixed"):
            v = c.get(k)
            if isinstance(v, str):
                c[k] = [v]
            elif not isinstance(v, list):
                c[k] = []
            c[k] = [str(x) for x in c[k]]
        if st == "analyzed":
            cid = c.get("comparison_id")
            if cid not in visible:
                issues.append(f"dropped analyzed comparison {cid}: not visible at cutoff")
                continue
            arm_ids = {r["arm_id"] for r in visible[cid]["rows"]}
            if not set(c["arms"]) <= arm_ids:
                c["arms"] = sorted(arm_ids)
            c.setdefault("finding", "")
        elif st == "proposed":
            c["comparison_id"] = None
            c.setdefault("decision_rule", "")
            if "available_for_test_usd" in c:
                c["available_for_test_usd"] = avail_for_test
                if isinstance(c.get("estimated_cost_usd"), (int, float)):
                    c["fits_budget"] = c["estimated_cost_usd"] <= avail_for_test
        else:
            issues.append(f"dropped comparison with status {st!r}")
            continue
        out.append(c)
    return out, issues


def sanitize_creatives(recs: list, ad_ids: set) -> list:
    out = []
    for r in recs or []:
        if not isinstance(r, dict) or not r.get("proposed_change"):
            continue
        if r.get("ad_variant_id") not in ad_ids:
            r["ad_variant_id"] = None
        out.append(r)
    return out


def known_ids(case: dict, comparisons: list, peers: list) -> set:
    req = case["request"]
    ids = {req["case_id"], req["campaign_id"]}
    for s in case["scopes"]:
        ids.add(s["scope"]["scope_id"])
        for lm in s["active_ad_limits"] + s["inactive_ad_limits"]:
            ids.add(lm["limit_id"])
        for d in s["deliveries"]:
            ids.add(d["delivery_id"])
            ids.add(d["ad_id"])
            for o in [d["outcome"], *d["funnel"].values(), *d["other_outcome_events"].values()]:
                if o:
                    ids.add(o["report_id"])
            for o in [d["secondary"], *d["other_secondary_metrics"].values()]:
                if o:
                    ids.add(o["report_id"])
            for g in d["video_segments"]:
                ids.add(g["segment_report_id"])
    for c in comparisons:
        if c["visible"]:
            ids.add(c["comparison_id"])
            for r in c["rows"]:
                ids.add(r["arm_id"])
                ids.add(r["delivery_id"])
    for a in tools.get_ads(req["campaign_id"]):
        ids.add(a["ad_id"])
    for p in peers:
        ids.add(p["delivery"]["delivery_id"])
        for v in list(p["outcomes"].values()) + list(p["funnel"].values()) + list(p["secondary"].values()):
            ids.add(v["report_id"])
    return ids


def fallback_rationale(case, allocations, unalloc) -> str:
    req = case["request"]
    if not allocations:
        return (f"No eligible placement has a confirmed {req['success_event']} result with a confirmed "
                f"{req['secondary_metric']} that meets the {req['secondary_operator']} {req['secondary_limit_pct']}% limit by {req['as_of']}, "
                f"so the ${clean_num(fnum(req['budget_usd']))} stays unallocated until pending reports settle.")
    parts = [f"{a['ad_variant_id']} in {a['scope']['scope_id']} gets ${a['allocation_usd']}" for a in allocations]
    return (f"Fund {', '.join(parts)}: the best confirmed {req['objective'].replace('_', ' ')} among eligible placements whose "
            f"{req['secondary_metric']} meets the limit, filled up to each cap. ${unalloc} stays unallocated because no other "
            f"qualifying placement has room.")


# --------------------------------------------------------------------------
def run_case(case_id: str, req: dict, llm: LLM, media_desc: dict) -> tuple[dict, dict]:
    t0 = time.time()
    trace = {"case_id": case_id, "steps": [], "started": time.strftime("%Y-%m-%dT%H:%M:%S")}

    def step(name, **kw):
        trace["steps"].append({"step": name, **kw})

    budget = fnum(req["budget_usd"]) or 0.0
    case = tools.build_case(case_id, req)
    step("tool:get_request", as_of=req["as_of"], budget=budget, objective=req["objective"])
    step("tool:get_brief", campaign_id=req["campaign_id"], chars=len(tools.get_brief(req["campaign_id"])))
    step("tool:get_scopes", scopes=[{"scope_id": s["scope"]["scope_id"], "eligible": s["scope"]["eligible"],
                                     "cap": s["scope"]["max_spend_usd"]} for s in case["scopes"]])
    step("tool:query_performance", deliveries=sum(len(s["deliveries"]) for s in case["scopes"]),
         candidates=len(case["candidates"]), qualifying=[(c["ad_id"], c["scope_id"]) for c in case["candidates"] if tools.qualifies(c)])
    step("tool:get_ad_limits", active=[l["limit_id"] for s in case["scopes"] for l in s["active_ad_limits"]],
         ignored=[l["limit_id"] for s in case["scopes"] for l in s["inactive_ad_limits"]])
    del_ids = [d["delivery_id"] for s in case["scopes"] for d in s["deliveries"]]
    comparisons = tools.get_comparisons(del_ids, req["as_of"])
    step("tool:get_comparisons", found=[(c["comparison_id"], c["visible"]) for c in comparisons])
    peers = tools.peer_evidence(req["campaign_id"], req)
    step("tool:get_peers", peer_deliveries=len(peers))
    mpaths = media_paths_for_case(case, peers)
    step("tool:inspect_creatives", media=mpaths, described=[m for m in mpaths if m in media_desc])

    allocs0, left0 = tools.greedy_allocate(case["candidates"], budget)
    default = {"allocations": allocs0, "unallocated": left0}
    step("engine:default_plan", **default)

    pk = packet.render(case, default, media_desc, peers, comparisons)
    trace["packet_chars"] = len(pk)
    blocks = [{"type": "text", "text": pk + "\n\nAnswer the request. Return the JSON object only."}]

    out, raw, meta = {}, "", {}
    try:
        out, raw, meta = llm.call_json(SYSTEM, blocks, tag="plan", case_id=case_id)
        if not isinstance(out, dict):
            out = {}
    except AllProvidersExhausted:
        raise
    except Exception as e:  # model failure must not kill the row
        step("llm:error", error=str(e)[:500])
    step("llm:plan", provider=meta.get("provider"), model=meta.get("model"), from_cache=meta.get("from_cache"),
         input_tokens=meta.get("input_tokens"), output_tokens=meta.get("output_tokens"), reading=out.get("reading"),
         exclusions=out.get("exclusions"), cap_overrides=out.get("cap_overrides"), value_overrides=out.get("value_overrides"))
    trace["llm_raw"] = raw[:20000]

    # ---- second opinion on exclusions that would drop a qualifying ad (real images in view)
    scope_ids = {s["scope"]["scope_id"] for s in case["scopes"]}
    qual = {(c["ad_id"], c["scope_id"]) for c in case["candidates"] if tools.qualifies(c)}
    exs = [e for e in (out.get("exclusions") or []) if isinstance(e, dict) and e.get("scope_id") in scope_ids]
    hits = [e for e in exs if (e.get("ad_id"), e["scope_id"]) in qual
            or (e.get("ad_id") in (None, "", "null") and any(sc == e["scope_id"] for _, sc in qual))]
    review_notes = []
    if hits and os.environ.get("REVIEW_EXCLUSIONS", "1") == "1":
        try:
            kept, reviews = review_exclusions(llm, case, req, hits, case_id)
            dropped_ex = [e for e in hits if e not in kept]
            out["exclusions"] = [e for e in exs if e not in dropped_ex]
            review_notes = [r for r in reviews if isinstance(r, dict) and r.get("verdict") == "reject"]
            step("llm:exclusion_review", reviewed=len(hits), overturned=[(e.get("ad_id"), e.get("scope_id")) for e in dropped_ex],
                 reviews=reviews)
        except AllProvidersExhausted:
            raise
        except Exception as e:
            step("llm:exclusion_review_error", error=str(e)[:300])

    # ---- apply the model's decisions through the engine
    excluded, caps = set(), {}
    for e in out.get("exclusions") or []:
        if not isinstance(e, dict) or e.get("scope_id") not in scope_ids:
            continue
        ad = e.get("ad_id")
        excluded.add((ad, e["scope_id"]) if ad not in (None, "", "null") else e["scope_id"])
    for c in out.get("cap_overrides") or []:
        if not isinstance(c, dict) or c.get("scope_id") not in scope_ids or not isinstance(c.get("max_usd"), (int, float)):
            continue
        k = f"{c['ad_id']}|{c['scope_id']}" if c.get("ad_id") not in (None, "", "null") else c["scope_id"]
        caps[k] = max(0.0, float(c["max_usd"]))
    vo = {}
    if req["objective"] == "net_value" and isinstance(out.get("value_overrides"), dict):
        vo = {k: float(v) for k, v in out["value_overrides"].items() if isinstance(v, (int, float))}
    if vo:
        case = tools.build_case(case_id, req, value_overrides=vo)
    allocs, left = tools.greedy_allocate(case["candidates"], budget, excluded, caps)
    changed = (allocs, left) != (allocs0, left0)
    step("engine:final_plan", allocations=allocs, unallocated=left, changed=changed,
         excluded=[list(x) if isinstance(x, tuple) else x for x in excluded], cap_overrides=caps, value_overrides=vo)

    if (changed or review_notes) and out:
        note = ("\n\n## FINAL PLAN AFTER YOUR DECISIONS\n" + json.dumps({"allocations": allocs, "unallocated_budget_usd": left})
                + ("\nA reviewer who inspected the actual creatives overturned these exclusions (fund them; put any required change "
                   "in creative_recommendations and keep it in the rationale): " + json.dumps(review_notes, ensure_ascii=False) if review_notes else "")
                + "\nRewrite creative_recommendations, comparisons, evidence_refs, metric_notes, answers and rationale so they match this "
                  "final plan. Keep the same cap_overrides/value_overrides. Return the full JSON object.")
        if vo:
            note += "\nCandidate values were recomputed with your value_overrides:\n" + "\n".join(
                f"- {c['ad_id']} @ {c['scope_id']}: net_value={c['primary_value']}, qualifies={tools.qualifies(c)}"
                for c in case["candidates"] if c["scope_eligible"])
        try:
            out2, raw2, meta2 = llm.call_json(SYSTEM, [{"type": "text", "text": pk + note}], tag="rewrite", case_id=case_id)
            if isinstance(out2, dict) and out2.get("rationale"):
                out = out2
                trace["llm_raw_rewrite"] = raw2[:20000]
            step("llm:rewrite", provider=meta2.get("provider"), from_cache=meta2.get("from_cache"))
        except AllProvidersExhausted:
            raise
        except Exception as e:
            step("llm:rewrite_error", error=str(e)[:300])

    # ---- targeted follow-up: missing proposed test / missing cost fields (cheap, only when needed)
    q = req["question"].lower()
    asks_test = any(w in q for w in ("propose", "follow-up", "future test", "experiment", "two-arm", "controlled test",
                                     "test of", "single opening", "what to test", "evaluate the result", "test next"))
    priced = bool(re.search(r"\$\s?\d+[^.]{0,60}\b(per arm|each arm|for each arm|fee)\b", req["question"], re.I))
    props = [c for c in (out.get("comparisons") or []) if isinstance(c, dict) and c.get("status") == "proposed"]
    need = (asks_test and not props) or (priced and props and not any("estimated_cost_usd" in c for c in props))
    if out and need:
        ask = ("\n\n## FOLLOW-UP\nThe request asks for a proposed A/B test" + (" with stated test prices" if priced else "") +
               ". Return ONLY a JSON object {\"proposed\": {...}} holding one proposed comparison with status, comparison_id null, "
               "arms, varied (one element), held_fixed, decision_rule (primary and secondary limit)"
               + (", estimated_cost_usd (both arms plus any fee), available_for_test_usd = " + str(left) + ", fits_budget, and any shortfall_usd"
                  if priced else "") + ". Final plan: " + json.dumps({"allocations": allocs, "unallocated_budget_usd": left}))
        try:
            fu, _, meta3 = llm.call_json(SYSTEM, [{"type": "text", "text": pk + ask}], tag="test_followup", case_id=case_id, max_tokens=1500)
            prop = fu.get("proposed") if isinstance(fu, dict) else None
            if isinstance(prop, dict):
                prop["status"] = "proposed"
                out["comparisons"] = [c for c in (out.get("comparisons") or []) if not (isinstance(c, dict) and c.get("status") == "proposed")] + [prop]
            step("llm:test_followup", provider=meta3.get("provider"), ok=isinstance(prop, dict))
        except AllProvidersExhausted:
            raise
        except Exception as e:
            step("llm:test_followup_error", error=str(e)[:300])

    # ---- assemble and sanitize
    ids = known_ids(case, comparisons, peers)
    refs, dropped = merge_refs(out.get("evidence_refs"), auto_refs(case, allocs), ids)
    comps, comp_issues = sanitize_comparisons(out.get("comparisons"), case, comparisons, left)
    have = {c.get("comparison_id") for c in comps if c.get("status") == "analyzed"}
    for cmp in comparisons:
        if cmp["visible"] and cmp["comparison_id"] not in have:
            comps.insert(0, auto_comparison(cmp, req))
            comp_issues.append(f"added analyzed {cmp['comparison_id']} from records (model omitted it)")
    ad_ids = {a["ad_id"] for a in tools.get_ads(req["campaign_id"])}
    recs = sanitize_creatives(out.get("creative_recommendations"), ad_ids)
    for r in recs:
        if r.get("source_id") and r["source_id"] not in ids:
            r.pop("source_id")
    rationale = str(out.get("rationale") or "").strip() or fallback_rationale(case, allocs, left)
    answers = [str(a) for a in (out.get("answers") or []) if a]
    for a in answers:
        nums = set(re.findall(r"\d+(?:\.\d+)?", a))
        if nums and nums <= set(re.findall(r"\d+(?:\.\d+)?", rationale)):
            continue  # already said
        if len(rationale) + len(a) > 1000:
            break
        rationale = rationale + " " + a
    rationale = re.sub(r"\s+", " ", rationale).strip()
    rationale = re.sub(r"\b(?:[Tt]he )?(?:deterministic )?engine(?:'s)?(?: allocation)?\b", "the plan", rationale)
    rationale = re.sub(r"(^|[.!?]\s+)the plan", lambda m: m.group(1) + "The plan", rationale)

    row = {
        "case_id": case_id,
        "allocations_json": allocs,
        "unallocated_budget_usd": left,
        "decision_metrics_json": decision_metrics(case["candidates"], req, out.get("metric_notes")),
        "creative_recommendations_json": recs,
        "comparisons_json": comps,
        "evidence_refs_json": refs,
        "rationale": rationale,
    }
    checks = verify.check_row(row, case, req)
    step("verify", passed=not checks["errors"], errors=checks["errors"], warnings=checks["warnings"] + comp_issues,
         dropped_refs=dropped)
    trace["seconds"] = round(time.time() - t0, 2)
    trace["used_model"] = bool(out)
    return row, trace


def creative_blocks(ad: dict, max_frames: int = 6) -> list[dict]:
    """Actual pixels for one ad: images as-is, videos as a few timestamped frames."""
    blocks = []
    for path in tools.media_list(ad["media_path"]):
        full = os.path.join(tools.DATA, path)
        if not os.path.exists(full):
            continue
        if full.lower().endswith((".mp4", ".mov", ".webm")):
            frames = media.video_frames(full)
            if len(frames) > max_frames:
                step_n = len(frames) / max_frames
                frames = [frames[int(i * step_n)] for i in range(max_frames)]
            for t, b64 in frames:
                blocks.append({"type": "text", "text": f"{ad['ad_id']} video {path.split('/')[-1]} frame at {media.fmt_ts(t)}"})
                blocks.append({"type": "image", "mime": "image/jpeg", "data": b64})
        else:
            blocks.append({"type": "text", "text": f"{ad['ad_id']} image {path.split('/')[-1]} (full image, top to bottom)"})
            blocks.append({"type": "image", "mime": "image/jpeg", "data": media._jpeg_b64(open(full, "rb").read(), 768)})
    return blocks


def review_exclusions(llm, case: dict, req: dict, exclusions: list[dict], case_id: str) -> tuple[list[dict], list[dict]]:
    """Second opinion on the planner's exclusions, with the real creatives in view.
    Returns (kept_exclusions, reviews)."""
    scope_map = {s["scope"]["scope_id"]: s for s in case["scopes"]}
    lines = ["## CLIENT REQUEST", req["question"], "", "## PROPOSED EXCLUSIONS"]
    for e in exclusions:
        lines.append(f"- ad={e.get('ad_id')} scope={e.get('scope_id')}: {e.get('reason')}")
    ads = set()
    lines += ["", "## PLACEMENTS AND REQUIREMENTS"]
    for sid in sorted({e["scope_id"] for e in exclusions}):
        s = scope_map[sid]
        sc = s["scope"]
        lines.append(f"- {sid}: {sc.get('region') or sc.get('country')} | {sc['audience']} | {sc['channel']} | cap {sc['max_spend_usd']}")
        for lm in s["active_ad_limits"]:
            lines.append(f"    {lm['limit_id']} {lm['ad_id']}: max ${clean_num(lm['max_spend_usd'])}. {lm['reason']}")
        for c in case["candidates"]:
            if c["scope_id"] == sid and tools.qualifies(c):
                ads.add(c["ad_id"])
                lines.append(f"    {c['ad_id']} qualifies on performance: spend ${c['spend_usd']} historical, primary {c['primary_value']}, "
                             f"secondary {c['secondary_rate_pct']}%")
    for e in exclusions:
        if e.get("ad_id"):
            ads.add(e["ad_id"])
    blocks = [{"type": "text", "text": "\n".join(lines) + "\n\n## CREATIVES"}]
    for ad_id in sorted(ads):
        ad = tools.get_ad(ad_id)
        if not ad:
            continue
        blocks.append({"type": "text", "text": f"\n{ad_id}: CTA '{ad['cta']}'. Copy: {ad['ad_copy']}"})
        blocks += creative_blocks(ad)
    blocks.append({"type": "text", "text": "Review each proposed exclusion. Return the JSON only."})
    res, _, _ = llm.call_json(REVIEW, blocks, tag="exclusion_review", case_id=case_id, max_tokens=2500, need_images=True)
    reviews = res.get("reviews", []) if isinstance(res, dict) else []
    rejected = {(r.get("ad_id") if r.get("ad_id") not in ("", "null") else None, r.get("scope_id"))
                for r in reviews if isinstance(r, dict) and r.get("verdict") == "reject"}
    kept = [e for e in exclusions if ((e.get("ad_id") if e.get("ad_id") not in ("", "null") else None), e.get("scope_id")) not in rejected]
    return kept, reviews


def save_trace(trace: dict):
    os.makedirs(TRACE_DIR, exist_ok=True)
    with open(os.path.join(TRACE_DIR, f"{trace['case_id']}.json"), "w", encoding="utf-8") as f:
        json.dump(trace, f, ensure_ascii=False, indent=1, default=str)
