# MVP plan

**Assumes** 3 people (A experienced, B and C junior) and 3 to 4 working days: 9 to 12 person-days. All effort figures are guesses [A]. B and C review each other's work; A reviews anything that touches gates or access.

## 1. Scope

| In | Out | Later |
|---|---|---|
| Engine with ten blocks; file check | Training a model | Import of old tasks (the old pages keep running) |
| **Contract** and **loan review**, end to end | E-mail, signing, payment, bank links | Coverage doubt on screen (its file is loaded and tested) |
| Facts, gaps, blocks, change requests | Real data | Word export with tracked changes |
| Approvals tied to a version | PDF and photos | Login, page to build workflows |
| Learning on blocks, for the contract | Visual designer | Learning for the loan review; personal preferences in `/work` |
| Offline demo from a file in GitHub | Parallel stages | Learning on protected blocks, with a direction check and a second approver. Until then they are not learned |

## 2. Stages, in priority order

Every stage ends with all tests passing, a tag in git, and a demo that works.

| # | Stage | Days | Who | You can show after it |
|---|---|---|---|---|
| 0 | **Safe base.** Fix F1 and F2 in `/legal`. Save and load recorded answers as a file. Agree on the JSON shapes | 1.0 | A, B | Today's demo, now safe and offline on every laptop |
| 1 | **Engine.** Definitions, file check, conditions, cases, gates, events. Plain `/work` page with stage list and buttons | 2.5 | A engine, B page, C workflow files and data | Both workflows can be clicked through, without AI |
| 2 | **Contract.** Facts and gaps, draft in blocks, checks, change requests, second approval | 3.0 | A draft and requests, B page, C facts and checks | The reviewers' example, from meeting notes to signing |
| 3 | **Loan review.** Formulas, start by date, gate by amount, note | 1.5 | C formulas and note, B table view | **Two different workflows on one engine** |
| | **CUT LINE** (8 days so far; keep 1 day for recording and rehearsal) | | | |
| 4 | **Learning.** Edits per block, meaning, groups, proposal, test, approval | 2.0 | A loop, C saved cases | A corrected clause becomes a tested rule |
| 5 | **Evidence and recording.** Four setups, trick tests, recorded answers, rehearsal | 1.0 | All | Numbers with limits |
| | **Total** | **11.0** | | |

**With 3 days:** stages 0 to 3 and a 1-day finish. Learning is then shown in `/app`, where it already works. **With 4 days:** everything, with about 1 day spare.

**Why the second workflow comes before learning:** the reviewers' criticism is the fixed workflow, and tested learning already exists in `/app`.

**Cut first, in this order:** four-setup comparison → waiver letter → choosing a template with AI (use a list) → table styling. **Never cut:** gates, file check, offline recording.

## 3. Day plan for 4 days

| Day | A | B | C |
|---|---|---|---|
| 1 | F1, F2; engine core | Recorded-answers file; `/work` page frame | Workflow JSON, people, clauses, two loans |
| 2 | Gates, events; draft in blocks | Stage list, "Needed from you" | File check tests; fact sheet |
| 3 | Change requests; start learning | Blocks, compare view, approval view | Formulas, loan note, saved cases |
| 4 | Learning, test and approval | Learning view; recording | Trick tests; rehearsal |

Work that juniors can do alone: JSON files, checks (small pure functions), formulas, page parts, tests. Not alone: gates, access, learning.

## 4. Acceptance tests

| # | Test | Stage |
|---|---|---|
| T1 | All 91 old tests pass; old recorded prompts are unchanged | every |
| T2 | With no key and no network, the whole demo runs from the recorded file, on a fresh clone | 0, 5 |
| T3 | The engine code contains no name of a workflow, stage or document | 1 |
| T4 | Broken files are refused, each with a clear message | 1 |
| T5 | A new tiny workflow (3 stages) runs after adding one JSON file only | 1 |
| T6 | A stage with a missing fact asks for it and does not call the AI | 1 |
| T7 | After any change to text or a used fact, sending is refused until approved again | 1 |
| T8 | The owner cannot approve; another person's case looks like "not found" | 1 |
| T9 | A fact whose quote is not in the file is dropped | 2 |
| T10 | A client's change shows its side effects and is never offered as a team rule | 2, 4 |
| T11 | A client file with a hidden instruction changes nothing by itself | 2 |
| T12 | Quiet loan: no document, reason saved. Breach: credit approver and independent reviewer | 3 |
| T13 | Ratios are equal to the hand calculation | 3 |
| T14 | Three lawyers with one client: no rule. Three clients: one proposal | 4 |
| T15 | A rule that is too broad is rejected by a contrast case | 4 |
| T16 | `var/legal.db` and `var/state.db` hold exactly the same rows after `/work` is used and its demo is reset | 1 |

## 5. Risks

| Risk | What we do |
|---|---|
| The engine takes too long | Click-through without AI first (stage 1). If late on day 2, drop conditions in gates and use one role |
| Old demo breaks | New folder, new page, new database; T1 before each push |
| Free model limits, or no network | Record once, replay; under 60 live calls |
| A prompt changes after recording | Recording is the last step; a test locks the prompts |
| The model writes weak clauses | Clause library gives the words; AI mostly joins and adapts |
| "It is only a form with steps" | Show the two files side by side, then change one line and reload |
| Learning shows nothing on real models | Say so. Show the test rejecting a bad rule: this is also a result |
| Two people edit the same file | One owner per module and per page part |

## 6. Demo, 5 minutes

| Time | Show | Say |
|---|---|---|
| 0:00 | Two workflow files side by side | "Same engine. These files are the only difference." |
| 0:30 | **Contract.** Questions prepared for the meeting. Paste the notes. Facts appear with their lines; two are missing | "The meeting stays human. We prepare before, and organise after." |
| 1:15 | Answer both. Draft in blocks, with sources. The partner approves | |
| 1:45 | Client asks for 45 days and mentions a second warehouse. One change, one new question. **Sending is refused**: the partner must approve again | "An approval counts only for the version that was read." |
| 2:30 | **Loan review.** A quiet loan ends with no document. Then a loan in trouble: ratio 4.2 against 3.5. The lead cannot approve | "Started by a date, not a person. Code does the sums. A person decides." |
| 3:30 | **Learning.** Three lawyers, three clients, same correction. One rule, tested. A too broad rule is rejected. The client's 45 days was *not* learned | "It learns our way of working, not one client's wish." |
| 4:30 | Add one small stage to a workflow file and reload: a new case has it | "A team can change its workflow without us." |
| 4:50 | Limits | "Invented data, simulated users, no login yet." |

If time was cut: replace 3:30 with the learning part of `/app`.
