# Component specification

Plain HTML, CSS and ES modules, served by the existing Python server. No build step.

## 1. Files

```text
web/work.html      the page frame and the safety line
web/work/app.js    address, loading, sending actions, focus, messages
web/work/ui.js     small helpers: html`…` (escapes every value), icon, tag, card, table, dialog
web/work/steps.js  step list and the ten step views, in one table: {capture: …, extract: …}
web/work/doc.js    document, edit, marked changes, chat line, compare
web/work/org.js    "used" panel, Library, coverage, kinds of work
web/work/appr.js   Approvals
web/work/work.css  tokens and parts
```

One person owns each file. `html` escapes by default, so client text can never become page code. A value that is already HTML must come from another `html` call.

## 2. Components

| Component | Needs from the server | States | Cut line |
|---|---|---|---|
| **Frame** (menu, who, safety line, status) | `state.me, menu` | loading · ready · no connection | before |
| **CaseTable** | `state.cases[]`: title, kind, step, needed, due, waiting_for | empty ("Nothing is waiting for you") · late · list | before |
| **StepList** | `case.steps[]`: name, state, only_if, approval | done · now · later · only if · left out (why) · no longer valid | before |
| **StepView** (chosen by `does`) | `case.step` | now · older (read only) · not yours (who it waits for) · unknown block (plain view) | before |
| **FactsForm** | `case.needed[]`: key, ask, why, type, options, ask_who | needed · saving · wrong format · not known yet · sources disagree | before |
| **FactList** with source lines | `case.facts[]`, `documents[]` | suggested · confirmed · changed (shows the old value) | before |
| **Figures** | `case.computed[]`: label, value, format, limit, formula, inputs | met · not met · cannot be worked out (what is missing) | before |
| **Decision** | `step.sets, outcomes, shows`, next gate | open · reason missing · saved | before |
| **Document** | `case.doc.blocks[]` | draft · waiting for approval · approved · read only | before |
| **Clause** | text, rev, sources, origin, marks | plain · editing · changed · needs a look · breaks a rule · no source | before |
| **Change** | request item: before, after, asked_by, also_affects, breaks | open · accepted · refused · became a question · adds something new | before |
| **ChatLine** | action `ask` | ready · working · proposal · question back · AI not reachable | before |
| **Tag / SourceCard** | source: kind, title, words, owner, version, found_by | solid · dashed · just for me · item has changed since | before |
| **UsedPanel** | `case.used`: per drawer, used, given, not given | used · given, not used · none · not used in this step | before |
| **ApprovalView** | version, changes since, why_you, checks, review_points | waiting · approved · no longer valid · not allowed (is the author) | before |
| **SendCheck** | `requires` with valid or not, what changed | allowed · refused (why, what to do) · sent | before |
| **Coverage** | `library.coverage` | ok · needs a look · gap · not used here | before |
| **ItemView** | `item` | active · needs a look · just for me · waiting for approval | before |
| **EditNote** (one line after an edit) | `edit.means`, set by code or person | known · asks once · closed | after |
| **KnowledgeChange** | `change` result | proposal · clash · saved, undo · sent · refused | after |
| **RuleApproval** | `learn`: rule, evidence, result | collecting · trying · rejected (why) · waiting · live | after |
| **WorkMap** | `definitions` | list (before the cut line) · map (after) | both |
| **Search** | `state` and `library`, searched in the browser | empty · results by type · none | after |

## 3. What the server sends for a case

The page never works out rules. It draws what it gets. Shortened example:

```json
{"id": "K12", "rev": 31, "title": "Bluebird Bakery", "kind": "Supply contract", "waiting_for": "you", "due": null,
 "steps": [{"id": "partner", "name": "Partner review", "state": "no_longer_valid", "note": "version 2 only", "approval": true}],
 "step": {"id": "revise", "name": "Changes", "does": "revise", "mode": "draft", "may_act": true, "actions": ["edit", "ask", "accept", "refuse"]},
 "needed": [{"key": "delivery_place", "ask": "Where are the goods delivered? More than one place?", "why": "…", "type": "text"}],
 "doc": {"title": "Supply contract", "version": 3, "blocks": [
   {"id": "B3", "title": "Price and payment", "rev": 1, "text": "…within 30 days…",
    "sources": [{"kind": "policy", "id": "CP2", "v": 2, "found_by": "app"}],
    "change": {"id": "Q7.1", "asked_by": "The client", "text": "…within 45 days…", "also_affects": [], "breaks": []}}]},
 "used": {"policy": {"used": ["CP2"], "given": ["CP4"], "not_given": 0}}}
```

- `may_act` and `actions` decide which buttons exist. **The server checks again** at each action.
- `not_given` is a number only, so it never reveals the title of something a person may not read.
- The server turns file names into words (`The client`, `no longer valid` + note). The browser has no word list for workflows.

## 4. Endpoints

| Endpoint | Status | Used by |
|---|---|---|
| `GET /api/work/state?who=` | planned; add `menu`, `needed`, `waiting_for`, `due` | Frame, My work, Approvals |
| `GET /api/work/case?who=&id=` | planned; shape above | Case |
| `POST /api/work/act` | planned; chat about the document is `action: "ask"` and gives the same request object as a client's message | Case, Approvals |
| `POST /api/work/learn` | planned | RuleApproval |
| `GET /api/job` | exists | Waiting for the AI |
| `GET /api/work/definitions?who=` | **new**: files with labels, conditions as sentences | Kinds of work, new case |
| `GET /api/work/library?who=&kind=&workflow=` | **new**: items the person may read, coverage, what needs a look | Library, Search |
| `GET /api/work/item?who=&id=` | **new**: words, owner, versions, used in (others as a number) | ItemView, SourceCard |
| `POST /api/work/change` `{who, do: propose/confirm/discard/undo, id, scope, text}` | **new**, after the cut line | KnowledgeChange |
| `GET /work/<file>` | **new**: only the files of section 1 and the test page, from a fixed list | Page files |

**`change` in short:** *propose* saves nothing and returns before, after, affects, clashes and who decides. *Confirm* with `scope: mine` works at once. With `scope: team` it starts the tries and then waits for the lead. Changing a "must follow" rule: only its owner lead, otherwise 403. Every confirm carries the version the person saw; if it changed, 409.

**Coverage, worked out by code for any workflow**

```text
for each step (or document part) and each drawer:
  listed in "uses"?           no  -> "-"
  count matching, readable items  0 -> gap
  any past its date, or older than a rule it follows?  -> needs a look
for each step where the AI writes: no past cases -> gap
```

## 5. Who sees and who may

| Action | Worker | Lead | Approver | Server check |
|---|---|---|---|---|
| Edit the document, ask for a change | Own case | Own case | – | Owner of the case |
| Approve a document | Never their own | If the gate says so | If the gate says so | `gate.by`, `not_by`, version |
| Keep just for me | ✔ | ✔ | ✔ | Only own items |
| Send a change to the team | ✔ | ✔ | – | Team member |
| Approve a way of working; change a "must follow" rule | hidden | ✔ own team | hidden | Lead of that team, else 403 |
| See another person's case | hidden | If a member of it | If asked to approve | else 404 |

The app has no login yet. The person is chosen from a list, for the demo only, and the page says so.

## 6. When things go wrong

| Case | The person sees |
|---|---|
| AI not reachable | "The AI cannot be reached. Nothing was lost. You can write this part yourself." Edit stays open |
| AI works for more than 1 second | "Writing a first draft…" in that area only; the rest can be used |
| 409 | Their text is kept in the box, beside the new version |
| 403, 404 | One sentence. No hint whether the case exists |
| No connection | A line at the top, "Not saved", and a "Try again" button |
| JavaScript error in one view | That area shows the plain view; menu and other areas keep working |
