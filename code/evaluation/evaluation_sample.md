# Evaluation — sample run

Generated 2026-12-12 19:31 by `code/evaluation/main.py` over `sample_run_output.csv` and the agent traces in `traces/`.

## Summary

- Cases: 37 | PASS 33 | PASS_WITH_ISSUES 4 | FAIL 0
- Header matches contract: True | rows in CSV: 37 | unexpected case IDs: none
- Engine-only fallback rows: 0
- Worked-plan agreement: allocations 37/37, unallocated 37/37, comparisons present when expected 34/37, creative present when expected 35/37

### Most common issues

- 2 × reasoning: question asks for a test but none proposed
- 1 × reasoning: rationale states $131 unallocated but the plan leaves $49
- 1 × reasoning: test is priced in the request but cost/fit fields are missing
- 1 × reasoning: rationale states $50 unallocated but the plan leaves $60

## Method

Each case is re-derived from the raw tables, independent of the agent's own numbers: evidence (trace steps, citations, cutoff), reasoning (recomputed metrics, comparison findings, test design, cost and timing), and decision (eligibility, caps, ad limits, budget, secondary limit, reconciliation). Verdicts: PASS = no issues; PASS_WITH_ISSUES = decision valid but evidence or reasoning gaps; FAIL = a hard constraint is broken or the row is missing.

## Verdicts

| case_id | verdict | reason | relevant steps |
|---|---|---|---|
| case_01 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_02 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_03 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_04 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_05 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_06 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_07 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_08 | PASS_WITH_ISSUES | R: rationale states $131 unallocated but the plan leaves $49 | engine:default_plan, llm:plan, engine:final_plan |
| case_09 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_10 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_11 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_12 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_13 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_14 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_15 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_16 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_17 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_18 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_19 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_20 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_21 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_22 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_23 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_24 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_25 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_26 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_27 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_28 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_29 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_30 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_31 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_32 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_33 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_34 | PASS_WITH_ISSUES | R: question asks for a test but none proposed | engine:default_plan, llm:plan, engine:final_plan |
| case_35 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_636 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing; R: rationale states $50 unallocated but the plan leaves $60 | engine:default_plan, llm:plan, engine:final_plan |
| case_637 | PASS_WITH_ISSUES | R: question asks for a test but none proposed | engine:default_plan, llm:plan, engine:final_plan |
