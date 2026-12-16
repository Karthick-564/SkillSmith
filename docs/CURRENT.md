# How SkillSmith works now

Checked against the code at commit `7c812d7` (`main`, same as GitHub, 32 tests pass) on 16 December 2026.

**Request flow.** Email → privacy scrub → router picks a skill → context assembler (access filter, search, limits) → agent tool loop → checks by code → employee edits and sends → edit captured → 3 employees agree → editor proposes one rule → replay on saved cases → lead approves → new skill version. Rare exceptions become precedents after a lead endorses them.

**Data**

| Where | What |
|---|---|
| `var/state.db`, one table `docs(name, json)` | `skills` (versions, rules), `policies`, `policy_rev`, `policy_history`, `pending_policy`, `cases`, `edits`, `overrides`, `proposals`, `traces`, `runs`, `sim`, `proof`, `exceptions` |
| `var/campus.db` | Fictional student records read by the tools. Rebuilt automatically when the fictional data changes |
| `var/answers.db` | Every model answer, keyed on the exact prompt. Any prompt change loses the saved answer |

**Screens.** Inbox, Learning and approval, Skill files, Precedents, Policy change, Health, Does it work? All are in one 152-line `web/index.html` with very long lines.

**Extension points.** Tools: `TOOLS` in `core/campus.py`. Context sources: `candidates()` in `core/context.py`. Departments and skills: `core/data.py`. Permissions: `allow()` and `view()` in `run.py`. State: new keys in `fresh()`; `migrate()` adds them without deleting anything.

**Limits found in the code**

| Limit | Effect |
|---|---|
| There is no login. The browser sends `who`, and the server trusts it | Roles are enforced, but only for the person you picked |
| `view()` sends every department's rules and health to everyone | A hostel employee receives the Exam Cell's rules. Edits, traces and emails are filtered correctly |
| A rule is flagged only while a policy change is pending | If the lead declines the update, the outdated rule stays live with no warning |
| An UPDATE replaces the rule's `why` and `by` | The names of the people who taught the rule disappear from the skill file |
| A new rule takes the highest current number plus one | After a deletion, an old ID can point to a different rule |
| Saved cases have no link to a policy clause | Affected cases are found by the model, not by a link |
| The agent never asks the employee anything | `ask_info` is a reply to the student |
| Nothing has an owner or a review date. There are no reply templates | Nothing shows who looks after an item |
| Only 2 departments and 2 tasks exist. The Hostel Office has no saved cases | An organisation view would look thin, and the hostel skill cannot learn |
