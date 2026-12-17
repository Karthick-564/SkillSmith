# SkillSmith

The AI drafts. Your team corrects it. The skill gets better.

SkillSmith is for knowledge workers such as lawyers and finance staff, whose work is writing documents for clients. The AI writes the first draft from the client's material, the team's **skill** (how our team does this kind of work) and the firm's **policies** (rules that must always be followed). Every paragraph shows where it came from. People correct the draft, and the changes that keep coming back become a better skill, but only after the team lead approves. No model is trained: only the skill text changes.

Two worked examples are in this project: a law firm (the main one) and a university office that answers student emails (the first one). All firms, people, clients, emails and policies are fictional. Nothing here is legal advice.

## The flow

The parts that need a person stay human: meeting the client, judging the advice, sending the final version. The app helps with the parts in between: the document and the rounds of changes.

Each piece of work is a **task**. A task belongs to a **kind of work** (for example "shop lease summary"), which brings its skill, its policies, what it always needs to know, and its usual **stages**:

```
Notes & files → Ask the client → Draft → Check the policies → Feedback → Send
```

| Stage | What happens | Who decides |
|---|---|---|
| Notes & files | Paste the meeting notes, add files (`.txt`, `.md`, Word). The AI lists the facts with their line; **code keeps a fact only if that line says it**. | The app checks |
| Ask the client | What is still missing, worked out by code from what this kind of work needs. Can be copied as an email. | You answer |
| Draft | The AI writes from the facts, the skill and the policies. Beside each paragraph: its Policy, Skill, Client file and Feedback sources. **Solid**: code found the words in the paragraph. **Dashed**: only the AI says it used it. | You check every word |
| Check the policies | Policies that code can check are checked on every draft and every change. The rest you tick. | Code, then you |
| Feedback | Optional: none, one round or many, from the client, a colleague or the lead, or "No changes". The AI splits a message into marked-up changes; **a change that breaks a policy cannot be accepted**. You can also edit a paragraph yourself. Every change can be undone. | You accept, edit or reject |
| Send | A checklist worked out by code, then the version is recorded as sent. | You |

**Stages are not fixed.** Add a stage anywhere in one task (for example *Review by the lead*, or your own named step), skip one, or remove one you added. Only that task changes. A read-only map shows the whole task as boxes and arrows.

## How the skill evolves

A skill is plain text: a short list of steps. It changes in three ways, and the team's version never changes silently.

```mermaid
flowchart LR
  E[You edit a paragraph] --> Q{Should the skill change too?}
  Q -->|Keep for me| M[Your own version<br/>only your drafts use it]
  Q -->|Send to the lead| P[Waiting for the lead]
  C[3 clients asked for the same change<br/>and their lawyer accepted it] --> S[Suggestion card<br/>shows the skill step it touches] --> P
  T[3 tasks added the same stage<br/>in the same place] --> V[Stage suggestion] --> L
  P --> L{Lead decides}
  L -->|Approve| N[New version for the whole team<br/>history: who changed it, who approved]
  L -->|Not now| X[Nothing changes]
```

1. **Personal.** After you edit a paragraph, the app asks whether the skill should change too. You see the change marked up and what it will do. *Keep for me* saves your own version at once; only your next drafts use it, and you can undo it.
2. **Team.** *Send to the lead* changes nothing until the lead approves. Then everyone in the team gets the new version. Before it can be sent, code checks that the new text contains no client names, long numbers or sentences copied from client files.
3. **From repeated work.** Code counts what happens across the team's tasks:
   - when 3 clients asked for a change on the same topic and their lawyers accepted it, a card shows the skill step it touches and lets anyone suggest new wording (other lawyers' clients are not named);
   - when 3 tasks of the same kind added the same stage in the same place, the app suggests adding it to that kind of work. After approval, new tasks start with it; running tasks keep their own stages.

**Policies** sit above the skill and always win. Only the team lead adds or changes one. Code checks the policies it can; a new policy is ticked by hand on each task.

**Tested changes (the university example).** There, a proposed rule is first replayed on saved cases with the old and the new skill. It goes to the lead only if it fixes at least 3 cases and breaks none. Rare exceptions become **precedents** that apply only under a condition the lead writes. When a policy changes, everything that depends on it is flagged. The legal desk has no saved work to replay yet, so its approval cards say "not tested".

## Architecture

```
Browser pages (plain HTML and JS)       /  landing page    /legal  legal desk    /app  university demo
        │  JSON over HTTP
run.py  (standard-library web server, permissions: lead-only actions → HTTP 403)
        │
core/desk.py + core/flow.py   tasks, stages, facts, draft, feedback, review, skill changes   → var/legal.db
core/engine.py + core/agent.py  emails, tool calls, rule tests, precedents (university)        → var/state.db
        │
core/llm.py   one call per AI step, answers saved by the exact prompt                          → var/answers.db
```

- **The AI does three jobs** in the legal desk: list the facts with their line, write the draft with source IDs, and split a message into changes. Everything that can be counted or checked is done by code: what is missing, which facts are kept, which sources are found in the text, policy checks, suggestions, the send checklist.
- **Privacy.** The names given to a task (client, contact, other parties) are replaced by labels such as `[CLIENT]` before any text goes to the AI, and put back in the answer.
- **Honest sources.** A source the AI names but that does not exist is shown as a warning. A number in the draft that is in no source is flagged.
- **Offline replay.** Every AI answer is saved in `var/answers.db`, keyed on the exact prompt. Steps already run are instant and work without a key.
- Python 3.10+ standard library only. No packages, no build step.

## Start

1. Create a file named `.env` in this folder with `GEMINI_API_KEY=your_key`, or `GROQ_API_KEY=your_key`, or both. With both, Gemini is used. Add `PROVIDER=groq` to switch the agent to Groq; search stays on Gemini.
2. Double-click `start.bat`, or run `python run.py` from this folder. It opens http://127.0.0.1:8765, a page that explains the product. The legal desk is at `/legal` and the university email demo at `/app`.

It needs Python 3.10 or newer and nothing else. **Rehearse the whole demo once before presenting**, and restart `python run.py` after updating the code.

Free limits are low: we measured 100 requests a day for each Groq model and 500 for a Gemini Flash-Lite model. If a run stops at the limit, start it again later: finished answers are kept.

Other providers: set `OPENROUTER_API_KEY`, or `LLM_BASE_URL`, `LLM_API_KEY` and `AGENT_MODEL` for any OpenAI-compatible API. `AGENT_MODEL` and `EDITOR_MODEL` change the models.

## Example 1: the legal desk

Open http://127.0.0.1:8765/legal. Tamarind Law (fictional) has a property team (Ira and Joseph, lawyers; Nandini, lead) and an employment team (Farid, lawyer; Grace, lead). Each person sees only their own tasks and their team's skills. The property team writes **shop lease summaries**; the employment team writes **client update letters**, on the same screens with a different skill and policy.

**Pages.** *My tasks* (a compact list, *+ New task*, and suggestion cards), one page per task (stages on the left, the stage you are on on the right), *Review* (for the lead: drafts to review, skill changes, stage changes) and *Skills & policies* (each kind of work, its stages, skill, policies and history; the lead adds policies here).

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
- The app checks three invented policies by code (deposit, insurance, no promises). The checks do not prove that the legal content is right.
- A suggested skill change is not tested on earlier work: the desk has none saved to test on.
- "Sent" only records the version. No email leaves the app. *Download for Word* saves the text as a `.doc` file.
- There is no login: the "Signed in as" menu is for the demo. A review request does not notify anyone; it waits under *Review*.
- The earlier task workspace (library, chat, `/why`) is still in the code and its API, but not on this page. Its design: [docs/LEGAL_UI_PLAN.md](docs/LEGAL_UI_PLAN.md).

## Example 2: the university email office

Open http://127.0.0.1:8765/app. Employees of a fictional university office correct an AI agent's replies to student emails. The agent looks facts up with real tool calls on a SQLite database. Here the skill changes are **tested**: a correction that three employees share becomes one rule, replayed on saved emails before the lead sees it.

**Demo (about 7 minutes).** Follow the steps in this order and each one replays from saved answers. Between rehearsals, choose **Leena, lead** and press **Reset demo**; the results in tab 7 stay. On a fresh copy of the project, run the steps once with an API key first (about 300 model calls).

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

**Results on a real model** (details in [docs/results.md](docs/results.md); small sets that we wrote, each run once):

| Test | Before | After |
|---|---|---|
| A rule learned from three employees' edits, on 15 saved emails | 4 correct | 9 correct, none broken |
| Rare exceptions, with approved precedents | 0 of 4 | 4 of 4, at about twice the tokens |
| 11 emails it never learned from | 3 correct | 5 correct (a skill written by hand: 10) |

**What is real and what is simulated**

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

**How it maps to reinforcement learning**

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
| `run.py` | Local web server, routes and permissions |
| `web/landing.html`, `web/img/`, `docs/DESIGN.md` | The page at `/`, its screenshots (real captures of the recorded demo) and its design rules |
| `web/legal.html` | The legal desk page |
| `core/flow.py`, `core/flow_data.py` | Tasks, stages, client file, facts, draft, feedback, review, send, suggestions |
| `core/desk.py`, `core/desk_data.py` | The legal desk's items (skills, policies, personal versions), staged changes, approvals; state in `var/legal.db` |
| `samples/` | A fictional file for the legal demo |
| `web/index.html` | The university demo page, served at `/app` |
| `core/agent.py` | Privacy scrub, router, the tool loop and the checks on each reply |
| `core/campus.py` | Student records database and the tools |
| `core/context.py` | Access filter, and what the agent may read for one email |
| `core/search.py` | Search by meaning, with keywords as a fallback |
| `core/engine.py` | Edit capture, precedents, consensus, editor, validator, approval, policy change, health, tests |
| `core/llm.py` | Model calls, retries and saved answers |
| `core/data.py` | Fictional data, policies and test emails for the university |
| `evals/search_test.py` | Search test with 40 questions |
| `docs/` | How it works, decisions, plans, research and results |

Tests: `python -m unittest discover tests`. They use a small stand-in model, so they check the code and not a real model's quality.

## Limits

- The test sets are small. They show the effect; they are not statistical proof.
- "Cited by the AI" (dashed sources, "rules used", "precedents used") is the AI's own report. What was supplied to it and what code found is recorded by code.
- The privacy scrub replaces the names it is given (legal desk), or the sender's name and ID, emails and phone numbers (university). It can miss another person's name.
- The university's Hostel Office has no saved test cases, so its skill cannot learn yet.
- Precedents are not new as an idea. Related work: [MemRL](https://arxiv.org/abs/2601.03192).
