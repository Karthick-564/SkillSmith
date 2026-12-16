# Legal desk: how the concept fits, and the working MVP

A lawyer writes a task. The desk finds their own documents, the shared knowledge and the right skill, asks for what is missing, writes a draft, and shows every source. The firm, clients and policies are fictional. Drafts are for a lawyer to check; they are not legal advice.

## 1. What already supported the concept

| Your step | Already in SkillSmith | Added for the MVP |
|---|---|---|
| 1. Task in plain words | Emails only | A task box |
| 2. Personal knowledge | Personal corrections only | Private documents, grouped by client file |
| 3. Shared knowledge | Skills, precedents and access checks by department | Shared notes; three levels: only me, my team, whole firm |
| 4. Find the skill | Router that sees only names and descriptions | The same idea, limited to the skills this person may use |
| 5. Do the task | Tool loop for university emails | One drafting call with labelled sources |
| 6. Result | Email reply | Letter, summary or analysis, depending on the skill |
| 7. Review | Checks by code, lead approval | "Needed from you", sources under each paragraph, approval by the lawyer |

## 2. How it is built

It sits **beside** the university demo, not inside it.

| | University demo | Legal desk |
|---|---|---|
| Page | `/` | `/legal` |
| Code | `core/engine.py`, `agent.py`, `context.py` (**not changed**) | `core/desk.py`, `core/desk_data.py` |
| Saved state | `var/state.db` | `var/legal.db` (new) |
| Shared by both | Model client, saved answers, keyword search | |

Existing files changed: `run.py` (10 lines, new addresses) and `web/index.html` (one link).

## 3. Your seven system concepts

| Concept | How it works now |
|---|---|
| Personal and shared stay separate | Documents and finished work are always private. No button or address can share them |
| Access permissions | `can_read()` runs before every search, count and prompt. Even the team lead cannot open a lawyer's documents |
| Share a skill, not its source | Others see "1 private document that you cannot open". Sharing is refused if the text has a listed client name, a long number, or eight words in a row from the author's documents |
| Attribution | Each change adds a name. Nothing replaces the earlier names |
| Missing information | Code checks the facts that the skill needs. Until they are there, no drafting call is made |
| Policy updates | Each skill and each piece of work remembers the policy version it was checked against |
| Traceable results | "Supplied" is recorded by code. "Cited" is the AI's own report. Numbers that are in no source are pointed out |

Two more safeguards: only one client file is used for each task, and listed client names are replaced by labels before anything goes to the AI.

## 4. The 14 acceptance tests

These tests come from `PLAN.md`. They describe the **planned** university workspace, so most do not exist there yet. The legal desk already passes its own version of 12.

| # | Test | Legal desk | University demo |
|---|---|---|---|
| 1 | A policy change marks exactly its dependents | Passes | Planned |
| 2 | Declined update stays marked | Passes | Planned (known gap) |
| 3, 4 | Counts and links are right | Passes | Planned |
| 5 | Search finds each type | Passes | Planned |
| 6 | Missing input: no draft, no AI call | Passes | Planned |
| 7 | Nothing missing: nothing asked | Passes | Planned |
| 8 | Other people's private content is in no response | Passes | Planned (known gap) |
| 9 | Contributors stay named | Passes | Planned (known gap) |
| 10 | IDs are never reused | Passes | Planned (known gap) |
| 11 | Existing prompts are unchanged | – | **Passes**: 123 prompts compared |
| 12 | Migration can run twice, nothing is lost | Passes | Has its own earlier test |
| 13 | The demo works offline | Passes, checked in a browser with the AI blocked | **Passes**, checked the same way |
| 14 | Keyboard only | Uses standard buttons and fields. **Not checked by hand yet** | Planned |

Three tests were added: a shared skill cannot reveal its source, two clients are never mixed, and documents that disagree lead to a question.

## 5. Demo (about 5 minutes)

Open http://127.0.0.1:8765/legal. First choose **Nandini**, **Review**, **Reset demo**. Use exactly these words and every AI answer comes from the saved ones. On another computer, run it once with a key first (3 AI calls).

| Step | Person | Do this | Say this |
|---|---|---|---|
| 1 | Ira | Click the first example, then **Find what I need** | "Ira describes the task. The desk finds the client file, the policies, and a skill that Joseph shared." |
| 2 | Ira | Show **Needed from you** | "Four facts were in the documents. It asks for the other two and will not draft without them." |
| 3 | Ira | Type `Bank transfer to the account on the last invoice`, choose **Nothing yet**, **Continue**, **Write the draft** | "The AI saw [TENANT], never the real name." |
| 4 | Ira | Show the sources, try **Approve** | "Each paragraph shows its sources. It stops me, because the date and the signature are still open." |
| 5 | Ira | Fill in both, tick the box, **Approve** | "The lawyer decides, not the AI." |
| 6 | Ira | Open the skill **Rent arrears notice** | "Joseph made it from a private document. Ira can use the method but cannot see the client." |
| 7 | Ira | **Suggest an improvement**: add the step `For Corner Cafe, be gentle.` and send | "Refused: that would reveal a client." |
| 8 | Ira | Change that step to `Keep the letter under 150 words.` and send | "Now it goes to the lead." |
| 9 | Nandini | **Review**, **Approve** | "Joseph and Ira are both named on it." |
| 10 | Nandini | **What we know**, **Time to pay**, **Save the new policy** | "14 days becomes 21. Exactly two items are marked: the skill, and Ira's letter." |
| 11 | Ira | Repeat steps 1 to 3 | "The new letter says 21 days." |
| 12 | Farid | **What we know** | "Another team sees none of this client's information." |

## 6. Limits

- There is no login. You choose a person, so this shows the rules but is not real security.
- Real client data must not be used: the free AI service receives the document text. Only the names listed in a client file are hidden.
- The sharing check finds listed names and copied text. It can miss a client described in other words, so the lead must still read it.
- The number check finds numbers that are in no source. It cannot tell if a number is used wrongly.
- Documents are pasted text or `.txt` files. There is no PDF or Word upload.
- Shared skills are approved by a lead, but not tested on saved cases as in the university demo.
- Search matches words, not meaning. Only three drafts (two letters and one lease summary) were checked with the real model; that shows it works, not how good it is in general.

## 7. Suggested next steps

| Order | Step | Why |
|---|---|---|
| 1 | Show the MVP and collect feedback | Decides whether law or the university leads |
| 2 | Test shared skills on saved cases before approval | Joins the concept with SkillSmith's main strength |
| 3 | Learn from what lawyers change in a draft | The app already saves how much was changed |
| 4 | Fix the four known gaps in the university demo, using the same methods | They are proven here |
| 5 | Login, then PDF and Word upload | Needed before any real use |
