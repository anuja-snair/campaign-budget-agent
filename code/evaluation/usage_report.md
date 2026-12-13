# Token usage and cost — scored run

Generated 2026-12-12 21:48 from the per-case usage saved by the run that produced the CSV.

Providers: Google Gemini API (free tier) as primary, Groq (free tier) as text-only fallback. Free tiers bill $0; the 'paid-equivalent' column shows what the same tokens would cost at paid list prices (USD per 1M input/output tokens: {"gemini": [0.3, 2.5], "groq": [0.15, 0.6]}).

| Provider:model | Calls | Input tokens | Output tokens | Thinking tokens | Total tokens | Actual cost (USD) | Paid-equivalent (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemini:gemini-3.1-flash-lite | 633 | 4,841,590 | 465,980 | 332,528 | 5,640,098 | 0.00 | 3.45 |
| gemini:gemini-3.1-flash-lite,gemini:gemini-3.5-flash-lite | 8 | 42,619 | 6,001 | 2,282 | 50,902 | 0.00 | 0.03 |
| gemini:gemini-3.5-flash-lite | 35 | 233,387 | 24,567 | 0 | 257,954 | 0.00 | 0.13 |
| gemini:gemini-3.5-flash-lite (creative inspection) | 73 | 491,681 | 31,150 | 0 | 522,831 | 0.00 | 0.23 |
| gemini:gemini-flash-latest (creative inspection) | 15 | 125,659 | 7,224 | 0 | 132,883 | 0.00 | 0.06 |
| **Total** | **764** | **5,734,936** | **534,922** | **334,810** | **6,604,668** | **0.00** | **3.89** |

- Requests in run: 500 (cases with saved results: 500)
- Average tokens per request: 13,209
- Average model calls per request: 1.53
- Estimated total cost: $0.00 (free tier); paid-equivalent $3.89
- Estimated cost per request: $0.00; paid-equivalent $0.0078

Notes: creative descriptions are generated once per media file and cached, so they are counted once for the whole run. Calls replayed from the on-disk response cache are counted with their original token usage. 'none' rows are cases finished by the engine-only fallback (zero model tokens).
