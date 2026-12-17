# SkillSmith MVP

Employees correct an AI agent's email drafts. SkillSmith turns a correction that several employees share into one tested rule in a small `SKILL.md`, and a lead approves it. No model is trained: only the skill text changes.

The university, people, emails and policies are all fictional.

## Start

1. Create a file named `.env` in this folder with `GEMINI_API_KEY=your_key`, or `GROQ_API_KEY=your_key`, or both. With both, Gemini is used. Add `PROVIDER=groq` to switch the agent to Groq; search stays on Gemini.
2. Double-click `start.bat`, or run `python run.py` from this folder. It opens http://127.0.0.1:8765

It needs Python 3.10 or newer and nothing else. Every model answer is saved in `var/answers.db`, so steps you have already run are instant and work offline. **Rehearse the whole demo once before presenting.**

Free limits are low: we measured 100 requests a day for each Groq model and 500 for a Gemini Flash-Lite model. One draft takes 2 to 4 requests, and testing one rule takes about 80. If a run stops at the limit, start it again later: finished answers are kept.

Other providers: set `OPENROUTER_API_KEY`, or `LLM_BASE_URL`, `LLM_API_KEY` and `AGENT_MODEL` for any OpenAI-compatible API. `AGENT_MODEL` and `EDITOR_MODEL` change the models.

## Legal desk (second demo)

Open http://127.0.0.1:8765/legal. A lawyer describes a task, and the desk finds their own documents, shared skills and policies, asks for what is missing, and drafts with sources. Steps, design and limits: [docs/LEGAL_MVP.md](docs/LEGAL_MVP.md). The workspace design: [docs/LEGAL_UI_PLAN.md](docs/LEGAL_UI_PLAN.md).

The firm, the people and the clients are fictional. The desk does not give legal advice: every draft is for a lawyer to check.

**The page.** Left: the library (everything you may see, by firm, team and "only me", with search and filters). Centre: your task, "Needed from you", the draft, and a chat. Right: what was supplied to the AI for this draft (solid cards, recorded by the app) and what the AI says it cited (dashed badge, the AI's own report, not its reasoning), or the details of one item.

**Legal demo (about 5 minutes, works offline from `var/answers.db`).** Start with *Reset demo* as Nandini (Review tab), then:

1. As **Ira**: click the example "Review the Bluebird Studio lease…" → *Find what I need* → choose "The tenant" → *Continue* → *Write the draft*.
2. Point at a paragraph's chips, then the right side: P5 has the dashed badge "the AI cited this"; "Supplied, not cited" holds the rest. Hover a chip: the same item lights up in every pane.
3. In the chat, type `/why P5`. The answer comes from the records: why the app supplied it, and the paragraph the AI says it used it in.
4. In the chat, type exactly: `Add that the summary must say who pays for insurance`. A proposed change to S2 opens on the right: the difference, the checks by code, and what each choice does. Nothing has changed yet. Click *Send to the lead*.
5. Switch to **Nandini** → Review → *Approve*. S2 is now version 2, with Ira named as a contributor.
6. As Nandini, open P5 in the library → *Edit* → change "repairs and deposit" to "repairs, insurance and deposit" → *Preview the change* (it lists what will be flagged) → *Save the new policy*. S2 and Ira's draft are flagged "Needs review".
7. Switch to **Farid** (employment team): he sees the property team's items only as counts.

Also try *Edit* → *Keep for me* on a skill: a personal change that only your drafts use, with *Undo* under Review.

**Limits of the legal workspace.**
- Offline, only these chat messages replay: the one in step 4, "Which skill do I use to review a lease?" and "Change the lease review policy so it also covers insurance", each typed as Ira from a reset desk. Any other free text needs the API key; without it the desk says so and changes nothing. Commands starting with `/` always work.
- A draft that uses a personal change ("Keep for me") sends a different prompt, so it needs the API key.
- The saved answers live in `var/answers.db`, which is not in git: a fresh copy of the project has no offline demo.
- The chat can change the text of one skill, note or policy at a time. Changes to the facts a skill asks for go through *Edit*, and always need the lead.
- "Checks by code" find client names, long numbers and copied sentences. They do not check that the legal content is right. The legal desk has no saved test cases.
- Saving a policy and approving a contribution are checked on the server (HTTP 403 for anyone but the team's lead). There is no login: the "Working as" menu is for the demo.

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
