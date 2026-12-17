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

---

# Decisions for the /legal workspace (planned, not built)

See `LEGAL_UI_PLAN.md`. L-, R- and I-numbers refer to `RESEARCH_LEGAL_UI.md`.

| Choice | Other option | Reason |
|---|---|---|
| Three panes: library, work, what was used | Two panes with tabs; a pack strip with a palette | Keeps the organisation of the data in view on both sides, and linked highlighting needs both views visible (L11). Below 1200 px the side panes become tabs (L1) |
| Change only `/legal` files; no `run.py` change | A new route for the chat | `/api/legal/<name>` already reaches every desk action, so the normal endpoint stays byte for byte the same |
| The chat model only **drafts** a proposal; code checks it; a person confirms | Let the chat apply changes | A plain request can be misread. Changes stay visible and reversible (L3, I2) |
| A proposal names exactly one item | Allow multi-item changes | Like the "working set" in code tools (L3). Easier to read and to check |
| "Why did you use X?" is answered by code from the records | Ask the model to explain | The model's account of itself is not reliable (R8). We show what was supplied and what it cited, nothing else |
| Slash commands run without the AI | Everything through the model | Works offline and costs no calls (L12) |
| Chips per paragraph, not per sentence | Sentence chips | The AI reports sources per paragraph. Finer chips would be our invention (I1) |
| Disagreement is shown only as an existing link, or as "this policy changed after the skill was checked" | Say "policy and practice disagree" | Code cannot judge meaning. It can prove a version is out of date |
| New personal change item `O`, live at once for its owner, with Undo | Send everything to the lead | The request asks for personal overrides. Undo is better than a confirmation dialog for a reversible change (L8) |
| Team changes use the existing `contribute()` and `decide()` | A new pipeline | One approval path. Its privacy check and named contributors stay |
| No "test result" for legal changes; the card says "not tested on saved cases" | Invent a test | The legal desk has no saved cases (I3). "Checks by code" lists what is really checked |
| New prompt text appears only when a personal change exists | Always add the section | Existing saved answers stay valid; checked by a prompt-identity test |
| The demo uses the lease review | The rent notice from `LEGAL_MVP.md` | Only the lease review draft replays offline on this computer today |
| Effort estimates are for one developer [A] | Split across three people | The build is done here, stage by stage |
| Personal changes are stored as items of type `override` (ID prefix O), not in a separate key | A `mine` key per person | Search, can_read, the library and "Used by" work for them with no new code paths |
| One open proposal per item and person; a new preview replaces the old one | Many open proposals | Two open changes to one item would be confusing to confirm |
| Saving a policy from a proposal checks the lead before anything else | Rely on `change_policy` alone | A non-lead gets 403 even when the proposal is out of date |
| The chat prompt does not include which item is open | Send the open item as context | The prompt then depends only on the message and what the person may read, so recorded answers replay |
| The chat does not answer "Needed from you" | Planned, then cut | Facts must come from the lawyer or the documents; a chat answer adds a model step where code was enough |
| The AI's reply on a proposal is labelled "The AI's note" | Show it as the desk's words | The model sometimes says "I have updated"; nothing is updated until a button is pressed |
| 6 model calls were spent to record the demo chat (3, then 3 again after a prompt fix) | None | Approved budget L2 was 6 to 10. The first run joined a skill's lines into one; the prompt now asks to keep line breaks |
