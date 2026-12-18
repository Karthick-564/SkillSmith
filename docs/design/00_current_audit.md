# Audit of the current system

Checked on 18 December 2026 at commit `df71878` (`main`; the `legal-flow` branch has nothing that `main` lacks). All 91 tests pass. `docs/HANDOFF.md` does not exist.

## 1. Main finding: two half systems

The brief says the prototype is fixed to university email replies. That is true for `/app`. But `/legal` (`core/flow.py`) already has tasks with stages, and its work types are partly data. Each half has what the other lacks:

| | University email (`/app`, `engine.py`, `agent.py`) | Legal desk (`/legal`, `flow.py`, `desk.py`) |
|---|---|---|
| Stages that can change | No, one fixed path | **Yes**, per task and per work type |
| Missing facts, paragraph sources | No | **Yes** |
| Rounds of changes | No | **Yes** |
| Learns from the worker's own edits | **Yes**, 3 different people | No: manual edits are never used for team learning; only *client* changes are |
| A new rule is tested on saved cases | **Yes** | **No**: the lead approves an untested text |

**So the job is to join the two halves, not to start again.**

## 2. Faults to fix whatever design is chosen

I checked the first two by running the real functions on an in-memory copy.

| # | Fault | Where |
|---|---|---|
| F1 | **Sending ignores the checks.** A draft that broke two policies and had 9 facts missing was sent as final. The checklist only informs | `flow.send`, [flow.py:593](../../core/flow.py#L593) |
| F2 | **An approval survives later edits.** After the lead approved, the lawyer changed the rent and added "unlimited liability". The review still said "fine", and the draft was sent | `flow.decide_review`, [flow.py:565](../../core/flow.py#L565) |
| F3 | **Three clients asking for the same thing becomes a team suggestion.** Our research says that client changes are mostly deal facts or compromises | `flow.asking`, [flow.py:624](../../core/flow.py#L624) |
| F4 | **Saved answers are not in GitHub.** `var/` is ignored, so the offline demo works only on a computer where it was recorded | `.gitignore` |
| F5 | The browser says who you are, and the server believes it. There is no login | [run.py:46](../../run.py#L46), `desk.act` |
| F6 | A `.docx` is limited to 3 MB packed, but not after unpacking, so a small file could fill the memory | [flow.py:90](../../core/flow.py#L90) |
| F7 | Only names that someone listed are hidden from the AI. A name that nobody listed is sent | `desk.mask`, [desk.py:149](../../core/desk.py#L149) |

## 3. What is fixed in code

| Kind | Location | What is assumed | Must become |
|---|---|---|---|
| **Workflow** | `agent.handle`, `decide`, [agent.py:158](../../core/agent.py#L158) | Email → route → look up → reply | A workflow definition |
| | `flow_data.STAGE_TYPES`, [flow_data.py:8](../../core/flow_data.py#L8) | 8 stage kinds. They are a plain list: no branches, no conditions, no owner | Stage building blocks, with `next` and conditions |
| | `flow.stage_done`, `write`, `send` | Actions never look at the current stage; a stage is only ticked off | The engine allows an action only in the right stage |
| | `desk.prepare`, `desk.draft` | A second, older path: task → skill → draft → approve | Keep for old tasks, no new work |
| **Trigger** | `data.INBOX`; `flow.new_task` | A message, or a person who starts a task | Also a date, an event, or another case |
| **Departments, people** | `data.PEOPLE`, `OFFICES`, `SKILLS`; `desk_data.PEOPLE`, `TEAMS` | Two offices; two legal teams; two separate lists of people | One table of people, teams and roles |
| **Roles** | `run.allow`, [run.py:46](../../run.py#L46); `desk.leads`, [desk.py:112](../../core/desk.py#L112) | Employee, lead, admin. One lead decides | Named approvers with limits, order and independence |
| **Artifact** | `agent.SUBMIT`, [agent.py:50](../../core/agent.py#L50); `verify` | One reply, under 70 words, with one of 5 decisions | A document made of blocks |
| | `flow.write`, [flow.py:270](../../core/flow.py#L270) | A flat list of paragraphs. No block types, tables or fixed IDs: changes point at a paragraph's *position* | Blocks with permanent IDs and types |
| **Required facts** | `flow_data.LEASE_NEEDED`, [flow_data.py:26](../../core/flow_data.py#L26) | Good idea, already data. But all facts are text, all are always needed, none has a type or a condition | Typed facts, needed per stage, with conditions |
| **Policy checks** | `flow.CHECKS`, [flow.py:351](../../core/flow.py#L351) | Python functions tied to policy IDs P2, P7 and P8, which search for words such as "deposit" | A small set of check kinds, set up by data |
| **Topics** | `flow_data.TOPICS`, [flow_data.py:19](../../core/flow_data.py#L19) | Lease words only, used for every work type | The block types of each artifact |
| **Feedback** | `engine.capture`, [engine.py:129](../../core/engine.py#L129) | Draft against final, once, by the employee who sends | Block-level edits that record who asked and why |
| | `engine.WHY` | 4 reasons | The 7 kinds from the research |
| | `flow.WHO`, [flow.py:21](../../core/flow.py#L21) | Client, colleague, you, lead | Also other side, legal, committee, reviewer |
| **Learning rules** | `CONSENSUS = 3`, `MIN_FIXED = 3`, [engine.py:7](../../core/engine.py#L7) | Same for every kind of work | Settings per workflow, with a safe minimum |
| | `engine.lint`, [engine.py:219](../../core/engine.py#L219) | Rule starts with If or When, up to 65 words, 15 rules | Keep |
| | `engine.grade`, [engine.py:279](../../core/engine.py#L279) | Right = decision + one word + one lookup | A checklist for each saved case |
| | `engine.proof`, `exception_test`, `simulate` | Skill name `exam-cell-revaluation` is written in the code | Leave as they are; write a general version beside them |
| **Tools** | `campus.TOOLS`, `data.PINNED` | Student records | Tool list per workflow stage |
| **Prompts** | `agent.SYS`, `flow.EXTRACT`, `WRITE`, `SPLIT` | "student", "university office", "a lawyer" | Role and artifact names come from the definition |
| **Privacy** | `agent.scrub`, [agent.py:9](../../core/agent.py#L9) | Student IDs such as TU1234 | Patterns and private facts per workflow |
| **Demo data** | `data.py`, `desk_data.py`, `flow_data.py` | Written as Python | JSON files |
| **Pages** | `web/index.html`, `web/legal.html` | Words such as "Meeting notes" and "their lawyer" in the page; one page per department | One page that reads labels from the definition |
| **Files** | `flow.read_file`, [flow.py:100](../../core/flow.py#L100) | .txt, .md, .docx; tables in Word become plain text | Enough for now; figures are typed or pasted |

## 4. What is general and worth keeping

| Part | Where | Note |
|---|---|---|
| Edit capture and edit cost | `engine.edit_cost`, `capture` | Use per block |
| Privacy scrub and leak check | `desk.mask`, `unmask`, `leaks` | `leaks` also finds 8 words copied in a row |
| Agreement gate | `engine.groups` | Counts different *people*; add different *clients* |
| Editor that proposes one small edit; code applies it | `engine.ask_editor`, `apply_edit`, `lint` | Research supports small edits over rewriting |
| Test by replay, with changed results run again | `engine.validate` | Swap only the grading function |
| Approval with version check | `engine.approve`, `desk.decide` | Refuses if the skill changed since the test |
| Versions, history, contributors, rollback | `World.s["skills"]`, `desk.new_item` | |
| Policy change finds what it affects | `engine.policy_change`, `desk.outdated` | Join both |
| Precedents approved by a lead, with "applies only when" | `engine.endorse` | |
| Personal version of a skill | `desk.keep_mine`, `flow.own_steps` | |
| Facts accepted only if the line says so; "Needed from you" by code | `flow.said_in`, `needed` | The core of the new fact sheet |
| Sources per paragraph, honest labels, unknown numbers flagged | `flow.rows`, `known_numbers` | |
| Change requests shown before they are saved, with undo | `flow.split`, `choose`, `conflicts` | The core of the new revision request |
| Stages added by 3 tasks become a suggestion | `flow.stage_cards` | The *workflow* also learns |
| Health, simulation, proof | `engine.health`, `simulate`, `proof` | Keep the idea; the new version reads the definition |
| Saved-answer cache, locked by a prompt test | `llm.ask`, `tests/test_prompts.py` | Any changed prompt loses its answer, so **old prompts must stay frozen** |
| "Not found" and "not yours" look the same | `desk.Hidden` | |
