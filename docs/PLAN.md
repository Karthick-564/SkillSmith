# Plan: an organised workspace on top of SkillSmith

Status: **waiting for review. Nothing here is built for the university demo.** A legal version of the main ideas is built: see `LEGAL_MVP.md`. It replaces `NEXT_PLAN.md`. [A] marks a guess. R-numbers refer to `RESEARCH_UI.md`.

## 1. Goal and scope

**Goal:** a person opens the app and sees what their organisation knows, does their task with it, and can check where every part came from.

| In | Deferred | Out |
|---|---|---|
| Organisation view: menu tree, coverage, task page, item page | Filing suggestions for new policy text (stage 6) | Comparison with plain Claude |
| Work view: queue, "Needed from you", draft, what was supplied | Learned required inputs (stage 6) | A legal product |
| Shared work: who taught a rule, who approved it, when | Reply templates | Model training |
| Policy change marks everything that depends on it | Real login | New libraries |
| Search, and a Review area for leads | PDF upload, real email | Drafting for the third department |

Deferred items either do not serve the main point, or would lose the saved answers.

## 2. How the information is organised

```
Organisation (Tarnhill University)
├── organisation rules (O1–O3)
└── Department ── has a lead
    ├── policy clauses (E1–E7)        one home per clause
    └── Task ── done by people with a job title
        ├── required inputs           what must be known first
        ├── skill rules (R1…)         how the team does it
        ├── precedents (T1…)          approved rare exceptions
        ├── live data (tools)         what the agent may look up
        └── saved test cases          how changes are checked

Person ── personal corrections (private, until shared and approved)

rule R1 ──cites──► clause E1 ◄──relied on── precedent T4
                       ▲
                       └──checks── saved case
```

| Entity | Key fields |
|---|---|
| Department | id, name, lead |
| Job title | id, name, department, tasks (exam officer, warden) |
| Task | id, department, title, tools, drafting on or off |
| Item | id, type, title, text, **who** (organisation, department or personal), **what** (type), **when** (version, changed, valid from and to, review date), owner, status, source, last supplied |
| Link | from, to, kind (cites, relied on, checks, reads), **basis** (declared by a person, recorded by code, reported by the agent) |
| Required input | id, task, question, reason, where to look first, when it is needed |

**Status is worked out by code:** draft (proposal waiting), active, needs review, retired.

**Needs review** means one of these: a cited clause changed after the item was last changed or checked; the review date passed; or a precedent is stale.

**Ownership:** the department's lead owns an item unless someone else is set. The review date is 180 days after the last check [A]. "Still correct" sets a new date and records who checked it.

**Coverage has written rules, so a cell is never a matter of opinion:**

| Column | Complete | Partial | Missing |
|---|---|---|---|
| Required inputs | At least 1 declared | – | None |
| Policy | Every cited clause exists and none needs review | Something needs review | No clauses |
| Skill rules | At least 1 active and none needs review | Something needs review | None |
| Live data | Every listed tool works | Some do | None |
| Test cases | Every active rule was used correctly in its last test | Some rules untested | No cases |
| Precedents | Shows a count only. Having none is normal | – | – |

## 3. Data changes and migration

Keep the `docs(name, json)` table and add four entries:

| New entry | Holds |
|---|---|
| `meta` | Per item: owner, review date, last checked by and when, policy revision at that check |
| `required_inputs` | The declared inputs for each task |
| `answers` | Per email and input: value, who, when, how it was obtained |
| `suggestions` | Stage 6 only |

**Items and links are not stored.** A new module, `core/library.py`, works them out from the current state on each request, so they cannot drift from what the agent uses.

**Migration.** Add the four names to `fresh()`. `migrate()` already adds missing entries and keeps the rest, and it is safe to run many times. Before the first upgrade, copy `state.db` to `state.before-v2.db` once. `answers.db` is never touched. `campus.db` rebuilds itself from the fictional data when that data changes, as it does today.

| Today | Becomes | Links |
|---|---|---|
| `policies`, `policy_history` | Policy items with earlier versions | – |
| `skills[*].versions[*].rules` | Rule items: `rule:<skill>:R1` | `refs` → clause (declared) |
| `traces` that are exceptions | Precedent items: `precedent:T4` | Cited clauses (reported by the agent, until the lead confirms them) |
| `traces`, all | "Last supplied" dates | `context_item_ids` (recorded by code) |
| `cases` | Test case items | New field `checks`, filled in by hand. It is not sent to the model |
| `overrides` | Personal items | – |
| `proposals` + `edits` | History and contributors | – |
| `TOOLS` | Live data items | Task → tool (declared) |

## 4. The existing engine

Edit capture, consensus, the validator, approval, versions, policy change and health keep their behaviour. Four small additions are needed. "Completely unchanged" is not possible.

| Change | File | Why |
|---|---|---|
| Never reuse a rule ID: take the highest number from **all** versions | `engine.py` | A link must always mean the same rule |
| Store the revision number in each `policy_history` entry | `engine.py` | Tells which came first, the rule or the policy change. Today's times only show minutes |
| `decide()` and `handle()` accept optional supplied answers; saved cases keep them too | `agent.py`, `engine.py` | Pushback, and fair replays |
| `get_result` can return the chosen paper when a student has several | `campus.py` | Pushback demo. The output for one paper stays identical |

**The prompt rule:** with no supplied answers, every existing prompt must stay **byte for byte** the same. A test enforces this from day one, because one changed prompt loses its saved answer.

## 5. Screens

Numbers in the wireframes are examples.

Menu: **Work · Organisation · Review** (leads) **· Evidence** (today's Health and "Does it work?"). Search is in the header.

### Organisation: overview

```
┌ Tarnhill University ─────────────────────────── [Search…] ┐
│ ▾ Exam Cell          │ Coverage                           │
│    ▸ Revaluation     │ Task         Inputs Policy Skill   │
│ ▾ Hostel Office      │ Revaluation  ● 2    ● 7    ● 1     │
│    ▸ Room change     │   Data ● 3   Tests ● 12  Prec. 1   │
│ ▾ Scholarship Office │ Room change  ○ 0    ● 4    ● 2     │
│    ▸ Applications    │   Data ● 2   Tests ○ 0   Prec. 0   │
│                      │ ● complete ◐ partial ○ missing     │
└──────────────────────┴────────────────────────────────────┘
```

Each dot also has a word for screen readers and colour-blind users (R21). In the real table, each type is a column.

### Organisation: task page (the task pack)

```
Exam Cell › Revaluation requests      Owner: Leena · Taught by 3 · Changed today
┌ Needed first ──────┐ ┌ Policy ─────────────┐ ┌ How we do it ──────────┐
│ Which paper        │ │ E1 10-day limit     │ │ R1 Late + certificate  │
│ Certificate dates  │ │ E2 Fee · E3 Theory  │ │ Taught by 3 colleagues │
└────────────────────┘ └─────────────────────┘ └────────────────────────┘
┌ Rare exceptions ───┐ ┌ Live data ──────────┐ ┌ Test cases ────────────┐
│ T4 Portal down     │ │ Result, script, fee │ │ 12 saved, 9 passed     │
└────────────────────┘ └─────────────────────┘ └────────────────────────┘
```

### Item page (the library detail page)

```
Rule R1 · Revaluation            ◐ Needs review: clause E1 changed
"If a student requests revaluation after the deadline and has a certificate…"
Owner Leena · Version 1 · Last checked 16 Dec · Review by 14 Jun
Taught by  Priya, Arun, Meena (3 corrections) · Approved by Leena
Uses       E1 10-day limit (declared)
Used by    5 saved cases · 4 past replies
History    v1 created from 3 corrections · tested 9 of 15 · approved by Leena
[Still correct]  [Ask for an update]                        (lead only)
```

"Uses" and "Used by" show one step at a time. Clicking an item moves to it (R10, R11).

### Work

```
┌ My queue ─────┐┌ Ishaan Roy ────────────────────┐┌ Supplied to this draft ┐
│ ● Ishaan  ask ││ "I was ill. Certificate        ││ E1 10-day limit     ›  │
│ ○ Farah       ││  attached. Please revalue."    ││ R1 Late + certificate ›│
│ ○ Joel        │├ Needed from you (2) ───────────┤│    taught by 3         │
│               ││ 1 Which paper is this about?   ││ Cited by the agent:    │
│               ││   ○ Statistics, 13 days ago    ││    E1, R1              │
│               ││   ○ History, 4 days ago        ││ Looked up: result      │
│               ││   Why: the time limit depends  ││ You supplied: paper,   │
│               ││   on the paper                 ││    dates     [Change]  │
│               ││ 2 Does the certificate cover…  ││ ▸ Left out (4)         │
│               ││ [Continue] [Ask the student]   ││                        │
└───────────────┘└────────────────────────────────┘└────────────────────────┘
```

**Wording rule:** "Supplied" is what code put in front of the agent. "Cited by the agent" is its own report. The page never says "why the agent decided" (R8).

### Search

Keyword search over everything the person may see, grouped by type with counts. Filters: department, task, type, status. It starts with "all" (R4). It uses the search already in `core/search.py` and makes no model calls.

### Review (leads)

```
Waiting for you (3)
 Rule update   R1 · because E1 changed · 6 → 9 of 15, none broken  [Approve] [Decline]
 Precedent     T4 out of date: E1 changed                          [Still valid] [Retire]
 Needs review  R1 still cites an older E1                          [Still correct] [Ask for an update]
 Suggestions   (stage 6) New clause: Exam Cell › Revaluation?      [Confirm] [Change]
```

Each row shows one change, its evidence and one decision (R16). Declining an update leaves the rule in this list, which closes the gap in today's version.

## 6. Making shared work visible

| Shown | Worked out from |
|---|---|
| Taught by 3 colleagues, with names for their own team | **All** proposals that touched the rule, joined to their edits. Today's `by` field is overwritten by updates |
| Approved by, and when | `approved_by` on the proposal, and the version date |
| Helped with N replies | Sent replies whose context included the rule |
| New employee banner | "Your drafts already use 1 rule and 1 exception from 4 colleagues" |

**New employee:** Nila, an exam officer, joined today and has no edits. Her first draft uses the rule that Priya, Arun and Meena taught.

## 7. Pushback: "Needed from you"

**Code decides what is missing, not the model.** Models tend to answer too early (R12) and often pick the wrong question (R13). It also costs no model calls.

1. Find the task's required inputs that apply to this email.
2. Fill each one from live data if there is exactly one possible value, or if the email names one of the known values.
3. If something is still missing, stop. **No draft is made.** Show the form.
4. Clean the answers of personal data and save them in `answers`.
5. Start the draft with a new section, "Supplied by the employee", treated as data and not as instructions.

| Input | Filled automatically when | Question | Reason shown |
|---|---|---|---|
| Paper | The student has one result, or the email names the paper | Which paper is this about? | The time limit depends on the paper |
| Certificate dates | Never. The agent cannot open attachments | Does the certificate cover the last date for requests? Yes / No / I cannot tell | The lead needs this to decide |

- **Question rules:** one fact per question, under 15 words, a reason, and buttons instead of typing where possible (R5).
- **Not the same as `ask_info`:** pushback asks the **employee** before drafting. "Ask the student instead" makes a normal `ask_info` reply.
- **Changing an answer** makes the draft out of date and offers to draft again.
- **Existing emails are not affected:** each has one result and no attachment, so nothing is asked and their saved answers still work.
- **Learning link (stage 6):** when 3 different employees add or ask for the same missing thing, the lead sees a proposed required input. Its test is a preview: "8 of the last 12 emails would have been asked".

## 8. Permissions

Your brief quotes a README note that roles are not enforced. That is out of date: `allow()` in `run.py` already checks roles on the server, and the current README says so. Two things remain: the server sends too much to other departments, and there is no login.

| | Own department: employee | Own department: lead | Other department | Admin |
|---|---|---|---|---|
| Structure, counts, policies | Read | Read | Read | Read |
| Rules, inputs, precedents, cases, names | Read | Read | **Counts only** | Read |
| Another person's corrections | No | Read | No | Read |
| Draft, answer "Needed from you" | Yes | Yes | No | Yes |
| Approve, check, set owner | No | Yes | No | Yes |

One function, `can_read(person, item)`, is used by the tree, item pages, search and `view()`. Hidden items return "not found", so their existence is not revealed. The page hides buttons the person cannot use. The person picker is labelled "Demo: choose a person (no login)".

## 9. Technical approach

Python 3.10+ standard library, plain HTML, CSS and JavaScript. No new packages.

| File | Change |
|---|---|
| `core/library.py` (new) | Items, links, status, coverage, contributors, search, `can_read` |
| `core/needs.py` (new) | Required inputs, automatic filling, answers |
| `core/engine.py`, `agent.py`, `campus.py` | Only the four changes in section 4 |
| `core/data.py` | Nila, job titles, 1 email, inputs, Scholarship Office |
| `run.py` | `GET /api/org`, `/api/item`, `/api/search`; `POST answer`, `checked`; a fixed list of page files |
| `web/` | Split into `index.html`, `app.css`, `common.js`, `work.js`, `org.js`, `review.js` |
| `tools/prepare_demo.py` (new) | Replays the script from saved answers to build the demo starting point |

- `python run.py` and `start.bat` stay the same.
- Nila is added to `PEOPLE` only, not to `EMPLOYEES`, because the four-week simulation plays everyone in that list.
- The Scholarship Office is "knowledge only". It stays out of the router's list, because adding it there would change every router prompt.
- The tree is nested `<details>`. The coverage view is a real table with row and column headers (R19, R22). SVG is used only for small status shapes.
- New model calls are needed only for the new email and changed demo steps: about 20–40 [A], well within one day's free limit (500 measured on a similar model).

## 10. Acceptance tests

| # | Test | Passes when |
|---|---|---|
| 1 | Change E1 | Exactly the items linked to E1 are marked: no more, none missed. Compared with a list written by hand |
| 2 | Decline the rule update | The rule **stays** marked as "needs review" |
| 3 | Counts | Tree and coverage equal counts taken directly from the saved state |
| 4 | Links | Every link points to an item that exists |
| 5 | Search | Finds one known item of each type |
| 6 | Missing input | No draft and **zero** model calls until it is supplied; then the draft contains it |
| 7 | One result, no attachment | Nothing is asked |
| 8 | Other department | Tara gets counts only. Exam Cell rule text appears nowhere in any of her server responses |
| 9 | Contributors | After an update, the original 3 names are still shown |
| 10 | Rule IDs | Delete R2, add a rule: it becomes R3 |
| 11 | Prompts | All existing prompts are identical to the recorded list |
| 12 | Migration | Running it twice gives the same state, and nothing is lost |
| 13 | Offline | The demo script runs with the network blocked (on a computer that has the saved answers) |
| 14 | Keyboard | Tree, table and form work without a mouse (checked by hand) |

**Small usability check:** 3 classmates who have not seen the app each try 4 tasks: find who owns E1; find which task lacks tests; say where a draft's rule came from; complete the missing information. Goal: at least 10 of 12 done without help [A]. Report the result as it is.

## 11. Who does what

| Person | Owns | First task |
|---|---|---|
| **A** (most experienced) | `core/library.py`, `core/needs.py`, permissions, the four engine changes | The prompt-identity test |
| **B** | `web/org.js`, `common.js`, `app.css`: tree, coverage, task and item pages, search | Split the page into files without changing how it looks |
| **C** | `web/work.js`, `review.js`, `core/data.py`, demo script | Scholarship Office data and the hand-written list for test 1 |

A writes a sample JSON response first, so B and C can start without waiting. Each change is read by one other person before it is merged.

## 12. Stages

Person-days are estimates for students [A].

| Stage | Result you can show | A | B | C | Total |
|---|---|---|---|---|---|
| **0. Safety** | Same app, page split into files, prompt test, demo starting point | 1 | 1 | 1 | 3 |
| **1. Organisation view** | Tree, coverage, task page, item page with uses and used by. Read only, correct permissions | 3 | 4 | 1 | 8 |
| **2. Work view** | Supplied and cited panel with links, taught by, Nila | 1 | 0 | 3 | 4 |
| **3. Needed from you** | Form, automatic filling, continue | 3 | 0 | 2 | 5 |
| **4. Change and review** | Policy change marks items, Review list, search | 2 | 2 | 1 | 5 |
| **5. Finish** | Usability check, fixes, rehearsal, README | 1 | 1 | 1 | 3 |
| **Core total** | | **11** | **8** | **9** | **28** |
| *Cut line* | | | | | |
| **6. Suggestions** | Learned inputs, policy filing. Only if stage 5 is safe | 1 | 2 | 2 | 5 |

B has spare time in stages 2 and 3: start search early and help C with the form.

**If time runs short, drop in this order:** stage 6 → search filters (keep the search box) → editing owners and review dates (show them only) → the Scholarship Office.
**Never drop:** stage 0, the Organisation view, "Needed from you", and tests 1, 6, 8 and 11.

Stage 1 comes first because it is the reviewers' main point.

## 13. Demo script (5 minutes)

Starting point, built by `prepare_demo.py`: Priya, Arun and Meena have taught R1, and Leena has approved R1 and one portal precedent.

| Time | Person | Action | Say |
|---|---|---|---|
| 0:00 | Nila | Organisation view | "Nila joined today. This is everything her organisation knows, by department and task." |
| 0:30 | Nila | Point at the coverage table | "We can see what is complete. Room change has no test cases, and the system says so." |
| 0:50 | Nila | Work: open Ishaan's email | "She does not search for policies. The task brings them." |
| 1:10 | Nila | "Needed from you" appears; answer 2 questions | "It looked up what it could. It asks only for the rest, and says why, before drafting." |
| 1:50 | Nila | Read the draft | "It sends the case to the lead. Nila never learned that habit. Her colleagues taught it." |
| 2:20 | Nila | Open R1 from the supplied panel | "Taught by three people, approved by Leena, and used in these cases. This is what was supplied, not a claim about the AI's thinking." |
| 3:00 | Leena | Apply the new E1 | "The policy changes once, in one place." |
| 3:20 | Leena | Organisation view, then E1 "Used by" | "Everything that depends on it is marked." |
| 3:50 | Leena | Review: the updated rule and its test | "The system proposes the update and tests it. A person decides." |
| 4:20 | Leena | Approve; R1's history | "The original teachers are still credited." |
| 4:40 | Tara | Organisation view | "The hostel team sees counts for the Exam Cell, not its internal rules." |

## 14. Risks

| # | Risk | What we do |
|---|---|---|
| 1 | A small prompt change breaks the offline demo | Test 11 from day one. Any prompt change needs the whole team to agree |
| 2 | The Organisation view looks thin or decorative | Build it first, with one extra department. Every number links to a real list |
| 3 | The map is wrong and people trust it | Work everything out from engine data; tests 1 to 4; show each link's basis |
| 4 | Too many screens, none finished | One complete task first (Revaluation), a working demo after each stage, and the cut line |
| 5 | Two less experienced members get stuck waiting for A | Sample JSON first, small first tasks, reviews within a day |

**What could go wrong live**

| Problem | Backup |
|---|---|
| A step goes off script and needs the internet | Rehearse the exact order. Say "this one is live" |
| The free limit is reached | Saved answers. Do not run new tests on the day |
| Wrong person selected | Large name and role in the header; the script names the person for each step |
| State left over from a rehearsal | Run `prepare_demo.py` just before |
| The laptop fails | A second laptop with a copy of `var/`, and a screen recording |

## 15. Assumptions to confirm

Reviewers want the organisation of the data shown first; 10 working days each; names visible within a team; a 180-day review period; 20–40 new model calls. See `OPEN_QUESTIONS.md`.
