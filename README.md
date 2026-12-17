# SkillSmith MVP

Employees correct an AI agent's email drafts. SkillSmith turns a correction that several employees share into one tested rule in a small `SKILL.md`, and a lead approves it. No model is trained: only the skill text changes.

The university, people, emails and policies are all fictional.

## Start

1. Create a file named `.env` in this folder with `GEMINI_API_KEY=your_key`, or `GROQ_API_KEY=your_key`, or both. With both, Gemini is used. Add `PROVIDER=groq` to switch the agent to Groq; search stays on Gemini.
2. Double-click `start.bat`, or run `python run.py` from this folder. It opens http://127.0.0.1:8765, a page that explains the product. The legal desk is at `/legal` and the university email demo at `/app`.

It needs Python 3.10 or newer and nothing else. Every model answer is saved in `var/answers.db`, so steps you have already run are instant and work offline. **Rehearse the whole demo once before presenting.**

Free limits are low: we measured 100 requests a day for each Groq model and 500 for a Gemini Flash-Lite model. One draft takes 2 to 4 requests, and testing one rule takes about 80. If a run stops at the limit, start it again later: finished answers are kept.

Other providers: set `OPENROUTER_API_KEY`, or `LLM_BASE_URL`, `LLM_API_KEY` and `AGENT_MODEL` for any OpenAI-compatible API. `AGENT_MODEL` and `EDITOR_MODEL` change the models.

## Legal desk: client work (second demo)

Open http://127.0.0.1:8765/legal. It follows a lawyer's work after a client meeting. The meeting stays human; the app helps with the document and the rounds of changes. Each task moves through **stages** (Notes & files → Ask the client → Draft → Check the policies → Feedback → Send), and the lawyer can add, skip or remove stages for one task.

The firm, the people and the clients are fictional. The desk does not give legal advice: every draft is for a lawyer to check.

**Words used on the page.**
- *Task*: one piece of client work, such as a shop lease summary for one client. *+ New task* starts one; the names typed there are replaced by labels such as `[CLIENT]` before anything goes to the AI.
- *Client file*: the meeting notes plus any files added (`.txt`, `.md`, Word `.docx`). The AI lists the facts, and **the app keeps a fact only if the line it names really says it**.
- *Needed from you*: what is still missing, worked out by the app from what this kind of work needs, not by the AI.
- *Skill (how our team does it)*: the team's steps for this kind of work. *Policy (must follow)*: rules that always win over the skill.
- *Draft*: each paragraph has fixed rows beside it: **Policy, Skill, Client file, Feedback**. **Solid**: the app found the source's words in the paragraph. **Dashed**: only the AI says it used it. *This draft uses* lists each policy and skill step with the paragraphs that use it.
- Three ways to change the draft: **Edit** a paragraph yourself (saved at once, can be undone), ask the AI for a change, or add *Feedback* from the client, a colleague or the lead. Feedback is optional: none, one round, many rounds, or *No changes, approved as it is*.
- *Review* (team lead): drafts to review, suggested skill changes and suggested stages. *Skills & policies*: each kind of work, its stages, skill, policies and history. Only the lead adds a policy.

**Demo (about 8 minutes, works offline from `var/answers.db`).** As **Nandini**, press *Reset the demo* on *My tasks*. Then:

1. As **Ira**, open *Bluebird Café – shop lease*. In *Notes & files*, press *+ Add files* and choose `samples/bluebird-offer-letter.txt` → *Find the facts*. Click a fact: its line lights up. The insurance fact comes from the file; "Did not talk about insurance" in the notes does not count as an answer.
2. *Ask the client* lists only the guarantee. Type exactly `Maya Chen guarantees the rent personally` → *Save* → *Mark done*.
3. *Draft* → *Write the first draft*. Click a source chip: it shows the exact words. Most paragraphs point only to the client file: the AI named few policies, and the page shows that as it is.
4. In the box under the draft, type exactly `Make the repairs part shorter` → *Suggest the change*. Look at the marked-up text (it drops "roof and outside walls") → *Accept*.
5. Press *+ Add a stage here* under *Draft* → *Review by the lead*. Back on *My tasks*, a card says 3 tasks added the same stage → *Suggest it to Nandini*.
6. Open the task again → *Feedback*. From: *The client* → *Use the sample reply* → *Find the changes*. Three changes appear. The deposit change **breaks a policy** and has no *Accept*: *Edit* it to two months' rent → *Accept the edited text*. *Accept* the break change and the fittings change.
7. *Draft*: press *Edit* on a paragraph, change a word → *Save the edit*. The page asks *Should the skill change too?* → *Change the skill* → change a step → *See what this changes* → *Keep for me* (only Ira's drafts use it) or *Send to Nandini*.
8. *Review by the lead* → *Ask Nandini to review*. *Send*: the checklist is worked out by the app. The card *Clients keep asking for this* shows 3 clients (one is "a client of Joseph") → *Suggest it to Nandini*.
9. Switch to **Nandini** → *Review*: read the draft → *Fine as it is*; *Approve for the team* on the skill change and on the stage. *Skills & policies*: the skill is version 2 and new lease tasks start with *Review by the lead*. *+ Add a policy* adds a rule that every later draft uses and the lawyer ticks.
10. Switch to **Farid** (employment team): he sees only his own task, a *Client update letter*. *Find the facts* → *Write the first draft*: the same screens serve another kind of work, with its own skill and policy.

**Limits.**
- Offline, only the steps above replay, with the same file and typed exactly as written, from a reset desk. Any other notes, file, draft or feedback needs the API key; without it the desk says so and changes nothing.
- The saved answers live in `var/answers.db`, which is not in git: a fresh copy of the project has no offline demo.
- Word files: only the text of the paragraphs is read (tables as plain lines, no images, no tracked changes). PDF files are not read: paste their text into the notes.
- The app checks three invented policies by code (deposit, insurance, no promises). A policy the lead adds is ticked by hand on each task. The checks do not prove that the legal content is right.
- A suggested skill change is not tested on earlier work: the desk has none saved to test on. The approval card says so.
- A stage added to a task changes only that task. When 3 tasks of one kind add the same stage in the same place, the app suggests it; after the lead approves, new tasks get it and running tasks keep their own stages.
- "Sent" only records the version. No email leaves the app. *Download for Word* saves the text as a `.doc` file.
- Lead-only actions are checked on the server (HTTP 403). There is no login: the "Signed in as" menu is for the demo. A review request does not notify anyone; it waits under *Review*.
- The earlier task workspace (library, chat, `/why`) is still in the code and its API, but not on this page. Its design: [docs/LEGAL_UI_PLAN.md](docs/LEGAL_UI_PLAN.md).

## Demo (about 7 minutes)

Open http://127.0.0.1:8765/app. Follow the steps in this order and each one replays from saved answers. Between rehearsals, choose **Leena, lead** and press **Reset demo**; the results in tab 7 stay. On a fresh copy of the project, run the steps once with an API key first (about 300 model calls).

| Step | Do this | Say this |
|---|---|---|
| 1 | As **Priya**, draft Asha's email | "The agent chose to look up the result, read the policy and refused. It has no skill yet." |
| 2 | **Fill in what our team would send**, then **Send reply** | "Our team sends these to the lead. That edit is the feedback." |
| 3 | The same as **Arun** (Rohit) and **Meena** (Neha) | "One person's edit stays personal. Three people make it a team proposal." |
| 4 | As **Leena**, tab 2: show the rule and its tested cases | "Only the lead can approve. It replayed every saved case with the old and the new skill." |
| 5 | **Test this rule** with the broad rule | "This rule is too vague. It fixes only 2 cases, so it is rejected." |
| 6 | **Approve** the good rule. As **Sam**, draft Vikram's email | "Same model, same agent. Only the skill file changed." |
| 7 | As **Priya**, draft Omkar's email (portal down). **Fill in**, reason **A rare exception**, send | "This happens twice a year. It should not become a rule." |
| 8 | As **Leena**, tab 4: write *the university's own portal was down on the last date, and days since result is 11 or 12*, then approve | "The lead decides when it may be reused." |
| 9 | As **Arun**, draft Ritu's email, then Dev's | "Ritu's case matches, so the precedent is used. Dev's only looks similar, so it is not." |
| 10 | As **Tara**, draft Kiran's hostel email | "Another department: other tools, another skill, and none of the Exam Cell's data." |
| 11 | As **Leena**, tab 5: **Apply this policy**, then **Confirm and update the skill** | "The policy changed. The rule is updated, and the old precedent is out of use until I confirm it." |
| 12 | Tab 7 | "Emails it never learned from, and the exception test. The four simulated weeks are optional and need about 400 more calls." |

## What is real and what is simulated

| Real | Simulated or missing |
|---|---|
| Every draft, rule and label comes from the model | The university, students, emails and policies are fictional |
| The agent chooses its tool calls; each call queries a SQLite database | That database is filled with made-up rows, not a real college system |
| Meaning-based search with Gemini embeddings | Policy is pasted as text. There is no PDF upload |
| Tests, approval, versions and rollback | In "four simulated weeks", code plays the employees and the lead |
| Permissions are checked on the server | There is no login: you pick who you are |
| Edits, traces and precedents are saved | "Send" saves the reply. No email leaves the app |
| | After approve or escalate, nothing happens in another system: no form, no ticket |
| | The autonomy level is shown, but a person still sends every reply |
| | "What our team would send" is a prepared answer for the demo |

## How it maps to reinforcement learning

| RL idea | Here |
|---|---|
| Policy being improved | The text of the skill, used by a frozen model |
| Reward | Edit cost in use; saved cases fixed or broken in testing |
| Action | One edit: CREATE, UPDATE, MERGE, PRUNE or NOOP |
| Rollback | A failed edit never goes live; the lead can restore any version |

An edit passes only if it fixes at least 3 saved cases and breaks none. A policy update must fix at least half of the changed answers that the current skill gets wrong. A lead's tidy-up (MERGE or PRUNE) must break none.

## Code

| File | Job |
|---|---|
| `core/agent.py` | Privacy scrub, router, the tool loop and the checks on each reply |
| `core/campus.py` | Student records database and the tools |
| `core/context.py` | Access filter, and what the agent may read for one email |
| `core/search.py` | Search by meaning, with keywords as a fallback |
| `core/engine.py` | Edit capture, precedents, consensus, editor, validator, approval, policy change, health, tests |
| `core/llm.py` | Model calls, retries and saved answers |
| `core/data.py` | Fictional data, policies and test emails |
| `core/desk.py`, `core/desk_data.py`, `web/legal.html` | The legal desk, with its own state in `var/legal.db` |
| `core/flow.py`, `core/flow_data.py` | Client work on the legal desk: tasks, stages, client file, draft, feedback, review, send |
| `samples/` | A fictional file for the client work demo |
| `run.py`, `web/index.html` | Local web app and permissions; the email demo is served at `/app` |
| `web/landing.html`, `web/img/`, `docs/DESIGN.md` | The page at `/`, its screenshots (real captures of the recorded demo) and its design rules |
| `evals/search_test.py` | Search test with 40 questions |
| `docs/` | How it works, decisions, plan and results |

Tests: `python -m unittest discover tests`. They use a small stand-in model, so they check the code and not a real model's quality.

## Limits

- The Hostel Office has no saved test cases, so its skill cannot learn yet.
- "Rules used" and "precedents used" are the agent's own report. Tool calls are recorded by code.
- The privacy scrub removes the sender's name and ID, emails and phone numbers. It can miss another person's name.
- The test sets are small. They show the effect; they are not statistical proof.
- Precedents are not new as an idea. Related work: [MemRL](https://arxiv.org/abs/2601.03192).
