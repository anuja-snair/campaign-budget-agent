# Are the Campaigns Working? — campaign-planning agent

A hybrid agent that tells a marketing agency which ads to fund, where, and how much, for 500 client requests. Deterministic tools retrieve evidence and do every calculation. An LLM handles the judgement calls: reading each request's twist, checking creatives against placement rules, analysing A/B results, designing follow-up tests and writing the plan. A verifier and an independent evaluator check the result.

It runs entirely on **free tiers**: Google Gemini (primary, text + vision) and Groq (text-only fallback).

## Setup

```bash
# from the repository root, Python 3.10+
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r code/requirements.txt
copy code\.env.example code\.env      # macOS/Linux: cp code/.env.example code/.env
# edit code/.env and paste your free keys (never commit or zip this file)
```

Keys: Gemini from https://aistudio.google.com (Get API key); Groq from https://console.groq.com/keys. No card needed.

## Run

```bash
python code/main.py --sample                 # 37 sample requests -> sample_run_output.csv
python code/evaluation/main.py --sample      # score against the worked plans -> evaluation/evaluation_sample.md

python code/main.py                          # 500 scored requests -> output.csv (repo root)  <- the one reproduce command
python code/evaluation/main.py               # -> evaluation/evaluation.md + evaluation/usage_report.md
```

* **Resumable.** Each finished case is saved to `code/results/<run>/`. If the free daily quota runs out, the run stops cleanly; run the same command again (quotas reset at midnight Pacific) and it continues.
* `--workers N` sets parallel cases (default 2; free tiers prefer 1–2). `GEMINI_RPM` / `GROQ_RPM` in `.env` pace requests.
* `--offline` runs the deterministic engine only (no model) for smoke tests. `--fill-offline` lets a quota-limited run finish remaining cases with the engine-only fallback; those rows are flagged in the evaluation.
* All model responses are cached in `code/cache/` keyed by the full request, so rerunning reproduces `output.csv` without new API calls.

## Architecture

```
request ──► tools (cutoff-aware retrieval)          ──► evidence packet ──► LLM (plan + narrative)
            brief · scopes · deliveries · outcomes       metrics, IDs,       exclusions / cap & value overrides,
            secondary · ad limits · A/B arms · video     default plan,       creative recs, A/B analysis,
            segments · creatives (vision, cached) ·      creatives           test design, citations, rationale
            peers                                                                │
                                                       engine recomputes allocations from the LLM's decisions
                                                                                 │
                                         verifier (caps, eligibility, budget, limit, IDs, cutoff) ──► output row + trace
```

| File | Role |
|---|---|
| `tools.py` | Retrieval tools + metric engine. Applies `as_of`: latest report with `reported_on <= as_of`; a report with `settles_on` and no count is **pending**; ad limits count only if `effective_on` and `reported_on <= as_of` (later ones are "next window", earlier ones superseded). Pools an ad's deliveries in a scope. Greedy allocation: best objective first, shared scope caps, per-ad limits, budget. |
| `media.py` | Creative inspection. Images go to the vision model; videos are sampled at 1 frame/s with timestamps from the start of the file. One description per file, cached in `cache/media/`. |
| `packet.py` | Renders the compact evidence packet with stable source IDs and precomputed figures (cushion to limit, max tolerable events, rate after one more event, outcomes per $100, A/B arm pooling, CTA clicks per 100 playbacks). |
| `prompts/agent_system.md` | The agent's rules and output schema. |
| `agent.py` | Orchestrates one case, applies the model's decisions through the engine, re-asks for the narrative if the plan changed, sanitises citations and comparisons, saves a trace. |
| `prompts/exclusion_review.md` | Second-opinion reviewer. When the planner wants to exclude an ad that qualifies on performance, the reviewer sees the real image pixels or timestamped video frames, the placement requirements and the request, and can overturn the exclusion (e.g. a signed crop removes a wrong address; historical spend never uses up a new-spend limit). Overturned exclusions trigger a narrative rewrite. |
| `verify.py` | Hard-constraint checks shared by the agent and evaluator. |
| `llm.py` | Provider router (Gemini → Groq), pacing, 429 handling, daily-quota fallback, disk cache, usage ledger. |
| `evaluation/main.py` | Evaluator: one verdict per case + usage report. |
| `traces/` | One JSON trace per case: every tool call, the model's decisions, final plan and verifier result. |

### Results on the final run
* 500/500 rows, zero hard-rule violations (caps, ad limits, eligibility, budget, secondary limit, reconciliation).
* Sample set: 37/37 allocations and unallocated amounts match the worked plans; 0 FAIL in the evaluator.
* The model changed the default plan in a minority of cases, for reasons the rules cannot see: per-ad contribution values given in the question, shared caps across ads, single indivisible bookings, and creatives that fail a placement requirement.
* Known residual issue: in tie cases where two ads perform identically but only one matches a named location or product (e.g. case_451, case_452), the reviewer can approve both and the tie-break may pick the less suitable ad.

### Why hybrid
Allocation errors are the costliest mistake and are fully determined by the records, so the arithmetic is code: on the 37 worked samples the engine reproduces **37/37 allocations and 270/270 decision metrics** exactly. The model is used where judgement is needed and its decisions flow back through the engine, so it cannot overspend a cap or fund a failing placement.

### How the agent uses comparisons
Completed A/B tests linked to the case's deliveries are retrieved, filtered to those reported by the cutoff, and each arm's deliveries are pooled with the same rules as candidates (spend, qualifying outcomes, primary value, secondary counts and rate, limit check). The model reports both arms, which arms pass the limit, what is pending, and whether the test isolates one element (credit a single element only if everything else was held fixed). When more evidence would change the decision it proposes a test with one varied element, explicit held-fixed items, and a decision rule on primary + secondary; when the request prices a test it adds cost, `available_for_test_usd` (= the unallocated budget after rollout), fit and timing.

### How the evaluator reviews decisions
Independently of the agent's own numbers it rebuilds each case from the raw tables and checks: **Evidence** (trace shows each retrieval step; citations exist and predate the cutoff; funded scopes and their reports are cited), **Reasoning** (decision metrics match a recomputation; analysed comparisons are visible and quote arm results; proposed tests have varied/held-fixed/decision rule mentioning the secondary limit; priced tests carry cost and fit; requested timestamps are cited), **Decision** (eligibility, scope caps, ad limits, budget, secondary limit, reconciliation). On the sample run it also compares against the worked plans.

## Reproducibility and nondeterminism
Temperature is 0 and every response is cached, so a rerun from the same cache is byte-identical. A fresh run can differ slightly in wording (free-tier models are not perfectly deterministic and provider fallback depends on quota at run time); allocations change only if the model makes a different exclusion decision, which the trace records.

## Packaging
`python code/package_submission.py` stages `code/` (no `.env`, caches or per-case result files) and writes a fresh `code.zip`, then checks `output.csv`.

## Token usage
See `evaluation/usage_report.md` (generated from the run that produced `output.csv`). Free tiers bill $0; the report also shows a paid-equivalent estimate.
