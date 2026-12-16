# Results on real models (16 December 2026)

Every number here was produced by running the code. Nothing was filled in by hand.

## First version (gemini-3.5-flash-lite, whole record placed in the prompt)

| Skill | Unseen emails correct |
|---|---|
| None | 3 of 12 |
| Learned live (1 rule) | 6 of 12 |
| Learned in four simulated weeks | 5 of 12 |
| Written by hand | 12 of 12 |

In week 4 the average edit cost was 28%, against 68% for the agent that never learns. Only 1 of 3 habits was learned, and 4 proposals were rejected. One cause was a bug: the rule cited a policy clause that search had not fetched, so the self-check failed the reply. This is fixed in the current version.

## Search (40 questions, `evals/search_test.py`)

| Method | Right clause first | Right clause in the top 3 |
|---|---|---|
| Shared words (first version) | 16 of 30 | 23 of 30 |
| Keywords (BM25) | 13 of 30 | 21 of 30 |
| Keywords + meaning | 19 of 30 | 27 of 30 |
| Meaning (used now) | 25 of 30 | 30 of 30 |

Two embedding models were compared on these same questions, so the last two rows are slightly optimistic. "The policy does not cover this" was judged correctly for 18 of 20 questions that were not used to set the threshold.

## Current version: small checks with the real tool loop

| Model | No skill | Skill written by hand |
|---|---|---|
| gemini-3.1-flash-lite | 2 of 6 | 6 of 6 |
| Groq gpt-oss-20b | 1 of 6 | 5 of 6 |
| Groq gpt-oss-120b | not run | 5 of 6 |

These six are saved cases, not sealed ones. They were run before two later changes: every decision now needs a lookup, and failed checks get two retries.

Precedents: after three design changes, both Groq models approved the real portal outage and refused the look-alike. Those two emails guided the changes, so they are not evidence that it works in general.

## Not run yet on the current version

The full rule test, the policy update, the 20-email exception test (the go or stop decision), the four simulated weeks and the 15 unseen emails. Together they need at least 1,090 model calls. Free limits measured on our key: 500 requests a day for a Gemini Flash-Lite model, 100 a day for each Groq model.
