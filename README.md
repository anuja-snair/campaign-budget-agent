# Campaign Budget Agent

An AI agent that decides **where a marketing agency should spend its clients' ad budgets**: which ads to fund, in which markets, and how much. It explains every decision with evidence.

Built in 24 hours for **HackerRank Orchestrate (December 2026)**, a hackathon for building AI agents. The challenge was called *"Are the Campaigns Working?"*.

---

## The problem

An agency runs ads for 30 client brands. For each of 500 budget requests, the agent gets:

- a **budget** (e.g. $180),
- a **goal**, e.g. the lowest cost per fulfilled order, the highest net value, or the most confirmed sign-ups,
- a **guardrail** the client won't break, e.g. "app uninstalls must stay at or below 10%",
- a **decision date**: only evidence reported by then may be used,
- a **question in plain English**, often with a twist ("Boston is closed this week", "the creative must show the correct store address").

The evidence lives in SQLite tables (deliveries, outcome reports, guardrail reports, market caps, ad limits, A/B tests, video segment stats) plus the ad images and videos.

The agent must return a budget split per ad and market, the money it leaves unspent, the metrics behind the decision, creative recommendations, A/B test analysis or proposals, citations, and a short rationale.

## How it works

**Code does the maths; AI does the understanding.**

```
request ─► retrieval tools ─► rule engine ─► LLM judgement ─► engine recomputes ─► reviewer ─► verifier ─► output row
```

1. **Retrieval tools** (`tools.py`) collect the evidence for a request. They respect the decision date: the latest report on or before that day, anything unsettled is *pending*, and only ad limits already in force apply.
2. **Rule engine.** For every ad in every market it computes the goal metric and the guardrail rate, keeps only ads that pass, then funds the best ones first within market caps, ad limits and the budget. Money without evidence stays unallocated.
3. **Creative inspection** (`media.py`). A vision model describes each image and video once (videos as timestamped frames) and the descriptions are cached.
4. **LLM judgement** (`agent.py`). Gemini reads the question and a compact evidence pack. It can only *exclude* options, *tighten* limits, or supply per-ad values stated in the question. It also writes creative recommendations, A/B analysis, test proposals and the rationale.
5. **Recompute.** The engine reruns the allocation with the model's decisions, so the model never writes dollar amounts and can't break a rule.
6. **Reviewer.** If the model wants to exclude an ad that qualifies on performance, a second check looks at the **actual image pixels or video frames** and can overturn the exclusion. For example, a signed crop can remove a wrong store address.
7. **Verifier** (`verify.py`). Checks budget, caps, limits, the guardrail and the decision date, and drops any citation that doesn't exist.

A separate **evaluator** (`evaluation/main.py`) rebuilds every case from the raw data and grades evidence, reasoning and decision for each one.

## Results

| Check | Result |
|---|---|
| Practice set (37 cases with worked answers) | **37/37** budget splits and **270/270** metric values match exactly |
| Full set (500 cases), hard-rule violations | **0** |
| Evaluator verdicts (500 cases) | **459 PASS**, 41 pass with minor issues, **0 FAIL** |
| Model cost | **$0**: free Gemini tier, cached and resumable |
| Hackathon | **#2** on the live leaderboard during evaluation (final results 15 Dec 2026) |

## Running it on free models

The agent runs entirely on **free tiers**:
- **Gemini** (Google AI Studio) is the primary model for text and vision. Each free model has its own daily quota, so the agent **rotates** between Flash-Lite models and moves to the next when one runs out or is overloaded.
- **Groq** is a text-only fallback.
- Every model response is **cached on disk**, so reruns are free and reproducible.
- Runs are **resumable**: if the daily quota ends mid-run, rerunning continues where it stopped.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r code/requirements.txt
cp code/.env.example code/.env          # add your free GEMINI_API_KEY (and optional GROQ_API_KEY)

python code/check_setup.py              # verify keys and models
python code/main.py --sample            # 37 practice cases
python code/evaluation/main.py --sample # grade against the worked answers
python code/main.py                     # all 500 requests -> output.csv
python code/evaluation/main.py          # -> code/evaluation/evaluation.md + usage_report.md
```

`python code/main.py --offline` runs the rule engine alone, with no API key needed.

## Repository layout

```
code/
  main.py               run the agent over a requests file
  agent.py              per-request pipeline: retrieve, judge, recompute, review, verify
  tools.py              cutoff-aware retrieval + metric and allocation engine
  packet.py             compact evidence pack for the model
  llm.py                Gemini/Groq router: rotation, retries, cache, usage ledger
  media.py              image/video inspection (cached)
  verify.py             hard-rule checks
  prompts/              agent, reviewer and creative-description prompts
  evaluation/           evaluator + evaluation.md + usage_report.md
  traces/               one JSON trace per case
  README.md             detailed design notes
dataset/                challenge data (from the HackerRank starter repo)
scripts/                submission helpers
```

## Known limitations

- **Tied ads with a named requirement.** When two ads perform identically and only one matches a location or product named in a placement rule, the agent can pick the less suitable one.
- **Missing details.** A few answers leave out a requested video timestamp or the cost fields of a priced test (flagged in `evaluation.md`).
- **Missing guardrail value.** A request with a blank guardrail limit is not handled yet; the fix is to treat it as unknown and fund nothing.
- **Free-tier wording.** Free models write less polished explanations than larger paid models.

## Credits

- Challenge, starter repo and dataset: [HackerRank Orchestrate, December 2026](https://github.com/interviewstreet/hackerrank-orchestrate-december26).
- Built by Anuja Nair, with Claude (Anthropic) as an AI coding assistant. The development log is kept in `log.txt` (not included in this repo).
- Models used by the agent: Google Gemini (Flash / Flash-Lite) and Groq (gpt-oss-120b), on free tiers.
