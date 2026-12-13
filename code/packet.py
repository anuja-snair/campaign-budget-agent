"""Render a compact, citation-ready evidence packet for one request.

The packet is plain text with stable IDs (scope_*, delivery_*, outcome-report_*,
secondary-report_*, ad-limit_*, ab-test_*, video-segment_*, ad_*), so the model
can cite exactly what it used. All arithmetic is precomputed here.
"""
from __future__ import annotations

import json

import tools
from tools import clean_num, compare, fnum, r2


def _scope_label(s: dict) -> str:
    bits = [s.get("country"), s.get("region"), s.get("audience"), s.get("platform"), s.get("channel"),
            s.get("device"), s.get("os"), s.get("language"), s.get("age_band")]
    return " | ".join(str(b) for b in bits if b)


def _fmt_out(o):
    if not o:
        return "no report visible"
    if o["count"] is None:
        return f"{o['report_id']} PENDING (reported {o['reported_on']}, settles {o['settles_on']})"
    md = f" def='{o['measurement_definition']}'" if o.get("measurement_definition") else ""
    return f"{o['report_id']}={o['count']} (reported {o['reported_on']}){md}"


def _fmt_sec(s, op, lim):
    if not s:
        return "no report visible"
    if s["numerator"] is None:
        return f"{s['report_id']} PENDING denom={s['denominator']} (reported {s['reported_on']}, settles {s['settles_on']})"
    rate = r2(100 * s["numerator"] / s["denominator"]) if s["denominator"] else None
    ok = compare(rate, op, lim)
    return (f"{s['report_id']}={s['numerator']}/{s['denominator']}={rate}% over {s['window_days']}d "
            f"(reported {s['reported_on']}) -> {'meets' if ok else 'FAILS'} {op}{lim}")


def what_if(c: dict, op: str, lim: float) -> str:
    """Precomputed sensitivity numbers the questions often ask for."""
    n, d = c.get("secondary_numerator"), c.get("secondary_denominator")
    if c["secondary_status"] != "confirmed" or not d:
        return ""
    rate = 100 * n / d
    gap = r2(lim - rate) if op in ("<=", "<") else r2(rate - lim)
    parts = [f"cushion_to_limit={gap}pp"]
    if op in ("<=", "<"):
        max_n = int((lim / 100) * d + 1e-9)
        if op == "<" and abs(max_n / d * 100 - lim) < 1e-9:
            max_n -= 1
        parts.append(f"max_numerator_under_limit_same_denominator={max_n}")
        parts.append(f"rate_if_one_more_event={r2(100 * (n + 1) / d)}% (same denominator)")
        parts.append(f"rate_if_one_more_event_and_one_more_unit={r2(100 * (n + 1) / (d + 1))}%")
    else:
        parts.append(f"rate_if_one_success_fails={r2(100 * (n - 1) / d)}% (cohort fixed)")
    outs, sp = c.get("qualifying_outcomes"), fnum(c.get("spend_usd"))
    if outs and sp:
        parts.append(f"outcomes_per_$100={r2(100 * outs / sp)}")
        parts.append(f"cost_if_one_outcome_reversed={r2(sp / (outs - 1)) if outs > 1 else None}")
    return "; ".join(parts)


def arm_metrics(rows: list[dict], req: dict) -> list[dict]:
    """Pool each A/B arm's deliveries with the same rules as the candidates."""
    out = []
    by_arm: dict[str, list] = {}
    for r in rows:
        by_arm.setdefault(r["arm_id"], []).append(r)
    for arm, rs in sorted(by_arm.items()):
        dels = []
        for r in rs:
            d = tools.q("delivery_report", "select * from delivery_report where delivery_id=?", r["delivery_id"])
            if d:
                dels.append(tools.delivery_evidence(d[0], req))
        m = tools.pooled_metrics(dels, req) if dels else {}
        out.append({"arm_id": arm, "deliveries": [r["delivery_id"] for r in rs],
                    "ads": sorted({d["ad_id"] for d in dels}), "scopes": sorted({d["scope_id"] for d in dels}),
                    "changed_element": rs[0]["changed_element"], "assignment": rs[0]["assignment_method"],
                    "held_fixed": rs[0]["held_fixed"],
                    "reports": [f"{d['delivery_id']}: spend ${d['spend_usd']}, impr {d['impressions']}, clicks {d['clicks']}, "
                                f"outcome {_fmt_out(d['outcome'])}; secondary {_fmt_sec(d['secondary'], req['secondary_operator'], fnum(req['secondary_limit_pct']))}"
                                for d in dels],
                    "pooled": {k: m.get(k) for k in ("spend_usd", "qualifying_outcomes", "primary_value", "primary_status",
                                                     "secondary_numerator", "secondary_denominator", "secondary_rate_pct",
                                                     "secondary_status", "meets_limit")}})
    return out


def render(case: dict, plan: dict, media_desc: dict, peers: list, comparisons: list) -> str:
    req = case["request"]
    op, lim = req["secondary_operator"], fnum(req["secondary_limit_pct"])
    L = []
    L.append("## REQUEST")
    L.append(json.dumps({k: req[k] for k in req if req[k] != ""}, ensure_ascii=False))
    L.append(f"Evidence cutoff (as_of) = {req['as_of']}. Anything reported after it is NOT usable today.")

    L.append("\n## CAMPAIGN BRIEF")
    L.append(tools.get_brief(req["campaign_id"]).strip())

    L.append("\n## SCOPES FOR THIS CASE (eligible scopes can be funded; scope cap is shared by all ads in the scope)")
    for s in case["scopes"]:
        sc = s["scope"]
        L.append(f"- {sc['scope_id']}: {_scope_label(sc)} | eligible={bool(sc['eligible'])} | scope_cap="
                 f"{'none' if sc['max_spend_usd'] is None else '$' + str(clean_num(sc['max_spend_usd']))}")
        for lm in s["active_ad_limits"]:
            L.append(f"    ACTIVE {lm['limit_id']} {lm['ad_id']}: max ${clean_num(lm['max_spend_usd'])}"
                     f"{'' if lm['remaining_capacity'] is None else ', remaining_capacity ' + str(lm['remaining_capacity'])}"
                     f" (effective {lm['effective_on']}) reason: {lm['reason']}")
        for lm in s["inactive_ad_limits"]:
            L.append(f"    IGNORED {lm['limit_id']} {lm['ad_id']} [{lm['status']}]: max ${clean_num(lm['max_spend_usd'])} "
                     f"(effective {lm['effective_on']}, reported {lm['reported_on']}) reason: {lm['reason']}")
        for d in s["deliveries"]:
            fun = ", ".join(f"{k}={v['count']}" for k, v in d["funnel"].items())
            seg = f" video_segments={len(d['video_segments'])}" if d["video_segments"] else ""
            ab = f" in {','.join(a['comparison_id'] + '/' + a['arm_id'] for a in d['ab_memberships'])}" if d["ab_memberships"] else ""
            L.append(f"    {d['delivery_id']} {d['ad_id']} on {d['delivery_date']}: spend ${clean_num(d['spend_usd'])}, impr {d['impressions']}, "
                     f"clicks {d['clicks']}, interactions {d['interactions']}, video_starts {d['video_starts']}; funnel[{fun}]; "
                     f"OUTCOME {_fmt_out(d['outcome'])}; SECONDARY {_fmt_sec(d['secondary'], op, lim)}{seg}{ab}")
            if d["other_outcome_events"]:
                L.append("      other outcome events (not the success_event): " + ", ".join(
                    f"{k}={_fmt_out(v)}" for k, v in d["other_outcome_events"].items()))
            if d["other_secondary_metrics"]:
                L.append("      other secondary metrics (not the request's): " + ", ".join(
                    f"{k}:{_fmt_sec(v, op, lim)}" for k, v in d["other_secondary_metrics"].items()))
            if d["reports_after_cutoff"]:
                L.append("      reports after cutoff (cannot be used today): " + json.dumps(d["reports_after_cutoff"]))
        if s["deliveries_after_cutoff"]:
            L.append(f"    deliveries dated after cutoff (ignored): {s['deliveries_after_cutoff']}")

    L.append("\n## CANDIDATE METRICS per (ad, scope), pooled over visible deliveries")
    for c in sorted(case["candidates"], key=lambda c: (not c["scope_eligible"], c["scope_id"], c["ad_id"])):
        q = "QUALIFIES" if tools.qualifies(c) else "does not qualify"
        L.append(f"- {c['ad_id']} @ {c['scope_id']} (eligible={c['scope_eligible']}): spend ${c['spend_usd']}, outcomes={c['qualifying_outcomes']}, "
                 f"primary={c['primary_value']} [{c['primary_status']}], secondary={c['secondary_rate_pct']}% "
                 f"({c['secondary_numerator']}/{c['secondary_denominator']}) [{c['secondary_status']}] meets={c['meets_limit']}, "
                 f"ad_limit={c['ad_limit_usd']} -> {q}. {what_if(c, op, lim)}")

    L.append("\n## DEFAULT PLAN FROM THE DETERMINISTIC ENGINE")
    L.append("Rule: fund only eligible scopes with a confirmed primary result and a confirmed secondary that meets the limit; "
             "rank by the objective (lowest cost per outcome / highest net value per $ / most outcomes per $); fill best-first "
             "respecting the shared scope cap, each ad's active limit and the budget; leave the rest unallocated.")
    L.append(json.dumps({"allocations": plan["allocations"], "unallocated_budget_usd": plan["unallocated"]}))

    if comparisons:
        L.append("\n## COMPLETED A/B COMPARISONS linked to this case's deliveries")
        for cmp in comparisons:
            L.append(f"- {cmp['comparison_id']} (reported {cmp['reported_on']}, visible_at_cutoff={cmp['visible']})")
            for arm in arm_metrics(cmp["rows"], req):
                L.append("  " + json.dumps(arm, ensure_ascii=False))

    seg_lines = []
    for s in case["scopes"]:
        for d in s["deliveries"]:
            for g in d["video_segments"]:
                pa, pe, cta = g["playbacks_at_start"], g["playbacks_at_end"], g["cta_clicks"]
                seg_lines.append(
                    f"- {g['segment_report_id']} {d['delivery_id']} {d['ad_id']} {g['segment_start_ms'] / 1000:.1f}s-{g['segment_end_ms'] / 1000:.1f}s: "
                    f"playbacks {pa}->{pe} (retained {r2(100 * pe / pa) if pa else None}%), cta_clicks={cta}, "
                    f"cta_per_100_playbacks_at_start={r2(100 * cta / pa) if (pa and cta is not None) else None}")
    if seg_lines:
        L.append("\n## VIDEO SEGMENT METRICS (timestamps from the start of the original video)")
        L += seg_lines

    L.append("\n## CREATIVES (client ads in this campaign; descriptions come from the vision model)")
    used = {c["ad_id"] for c in case["candidates"]}
    for ad in tools.get_ads(req["campaign_id"]):
        if ad["ad_source"] != "campaign":
            continue
        mark = "" if ad["ad_id"] in used else " (no delivery in this case)"
        files = tools.media_list(ad["media_path"])
        L.append(f"- {ad['ad_id']}{mark}: CTA='{ad['cta']}' media={files or 'none (text only)'}")
        L.append(f"  copy: {ad['ad_copy']}")
        for i, f in enumerate(files, 1):
            md = media_desc.get(f)
            if md:
                tag = f"  creative[{i}/{len(files)}] {f.split('/')[-1]}: " if len(files) > 1 else "  creative: "
                L.append(tag + json.dumps({k: md.get(k) for k in ("summary", "timeline", "product_first_visible", "people",
                                                                   "objects", "setting", "text_in_creative", "cta_on_screen",
                                                                   "notable_details") if md.get(k)}, ensure_ascii=False))

    if peers:
        L.append("\n## PEER / COMPETITOR ADS (benchmark only when goal, audience and window are comparable)")
        seen = set()
        for p in peers:
            if p["ad_id"] not in seen:
                ad = tools.get_ad(p["ad_id"])
                L.append(f"- {p['ad_id']} {p['brand']}: CTA='{ad['cta']}' media={tools.media_list(ad['media_path'])} copy: {ad['ad_copy']}")
                for f in tools.media_list(ad["media_path"]):
                    md = media_desc.get(f)
                    if md:
                        L.append("  creative: " + json.dumps({k: md.get(k) for k in ("summary", "text_in_creative", "notable_details") if md.get(k)},
                                                             ensure_ascii=False))
                seen.add(p["ad_id"])
            sc = p["scope"] or {}
            L.append(f"  {p['delivery']['delivery_id']} in {_scope_label(sc)}: spend ${p['delivery']['spend_usd']}, "
                     f"impr {p['delivery']['impressions']}, clicks {p['delivery']['clicks']}; outcomes "
                     + json.dumps({k: (v['count'], v['report_id'], v.get('measurement_definition')) for k, v in p["outcomes"].items()})
                     + "; funnel " + json.dumps({k: v["count"] for k, v in p["funnel"].items()})
                     + "; secondary " + json.dumps({k: (v['numerator'], v['denominator'], v['window_days']) for k, v in p["secondary"].items()}))
    return "\n".join(L)
