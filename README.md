# SkillSmith

**The AI drafts. Your team corrects it. The skill gets better.**

SkillSmith is a workspace for **knowledge workers** (such as lawyers, analysts, and operations staff) where AI drafts client-ready documents from messy case files, team **skills** (how your team does the work), and firm **policies** (rules that must always hold).

Instead of retraining models or managing scattered chat threads, SkillSmith keeps context organized, **pushes back when information is missing**, cites every source, and turns repeated employee edits into approved, versioned team skills.

---

## How It Helps

- **Organized Context, Not Scattered Chats:** Keeps client notes/files, firm policies, and team playbooks (`SKILL.md`) structured per task and role.
- **Smart Pushbacks:** Detects missing facts before drafting and flags policy violations automatically—no silent guessing.
- **Traceable Drafts:** Links every paragraph to its source (Client File, Policy, Skill, or Feedback) and flags ungrounded numbers.
- **Zero-Friction Learning:** Employees never fill out rating forms. Normal draft edits become **personal preferences** immediately, and repeated fixes across team members become **team skill proposals** for lead approval.
- **Flexible Workflows:** Managers and workers can add, skip, or reorder task stages (e.g., *Review by the lead*) on the fly.

---

## How the Workflow & Learning Loop Work

```text
Notes & files ─▶ Ask the client (pushback) ─▶ Draft (with sources) ─▶ Policy checks ─▶ Feedback & edits ─▶ Send
```

1. **Triage & Pushbacks:** Upload meeting notes or files (`.txt`, `.md`, `.docx`). Code checks what required facts are missing before the AI drafts.
2. **Draft & Verify:** The AI drafts using only authorized context and cites sources per paragraph. Code checks deterministic policy rules and flags unsupported numbers.
3. **Fine-Tune & Learn:**
   - **Personal:** Editing a draft can update *your* personal skill version immediately.
   - **Team Consensus:** When multiple teammates accept the same kind of client change (or add the same workflow stage), SkillSmith proposes updating the shared team skill.
   - **Lead Approval:** Nothing changes for the whole team until the lead approves (with privacy leak checks and version history).

---

## Quick Start

**Requirements:** Python 3.10+ (standard library only — no extra packages or build step).

1. Create a `.env` file in the project root with your API key:
   - `GEMINI_API_KEY=your_key`, **or**
   - `GROQ_API_KEY=your_key` (if both are set, add `PROVIDER=groq` to use Groq).
   - *(Also supports `OPENROUTER_API_KEY` or `LLM_BASE_URL` + `LLM_API_KEY`.)*
2. Run the app:
   ```bash
   python run.py
   ```
   *(Or double-click `start.bat` on Windows.)*
3. Open your browser:
   - **`http://127.0.0.1:8765/`** — Product overview & measured results
   - **`http://127.0.0.1:8765/legal`** — **Knowledge / Legal Desk** (modular task stages, pushbacks, source citations, feedback rounds, lead review)
   - **`http://127.0.0.1:8765/app`** — **University Email Office** (real tool calls, 3-employee consensus, zero-regression replay testing, precedents, policy propagation)

---

## Architecture & Databases

```text
Browser UI (/ , /legal , /app)
       │  JSON over HTTP
   run.py (HTTP server + role permissions)
       ├──▶ core/desk.py + core/flow.py     ──▶ var/legal.db    (tasks, stages, docs, skills, policies, approvals)
       ├──▶ core/engine.py + core/agent.py  ──▶ var/state.db    (email runs, edits, overrides, proposals, cases)
       ├──▶ core/campus.py                  ──▶ var/campus.db   (fictional student records for tool calls)
       └──▶ core/llm.py                     ──▶ var/answers.db  (prompt-keyed LLM cache for offline replay)
```

- **Privacy Scrubbing:** Client/student names, IDs, emails, and phone numbers are masked (e.g. `[CLIENT]`, `[STUDENT]`) before any LLM call and restored only in the UI.
- **Role Permissions:** Lead-only actions (approving team skills, changing policies, resetting demos) are enforced on the server (`HTTP 403` for unauthorized roles).

---

## Project Structure & Tests

| Path | Purpose |
|---|---|
| `run.py` | Local server, API routes, and role-based access control |
| `web/` | Frontend pages (`landing.html`, `legal.html`, `index.html`) |
| `core/flow.py`, `core/desk.py` | Modular task stages, fact extraction, drafting, feedback, approvals |
| `core/agent.py`, `core/engine.py` | Tool-calling email agent, consensus, replay validator, precedents |
| `core/search.py`, `core/context.py` | Semantic/keyword search and context assembly |
| `core/llm.py` | OpenAI-compatible client (Gemini, Groq, OpenRouter) + SQLite cache |
| `docs/` | Architecture notes, UI research, legal MVP details, and [results.md](docs/results.md) |
| `tests/`, `evals/` | Automated unit tests and retrieval benchmarks |

Run all unit tests:
```bash
python -m unittest discover tests
```

> **Note:** All firms, clients, universities, emails, and policies in this repository are fictional, and the legal desk is for demonstration only (not legal advice).
