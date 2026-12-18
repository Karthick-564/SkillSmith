# Architecture

## 1. Picture

```text
 Browser: /work (new)        /legal, /app (old, unchanged)
      |  JSON
 run.py ---- who are you, may you do this? --------------------- [code]
      |
 +----v-------------------- core/work/ -------------------------------+
 | engine.py     opens a case, moves it from stage to stage   [code]  |
 |    | reads                                                         |
 |    +-- workflows/*.json     contract, yearly review, denial [data] |
 |    | asks                                                          |
 |    +-- facts.py      fact sheet, what is missing      [code + AI]  |
 |    +-- artifact.py   blocks, versions, change requests[code + AI]  |
 |    +-- checks.py     policy and document checks            [code]  |
 |    +-- knowledge.py  finds allowed items for a stage       [code]  |
 |    +-- gates.py      approvals, fingerprints              [HUMAN]  |
 |    +-- learn.py      edits -> rule -> test -> approval             |
 |                                        [AI proposes, code tests,   |
 |                                         HUMAN approves]            |
 |    +-- store.py      tables, events, import of old data    [code]  |
 +----+--------------------------------------------------------+------+
      |                                                        |
  var/work.db (new)                          core/llm.py -> var/answers.db
  legal.db, state.db, campus.db (read only)  recorded/answers.json (in git)
```

## 2. Modules

| Module | Job | Main functions | Reuses |
|---|---|---|---|
| `definition.py` | Load and check workflow files; work out conditions | `load()`, `problems(defn)`, `value(expr, facts)` | – |
| `engine.py` | The only place that moves a case | `open_case`, `act`, `advance`, `missing` | stage edits from `flow.py` |
| `facts.py` | Propose, confirm, change facts | `propose`, `confirm`, `needed` | `said_in`, `nums`, `docx_text`, `needed` |
| `artifact.py` | Draft, edit, change requests, compare | `draft`, `edit`, `request`, `choose`, `render` | `split`, `choose`, `rows`, `desk.diff` |
| `checks.py` | A list of check kinds, set up by data | `run(checks, artifact, facts)` | `CHECKS`, `known_numbers` |
| `knowledge.py` | Access, selection, order, limits | `may(person, item, action)`, `select(stage, case)` | `context.assemble`, `desk.can_read` |
| `gates.py` | Who must approve; is the approval still valid | `needed_approvals`, `decide`, `valid` | `decide_review` |
| `learn.py` | Edits, grouping, proposal, test, approval | `record`, `groups`, `propose`, `test`, `approve` | `engine.py` (old) |
| `store.py` | SQLite, events, import | `tx`, `event`, `import_old` | `World`, `Desk` |

Modules call down the list, never up. Only `engine.act` is called by the server. `core/engine.py` and the old pages are not changed, except for faults F1 and F2.

## 3. Stage blocks: what code knows how to do

| Block | What happens | Who does it | Loosest mode allowed |
|---|---|---|---|
| `capture` | Shows questions before; stores notes or files after | Person | human |
| `extract` | AI suggests facts with quotes; code checks; person confirms | Person + AI | assisted |
| `choose` | Lists allowed items with reasons; person picks | Person + AI | assisted |
| `compute` | Formulas from the file | Code | auto |
| `draft` | AI writes blocks; code fills in facts and checks | AI, then person | draft |
| `revise` | AI turns a message into change requests; person decides each | AI, then person | draft |
| `decide` | A person picks an outcome and gives a reason. Also used for a team's own steps | Person | human |
| `approve` | Named approvers read one exact version | Person | human |
| `deliver` | A person confirms that they sent, signed or paid. **The system sends nothing** | Person | human |
| `file` | Closes the case and keeps the record | Code | auto |

A workflow file may make a stage **stricter** (for example `draft` as `assisted`: AI gives an outline only), never looser. The engine refuses a file with an automatic `approve`.

## 4. How one step runs

```text
act(person, case, stage, action, data, rev)
 1 may(person, case, action)?                     no -> "not found"
 2 rev is the latest, and stage is the current one?  no -> "changed meanwhile"
 3 missing facts for this stage?                  yes -> "Needed from you"
 4 AI call, if the block has one      (outside the lock; result is a proposal)
 5 checks by code                     "block" level stops here
 6 save result + event in one transaction
 7 advance: first matching rule in "next"; run auto stages; stop at a person
```

- Steps 2 and 6 use `rev`, so two open browser tabs cannot overwrite each other.
- If the AI cannot be reached, nothing changes and the person can work by hand.
- `advance` stops after 20 automatic moves. The file check already refuses any loop without a person in it.

## 5. Where AI is used

| Use | Input | It can only return | Then |
|---|---|---|---|
| Suggest facts | Case files, names hidden | Label, value, quote, line | Code finds the quote; person confirms |
| Rank templates | Titles and tags, never other clients' text | An order with a reason | Person picks |
| Write blocks | Confirmed facts, selected knowledge | Text per block ID | Checks; person reads |
| Split a message into requests | The message, the current blocks | New text per block ID | Person accepts or refuses each |
| Guess what a correction means | Before, after, who asked | One of 7 kinds | Person can correct it; some kinds are set by code |
| Propose one rule | Grouped corrections | One small edit | Tested by code; lead approves |

AI never chooses the next stage, the approver, the access rights or the numbers.

## 6. Server

`GET /api/work/state?who=` · `GET /api/work/case?who=&id=` · `POST /api/work/act` with `{who, case, stage, action, data, rev}` · `POST /api/work/learn` · `GET /api/job`. Errors: 400 not possible, 403 not allowed, 404 not found or not yours, 409 changed meanwhile.
