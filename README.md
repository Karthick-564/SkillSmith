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
   - **`http://127.0.0.1:8765/legal`** — **Legal Desk** (start here: assistant, tasks, storage, workflows and rules; the demo runs without a key, see below)
   - **`http://127.0.0.1:8765/work`** — **Workspace**, the first version, for other kinds of work
   - **`http://127.0.0.1:8765/app`** — **University Email Office** (real tool calls, 3-employee consensus, zero-regression replay testing, precedents, policy propagation)

---

## The Legal Desk (`/legal`)

The main app. The assistant is the first page and stays beside every other page.

| Page | What it shows |
|---|---|
| **Ask** | The assistant. It answers from the records you may open and shows which ones it used. It can also start work (read a client file, write a draft, change a paragraph), as a button that you press |
| **Tasks** | Each task with its steps: client file, questions, draft with sources, policies, feedback, review, send |
| **Storage** | Every record you may open, what it is tied to, who can open it, and a switch between *What you see* and *What the AI sees* (private names blacked out) |
| **Workflows** | The steps of each kind of work, laid out by who acts (you, AI, app, client, lead), with the running tasks on them. Leads and the admin change the steps here |
| **Rules** | Policies, the work they are tied to, and the skills step by step |
| **Review**, **Team** / **Firm** | What waits for the lead; who does what; every team for the admin |

**Try it (no key needed):**

1. Open `/legal` as Ira. Press *Sum up Bluebird Café in three sentences*, then **Start over**.
2. Press *Find the facts for Bluebird Café*, then the button under the answer.
3. Open the step **Draft** and press **Write the draft**. Point at a label beside a paragraph to see its source.
4. In the panel at the right ask *Make the repairs part shorter*. Press **Prepare this change**, then accept it.
5. Open **Storage**, choose Bluebird Café and switch to **What the AI sees**.
6. At **You are**, choose Nandini (team lead) or Asha (firm admin) to change steps, policies and skills. Asha sees every team's rules but opens no client folder.

**How the assistant works** (`core/assistant.py`): plain questions ("what is waiting", "who can open", "which policies apply") are answered by code. Other questions go to the AI with private names replaced by labels. The AI can only propose one of six actions, and nothing changes until a person presses the button. Without the AI it searches the records. `core/storage.py` builds the storage page from the same access rules.

**What the AI may look at** (three choices above every question): *This task* sends only that client folder with its skill and policies, never another client. *Only my work* sends only your own tasks, documents, notes and versions of a skill. *All I may open* sends the records closest to the question, from what you may open. The server enforces it, and every answer shows how many records were included and how many were left out.

The private names are the ones written in each client folder. A name that is not listed there is not hidden, so check *What the AI sees* first. There is no sign-in yet: *You are* is a demo switch, not security. The app never sends anything to a client itself.

**Fonts:** Schibsted Grotesk, served from `web/legal/fonts/`, and STIX Two Text, both under the SIL Open Font License.

---

## The Workspace, first version (`/work`)

One engine and one page run every kind of work. A kind of work is a JSON file in `workflows/`: its steps, facts, document parts, checks and who approves. The page draws each of the ten step kinds, so a new kind of work needs a new file and no new page code.

Three are included: **a supply contract** (law firm), **a yearly loan review** (bank) and **a coverage doubt** (insurance). The people, firms and figures are fictional, and nothing on the page is legal or financial advice.

**Try it (5 minutes, no key needed):**

1. Open `/work`. You are Ira, a lawyer. Open *Bluebird Bakery*, press **Fill in the demo notes**, then **Save the notes**, confirm the private names, and **Go on**.
2. Press **Find the facts** and answer **Yes** to each. Set the side to *buyer* and the place to *Kochi, Main Street 4*. **Go on**, **Start from this**, **Write a first draft**.
3. Point at a tag beside a part to see which rule, guide, wording or past case it used. A solid line was set by the app; a dashed line is the AI's own claim.
4. Set the warranty to 24 months and press **Draft is ready**. At **You are**, choose Nandini and approve it under **Approvals**.
5. Back as Ira, edit any part: "You cannot send this yet", because the approval was for another text. Press **Go back to version 1** and then **I have done it**.
6. Press **Fill in the demo message**, **Client wants changes**, then **Mark what should change**. Accept or refuse each marked change.
7. Work as Omar (bank) and open *Hillcrest Foods*. It is the same page with different work; Grace approves it.
8. At **You are**, choose Asha, the firm admin. **The firm** shows what every team has written down, what is missing and what changed. Press **Add to the library**, write a rule, and press **See the effect**: the steps and open cases that get it, and whether saved past cases still pass. Then publish it.

**Who may change the Library (policies, ways of working, wording, examples):**

| Person | May do |
|---|---|
| Firm admin (Asha) | See, add, change and retire items of every team, or write one for the whole firm |
| Team lead (Nandini, Lena, Viktor) | The same for their own team; hand a case to somebody else |
| Everybody else | Suggest a change; the lead or the admin decides |

Nothing goes live before its effect was shown. Every version is kept and an earlier one can be brought back. The admin does not see client files, or ways of working that people keep for themselves.

What the AI does there: finds facts in a text, writes parts, and turns a message into suggested changes. It never decides, approves, chooses a side or does sums.

**Without a key**, the sample texts use answers recorded from Gemini (`recorded/answers.json`). Your own text needs a key.

**Not built yet:** learning from corrections inside `/work` (it runs in `/app`), changing the steps of a kind of work from the page (edit its file in `workflows/`), and sign-in. *You are* is a demo switch, not security: run it only on your own computer.

**Tests:** `python -m unittest tests.test_work`, and open `/work/test.html` while the app runs.

**Fonts:** Archivo and STIX Two Text, served from `web/work/fonts/` under the SIL Open Font License (texts in the same folder).

---

## Architecture & Databases

```text
Browser UI (/ , /work , /legal , /app)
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
| `web/` | Frontend pages (`landing.html`, `legal.html` with `legal/`, `work.html` with `work/`, `index.html`) |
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
