# Token usage and cost — sample run

Generated 2026-12-12 19:31 from the per-case usage saved by the run that produced the CSV.

Providers: Google Gemini API (free tier) as primary, Groq (free tier) as text-only fallback. Free tiers bill $0; the 'paid-equivalent' column shows what the same tokens would cost at paid list prices (USD per 1M input/output tokens: {"gemini": [0.3, 2.5], "groq": [0.15, 0.6]}).

| Provider:model | Calls | Input tokens | Output tokens | Thinking tokens | Total tokens | Actual cost (USD) | Paid-equivalent (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemini:gemini-3.5-flash-lite | 37 | 432,019 | 25,457 | 0 | 457,476 | 0.00 | 0.19 |
| gemini:gemini-3.5-flash-lite (creative inspection) | 73 | 491,681 | 31,150 | 0 | 522,831 | 0.00 | 0.23 |
| gemini:gemini-flash-latest (creative inspection) | 15 | 125,659 | 7,224 | 0 | 132,883 | 0.00 | 0.06 |
| **Total** | **125** | **1,049,359** | **63,831** | **0** | **1,113,190** | **0.00** | **0.47** |

- Requests in run: 37 (cases with saved results: 37)
- Average tokens per request: 30,086
- Average model calls per request: 3.38
- Estimated total cost: $0.00 (free tier); paid-equivalent $0.47
- Estimated cost per request: $0.00; paid-equivalent $0.0128

Notes: creative descriptions are generated once per media file and cached, so they are counted once for the whole run. Calls replayed from the on-disk response cache are counted with their original token usage. 'none' rows are cases finished by the engine-only fallback (zero model tokens).
