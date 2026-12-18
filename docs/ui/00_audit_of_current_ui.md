# Audit of the current UI

Read on 18 December 2026 at commit `df71878`. `docs/HANDOFF.md` does not exist. `docs/design/` and `docs/research/` are present.

## 1. Pages

| Address | File | What it is |
|---|---|---|
| `/` | `web/landing.html` (218 lines) | Product page with screenshots |
| `/legal` | `web/legal.html` (525 lines) | **The current workspace**: My tasks, Review, Skills & policies, for the fictional law firm |
| `/app` | `web/index.html` (152 long lines) | The university e-mail demo: inbox, learning, skill files, precedents, policy change, health, proof |
| `/work` | – | Does not exist. Planned in `docs/design/` |

**History that matters.** An earlier `/legal` had three panes: library, work with **chat**, and "used for this draft". It was replaced on purpose by the simpler stage page (commit `7be049b`). Today's page has **no chat, no search and no library browser**, although the server still has the `chat`, `find` and `change_policy` actions. The old page can be read with `git show 370e039:web/legal.html`. So the brief asks for the best of both: today's clear stages, plus the earlier organisation of data.

## 2. What is fixed to one workflow

| Where in `legal.html` | Fixed | Must come from |
|---|---|---|
| `task()` | 8 stage views, chosen by stage type | The stage's block (`does`). Good idea, keep |
| `rail()`, `map()` | A straight line of stages | Branches, returns and "not reached" |
| `cur()` | "Now" = first stage not done | The case's real stage |
| `FROM`, `ROW` | Client, colleague, lead, you; 4 source types | Workflow roles; item types |
| `newForm()` | Client, contact person, names to hide | Facts of the first stage |
| `vNotes()` | "Meeting notes", "Client file" | Stage name, questions to ask |
| `neededHtml()` | Every answer is a one-line text box | Fact type: date, money, choice, yes/no |
| `vDraft()` | Numbered paragraphs | Blocks: clause, text, **table** |
| `vReview()` | One lead, "fine" or "send back" | Gate: who, why them, which version |
| `vSend()` | A checklist that does not stop anything | `requires`: refused until approved |
| `download()` | "Draft for a lawyer to check" | Reader and limit text of the artifact |
| Banner | "A fictional firm" | One text for all teams |

Nothing shows numbers with formulas, deadlines, decisions with evidence, or work that starts from a date.

## 3. Problems seen on screen

| Problem | Evidence |
|---|---|
| **Empty source rows take the most space.** Each paragraph always shows Policy, Skill, Client file and Feedback, mostly with "–" | `web/img/draft.png`: 14 of the 20 visible rows are empty |
| "+ Add a stage here" appears between all stages, all the time | `web/img/rail.png` |
| Sources show *where it came from*, but not *what else exists* (what was available and not used) | No overview of the case's data |
| "Skill" is our word, not a lawyer's | Tabs, rows, buttons |
| The whole page is redrawn at each click, so the place where you type can lose focus | `draw()` sets `innerHTML` of `main` |
| No dark theme | No `prefers-color-scheme` in any page |
| The library shows one kind of work after another; you cannot see gaps or outdated items across them | `lib()` |

## 4. What to keep

| Keep | Why |
|---|---|
| Stage list beside the work | Clear, and chosen over the three panes |
| Line numbers, and a click that shows the source line | Checking takes one click |
| "Needed from you" with the reason for each question | Good guided questions |
| Solid outline = found by the app, dashed = only the AI says so | Honest, and already built |
| Marked-up change with Accept, Edit, Reject, Undo | Works; needs only "who asked" and side effects |
| **Edit** on each paragraph | Direct editing must stay |
| "Keep for me" and "Send to the lead" | Clear personal and team difference |
| `esc()` on all texts | Safe with client files |
| Plain wording and serif type for documents | Feels like a document, not a chat tool |
| From the old page: one shape for each item type, two lanes, linked highlight | The organisation that the reviewers ask for |
