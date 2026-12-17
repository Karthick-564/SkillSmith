# Plan: the /legal workspace

Status: **waiting for approval. No code changed.** Facts: `LEGAL_CURRENT.md`. Evidence: `RESEARCH_LEGAL_UI.md` (L-, R-, I- and A-numbers). [A] marks a guess. Effort is in days for one developer [A].

**Scope:** only `/legal`: `web/legal.html`, `core/desk.py`, `core/desk_data.py`, `tests/test_desk.py`. The normal endpoint (`/`, `index.html`, `engine.py`, `agent.py`, `context.py`) is not touched. `run.py` needs no change: every new action goes through the existing `/api/legal/<name>` route.

## 1. Item types and one look for each

The legal desk has its own types. The page maps them to the words in the request, but never invents a type that has no data behind it.

| Look | Type | Lane | Request word |
|---|---|---|---|
| ■ blue | Policy `P` | Written policy | Policies |
| ● green | Skill `S` (steps and the facts it needs) | How we do it | Skill rules |
| ◆ brown | Shared note `N` | How we do it | Team know-how |
| ○ grey | **My change `O`** (new: a personal override of a skill) | How we do it | Own overrides |
| ▲ purple | Client document `D` and facts `F` | Client file | Live data |
| ★ dark | Finished work `T` | Past work | Saved cases (they are **not tests**) |

There are no past exceptions and no saved test cases in the legal desk. The page says so in plain words instead of showing empty boxes (I3).

## 2. Layout options

### A. Three panes: library on the left, work in the centre, "used" on the right (recommended)

```
┌ Tamarind Law › Property team › Lease review summary        Ira · lawyer   ⚠ 1 needs review   ⏳ 1 waiting ┐
├ Library (fixed 250px) ─┬ Work with the agent (flexes) ───────────────┬ Used for this draft (340px) ────┤
│ [Search what I may see]│ Task: Review the Bluebird Studio lease…      │ Pack ■2 ●1 ◆1 ○0 ▲1 ★0           │
│ [Team▾][Type▾][⚠ only] │ ✓Task ✓Found ✓Missing ●Draft ○Review          │ Written policy │ How we do it    │
│ ▾ Whole firm           │ ┌ Draft ────────────────────────────────┐    │ ■ P5 Review    │ ● S2 Lease rev. │
│   ■ P1 Reply date      │ │ ¶ Rent is Rs 60,000 rising 7%…        │    │   points ✓cited│   ✓cited        │
│   ◆ N2 Plain words     │ │   [▲ D3 Draft lease] [■ P5]           │    │   S2 follows P5│   taught: Nandini│
│ ▾ Property team        │ │ ¶ …                                    │    │ Client file    │                 │
│   ■ Policies (3)       │ │ Final text  [editable box]  [Approve] │    │ ▲ D3 · F1 F2   │                 │
│   ● Skills (2)         │ └────────────────────────────────────────┘    │ ▸ Supplied, not cited (4)        │
│ ▾ Only me              │ ┌ Chat ─────────────────────────────────┐    │ ▸ Left out (0)                   │
│   ○ My changes (0)     │ │ You: add that the summary says who…   │    │ ─ selecting an item opens its    │
│   ▲ Client files (2)   │ │ Agent: proposal for ● S2  [diff][effect]│   │   details here, with Back        │
│   ★ Finished work (1)  │ │ [ / for commands, or type…   ] [Send] │    │                                  │
└────────────────────────┴────────────────────────────────────────────┴──────────────────────────────────┘
```

| Width | Behaviour |
|---|---|
| ≥ 1200 px | Three panes |
| 840–1199 px | Centre and one side pane, chosen with tabs **Used / Library** (L1) |
| < 840 px | One column, with a tab bar **Work · Used · Library**. The header shortens to the task and the person |

Good: everything stays in view, so linked highlighting can be seen at a glance (L11), and the library is always one click away. Weak: dense; the centre gets about 600 px at 1366 px wide.

### B. Two panes: work, and one tabbed side panel

```
┌ breadcrumb · person · status ───────────────────────────────────────────┐
├ Work with the agent ─────────────────────┬ [Used] [Library] [My changes]─┤
│ task · needed from you · draft · chat    │ the chosen tab                │
└──────────────────────────────────────────┴───────────────────────────────┘
```

Good: simplest, more room for the draft. Weak: you cannot see the library and what was used at the same time, which loses the main point (organisation in view).

### C. A task-pack strip on top, work in the centre, an inspector on the right; the library opens as a palette

```
┌ breadcrumb · person · status ────────────────────────────────────────────────┐
│ Pack: [Needed 6✓] [Policy ■2] [Skill ●1] [Notes ◆1] [Client file ▲2] [Past ★0] │
├ Work with the agent ──────────────────────────────┬ Inspector ────────────────┤
└───────────────────────────────────────────────────┴───────────────────────────┘
        Ctrl+K: search everything (palette)
```

Good: the organisation of one task is very clear. Weak: browsing the whole library needs a palette, so it is hidden by default, which works against "find quickly".

**Recommended: A**, with C's pack strip as the head of the right pane. It keeps the organisation visible on all sides, as the reviewers asked; it follows the supporting-pane pattern when narrow (L1); and linked views work only when the views are in sight (L11).

## 3. Interaction flows

| Flow | Steps |
|---|---|
| **Find** | Type in search (keyword search over what you may see, R4) → results grouped by type with counts → filters team, type, "needs review" → choosing a result **selects** the item: its library row, its card and its chips light up, and its details open in the right pane. Or browse the library tree: firm › team › type › item |
| **See what was used** | Right pane: pack strip (counts, used parts lit, others dim) → two lanes: Written policy / How we do it → Client file (documents and facts, each fact saying where it came from) → folds "Supplied, not cited" and "Left out". Chips on each draft paragraph. Solid card = supplied by the app. Dashed badge = "the AI cited this" (its own report) |
| **Understand links** | An item's details: Follows (uses), Learned from (private sources as a count), Used by, one step at a time (R10, R11). Links are written out: "S2 follows P5". A stale link is shown as "P5 changed to version 2 after S2 was last checked", with both texts |
| **Change directly** | Item details → **Edit** → the same form as today → **Preview** → proposal card (diff + effect) → Keep for me / Send to the lead / Save policy (lead). The draft's final text box stays exactly as now |
| **Change by chat** | Type a request → the agent replies with a **proposal card** for one named item: before/after diff, effect, checks by code, and the choices allowed. Nothing changes until the person presses one. A question ("why did you use P5?") is answered **by code from the records**, never as the AI's reasoning |
| **What happens next** | Keep for me → a personal change, live at once for you only, with **Undo**. Send to the lead → the existing contribution, status "Waiting for Nandini" in the header and in **My changes**; approved or declined appears there with the reason. Lead's policy change → the existing flags |
| **Missing information** | "Needed from you" stays in the centre, above the draft, as today. The chat can answer one ("the tenant pays by bank transfer"): the agent proposes the answer, and the form shows it filled in for the person to confirm |
| **Stay oriented** | Header: breadcrumb (firm › team › task), person and role, "⚠ needs review" count, "⏳ waiting" count. Each count opens its list |

## 4. The seven ideas

| # | Idea | Decision | Reason |
|---|---|---|---|
| 1 | Two lanes, with a link when they disagree | **Adopt, with a change** | Lanes: yes. Code cannot judge whether a skill disagrees with a policy. It shows the link that exists ("S1 follows P3") and the stale case it can prove ("P3 changed after S1 was checked"), with both texts side by side. It never says "they disagree" on its own |
| 2 | Chips on the draft's sentences | **Adopt per paragraph** | The AI already gives sources per paragraph, and code removes made-up IDs. Sentence-level chips would be our invention (I1). A paragraph with no source keeps its "No source given" warning |
| 3 | Task pack, used parts lit | **Adopt as the head of the right pane** | Compartments: Needed facts, Policy, Skill, Notes, Client file, Past work. "Tests" is shown as "none in the legal desk" (I3). Clicking a compartment scrolls to its cards |
| 4 | One look per type | **Adopt** | Section 1. Shape + colour + word, the same in the library, chips, cards and chat (R21) |
| 5 | Command palette / slash commands | **Adopt, small** | `/find`, `/open`, `/why`, `/change`, `/mine`. They run in code, with no AI, so they work offline (L12). The palette follows the APG combobox (L9) |
| 6 | Chat replies cite items as chips | **Adopt** | Only IDs that exist and that the person may read become chips. Others are dropped and reported, like the draft's sources |
| 7 | "What will this affect?" before confirming | **Adopt** | Worked out by code from `dependents()`, the tasks that used the item, and the skill's facts: "Your next lease reviews", "1 finished work of yours will need a review", "After approval: everyone in the Property team". No model guess |

## 5. Data and API changes

All are additions. Existing actions behave as before.

| Change | Where | Detail |
|---|---|---|
| New state keys `mine` (personal changes), `chat` (per person, last 50 messages), `staged` (proposals not yet confirmed) | `desk.fresh()` | `migrate()` already merges new top-level keys and keeps saved work. A test runs it twice on an old file |
| Personal change item `O` | `desk.py` | `{type: "override", of: "S1", text, owner, scope: "personal"}`. `can_read` already hides personal items from everyone else, the lead included |
| `prepare()` adds your changes for the chosen skill as "Your own change", and `material()` adds a section "YOUR OWN CHANGES TO THE SKILL" **only when one exists** | `desk.py` | With no personal change, every prompt stays byte for byte the same, so saved answers keep working (test L-P) |
| `chat` action | `desk.py` | `/commands` → code. Free text → one model call that returns `{intent, target, new_text, new_inputs, answer}`; code then checks the target (readable; a skill or note, or a policy for its lead), runs `leaks()`, builds a word diff (`difflib`) and the effect, and stores a **staged proposal**. The model never applies anything |
| `confirm` action | `desk.py` | `{staged id, as: "mine" \| "team" \| "policy"}` → `mine`: create or update `O`; `team`: the existing `contribute()`; `policy`: the existing `change_policy()` (403 if not that team's lead) |
| `preview`, `discard`, `undo_mine` actions | `desk.py` | Preview builds the same staged proposal from a direct edit, so both ways show the same diff and effect |
| `view()` adds `mine`, `staged`, `chat`, and library counts per team and type | `desk.py` | Filtered by `can_read`, as today |
| Page | `web/legal.html` | New layout; the existing forms, checks and wording are kept |

## 6. Roles and permissions

| Action | Lawyer | Team lead | Enforced |
|---|---|---|---|
| Chat, preview, discard | Yes | Yes | – |
| Keep for me, Undo my change | Own only | Own only | Server: you can only touch your own `O` items (404 otherwise) |
| Send to the lead | Yes | Yes | Existing `contribute()` with its privacy check |
| Approve or decline a contribution | No | Own team | Existing `decide()` → **403** |
| Change a policy, from a form or a chat proposal | No | Own team | Existing `change_policy()` → **403**. `confirm` with `as: "policy"` goes through it |
| Mark a shared item "still correct" | No | Own team | Existing → **403** |
| Reset the demo | No | Yes | Existing → **403** |

The page hides what you cannot do, but only after the server refuses it. Tests call the server directly.

## 7. Tests (added to `tests/test_desk.py`)

| # | Test | Passes when |
|---|---|---|
| L1 | Chat change to a team skill | A staged proposal exists; S2 is still version 1; after "Send to the lead" it is `waiting`; it becomes version 2 only after Nandini approves |
| L2 | Chat never applies anything | After any chat message, `items` and `pending` are unchanged |
| L3 | Personal change | Applies to Ira's next `material()`; Joseph's material and view do not contain it; Undo restores Ira's material exactly |
| L4 | 403 over HTTP | Ira on `decide`, `change_policy`, `still_correct`, `reset`, and `confirm as policy` → 403 |
| L5 | Search finds each type | P, S, N, D, T and Ira's own O are each found; other people's O are not |
| L6 | Policy change flags dependents | The existing test 01 still passes, and the page data marks the same items |
| L-P | Prompt identity | For both examples, the pick and draft prompts are identical to a recorded hash when there is no personal change |
| L7 | Migration | An old `legal.db` without the new keys loads, keeps everything, and running it twice gives the same state |
| L8 | Without the AI | Slash commands work; free text answers "The AI cannot be reached" and changes nothing |
| L9 | Chips are safe | A chat reply naming an unreadable or made-up ID shows no chip for it and reports it |
| L10 | Normal endpoint | `tests/test_core.py` and `tests/test_prompts.py` pass unchanged, and `git diff main` shows no change in `index.html`, `engine.py`, `agent.py`, `context.py` or `run.py` |

## 8. Stages (priority order)

| Stage | Result you can show | Days [A] |
|---|---|---|
| 0. Safety | New branch from `main`; L-P and L10 written first | 0.5 |
| 1. Layout and evidence | Three panes, header with breadcrumb and counts, library tree and search with filters, right pane with pack, lanes, solid/dashed, paragraph chips, linked highlighting, one look per type | 2 |
| 2. Details and direct change | Item details in the right pane; Edit → Preview → diff + effect → Send to the lead / Save policy | 1.5 |
| 3. My changes | Personal change items, Keep for me, Undo, "My changes" list with statuses | 1.5 |
| 4. Chat | Chat log, slash commands and "why" answered by code (1 day); free text → proposal (1.5 days) | 2.5 |
| 5. Finish | README demo and limits, record the demo's model answers once with the key (about 6 to 10 calls [A]), browser and keyboard check | 1 |
| **Total** | | **9** |

**Cut line, drop in this order:** free-text chat (keep slash commands and code answers) → the pack strip → the chat answering "Needed from you" → filters (keep the search box).
**Never drop:** proposals that change nothing until confirmed, the 403 tests, prompt identity, supplied versus cited styles.

## 9. Demo path (3 minutes)

Uses the lease review, because its draft replays offline today. Its chat answers must be recorded once (stage 5).

| Time | Person | Do | Say |
|---|---|---|---|
| 0:00 | Ira | Open `/legal` | "Ira is a lawyer in the Property team. On the left is everything she may see, by team and type." |
| 0:20 | Ira | Example 2, **Find what I need**; answer "Our client is the tenant"; **Write the draft** | "It asks before it drafts. No AI call until the facts are there." |
| 0:50 | Ira | Point at the right pane; hover a chip | "This is what the app supplied. A dashed badge is only what the AI says it cited. It is not its reasoning." |
| 1:15 | Ira | Chat: `/why P5` | "Answered from the record, by code." |
| 1:30 | Ira | Chat: "Add that the summary must say who pays for insurance" | "It does not change the skill. It shows a proposal: the diff, and what it would affect." |
| 1:55 | Ira | **Send to the lead** | "Team skills change only with the lead's approval. The header shows it is waiting." |
| 2:15 | Nandini | Review → **Approve** | "Now it is live. Ira is named next to the skill's author." |
| 2:35 | Nandini | Open P5, change it | "The policy changes once. The skill and Ira's finished work are flagged in the library and the header." |
| 2:55 | Farid | Open `/legal` | "Another team sees counts, not this team's skills or files." |

## 10. What could go wrong

| Risk | What we do |
|---|---|
| The model misreads a plain request | It is only a proposal: the diff shows exactly what would change, code checks it, a person confirms |
| A new prompt has no saved answer on the demo laptop | Record the demo once with the key; rehearse the exact words; slash commands work without the AI |
| Too much on one screen | Folds closed by default; three panes only from 1200 px; a reading test with 3 classmates [A] |
| A personal change leaks to the team | It is a personal item, so `can_read` hides it; test L3 |
| The rent notice draft still has no saved answer | The demo uses the lease review instead. The rent notice works live with a key |
