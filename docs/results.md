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

## Current version (gemini-3.1-flash-lite, real tool calls)

The whole demo script was run once on the real model.

| Step | Result |
|---|---|
| Rule learned from three employees' edits | Passed: 4 of 15 saved emails correct before, 9 after, none broken |
| Vague rule typed by hand | Rejected: it fixed only 2, and 3 are needed |
| Policy change | The rule was rewritten and passed: 6 of 15 before, 9 after, none broken. The precedent went out of use |

**11 unseen emails:** no skill 3, after learning one rule 5, skill written by hand 10. The learned skill covers only one of the four habits, so most of the gap remains.

**Precedents, 10 emails.** The rule for success was written before the run: fix at least 3 of 4 exceptions and make nothing else worse.

| Setup | Exceptions | Look-alikes | Normal | Tokens per email |
|---|---|---|---|---|
| Policy + skill | 0 of 4 | 4 of 4 | 2 of 2 | 3,830 |
| Policy + skill + precedents | 4 of 4 | 4 of 4 | 2 of 2 | 7,437 |

Result: go. The cost is about twice the tokens.

**Read these with care.** The sets are tiny and we wrote the emails ourselves. The tests were made smaller to save model calls, before this run. The way precedents are shown to the agent was improved using two demo emails, not these ten. Each test was run once; only changed results in rule tests were repeated.

## Not run

The four simulated weeks on the current version, and the full set on Groq (its free limit is 100 requests a day for each model). On six saved emails, Groq gpt-oss-20b scored 1 without a skill and 5 with the one written by hand.
