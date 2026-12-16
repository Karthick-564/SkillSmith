# Decisions

| Choice | Other option | Reason |
|---|---|---|
| The agent looks facts up with native tool calls, and finishes by calling `submit_reply` | Give it the whole record in the prompt | A skill can now teach steps ("check the payment first"), and the trace shows what was really checked |
| The server decides which student a tool may read. The model never supplies a student ID | Let the model pass an ID | A wrong or malicious email cannot open another student's record |
| Every decision except escalate is refused until the record was looked up | Trust the prompt | It is checked by code. Two models asked students for facts the office already had |
| A clause cited by a live rule is always in the context | Rely on search | In the first version a missing clause made the self-check reject good rules |
| Search by meaning only | Keywords + meaning | Tested on 30 questions: the mix was worse on policies this short. See `evals/search_test.py` |
| If no clause is close enough, the agent may not approve or deny on policy alone | Always answer | A wrong confident answer is worse than asking a person |
| A failed proposal gets one more attempt, and the editor sees which saved cases went wrong | Loosen the test | The test stays as strict as before. Sealed cases are never shown |
| New skill rules are tested without precedents | Test with everything on | Otherwise a precedent hides the problem that the rule should fix |
| Order: organisation rules, matching precedent, skill rule or personal correction, policy | Skill first | An exception has to beat the normal rule, or it is useless |
| A lead must write "applies only when…" to approve a precedent | One-click approval | Without a condition, an exception spreads to similar cases |
| The agent must judge each shown precedent before it decides, and code checks that it did | Mention precedents in the prompt | Two Groq models ignored a precedent that was in their context |
| A changed clause takes its precedents out of use until a lead confirms them | Keep using them | The exception may no longer make sense |
| Roles are checked on the server | Hide buttons only | Hidden buttons protect nothing. There is still no login, so this is role simulation |

---

# Decisions for the next version (planned, not built)

[A] marks a guess. R-numbers refer to `RESEARCH_UI.md`.

## How to organise the workspace

| | A. Task first | B. Type first | C. Graph first |
|---|---|---|---|
| Main screen | Departments → tasks → everything that task needs | One library with tabs: policies, rules, precedents | A network of linked items |
| Good for | Employees, because it matches their work | People who look after one type of content | Seeing the effect of a change |
| Weak at | Comparing one type across tasks | Seeing whether a task is complete | Reading, beyond about 20 items (R10) |
| For our team | Plain tables and lists. Easy to share out | Easiest to build, but looks like a file list | Hardest: drawing, layout, keyboard use |
| Shows the organisation of the data | Yes | Partly | Looks impressive, hard to read |

**Recommended: A**, with two things borrowed. Type becomes the columns of the coverage table and a search filter (from B). "Uses / Used by" on each item covers the useful part of C.

## Your eight proposals

| # | Proposal | Decision | Reason |
|---|---|---|---|
| 1 | Task pack | **Adopt, without reply templates** | Templates do not exist yet. Adding them to the prompt would also lose every saved answer |
| 2 | Three axes plus owner, status, source | **Change** | Keep who, what and when. No "role" scope yet: a job title decides which tasks you see. "Trial" is dropped because the engine has no such state. Status is worked out from the engine, not typed |
| 3 | One home per fact | **Adopt** | Already true for clauses. Each link also records its basis: declared by a person, recorded by code, or reported by the agent |
| 4 | Three levels of visibility | **Change** | Two levels, plus a separate Review area for leads. Three levels confuse people (R2) |
| 5 | Organisation view with tree, Map, Coverage, Connections | **Change** | Four views of the same data is too much for three people. The tree is the menu, Coverage is the overview, the Map card becomes the task page, and Connections becomes "Uses / Used by" |
| 5b | Readable by every role | **Change** | It conflicts with "a person from another team cannot see items outside their scope". Everyone sees the structure, counts and policies. Only the team sees rules, precedents, cases and names [A] |
| 6 | Global search | **Adopt** | Keyword search inside the app, with no model calls. No role filter, because no item has a role scope |
| 7 | Pushback | **Adopt, with changes** | Code decides what is missing, not the model (R12, R13). A learned input goes through the same approval screen, but its check is "how many recent emails would have been asked", because "fix 3, break none" does not apply |
| 8 | Auto-filing | **Defer, and reduce** | Edits and precedents already belong to a task. Only new policy text needs filing |

Your understanding in section 3 is adopted as written.

## Other choices

| Choice | Other option | Reason |
|---|---|---|
| Work out items and links from the existing state each time | Copy everything into new tables | Two copies would drift apart. The engine stays the only writer |
| Store only what is new: owners, review dates, required inputs, answers | A full content system | Smallest change |
| Existing prompts must stay identical, checked by a test | Re-record all answers | One lost prompt breaks the offline demo |
| Continue by starting the draft again with the answers | Pause the running agent | It survives a restart and is easier to test |
| One extra department as "knowledge only" | Only two departments | The view needs enough content. Keeping it out of the router leaves saved answers valid |
| Show names of contributors to their own team, counts to others [A] | Names to everyone | Respects the people who made corrections |
| Keep the person picker, and say that it is not a login | Build a login | It does not help the reviewers' main point |
