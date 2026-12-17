# SkillSmith MVP

Employees correct an AI agent's email drafts. SkillSmith turns a correction that several employees share into one tested rule in a small `SKILL.md`, and a lead approves it. No model is trained: only the skill text changes.

The university, people, emails and policies are all fictional.

## Start

1. Create a file named `.env` in this folder with `GEMINI_API_KEY=your_key`, or `GROQ_API_KEY=your_key`, or both. With both, Gemini is used. Add `PROVIDER=groq` to switch the agent to Groq; search stays on Gemini.
2. Double-click `start.bat`, or run `python run.py` from this folder. It opens http://127.0.0.1:8765

It needs Python 3.10 or newer and nothing else. Every model answer is saved in `var/answers.db`, so steps you have already run are instant and work offline. **Rehearse the whole demo once before presenting.**

Free limits are low: we measured 100 requests a day for each Groq model and 500 for a Gemini Flash-Lite model. One draft takes 2 to 4 requests, and testing one rule takes about 80. If a run stops at the limit, start it again later: finished answers are kept.

Other providers: set `OPENROUTER_API_KEY`, or `LLM_BASE_URL`, `LLM_API_KEY` and `AGENT_MODEL` for any OpenAI-compatible API. `AGENT_MODEL` and `EDITOR_MODEL` change the models.

## Legal desk: client work (second demo)

Open http://127.0.0.1:8765/legal. It follows a lawyer's real work after a client meeting: **meeting notes → draft → client's changes → send**. The meeting itself stays human; the app helps with the document.

The firm, the people and the clients are fictional. The desk does not give legal advice: every draft is for a lawyer to check.

**The page.**
- *My clients*: one card per client file, with its progress and one next action.
- *Meeting notes*: paste the notes. The AI lists the facts with their line number, and **the app keeps a fact only if that line really says it**. *Still to ask the client* is worked out by the app from what every shop lease summary needs, not by the AI.
- *Draft*: the document, with the source of each paragraph beside it. **Solid border**: the app found the source's words in the paragraph. **Dashed**: only the AI says it used it. *Check this*: no source. A box at the bottom takes a change you ask for, which comes back as a marked-up suggestion.
- *Client's changes*: paste the client's email. The AI splits it into changes, each shown marked up with *Accept*, *Edit* and *Reject*. **The app checks the firm's rules, and a change that breaks one cannot be accepted.** Every choice can be undone.
- *Send*: a checklist worked out by the app. When 3 clients' accepted changes point at the same step of *Our usual way*, a card offers to suggest a new wording to the team lead.
- *To approve* (team lead) and *Our usual way* (the team's steps, the firm's rules, the history).

**Demo (about 5 minutes, works offline from `var/answers.db`).** As **Nandini**, press *Reset the demo* on *My clients*. Then:

1. As **Ira**, open *Bluebird Café – shop lease* → *Find the facts* (the notes are already there). Click a fact: its line lights up. *Still to ask* lists insurance and the guarantee, with the reason for each.
2. *Write the first draft →*. Click the sources beside a paragraph: each shows the exact words it points to.
3. In the box at the bottom, type exactly `Make the repairs part shorter` → *Suggest the change* → *Accept*.
4. *Send to the client for comments →* → *Use the sample reply* → *Find the changes*. Three changes appear.
5. The deposit change *breaks a firm rule* and has no *Accept* button. *Edit* it to two months' rent → *Accept the edited text*. *Accept* the break change and the fittings change.
6. *Go to the final check →*. The checklist still flags who insures the building and the guarantee: the app does not guess them. The card *Clients keep asking for this* shows 3 clients (one is "a client of Joseph": other lawyers' clients are not named). *Suggest it to Nandini*.
7. Switch to **Nandini** → *To approve* → *Approve for the team*. *Our usual way* is now version 2.
8. Switch to **Farid** (employment team): he sees no client files and no *Our usual way* tab, because both belong to the property team.

**Limits.**
- Offline, only the steps above replay, typed exactly as written, from a reset desk. Any other notes, draft or email needs the API key; without it the desk says so and changes nothing.
- The saved answers live in `var/answers.db`, which is not in git: a fresh copy of the project has no offline demo.
- The rule checks are simple checks for two invented rules (deposit, insurance). They do not check that the legal content is right.
- A suggestion to the lead is not tested on earlier leases: the desk has no saved leases to test on. The approval card says so.
- "Sent" only records the version. No email leaves the app. *Download for Word* saves the text as a `.doc` file.
- Approving is checked on the server (HTTP 403 for anyone but the team's lead). There is no login: the "Signed in as" menu is for the demo.
- The earlier task workspace (library, chat, `/why`) is still in the code and its API, but no longer on this page. Its design: [docs/LEGAL_UI_PLAN.md](docs/LEGAL_UI_PLAN.md).

## Demo (about 7 minutes)

Follow the steps in this order and each one replays from saved answers. Between rehearsals, choose **Leena, lead** and press **Reset demo**; the results in tab 7 stay. On a fresh copy of the project, run the steps once with an API key first (about 300 model calls).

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
| `core/flow.py`, `core/flow_data.py` | Client work on the legal desk: notes, draft, client's changes, send |
| `run.py`, `web/index.html` | Local web app and permissions |
| `evals/search_test.py` | Search test with 40 questions |
| `docs/` | How it works, decisions, plan and results |

Tests: `python -m unittest discover tests`. They use a small stand-in model, so they check the code and not a real model's quality.

## Limits

- The Hostel Office has no saved test cases, so its skill cannot learn yet.
- "Rules used" and "precedents used" are the agent's own report. Tool calls are recorded by code.
- The privacy scrub removes the sender's name and ID, emails and phone numbers. It can miss another person's name.
- The test sets are small. They show the effect; they are not statistical proof.
- Precedents are not new as an idea. Related work: [MemRL](https://arxiv.org/abs/2601.03192).
