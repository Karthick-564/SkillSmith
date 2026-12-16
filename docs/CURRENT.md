# How SkillSmith works now

**Request flow.** Email → privacy scrub → router (picks one skill) → context assembler (access filter, then search, then limits) → agent tool loop → checks by code → an employee edits and sends → the edit is captured → three employees agree → the editor proposes one rule → replay on saved cases → the lead approves → new skill version.

**Data.** `var/state.db` holds one JSON document per topic: skills and versions, edits, personal overrides, proposals, saved cases, traces, policies and policy history. `var/campus.db` holds the student records that the tools query. `var/answers.db` holds every model answer, so a finished step repeats for free.

**Where to extend**

| To add | Change |
|---|---|
| A tool | A function and one line in `TOOLS` in `core/campus.py`, and its name in the skill's `tools` |
| A department | `POLICIES`, `OFFICES`, `SKILLS` and `PEOPLE` in `core/data.py`, plus saved cases so its skill can learn |
| A context source | `candidates()` in `core/context.py`. The access filter applies to it automatically |
| A permission | `allow()` in `run.py` |
