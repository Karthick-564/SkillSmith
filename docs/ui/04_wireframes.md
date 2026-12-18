# Wireframes

All names and numbers are invented. The text in `code font` under each picture says where each element comes from. Table and field names are those of `docs/design/05_data_model.md`.

**Signs used here:** `v` done, `>` now, `o` later, `?` only sometimes, `(P)` needs an approval, `[-cut-] {+added+}` a marked change, `!` needs a look, `[####]` how much of a drawer is used. On the real screen these are drawn icons with words ([design system](05_design_system.md)).

## 1. My work

```text
+------------------------------------------------------------------------------------------------------------------+
| SkillSmith   [My work]  Library  Kinds of work                           Search Ctrl+K    Omar, credit analyst v |
+------------------------------------------------------------------------------------------------------------------+
| Fictional data. Not legal or financial advice. A person must check every document.                               |
+------------------------------------------------------------------------------------------------------------------+
| My work                                                                  [+ Start something new]                 |
|                                                                                                                  |
| WAITING FOR YOU (3)                                   sorted by date                                             |
|   Case                        Kind of work           Step now                      Needed   Due                  |
|   Hillcrest Foods             Yearly loan review     Keep or change the rating     -        ! 2 days late        |
|   Old Quay Printing           Yearly loan review     Read the figures              3 facts  in 4 days            |
|   Lakeside Tools              Yearly loan review     Wait for the new figures      -        in 12 days           |
|                                                                                                                  |
| WAITING FOR SOMEONE ELSE (1)                                                                                     |
|   Marlow Textiles             Yearly loan review     Approval: Grace, 1 day        -        in 9 days            |
|                                                                                                                  |
| FINISHED THIS MONTH (4)  > show                                                                                  |
+------------------------------------------------------------------------------------------------------------------+
```

Narrow (phone):

```text
+--------------------------------------------+
| SkillSmith                      Omar  [=]  |
| Fictional data. Not advice.  [more]        |
+--------------------------------------------+
| Waiting for you (3)  |  Others (1)         |
|                                            |
| Hillcrest Foods          ! 2 days late     |
| Yearly loan review                         |
| Now: Keep or change the rating             |
| ------------------------------------------ |
| Old Quay Printing            in 4 days     |
| Yearly loan review                         |
| Now: Read the figures - 3 facts needed     |
+--------------------------------------------+
| [My work]   [Library]   [Kinds of work]    |
+--------------------------------------------+
```

| Element | From |
|---|---|
| Case, kind of work | `cases.title`, `definitions.title` |
| Step now | `cases.stage` → `stages[].name` |
| Needed | count of `missing(stage)` |
| Due | `cases.due`, set by `trigger.date` or a `clock` |
| Waiting for | `stage_runs` and the stage's `gate` |
| Start something new | Kinds of work whose `trigger.type` is `person`. Loan reviews start by date, so they are not offered |

## 2. Case: facts and gaps (block `extract`)

```text
+------------------------------------------------------------------------------------------------------------------+
| My work > Supply contract > Bluebird Bakery                                    Waiting for: you    Ira, lawyer v |
+------------------------+------------------------------------------------------+----------------------------------+
| STEPS                  | Facts and gaps                                       | YOUR NOTES                       |
| v Screening call       |                                                      |                                  |
| v Client meeting       | NEEDED FROM YOU (2)     you can go on when done      |  1  Met Maya, 12 Dec             |
| > Facts and gaps   NOW |  Where are the goods delivered? More than one        |  2  Wants two bread ovens        |
| o Choose a start       |  place?                                              |  3  Pay 30 days after invoice    |
| o First draft          |  Why: clients often mention a second place late.     | >4  Delivery from 1 March 2027   |
| o Partner review   (P) |  [                                ] [Save]           |  5  Did not talk about warranty  |
| o Send to client       |  ( ) Not known yet - keep it on the list             |                                  |
|   ... 5 more           |                                                      | Line 4 is marked because you     |
|                        |  How many months of warranty?                        | chose 'First delivery'.          |
| Comes back here if the |  Why: only if we act for the buyer.                  |                                  |
| client wants changes   |  [     ] months                     [Save]           | [+ Add notes or a file]          |
|                        |                                                      |                                  |
| [Another meeting]      | FOUND IN YOUR NOTES (6)     please confirm           |                                  |
|                        |  First delivery   1 March 2027      [Yes] [Fix]      |                                  |
|                        |  Days to pay      30                [Yes] [Fix]      |                                  |
+------------------------+------------------------------------------------------+----------------------------------+
```

| Element | From |
|---|---|
| Steps | `stages[]` + `stage_runs`. (P) = `does: approve`. The sentence about coming back = `on_revision` |
| Needed from you | `missing()` for this and the next steps, with `ask`, `why`, `when`, `type` |
| Found in your notes | `facts` with state `proposed`, from `sources[].line` |
| Your notes | `documents.text`, with line numbers |
| Another meeting | `exits[]` |

"Not known yet" sets the state `not_known`: the fact stays on the list, and a step that only *wants* it can go on with "[to be confirmed]".

## 3. Case: the document (blocks `draft` and `revise`)

The client has answered, and the first approval is no longer enough.

```text
+------------------------------------------------------------------------------------------------------------------+
| My work > Supply contract > Bluebird Bakery                Version 3, draft    Waiting for: you    Ira, lawyer v |
+------------------------+------------------------------------------------------+----------------------------------+
| STEPS                  | Supply contract       [Show changes|Clean] [History] | USED FOR THIS DOCUMENT           |
| v Screening call       |                                                      | Must follow    [###-] 3 of 4     |
| v Client meeting       | 4 Delivery                                  [Edit]   | How we do it   [##--] 2 of 4     |
| v Facts and gaps       | The Seller delivers the goods from 1 March 2027.     | Ready wording  [####] 5 of 5     |
| v Choose a start       | A late delivery lowers the price by 1% a week.       | Past examples  [#---] 1 of 4     |
| v First draft          | (Fact: First delivery) (How we do it: Late...)       | Case facts     [###-] 9 of 11    |
| ! Partner review  (P)  |                                                      | Just for me    [----] none       |
|    version 2 only      | 5 Price and payment                         [Edit]   |                                  |
| v Send to client       | The Buyer pays within [-30-] {+45+} days of the      | MUST FOLLOW    | HOW WE DO IT    |
| v Client's answer      | invoice.                                             | Pay >= 14 days | Late delivery   |
| > Changes         NOW  | (Must follow: Pay at least 14 days)                  |  in clause 5   |  in clause 4    |
|                        | Asked by: the client      [Accept] [Refuse]          | Cap always set |  ^ follows 'Pay |
| Next:                  |                                                      |  in clause 6   |  >= 14 days'    |
| o Partner review  (P)  | 6 Liability                                 [Edit]   |                                  |
|    for version 3       | Each party's liability is limited to Rs 900,000.     | > Given, but not used (8)        |
|   ... 3 more           | (Ready wording: Liability cap)                       | > Not given (4)                  |
+------------------------------------------------------------------------------------------------------------------+
| Ask for a change to this document, or ask where something comes from                                             |
| [ make the delivery clause shorter                                                               ] [Suggest it]  |
| The change will be marked in the document. Nothing changes until you accept it.                                  |
+------------------------------------------------------------------------------------------------------------------+
```

Narrow:

```text
+--------------------------------------------+
| < Bluebird Bakery              Version 3   |
| Now: Changes                   [All steps] |
+--------------------------------------------+
| [Document] [Used: 6 kinds] [Facts]         |
|                                            |
| 4 Delivery                         [Edit]  |
| The Seller delivers the goods from         |
| 1 March 2027. A late delivery lowers the   |
| price by 1% a week.                        |
| (Fact) (How we do it)   tap to see words   |
|                                            |
| 5 Price and payment                [Edit]  |
| The Buyer pays within [-30-] {+45+} days   |
| of the invoice.                            |
| Asked by: the client                       |
| [Accept]  [Refuse]                         |
+--------------------------------------------+
| [ Ask for a change...            ] [Go]    |
+--------------------------------------------+
```

| Element | From |
|---|---|
| Clauses | `artifacts[].blocks[]`, text from the latest `blocks` row |
| Edit | Always there. Typing is saved as an `edit` by the person |
| Marked change, Accept, Refuse | `requests.items[]`; "Asked by" = `asked_by` |
| Tags under a clause | `blocks.sources`. **Only tags that exist are shown**, never empty rows |
| Drawers on the right | Items that `select(stage, case)` gave, against those used by at least one clause |
| Two lanes | Items of kind `policy` and `skill`; the link is the rule's reference to the policy |
| Chat line | The same action as a client's message, with `asked_by: owner` |

**Hover or focus on a tag** shows the exact words, the owner, the version and one sentence: "Put in by the app" (solid outline) or "The AI says it used this. The app did not find the words" (dashed outline). **Choosing a tag** marks the card on the right *and* all clauses that use it.

```text
+--------------------------------------------------------+---------------------------------------------------------+
| MUST FOLLOW                 Put in by the app (solid)  | HOW WE DO IT          Only the AI says so (dashed)      |
| Pay at least 14 days, version 2                        | Payment wording, version 1                              |
| 'Every supply contract gives at least 14 days to pay.' | 'Say from which day the payment time runs.'             |
| Owner: Nandini        [Open in Library]                | The app did not find these words in the clause.         |
+--------------------------------------------------------+---------------------------------------------------------+
```

**A clause with no source** says: "Nothing in the library or the file supports this. Please check it."

### Right after an edit

```text
+------------------------------------------------------------------------------------------------------------------+
| Saved. Kept for this client only, because the client asked for it.                                      [Change] |
+------------------------------------------------------------------------------------------------------------------+
```

```text
+------------------------------------------------------------------------------------------------------------------+
| Saved. Is this how you usually do it?   (o) Only this time   ( ) My way   ( ) Our team's way          [Close]    |
+------------------------------------------------------------------------------------------------------------------+
```

The first line appears when code knows the answer (a client asked; only a fact changed). The second appears only for the worker's own edit. Doing nothing means "Only this time".

### A request in chat that changes shared knowledge

```text
+------------------------------------------------------------------------------------------------------------------+
| You asked: 'We should always offer a fixed price cut for late delivery'                                          |
| This changes HOW WE DO IT, not only this document.                                                               |
|                                                                                                                  |
| Delivery     [-Say what happens if delivery is late.-]                                                           |
|              {+Say that a late delivery gives the Buyer a fixed price cut.+}                                     |
|                                                                                                                  |
| WHAT THIS AFFECTS     This document: no change. New supply contracts: yes. 2 open cases: keep the old way.       |
| DOES IT CLASH?        No 'must follow' rule speaks about this. Ready wording 'Late delivery' already fits.       |
|                                                                                                                  |
| [Only in this document]   [Just for me]   [Send to Nandini, after a try on past cases]   [Forget it]             |
+------------------------------------------------------------------------------------------------------------------+
```

Nothing is saved before a button is chosen. "Just for me" works at once and can be undone. "Send to" starts the usual try on past cases, then waits for the lead. Only a lead sees "Change the rule for everyone", and the server checks this too. From `change` (new, see [06](06_component_spec.md)). *Comes after the cut line.*

### Sending is refused

```text
+------------------------------------------------------------------------------------------------------------------+
| Send to the client                                                                   YOU CANNOT SEND THIS YET    |
|                                                                                                                  |
| The partner approved version 2. This is version 3.                                                               |
| Changed since then:  5 Price and payment: within [-30-] {+45+} days        (asked by the client)                 |
|                                                                                                                  |
| [Ask Nandini to approve version 3]        [Go back to version 2]                                                 |
+------------------------------------------------------------------------------------------------------------------+
```

From `approvals.fingerprint` against the latest `versions.fingerprint`, and `requires` of the step.

## 4. Case: a step for people only (block `capture`)

```text
+------------------------------------------------------------------------------------------------------------------+
| My work > Supply contract > Bluebird Bakery                                    Waiting for: you    Ira, lawyer v |
+------------------------+-----------------------------------------------------------------------------------------+
| STEPS                  | Client meeting                                   THE APP TAKES NO PART IN THIS STEP     |
| v Screening call       |                                                                                         |
| > Client meeting   NOW | BEFORE: questions still open (7)                                    [Print] [Copy]      |
| o Facts and gaps       |  [ ] Is our client the buyer or the seller?      It decides who carries each risk       |
| o Choose a start       |  [ ] When does delivery start?                   Used in several clauses                |
|   ... 7 more           |  [ ] Where are the goods delivered?              Clients often mention a second one     |
|                        |      ... 4 more                                                                         |
|                        |                                                                                         |
|                        | AFTER: what did you learn?                                                              |
|                        |  [ Paste or type your notes                                                          ]  |
|                        |  [                                                                                   ]  |
|                        |  [+ Add a file (.txt .md .docx)]    When: [12 Dec 2026]    With: [Maya Chen          ]  |
|                        |                                                                                         |
|                        |  Names to hide from the AI: Bluebird Bakery, Maya Chen   [+ add]                        |
|                        |  We also saw: 'Orchard Mills'. Hide it?  [Yes] [No, it is not private]                  |
|                        |                                                                                         |
|                        |                                           [Save and look for facts]                     |
+------------------------+-----------------------------------------------------------------------------------------+
```

Narrow (a claims adjuster uses this at a house):

```text
+--------------------------------------------+
| < Bluebird Bakery                          |
| Now: Client meeting            [All steps] |
| THE APP TAKES NO PART IN THIS STEP         |
+--------------------------------------------+
| [Before: 7 questions] [After: notes]       |
|                                            |
| [ ] Are we for the buyer or the seller?    |
|     It decides who carries each risk       |
| [ ] When does delivery start?              |
|     Used in several clauses                |
|     ... 5 more                             |
+--------------------------------------------+
| [Add notes]                                |
+--------------------------------------------+
```

| Element | From |
|---|---|
| "The app takes no part in this step" | `mode: human` |
| Questions | All facts that later steps need and nobody confirmed: `ask` and `why` |
| Notes, when, with whom | `documents`, `from_whom`, `at` |
| Names to hide | `facts` with `private: true`, plus words in capitals that the app does not know |

There is **no** record button, no "join the call", and no AI suggestion during the step.

## 5. Case: a decision with numbers (blocks `compute` and `decide`)

```text
+------------------------------------------------------------------------------------------------------------------+
| My work > Yearly loan review > Hillcrest Foods              ! 2 days late    Waiting for: you    Omar, analyst v |
+-------------------------------+--------------------------------------------------+-------------------------------+
| STEPS                         | Keep or change the rating                        | USED FOR THIS STEP            |
| v Wait for the new figures    |                                                  | Live figures  [####] 4 of 4   |
| v Read the figures            | WHAT THE FIGURES SAY      worked out by the app  | Case facts    [####] 8 of 8   |
| v Test the covenants  (auto)  |  Debt / earnings     4.2   limit 3.5   ! NOT MET | Must follow   not used here   |
| > Keep or change...  NOW      |    84,000,000 / 20,000,000      [where from?]    | How we do it  not used here   |
| ? Write the review note       |  Accounts late       21 days                     |                               |
|     only if something changed |  Debt since last year  +40%                      | WHO DECIDES NEXT              |
| o Approval                    |                                                  | Grace, credit approver        |
| ? Independent review          | ASK THE OWNER                                    |  because: limit not met       |
|     only after a breach       |  Debt rose by 40%. Why?        not answered yet  | then: an independent reviewer |
|   ... 5 more                  |                                                  |                               |
|                               | YOUR DECISION        rating now: 4               |                               |
| [Move to the problem          |  Rating [6]    Why? [                         ]  |                               |
|   loan team]                  |  The app does not suggest a rating.              |                               |
|                               |                           [Save my proposal]     |                               |
+-------------------------------+--------------------------------------------------+-------------------------------+
```

Narrow: the same order in one column: figures, questions, decision. Steps and "used" open from buttons at the top, as in section 3.

| Element | From |
|---|---|
| Figures and formulas | `stages[].compute`, with labels from `computed[]` (new, see `06_component_spec.md`) |
| Not met | The computed fact `breach` |
| Ask the owner | `main_reason`, needed by a later step, `ask_who: customer` |
| Decision | `sets` and `outcomes`. One outcome here, so one button |
| Who decides next | The first matching rule in the next `gate`; "because" is the condition in words |

**The same page code draws sections 2 to 5.** Only the workflow file is different.

## 6. Library, with coverage

```text
+------------------------------------------------------------------------------------------------------------------+
| SkillSmith   My work  Approvals (2)  [Library]  Kinds of work                   Search Ctrl+K    Nandini, lead v |
+------------------------------------------------------------------------------------------------------------------+
| Library        What our team follows and knows          [Overview] [List] [Just for me]      [+ Add]             |
|                                                                                                                  |
| COVERAGE: Supply contract v                            Show: (o) by step   ( ) by part of the document           |
|                                                                                                                  |
|   Step                  Must follow    How we do it   Ready wording  Past examples  Past cases to test           |
|   Choose a start        -              -              2 ok           3  ! 1 old     -                            |
|   First draft           4 ok           4 ok           5 ok           -              6 ok                         |
|   Changes               4 ok           -              5 ok           -              ? NONE                       |
|   > 9 steps that use nothing from the library                                                                    |
|                                                                                                                  |
|   ok = in date     ! = needs a look     ? NONE = this step may use it, but we have nothing     - = not used here |
+------------------------------+-----------------------------------------------------------------------------------+
| NEEDS A LOOK (2)             | MUST FOLLOW: Pay at least 14 days                     version 2    [Change it]    |
| ! Pay at least 14 days       | Every supply contract gives at least 14 days to pay.                              |
|   changed 3 Dec; 1 way of    |                                                                                   |
|   working is older           | Owner Nandini    Review by 30 June 2027    Who can read: Commercial team          |
| ! Contract for ovens, 2022   |                                                                                   |
|   review date has passed     | FOLLOWED BY            How we do it: Payment wording      ! older than this rule  |
|                              | USED IN                3 open cases you may see, and 2 others                     |
| TEAM: Commercial v           | CHECKED BY             the app, on every draft                                    |
| KIND: all v                  | HISTORY                v2 Nandini, 3 Dec: 10 -> 14 days    v1 Nandini, 1 Dec      |
| [x] only what needs a look   |                                                                                   |
+------------------------------+-----------------------------------------------------------------------------------+
```

Narrow:

```text
+--------------------------------------------+
| Library                          [Search]  |
| Supply contract v                          |
+--------------------------------------------+
| First draft                                |
|   Must follow 4   How we do it 4           |
|   Ready wording 5   Cases to test 6        |
| Changes                                    |
|   Must follow 4   Ready wording 5          |
|   ? NONE: Cases to test                    |
| ------------------------------------------ |
| Needs a look (2)                         > |
+--------------------------------------------+
| [My work] [Approvals 2] [Library] [More]   |
+--------------------------------------------+
```

| Element | From |
|---|---|
| Rows | `stages[]`, or `artifacts[].blocks[]` of the chosen kind of work |
| Columns | Kinds of `knowledge`, and `test_cases` |
| A number | Items that match the step's `uses`, and that this person may read |
| ? NONE | The step lists this kind in `uses`, but nothing matches. Or the AI writes in this step, and there are no past cases to test it |
| ! | `review_by` has passed, or an item it follows has a newer version |
| Used in "and 2 others" | Cases the person may not see are only counted |

Change it → the marked change → **what it affects** → Save (own rule), Keep for me, or Send to the lead.

The **List** tab shows the same items with search and filters. **Just for me** shows personal versions, each with "Team's version" beside it and "Stop using mine".

## 7. Approvals

A document:

```text
+------------------------------------------------------------------------------------------------------------------+
| SkillSmith   My work  [Approvals (2)]  Library  Kinds of work                   Search Ctrl+K    Nandini, lead v |
+------------------------------+-----------------------------------------------------------------------------------+
| DOCUMENTS (1)                | Supply contract, Bluebird Bakery               Version 3, from Ira                |
| > Bluebird Bakery, contract  | Why you: you are the team lead, and you did not write it.                         |
|   version 3, Ira, 1 hour ago |                                                                                   |
|                              | CHANGED SINCE VERSION 2, WHICH YOU APPROVED       [Only changes | Whole document] |
| WAYS OF WORKING (1)          |  5 Price and payment: within [-30-] {+45+} days      Asked by: the client         |
|   Delivery: late delivery    |                                                                                   |
|   tried, waiting             | CHECKED BY THE APP                        NOT CHECKED BY ANYONE YET               |
|                              |  v all parts are there                     - is 45 days good for this client?     |
| DECIDED (6)  > show          |  v pays after at least 14 days             - does the text say what was agreed?   |
|                              |  v no unknown numbers                                                             |
|                              |                                                                                   |
|                              | Note [                                                                  ]         |
|                              | [Approve version 3]   [Ask for changes]                                           |
+------------------------------+-----------------------------------------------------------------------------------+
```

A way of working:

```text
+------------------------------------------------------------------------------------------------------------------+
| Way of working: Delivery                                       From 3 lawyers, 3 clients                         |
|                                                                                                                  |
| NEW SENTENCE      {+If we act for the buyer, say that a late delivery gives the Buyer a fixed price cut.+}       |
| NOT WHEN          The buyer collects the goods.                                                                  |
|                                                                                                                  |
| WHAT THIS AFFECTS                              TRIED ON PAST CASES                                               |
|  New supply contracts for buyers                fixes 3 of 6, breaks 0      [see each case]                      |
|  2 open cases keep the old way                  1 look-alike case: correctly left alone                          |
|  Nobody's personal version                      The app looked for words. Please read the sentence yourself.     |
|                                                                                                                  |
| WHERE IT CAME FROM     Ira 4 Dec, Joseph 9 Dec, Farid 15 Dec       No client names are shown.                    |
|                                                                                                                  |
| [Approve for the team]   [Change the words, then try again]   [Not now: say why]                                 |
+------------------------------------------------------------------------------------------------------------------+
```

Narrow:

```text
+--------------------------------------------+
| < Approvals                                |
| Supply contract, version 3, from Ira       |
| Why you: team lead, not the author         |
+--------------------------------------------+
| Changed since version 2:                   |
| 5 Price and payment                        |
| within [-30-] {+45+} days                  |
| Asked by: the client                       |
|                                            |
| Checked by the app: 3 of 3     [see]       |
| Not checked by anyone: 2       [see]       |
|                                            |
| Note [                              ]      |
+--------------------------------------------+
| [Approve version 3]  [Ask for changes]     |
+--------------------------------------------+
```

| Element | From |
|---|---|
| Why you | The `gate` rule that matched, and `not_by` |
| Changed since | The two `versions` that this person saw |
| Checked by the app | Results of `checks[]` |
| Not checked by anyone | `review_points[]` of the document (new). Reminds the approver what is left to them |
| Tried on past cases | `proposals.result` |
| 2 open cases keep the old way | Cases already past the step, or that hold the older version |

## 8. Kinds of work (read only)

```text
+------------------------------------------------------------------------------------------------------------------+
| SkillSmith   My work  Approvals (2)  Library  [Kinds of work]                   Search Ctrl+K    Nandini, lead v |
+------------------------------------------------------------------------------------------------------------------+
| Yearly loan review     version 1     starts 30 days before the review date     4 open cases         [Start one]  |
|                                                                                                                  |
|  [Wait for figures]-->[Read figures]-->[Test]-->[Rating]--+-- something changed -->[Write note]--+               |
|   person               person + AI      app      person    |                        AI draft       |             |
|                                                            +-- nothing changed --------------------+->[Approval] |
|                                                                                                        person    |
|                                                                                                                  |
|  STEP: Approval      Person decides. The app cannot do this step.                                                |
|  Who       the credit approver, if the loan is over 50,000,000, the limit is not met, or the rating gets worse   |
|            otherwise the team lead. Never the person who wrote it.                                               |
|  Then      Approve -> Independent review (after a breach) or File        Ask for changes -> Rating               |
|                                                                                                                  |
|  Key:  person = only people    person + AI = AI helps    AI draft = AI writes, a person checks   app = automatic |
|  To change this kind of work, talk to the person who looks after it: Grace.                                      |
+------------------------------------------------------------------------------------------------------------------+
```

Narrow: a list with the branches written out.

```text
+--------------------------------------------+
| Yearly loan review            version 1    |
| starts 30 days before the review date      |
+--------------------------------------------+
| 1 Wait for the new figures       person    |
| 2 Read the figures          person + AI    |
| 3 Test the covenants                app    |
| 4 Keep or change the rating      person    |
|    something changed -> 5                  |
|    nothing changed   -> 6                  |
| 5 Write the review note        AI draft    |
| 6 Approval                       person    |
|    [who decides?]                          |
+--------------------------------------------+
```

All of it comes from the workflow file. The sentences about who decides are made from the conditions and the labels.
