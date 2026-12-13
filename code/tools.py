"""Evidence-retrieval tools and deterministic metric engine.

Every function respects the request's `as_of` cutoff: a report, limit, or
comparison is visible only when its `reported_on` (and, for limits,
`effective_on`) is on or before the cutoff. Anything later is returned
separately as "not yet visible" so the agent can explain it, never use it.
"""
from __future__ import annotations

import csv
import glob
import os
import re
import sqlite3
import threading
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATASET_DIR", os.path.join(ROOT, "dataset"))


# --------------------------------------------------------------------------
# Low-level access
# --------------------------------------------------------------------------
_local = threading.local()


def _conn(db: str) -> sqlite3.Connection:
    """One read-only connection per thread per database."""
    conns = getattr(_local, "conns", None)
    if conns is None:
        conns = _local.conns = {}
    if db not in conns:
        uri = "file:" + os.path.join(DATA, f"{db}.sqlite").replace(os.sep, "/") + "?mode=ro"
        c = sqlite3.connect(uri, uri=True)
        c.row_factory = sqlite3.Row
        conns[db] = c
    return conns[db]


def q(db: str, sql: str, *args) -> list[dict]:
    return [dict(r) for r in _conn(db).execute(sql, args)]


@lru_cache(maxsize=None)
def load_requests(filename: str = "marketing_requests.csv") -> dict[str, dict]:
    with open(os.path.join(DATA, filename), encoding="utf-8") as f:
        return {r["case_id"]: r for r in csv.DictReader(f)}


def fnum(x):
    if x in (None, ""):
        return None
    return float(x)


def r2(x):
    return None if x is None else round(x + 0.0, 2)


def clean_num(x):
    """Render 55.0 as 55, keep 4.77 as 4.77."""
    if x is None:
        return None
    x = round(float(x), 2)
    return int(x) if x == int(x) else x


# --------------------------------------------------------------------------
# Tool: brief
# --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def _brief_index() -> dict[str, str]:
    idx = {}
    for path in glob.glob(os.path.join(DATA, "campaign_briefs", "*.md")):
        text = open(path, encoding="utf-8").read()
        m = re.search(r"campaign_\d+", text)
        if m:
            idx[m.group(0)] = path
    return idx


def get_brief(campaign_id: str) -> str:
    path = _brief_index().get(campaign_id)
    return open(path, encoding="utf-8").read() if path else ""


# --------------------------------------------------------------------------
# Tool: ads / creatives
# --------------------------------------------------------------------------
def get_ads(campaign_id: str) -> list[dict]:
    return q("ads", "select * from ads where campaign_id=? order by ad_source, ad_id", campaign_id)


def media_list(media_path: str | None) -> list[str]:
    """An ad's media_path may hold several newline-separated files (carousel)."""
    return [m.strip() for m in re.split(r"[\n;]+", media_path or "") if m.strip()]


def get_ad(ad_id: str) -> dict | None:
    r = q("ads", "select * from ads where ad_id=?", ad_id)
    return r[0] if r else None


# --------------------------------------------------------------------------
# Visibility helpers
# --------------------------------------------------------------------------
def _latest_visible(rows: list[dict], as_of: str):
    vis = [r for r in rows if r["reported_on"] <= as_of]
    later = [r for r in rows if r["reported_on"] > as_of]
    return (max(vis, key=lambda r: r["reported_on"]) if vis else None), later


def compare(value, op, limit):
    if value is None:
        return None
    return {"<=": value <= limit, ">=": value >= limit, "<": value < limit, ">": value > limit}[op]


# --------------------------------------------------------------------------
# Tool: per-delivery evidence
# --------------------------------------------------------------------------
def delivery_evidence(d: dict, req: dict) -> dict:
    as_of = req["as_of"]
    did = d["delivery_id"]
    outs = q("outcome_reports", "select * from outcome_reports where delivery_id=?", did)
    by_event: dict[str, list] = {}
    for o in outs:
        by_event.setdefault(o["event"], []).append(o)
    funnel, outcome, other_outcomes, hidden = {}, None, {}, []
    for ev, rows in by_event.items():
        latest, later = _latest_visible(rows, as_of)
        hidden += [{"report_id": x["report_id"], "event": ev, "count": x["count"], "reported_on": x["reported_on"]} for x in later]
        if latest is None:
            continue
        item = {
            "report_id": latest["report_id"], "count": latest["count"], "reported_on": latest["reported_on"],
            "settles_on": latest["settles_on"], "measurement_definition": latest["measurement_definition"],
        }
        if ev == req["success_event"]:
            outcome = item
        elif latest["stage"] == "funnel":
            funnel[ev] = item
        else:
            other_outcomes[ev] = item

    secs = q("secondary_reports", "select * from secondary_reports where delivery_id=?", did)
    sec_by: dict[str, list] = {}
    for s in secs:
        sec_by.setdefault(s["metric"], []).append(s)
    secondary, other_secondary = None, {}
    for m, rows in sec_by.items():
        latest, later = _latest_visible(rows, as_of)
        hidden += [{"report_id": x["report_id"], "metric": m, "numerator": x["numerator"], "denominator": x["denominator"],
                    "reported_on": x["reported_on"]} for x in later]
        if latest is None:
            continue
        item = {k: latest[k] for k in ("report_id", "numerator", "denominator", "window_days", "reported_on", "settles_on")}
        if m == req["secondary_metric"]:
            secondary = item
        else:
            other_secondary[m] = item

    segs = q("video_segment_metrics", "select * from video_segment_metrics where delivery_id=? and reported_on<=? order by segment_start_ms",
             did, as_of)
    abs_ = q("ab_tests", "select comparison_id, arm_id, reported_on from ab_tests where delivery_id=?", did)
    return {
        **{k: d[k] for k in ("delivery_id", "scope_id", "ad_id", "delivery_date", "impressions", "clicks", "interactions",
                             "video_starts", "spend_usd")},
        "outcome": outcome, "funnel": funnel, "other_outcome_events": other_outcomes,
        "secondary": secondary, "other_secondary_metrics": other_secondary,
        "video_segments": segs, "ab_memberships": abs_, "reports_after_cutoff": hidden,
    }


# --------------------------------------------------------------------------
# Tool: ad limits
# --------------------------------------------------------------------------
def ad_limits_for_scope(scope_id: str, as_of: str) -> dict:
    rows = q("ad_limits", "select * from ad_limits where scope_id=? order by ad_id, effective_on, reported_on", scope_id)
    active, inactive = {}, []
    for r in rows:
        if r["effective_on"] <= as_of and r["reported_on"] <= as_of:
            cur = active.get(r["ad_id"])
            if cur is None or (r["effective_on"], r["reported_on"]) >= (cur["effective_on"], cur["reported_on"]):
                if cur:
                    inactive.append({**cur, "status": "superseded"})
                active[r["ad_id"]] = r
            else:
                inactive.append({**r, "status": "superseded"})
        else:
            inactive.append({**r, "status": "not_yet_effective_or_visible"})
    return {"active": active, "inactive": inactive}


# --------------------------------------------------------------------------
# Metric engine
# --------------------------------------------------------------------------
def unit_value(req: dict, ad_id: str, overrides: dict | None = None):
    if overrides and ad_id in overrides:
        return overrides[ad_id]
    v = fnum(req.get("outcome_value_usd"))
    if v is None:
        return None
    return v - (fnum(req.get("incentive_cost_usd")) or 0.0)


def pooled_metrics(dels: list[dict], req: dict, value_overrides=None) -> dict:
    """Pool one ad's deliveries inside one scope."""
    spend = sum(d["spend_usd"] for d in dels)
    lim = fnum(req["secondary_limit_pct"])
    op = req["secondary_operator"]
    outs, pend_out, num, den, pend_sec, missing_out, missing_sec = 0, [], 0, 0, [], [], []
    for d in dels:
        o = d["outcome"]
        if o is None:
            missing_out.append(d["delivery_id"])
        elif o["count"] is None:
            pend_out.append(o.get("settles_on"))
        else:
            outs += o["count"]
        s = d["secondary"]
        if s is None:
            missing_sec.append(d["delivery_id"])
        elif s["numerator"] is None:
            pend_sec.append(s.get("settles_on"))
        else:
            num += s["numerator"]
            den += s["denominator"] or 0

    if missing_out and len(missing_out) == len(dels):
        p_status = "unavailable"
    elif pend_out and len(pend_out) == len(dels):
        p_status = "pending"
    elif pend_out or missing_out:
        p_status = "partial_window"
    else:
        p_status = "confirmed"

    if missing_sec and len(missing_sec) == len(dels):
        s_status = "unavailable"
    elif pend_sec and len(pend_sec) == len(dels):
        s_status = "pending"
    elif pend_sec or missing_sec:
        s_status = "partial_window"
    elif den == 0:
        s_status = "unavailable"
    else:
        s_status = "confirmed"

    rate = r2(100.0 * num / den) if (s_status in ("confirmed", "partial_window") and den) else None
    meets = compare(rate, op, lim) if s_status == "confirmed" else None

    obj = req["objective"]
    ad_id = dels[0]["ad_id"]
    if p_status != "confirmed":
        pval = None
    elif obj == "cost_per_outcome":
        pval = r2(spend / outs) if outs else None
    elif obj == "net_value":
        uv = unit_value(req, ad_id, value_overrides)
        pval = r2(outs * uv - spend) if uv is not None else None
    else:  # max_confirmed_outcomes
        pval = outs

    # ranking score: higher is better
    score = None
    if p_status == "confirmed" and outs:
        if obj == "cost_per_outcome":
            score = -spend / outs
        elif obj == "net_value" and pval is not None:
            score = pval / spend if spend else None
        elif obj == "max_confirmed_outcomes":
            score = outs / spend if spend else outs
    return {
        "spend_usd": clean_num(spend), "qualifying_outcomes": outs if p_status != "pending" else None,
        "primary_status": p_status, "primary_value": pval,
        "primary_pending_settles_on": sorted(x for x in pend_out if x) or None,
        "secondary_numerator": num if s_status != "pending" else None,
        "secondary_denominator": den if den else None,
        "secondary_rate_pct": rate, "secondary_status": s_status, "meets_limit": meets,
        "secondary_pending_settles_on": sorted(x for x in pend_sec if x) or None,
        "score": score,
        "delivery_ids": [d["delivery_id"] for d in dels],
    }


PRIMARY_NAME = {"cost_per_outcome": ("cost_per_outcome", "USD"),
                "net_value": ("net_value", "USD"),
                "max_confirmed_outcomes": ("max_confirmed_outcomes", "count")}


# --------------------------------------------------------------------------
# Tool: full case packet
# --------------------------------------------------------------------------
def build_case(case_id: str, req: dict, value_overrides=None) -> dict:
    as_of = req["as_of"]
    scopes = q("case_scopes", "select * from case_scopes where case_id=? order by scope_id", case_id)
    scope_out, candidates = [], []
    for s in scopes:
        all_dels = q("delivery_report", "select * from delivery_report where scope_id=? order by delivery_date, delivery_id", s["scope_id"])
        vis = [d for d in all_dels if d["delivery_date"] <= as_of]
        evid = [delivery_evidence(d, req) for d in vis]
        limits = ad_limits_for_scope(s["scope_id"], as_of)
        by_ad: dict[str, list] = {}
        for e in evid:
            by_ad.setdefault(e["ad_id"], []).append(e)
        for ad_id, ds in by_ad.items():
            m = pooled_metrics(ds, req, value_overrides)
            lim = limits["active"].get(ad_id)
            cap = s["max_spend_usd"]
            ad_cap = lim["max_spend_usd"] if lim else None
            candidates.append({
                "ad_id": ad_id, "scope_id": s["scope_id"], "scope_eligible": bool(s["eligible"]),
                "scope_cap_usd": cap, "ad_limit_usd": ad_cap,
                "ad_limit_id": lim["limit_id"] if lim else None,
                "ad_limit_reason": lim["reason"] if lim else None,
                **m,
            })
        scope_out.append({
            "scope": s, "deliveries": evid,
            "deliveries_after_cutoff": [d["delivery_id"] for d in all_dels if d["delivery_date"] > as_of],
            "active_ad_limits": list(limits["active"].values()),
            "inactive_ad_limits": limits["inactive"],
        })
    return {"request": req, "scopes": scope_out, "candidates": candidates}


def qualifies(c: dict) -> bool:
    return (c["scope_eligible"] and c["primary_status"] == "confirmed" and c["score"] is not None
            and c["secondary_status"] == "confirmed" and c["meets_limit"] is True
            and (c["ad_limit_usd"] is None or c["ad_limit_usd"] > 0)
            and (c["scope_cap_usd"] is None or c["scope_cap_usd"] > 0))


def _cushion(c: dict) -> float:
    r = c.get("secondary_rate_pct")
    return r if r is not None else 0.0


def greedy_allocate(candidates: list[dict], budget: float, excluded: set | None = None,
                    cap_overrides: dict | None = None) -> tuple[list[dict], float]:
    """Fund qualifying (ad, scope) pairs best-first.

    Scope caps are shared by every ad in the scope; ad limits cap one ad.
    `excluded` holds (ad_id, scope_id) pairs or scope_ids the agent rejected.
    `cap_overrides` maps "ad_id|scope_id" or scope_id to a tighter USD cap.
    """
    excluded = excluded or set()
    cap_overrides = cap_overrides or {}
    pool = [c for c in candidates if qualifies(c)
            and (c["ad_id"], c["scope_id"]) not in excluded and c["scope_id"] not in excluded]
    # ties on the objective go to the placement with more room under the secondary limit
    pool.sort(key=lambda c: (-round(c["score"], 9), _cushion(c), c["ad_id"], c["scope_id"]))
    scope_room: dict[str, float] = {}
    left = budget
    allocs = []
    for c in pool:
        sid = c["scope_id"]
        if sid not in scope_room:
            cap = c["scope_cap_usd"] if c["scope_cap_usd"] is not None else budget
            if sid in cap_overrides:
                cap = min(cap, cap_overrides[sid])
            scope_room[sid] = cap
        room = scope_room[sid]
        if c["ad_limit_usd"] is not None:
            room = min(room, c["ad_limit_usd"])
        k = f"{c['ad_id']}|{sid}"
        if k in cap_overrides:
            room = min(room, cap_overrides[k])
        amt = min(room, left)
        if amt <= 0:
            continue
        amt = float(int(amt)) if amt >= 1 else amt  # whole dollars, never above a cap
        allocs.append({"ad_variant_id": c["ad_id"], "scope": {"scope_id": sid}, "allocation_usd": clean_num(amt)})
        scope_room[sid] -= amt
        left -= amt
        if left <= 0:
            break
    return allocs, clean_num(left)


# --------------------------------------------------------------------------
# Tool: comparisons
# --------------------------------------------------------------------------
def get_comparisons(delivery_ids: list[str], as_of: str) -> list[dict]:
    if not delivery_ids:
        return []
    ph = ",".join("?" * len(delivery_ids))
    cids = {r["comparison_id"] for r in q("ab_tests", f"select comparison_id from ab_tests where delivery_id in ({ph})", *delivery_ids)}
    out = []
    for cid in sorted(cids):
        rows = q("ab_tests", "select * from ab_tests where comparison_id=? order by arm_id, delivery_id", cid)
        out.append({"comparison_id": cid, "visible": all(r["reported_on"] <= as_of for r in rows),
                    "reported_on": max(r["reported_on"] for r in rows), "rows": rows})
    return out


# --------------------------------------------------------------------------
# Tool: peer benchmarks
# --------------------------------------------------------------------------
def peer_evidence(campaign_id: str, req: dict) -> list[dict]:
    out = []
    for ad in q("ads", "select * from ads where campaign_id=? and ad_source='peer'", campaign_id):
        dels = q("delivery_report", "select * from delivery_report where ad_id=? and delivery_date<=?", ad["ad_id"], req["as_of"])
        for d in dels:
            sc = q("case_scopes", "select * from case_scopes where scope_id=?", d["scope_id"])
            ev = delivery_evidence(d, {**req, "success_event": "__none__", "secondary_metric": "__none__"})
            out.append({"ad_id": ad["ad_id"], "brand": ad["brand"], "scope": sc[0] if sc else None,
                        "delivery": {k: ev[k] for k in ("delivery_id", "delivery_date", "impressions", "clicks", "spend_usd")},
                        "outcomes": ev["other_outcome_events"], "funnel": ev["funnel"],
                        "secondary": ev["other_secondary_metrics"]})
    return out
