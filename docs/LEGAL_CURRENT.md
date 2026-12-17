# The /legal endpoint today

Read from the code on 17 December 2026 (`main`, commit `6eaa30a`). All data is fictional. The page says that drafts are for a lawyer to check; it gives no legal advice.

## How it is wired

| Part | Where |
|---|---|
| Page | `GET /legal` → `web/legal.html` (one file, 171 lines, no library) |
| State | `GET /api/legal/state?who=<person>` → `desk.view()`. Unknown person → 403 |
| Actions | `POST /api/legal/<name>` → `desk.act()` → the `ACTIONS` table in `core/desk.py` |
| Data | `core/desk_data.py`. Saved state in `var/legal.db` (separate from the university's `state.db`) |
| Shared with the normal endpoint | `llm.ask` (saved answers), `search.keyword`, `engine.copy`, `engine.edit_cost`. Nothing in the university code calls the desk |

**People:** Ira and Joseph (property lawyers), Nandini (property lead), Farid (employment lawyer), Grace (employment lead). A person picker says "Demo, no login".

**Items** (`S.items`), each with `v`, `history`, `contributors`, `approved_by` and `checked` (the policy versions it was checked against):

| Type | Examples | Scope | Links |
|---|---|---|---|
| Policy `P` | P1 reply date, P3 time to pay (14 days), P4 exact amount | Team or whole firm | – |
| Skill `S` | S1 rent arrears notice, S2 lease review | Team or whole firm | `uses` → policies; `based_on` → private documents; `inputs` = facts needed first |
| Shared note `N` | N1 tone, N2 plain words | Team or whole firm | `based_on` |
| Document `D` | D1 lease terms, D2 rent ledger | Personal, inside a client file `M` | – |
| Finished work `T` | An approved task | Personal | `checked` policies |
| Contribution `C` | A proposed new or improved skill or note | Waiting for the team's lead | `item`, `base` version |

## What is on the page

| Area | Control | What it does | API |
|---|---|---|---|
| Header | Person picker, link to the university demo | Changes who you are | `state` |
| Bar | Tabs **Do a task**, **What we know**, **Review** (with a count), search box | – | `find` |
| Do a task | Task box, two example links, **Find what I need** | Picks a skill (AI, or word match offline), guesses the client file, finds what will be used, works out what is missing. No draft yet | `start` |
| | Step bar | Task → found → missing → draft → review | – |
| | Change the skill or client file | Starts the search again | `supply` |
| | **Needed from you** | One question per missing fact, with its reason and options. **No model call until it is filled** | `supply` |
| | Right panel "What will be used" | Your own versus shared items, a **Use** tick box per item, "Needs review" tags, who made each item | `supply` (`off`) |
| | **Write the draft** | One model call. The AI sees labels instead of client names | `draft` |
| | Draft | Paragraphs, each with the sources the AI cited. A source that was not supplied is removed and reported | – |
| | Your review | Problems found by code (numbers in no source, promises, open `[LABELS]`), gaps, **final text box** (direct editing), "I have checked" tick, **Approve**, **Draft again** | `approve` |
| | After approval | Approved text, and **Share how I did this** | – |
| What we know | Table of type × who can see it, with every item as a link. Other teams' items appear as counts only | | – |
| | **Add a document**, **Share a skill or note** | Forms | `add_document`, `contribute` |
| Item page | Text, version, "Seen by", Needs review; **Who made it**; **Follows**; **Learned from** (private sources appear only as a count); **Used by**; **Earlier versions** | | – |
| | **Suggest an improvement** (skill or note) | Form, then the lead decides | `contribute` |
| | **Change this policy** (lead only) | New version. Returns how many items now need a review | `change_policy` |
| Review | Items affected by a policy change: **Still correct** / **Change it**. Contributions: **Approve** / **Decline** (lead), "Waiting for the lead" (author). Decided list. **Reset demo** (lead) | | `still_correct`, `decide`, `reset` |

**Server-side checks:** `change_policy`, `decide`, a lead's `still_correct` and `reset` raise `PermissionError` → 403. Someone else's task or file → 404, so its existence is not revealed. Sharing is refused if it contains a client name, a long number or 8 copied words.

## What already works

The privacy masks, the "never mix two clients" rule, missing information without a model call, "supplied" (code) versus "cited" (AI) in the panel, sources under each paragraph, policy change flags exactly its dependents, contributors are never overwritten, IDs are never reused, keyword search over what you may see, and an idempotent `migrate()`. `tests/test_desk.py` covers these.

**Offline replay, checked today on a scratch copy with no key:** choosing the skill for both examples, and the **lease review draft**, replay from `answers.db`. The **rent notice draft**, which `LEGAL_MVP.md` uses as its demo, has **no saved answer on this computer**.

## What is missing, compared with the new request

| Wanted | Today |
|---|---|
| Chat with the agent | None. The only AI calls are "pick a skill" and "write the draft" |
| Change by chat → structured proposal | None |
| Before/after diff and "what will this affect" | A proposal shows "Text now" (folded) and the new text, with no diff. The effect is shown only after a policy change |
| Personal overrides that apply at once | **Do not exist.** Everything shared goes to the lead |
| Saved test cases, a test result for a change | **Do not exist.** A shared skill is checked by code for leaks and approved by a lead, but never tested on cases |
| Past exceptions, live data tools | **Do not exist.** Client documents are the only live data. Facts come from lines like `Amount owed: …` |
| Browse by team and type, with filters | Only the type × visibility table and plain search results |
| One look per type; linked highlighting | Text tags only. Nothing is highlighted across panels |
| Always seeing where you are | Tabs and the step bar. No breadcrumb with team, task and role in one place |

## Extension points

`ACTIONS` and `act()` (new actions and their 403s); `view()` (what the page receives); `prepare()` and `material()` (what is used, and what the AI sees); `fresh()` and `migrate()` (new state keys, safe to run twice); `can_read()` (the one access rule); `dependents()` and `outdated()` (impact); `leaks()` (the privacy check); `contribute()` and `decide()` (the existing approval pipeline).
