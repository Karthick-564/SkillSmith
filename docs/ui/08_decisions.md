# Decisions

**[A]** = a guess, not tested with people.

## Which page is which (asked for in the brief)

| Page | Assumption |
|---|---|
| `/legal` | **The current workspace.** Stays as it is, apart from the two safety faults |
| `/app` | The e-mail demo. Stays, and shows learning until `/work` has it |
| `/` | Product page, opens first, with `/work` as its main button |
| `/work` | **New.** This design. The name is already used in `docs/design/` |

`docs/HANDOFF.md` does not exist, so I used the code and `docs/design/`.

## Choices

| # | Choice | Instead of | Reason |
|---|---|---|---|
| 1 | A new page `/work` | Rebuilding `/legal` | The old demo keeps working. `/legal` is a teammate's work and fixed to one path |
| 2 | Document in the centre, chat as **one line below it** | Chat in the centre, as in many AI tools | The result is a document, not a talk. Changes inside the document tested better than a chat ([research](01_research_ui.md)). The brief's chat is still there |
| 3 | Chat answers are **marked changes** in the text | The chat writes directly | Nothing changes without the person |
| 4 | Chat and a client's message use the same function | A separate chat agent | Less to build, same safety, and "asked by" stays correct |
| 5 | Two lanes, **Must follow** and **How we do it**, only in the panel and Library | Lanes around every clause | Lanes on each clause would bring back the empty rows |
| 6 | Link between the lanes only where code knows about it | AI looks for contradictions | A wrong alarm costs trust. An AI check can come later, marked as a guess |
| 7 | Six drawers with "3 of 4 used" [A] | A flat list; a network graph | Shows what was *not* used as well. A graph looks good and answers few questions |
| 8 | Tags **only** where a source exists; no "12 sources" | All types under every paragraph | 14 of 20 rows are empty today. People trust citations even when they are random |
| 9 | Solid and dashed outlines, with words | Percent of confidence | We know who found the source. We do not know how sure the AI is |
| 10 | "Used for this document" | "Why the AI wrote this" | We can show what it was given, not how it thought |
| 11 | Coverage as a **table** | Cards, graph, percent | Gaps are easy to see in a table. A percent would suggest that 100% is the goal |
| 12 | A gap only where the workflow *says* it uses a drawer | Every empty cell | Otherwise the table is full of false gaps |
| 13 | Any step can be *read*, only the current one can be *worked on* | All open, or a strict wizard | Approvals need order, reading does not |
| 14 | The page draws what the server sends, and knows only ten blocks | Rules in the browser | One place for rules; new workflows need no page code |
| 15 | Unknown block → plain view | An error | The engine can grow without breaking the page |
| 16 | A file without labels is refused | Show the internal name | People must never see `debt_ratio` |
| 17 | The analyst gives rating and reason before any AI text exists | AI suggests a rating | Less being led by the AI. People may like it less, so only here |
| 18 | "The app takes no part in this step", in large letters | Hide the step | The reviewers ask that human steps are visible, and honest |
| 19 | After an edit, one quiet line; doing nothing means "only this time" | A question each time | No extra work, and no wrong rules |
| 20 | Approver sees only the changes first, then the whole document | Whole document only | Faster, and the second look is one click away. The first approval always opens the whole document |
| 21 | "Not checked by anyone yet" beside the app's checks | Only green ticks | Green ticks alone look like "all is fine" |
| 22 | Undo for personal things; a confirmation only for "I have sent it" | Ask each time | Too many questions are no longer read |
| 23 | Kinds of work are **read only** | Visual editor | It needs its own safety tests. A changed file shows the same point |
| 24 | Organisation panel and Library **before** learning in `/work` | Learning first | The reviewers put the organisation of data "above all", and learning already runs in `/app` |
| 25 | Light theme first, dark colours already chosen | Both at once | Saves time; only variables change later |
| 26 | No density switch | Compact and open modes | Tables tight, documents open covers both kinds of work [A] |
| 27 | Colours of the types kept from today's page | A new set | Users and teammates know them |

## What this design does not do

- No login, real data, e-mail, signing or payment.
- No two people on one case at the same time, so the due diligence journey is only partly possible.
- The main idea (drawers, lanes, coverage) has **not** been tested with a lawyer or an analyst.

## Changed on 2026-12-18

- The look is now a case file: steps as tabs on top, the document on white paper, and an index at the right with one colour per kind of knowledge (replaces 25 in part).
- Policies, ways of working, wording and examples **can** be changed from the page: by the firm admin for every team, by a lead for their own team. Others suggest. The effect is always shown before publishing. The steps of a kind of work are still read only (23).
