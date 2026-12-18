# Information architecture

## 1. Navigation map

```text
My work (opens first) --> Case: steps | the work | what it uses
                           |        |         |
                           |        |         +--> a tag or card --> Library item
                           |        +--> approval asked -----------> Approvals
                           +--> a step's name ---------------------> Kinds of work
Approvals      --> one document version, or one way of working --> Case or Library item
Library        --> Overview (coverage) | List | Just for me --> item --> cases that use it
Kinds of work  --> map of one kind of work (read only) --> step --> its items in the Library
Search Ctrl+K  --> cases, library items and steps that you may see
```

Four places in the menu, and one screen (*Case*) where the work happens. Every item can be reached from the place where it is used **and** from the Library.

| Person | Menu |
|---|---|
| Worker | My work · Library · Kinds of work |
| Lead, approver, reviewer | the same + **Approvals**, with a number |

## 2. Screen inventory

| Screen | Question it answers | Address | Main data |
|---|---|---|---|
| My work | What must I do next, and what is late? | `/work` | `state` |
| Case | What is this step, and what does it need? | `/work#case/K12` | `case` |
| Case, older step | What happened there? (read only) | `/work#case/K12/meet` | `case` |
| Approvals | Why me, what changed, may it pass? | `/work#approvals` | `state`, `case`, `learn` |
| Library, Overview | What do we have, where are the gaps? | `/work#library` | `library` |
| Library, item | What does it say, who owns it, where is it used? | `/work#library/CP2` | `item` |
| Kinds of work | How does this work run, and who decides? | `/work#kinds/loan_review` | `definitions` |

Every address can be shared. A person without access sees "Not found", the same as for a case that does not exist.

## 3. How the data is organised for the eye

The same six drawers appear in the case, the Library, the search and the approvals. Same name, order, shape and colour everywhere.

| Drawer | In the data | Question |
|---|---|---|
| **Must follow** | `policy` | What am I not allowed to change? |
| **How we do it** | `skill` | What does our team usually do? |
| **Ready wording** | `clause`, `template` | Which text can I start from? |
| **Past examples** | `precedent` | How did we do it before? |
| **Live figures** | `tool`, `compute` | Which numbers were worked out? |
| **This case's file** | facts, documents | What did this client tell us? |

Two marks can sit on any of them: **Just for me** (a personal version) and **Needs a look**.

| Zoom | Shows |
|---|---|
| Organisation | Coverage: kinds of work × drawers, with gaps |
| Case | Which drawers this document used, and what was given but not used |
| Clause or figure | The exact words behind it |

**Must follow** and **How we do it** stand side by side, because they answer different questions and can disagree. A link between them appears only when the app *knows* of one: the rule names the policy, the policy changed after the rule was last tried, or a check fails. The app does not guess.

## 4. How the workflow file drives each screen

The page knows the **ten blocks**. It does not know any workflow, step or document by name.

| In the file | On the screen |
|---|---|
| `stages[].name`, order, `next` | Step list; branches as "only if …" |
| `stages[].does` | Which of the ten views is in the centre |
| `stages[].mode` | The label *person*, *person + AI*, *AI draft*, *app* |
| `facts[]` with `ask, why, type, when, ask_who` | "Needed from you"; the right input for each type |
| `needs` against `wants` | Needed (stops) against helpful (does not stop) |
| `artifacts[].blocks[]` | The document view; `kind: table` gives a table |
| `uses` | Drawers on the right; columns of the coverage table |
| `gate`, `not_by` | "Who decides and why"; who sees it in Approvals |
| `outcomes` | Buttons, with these words |
| `requires` | What must be valid before sending |
| `on_revision`, `exits` | "Comes back here if …"; extra buttons |
| `clock`, `trigger` | Due date; "Start" button or automatic start |

**Step views and where they appear**

| Block | Contract | Loan review | Coverage doubt |
|---|---|---|---|
| `capture` | Client meeting | Wait for the new figures | Interviews and evidence |
| `extract` | Facts and gaps | Read the figures | – |
| `choose` | Choose a starting point | – | – |
| `compute` | – | Test the covenants | – |
| `draft` | First draft | Review note, waiver letter | Two letters |
| `revise` | Changes | – | – |
| `decide` | Screening call, Other side | Rating, What do we do? | The concern, the objection |
| `approve` | Partner review, Client's answer | Approval, Independent review, Approve the letter | Check the letter, Decide on cover, Legal review, Review by someone not involved |
| `deliver` | Send, Signing | Send the letter | Two sendings |
| `file` | Close the file | File and set next year's date | Close the file |

The first two workflows together use all ten views, with no special page for either.

**A block that the page does not know** falls back to a plain view: name, questions, facts and buttons. So nothing breaks when a new block is added to the engine.

**A step for people only** (`mode: human`) always shows "The app takes no part in this step", whatever its name.

## 5. What the files still lack for a screen

I checked the three workflow files against these screens. They run, but some parts have no words for a person. These are small additions to the format, and none of them changes how the engine works.

| # | Add | Because |
|---|---|---|
| 1 | `computed`: label, format, limit | `debt_ratio`, `breach`, `days_late` and `debt_growth` have no label |
| 2 | `roles`: a name for each role | "independent_reviewer" is not for readers |
| 3 | `message` on each check | 13 checks have no sentence for the person |
| 4 | `shows` on decide and approve steps | The page must know which facts and figures to show as evidence |
| 5 | `label` on each clock | "accounts_reminder" |
| 6 | `columns` on table blocks | The "figures" table |
| 7 | `say` on conditions of gates and branches | "because the limit is not met" reads better than a generated sentence |
| 8 | `review_points` on a document | "Not checked by anyone yet" needs a list |

**If a label is missing, the workflow file is refused at load**, with the place named. A person never sees an internal name.
