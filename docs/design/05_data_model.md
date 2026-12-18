# Data model

One idea holds it together: **the workflow file says what should happen; the case stores what did happen.**

## 1. Workflow definition (data)

```text
workflow: id, version, title, team, trigger, facts[], artifacts[], stages[],
          on_revision{who asked -> stage}, exits[], protected[]
```

| Part | Fields |
|---|---|
| `trigger` | `type`: `person`, `date` (with the fact that holds the date) or `case` (started inside another) |
| `facts[]` | `key, label, type, ask, why, ask_who, private, when`. Types: text, number, money, date, yesno, choice |
| `artifacts[]` | `id, title, reader, blocks[]`. A block: `type, title, when, risk` |
| `stages[]` | `id, name, kind, mode, does, who`, then what the block needs (below) |
| `on_revision` | Where a change goes, by who asked: `{"client": "revise"}` |
| `exits[]` | Leave the normal path from any stage: `name, who, starts` |
| `protected[]` | Block types or facts where learning needs a second approver |

**Stage fields**

| Field | Meaning |
|---|---|
| `kind` | Word from the shared vocabulary (intake, triage, converse …). For display and statistics only |
| `mode` | `human`, `assisted`, `draft`, `auto` |
| `does` | One of the ten blocks in `04_architecture.md` |
| `needs` | Facts that must be confirmed before the stage can run |
| `wants` | Facts that would help. Missing ones appear as "[to be confirmed]" |
| `uses` | Knowledge it may read: `{"kind": "clause", "tags": ["supply"]}` |
| `artifact` | What it writes, checks, approves or sends |
| `sets` | Facts that the person fills in here |
| `compute` | `{"fact": formula}` |
| `checks` | `{"check", "args", "level": "block" or "warn", "policy"}` |
| `gate` | `by` (list of rules), `not_by` |
| `requires` | Approval stages that must be valid before sending |
| `next` | A stage, or rules: first match wins, the last has no `when` |
| `outcomes` | For a person's choice: each button and its `next` |
| `locked` | Cannot be skipped in a single case |

**Conditions and formulas** are small JSON lists. Text is a fact name; fixed text is `{"is": "breach"}`.

```json
{"any": [{"gt": ["loan_amount", 50000000]}, {"eq": ["breach", {"is": "yes"}]}]}
```

Operators: `all any not eq ne gt ge lt le known add sub mul div`. A missing fact makes a condition *unknown*, and the engine asks for the fact. It never counts as "no".

**The file is refused if:** a stage name in `next` does not exist; a stage cannot be reached; the end cannot be reached; a mode is looser than the block allows; a loop has no person in it; a `deliver` stage with a document has no `requires`; a fact, artifact or approval name is unknown.

**Running cases keep the version they started with.** A new version applies to new cases.

Two full files and a third short one are in [06_workflows_configured.md](06_workflows_configured.md).

## 2. Fact sheet and missing facts

```json
{"key": "delivery_date", "value": "2027-03-01", "state": "confirmed",
 "sources": [{"doc": "Meeting notes", "line": 4, "quote": "Deliveries start on 1 March 2027"}],
 "by": "ira", "at": "2026-12-18 10:20", "replaces": null}
```

| State | Meaning | Counts as known? |
|---|---|---|
| `proposed` | AI found it, and code found the quote | No |
| `confirmed` | A person agreed, or typed it | **Yes** |
| `disputed` | Two sources say different things | No: ask |
| `not_known` | Asked, no answer yet | No |
| `not_needed` | Does not apply, with a reason | Yes |

```text
missing(stage) = facts in stage.needs
                 whose own "when" is true
                 and whose state is not confirmed or not_needed
```

This list **is** the "Needed from you" panel. The same list, for the stages ahead, becomes the **question list before a meeting**. A changed fact gets a new row; the old one stays.

## 3. Artifact and blocks

```json
{"block": "B4", "type": "delivery", "title": "Delivery", "rev": 2,
 "template": "The Seller delivers the goods from {delivery_date}.",
 "text": "The Seller delivers the goods from 1 March 2027.",
 "facts": ["delivery_date"],
 "sources": [{"item": "CL3", "v": 2}, {"fact": "delivery_date"}],
 "origin": {"kind": "request", "id": "Q7.1", "asked_by": "client"}}
```

- Code fills `{delivery_date}`. **One date changes, and every block that uses it changes**, as a visible change request.
- If a person types over a block, `template` becomes empty. The block is then *marked* when a fact changes, not rewritten.
- A block may be a table made by `compute` (finance). AI cannot write in it.
- A version is a list of block revisions. Its **fingerprint** = SHA-256 of all block texts, the facts they use and the facts the gate looks at. With no document, it covers all confirmed facts. So a later fact that is not in the document, such as who signs, does not cancel an approval; a new price does.

## 4. Revision request

```json
{"id": "Q7", "case": "K12", "artifact": "contract", "base_version": 3,
 "asked_by": "client", "received": "Could we pay after 45 days? And there is a second warehouse.",
 "items": [
   {"id": "Q7.1", "block": "B5", "asks": "Pay after 45 days",
    "facts": {"payment_days": 45}, "new_text": "The Buyer pays within {payment_days} days of the invoice.",
    "also_affects": ["B9"], "breaks": [], "decision": null, "why": ""},
   {"id": "Q7.2", "block": null, "asks": "Second warehouse",
    "opens_question": "delivery_place", "decision": null, "why": ""}]}
```

- `also_affects` is found by code (same fact, or a reference to the block), plus AI hints marked as hints.
- `breaks` is found by checks. Such a change needs a recorded **exception** or different words.
- A request with no clear answer opens a question instead of a guess.
- Accepting a change cancels earlier approvals.

## 5. Knowledge items

```json
{"id": "CL7", "kind": "clause", "title": "Liability cap", "team": "commercial", "scope": "team",
 "owner": "nandini", "review_by": "2027-06-30", "tags": ["supply", "liability"],
 "body": {"block": "liability",
   "preferred": "Each party's liability is limited to {liability_cap}.",
   "fallbacks": [{"text": "…limited to twice the yearly price.", "when": "The other side refuses the first text", "needs": "lead"}],
   "never": "Unlimited liability"}}
```

| Kind | Body | Who may change it |
|---|---|---|
| `policy` | Text, dates, `checks` | Owner lead |
| `skill` | `applies_to`, rules | Learning loop + lead |
| `clause` | Preferred, fallbacks, never | Owner lead |
| `template` | Block list, default clauses | Owner lead |
| `precedent` | Text without client data, `applies_when`, side, date | Lead endorses |
| `tool` | Name, allowed inputs | Code |
| `clock` | Days, start, place, source | Owner lead |

**How they are organised:** `team` and `scope` decide who may read; `tags` and `applies_to` decide where they are used; a stage's `uses` decides when. Order when they disagree: policy → this case → team skill → personal → clause or template → precedent.

**A policy exception** is a row with the policy, the block or fact, the reason, the approver and the document fingerprint.

## 6. Skills, edits and saved cases

```json
{"id": "S11", "kind": "skill", "title": "How we write supply contracts",
 "applies_to": {"workflow": "supply_contract", "stage": "draft", "artifact": "contract"},
 "rules": [{"id": "R4", "block": "delivery",
   "when": "If we act for the buyer", "do": "say that a late delivery gives the Buyer a fixed price cut",
   "why": "3 lawyers made this change for 3 clients", "evidence": ["E21", "E25", "E30"], "not_when": "The buyer collects the goods"}]}
```

```json
{"id": "E21", "case": "K12", "workflow": ["supply_contract", 1], "stage": "draft", "block_type": "delivery",
 "before": "…", "after": "…", "cost": 0.31, "by": "ira", "asked_by": "self",
 "means": "team_rule", "means_set_by": "person", "reason": "We always add this for buyers",
 "facts": {"our_side": "buyer"}, "used": [{"item": "S11", "v": 3}]}
```

```json
{"id": "T5", "workflow": "supply_contract", "stage": "draft", "set": "open", "from": "E21",
 "facts": {"our_side": "buyer", "goods": "oven", "delivery_date": "2027-03-01"},
 "checklist": [{"check": "block_says", "args": {"block": "delivery", "all_of": ["price", "late"]}},
               {"check": "no_unknown_numbers"}],
 "good_text": {"delivery": "…"}}
```

`facts` in an edit holds only facts that are not `private`. `set` is `open` (used to accept rules) or `sealed` (used only for the final comparison).

## 7. Tables (`var/work.db`)

```sql
create table if not exists meta(key text primary key, value text);
create table if not exists people(id text primary key, name text, team text);
create table if not exists roles(person text, team text, role text, primary key(person, team, role));
create table if not exists definitions(id text, version int, body text, status text, approved_by text, primary key(id, version));
create table if not exists cases(id text primary key, workflow text, version int, title text, owner text, team text,
  stage text, state text, parent text, due text, rev int default 0, extra text default '{}');
create table if not exists members(case_id text, person text, role text, primary key(case_id, person));
create table if not exists walls(case_id text, person text, reason text, by text, at text, primary key(case_id, person));
create table if not exists stage_runs(id integer primary key, case_id text, stage text, state text, outcome text, reason text, by text, started text, ended text);
create table if not exists documents(id text primary key, case_id text, name text, text text, from_whom text, at text);
create table if not exists facts(id integer primary key, case_id text, key text, value text, state text, sources text, by text, at text, replaces int);
create table if not exists blocks(case_id text, artifact text, block text, rev int, type text, body text, by text, at text, primary key(case_id, artifact, block, rev));
create table if not exists versions(case_id text, artifact text, version int, blocks text, fingerprint text, at text, primary key(case_id, artifact, version));
create table if not exists requests(id text primary key, case_id text, artifact text, asked_by text, body text, at text);
create table if not exists approvals(id integer primary key, case_id text, stage text, artifact text, fingerprint text, person text, role text, outcome text, note text, at text);
create table if not exists exceptions(id integer primary key, case_id text, policy text, reason text, approved_by text, fingerprint text, at text);
create table if not exists knowledge(id text, v int, kind text, title text, team text, scope text, owner text, status text, review_by text, tags text, body text, at text, primary key(id, v));
create table if not exists edits(id text primary key, case_id text, body text, means text, asked_by text, done int default 0);
create table if not exists proposals(id text primary key, item text, base_v int, body text, result text, status text, by text, at text);
create table if not exists test_cases(id text primary key, workflow text, stage text, in_set text, body text, source text);
create table if not exists events(id integer primary key, case_id text, at text, person text, what text, detail text);
create table if not exists imported(source text, kind text, old_id text, new_id text, primary key(source, kind, old_id));
```

`facts`, `blocks`, `versions`, `approvals`, `knowledge` and `events` are only added to, never overwritten.

## 8. Migration

| Old | New |
|---|---|
| `legal.db` `items` | `knowledge`; `history` becomes earlier versions |
| `legal.db` `clients` (tasks) | `cases`, `documents`, `facts`, `blocks`, `requests`. Paragraph 1, 2, 3 become B1, B2, B3 |
| `legal.db` `worktypes` | `definitions`, version 1, as a straight path. Needs a small converter |
| `state.db` skills, policies, cases, edits | `knowledge`, `test_cases`, `edits`; marked `email`. Read only in the first version |
| `desk_data.PEOPLE`, `data.PEOPLE` | `people`, `roles` |

1. Open old files **read only** (`file:…?mode=ro`). They are never written, moved or deleted.
2. Everything in one transaction: all or nothing.
3. `imported` records each old ID. A second run skips what is there, so it changes nothing.
4. New IDs start after the highest old one.
5. Old approvals come in as history. They **do not count** as valid approvals, because they were not tied to a version.
6. Schema changes are numbered steps in `meta`. Each only adds tables or columns.
7. "Reset demo" deletes only cases marked `demo`, and only in `work.db`.

**Test:** run the import twice; compare row counts and a checksum of the old files before and after.
