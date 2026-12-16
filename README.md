# SkillSmith MVP

Employees correct an AI agent's email drafts. SkillSmith turns a correction that several employees share into one tested rule in a small `SKILL.md`, and a lead approves it. No model is trained: only the skill text changes.

The university, people, emails and policies are all fictional.

## Start

1. Create a file named `.env` in the project folder (or in this one) with one line: `GEMINI_API_KEY=your_key`
2. From this folder, run `python run.py`. It opens http://127.0.0.1:8765

It needs Python 3.10 or newer and nothing else. Every model answer is saved in `var/answers.db`, so steps you have already run are instant and work offline. **Rehearse the whole demo once before presenting.**

Other providers: set `OPENROUTER_API_KEY`, or `LLM_BASE_URL`, `LLM_API_KEY` and `AGENT_MODEL` for any OpenAI-compatible API. `AGENT_MODEL` and `EDITOR_MODEL` change the models.

## Demo (about 5 minutes)

Before presenting, open tab 6 and run **Run four weeks**, then **Compare skills**. Then press **Reset demo**; those results stay.

| Step | Do this | Say this |
|---|---|---|
| 1 | Inbox, as **Priya**: draft Asha's email | "The agent follows the written policy and refuses. It has no skill yet." |
| 2 | **Fill in what our team would send**, then **Send reply** | "Our team sends these to the lead. That edit is the feedback. Nobody fills in a form." |
| 3 | Do the same as **Arun** (Rohit's email) and **Meena** (Neha's email) | "One person's edit stays personal. Three people make it a team proposal." |
| 4 | Tab 2 opens: show the rule and its tested cases. Do not approve yet | "It replayed every saved case with the old and the new skill." |
| 5 | **Test this rule** with the broad rule | "This one fixes cases too, but breaks others, so it is rejected." |
| 6 | **Approve** the good rule. As **Sam**, draft Vikram's email | "Same model, same agent. Only the skill file changed." |
| 7 | Tab 3 | "The skill is a small file. Each rule shows who caused it, and any version can be restored." |
| 8 | Inbox: draft Sara's hostel email | "Another department: same agent, different skill, tools and policy." |
| 9 | Tab 4: **Apply this policy**, then **Confirm and update the skill** | "The policy changed, so the system finds the rule that is now wrong and proposes an update." |
| 10 | Tab 6 | "Unseen emails, and four simulated weeks against an agent that never learns." |

## How it maps to reinforcement learning

| RL idea | Here |
|---|---|
| Policy being improved | The text of the skill, used by a frozen model |
| Reward | Edit cost in use; saved cases fixed or broken in testing |
| Action | One edit: CREATE, UPDATE, MERGE, PRUNE or NOOP |
| Rollback | A failed edit never goes live; the lead can restore any version |

An edit passes only if it fixes at least 3 saved cases and breaks none. A policy update must fix at least half of the answers it changed. A lead's tidy-up (MERGE or PRUNE) must break none.

## Code

| File | Job |
|---|---|
| `core/agent.py` | Privacy scrub, router, tools, context, draft, self-check |
| `core/engine.py` | Edit capture, consensus, editor, validator, approval, versions, policy change, health, simulation |
| `core/llm.py` | Model calls, retries and saved answers |
| `core/data.py` | Fictional data, policies and test emails |
| `run.py`, `web/index.html` | Local web app |
| `var/` | SQLite state and the live `SKILL.md` files |

Tests: `python -m unittest discover tests`. They use a small stand-in model, so they check the code and not a real model's quality.

## Limits

- A person sends every reply. The autonomy level is shown, but nothing is sent automatically.
- The Hostel Office has no saved test cases, so its skill cannot learn yet.
- Policy search uses keywords. "Rules used" is the agent's own report.
- Roles are not enforced: anyone can press the lead's buttons.
- 12 unseen emails show the effect. They are not statistical proof.
