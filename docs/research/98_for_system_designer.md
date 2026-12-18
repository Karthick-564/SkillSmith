# Brief for the system designer

From six workflows of three personas: lawyer (contract, due diligence), credit analyst (credit memo, yearly review), claims adjuster (claim, denial). Evidence and tags are in the persona files. No interviews were done.

## Stage vocabulary

Intake · Triage · Converse · Gather · Find knowledge · Analyse · Produce · Review · Revise · Decide · Deliver · Monitor · Archive

Any stage can be skipped, repeated or entered late. A workflow is a **choice of stages**, not a fixed path.

## Axes of variation

Trigger (person, date, event, finding) · artifact (text, numbers, form, decision, nothing) · counterpart · live conversation or not · one deep case or many small ones · legal clocks · number of revision rounds · who asks for changes · knowledge sources · approval (one lead, limit, committee, independent team) · speed of feedback · confidentiality

## Automation boundaries

| Level | Typical work | Control needed |
|---|---|---|
| **H** human only | Sensitive talks, negotiation, approval, refusal, suspicion, independent review | The system waits, prepares before, and captures after |
| **HA** human-led | Choosing precedents, weighing risk, reading policy wording | Show options and sources, no single answer |
| **AR** AI drafts | Drafts, summaries, letters, "what changed", applying requested edits | A named reviewer; sources visible |
| **A** automatic | Reminders, arithmetic, completeness checks, filing | A log that can be read later |

The level belongs to a **stage in a workflow**, set by the team, because the same stage has different levels elsewhere.

## Knowledge types

| Type | Example | Behaviour |
|---|---|---|
| Rule or policy | Lending policy, claims regulation | Has an owner, version and place where it applies |
| Skill | "How we write an arrears notice" | Learned, tested, approved |
| Precedent or past case | An earlier contract | Needs its context: which side, which law, when |
| Required input | Photo of the undamaged wall | Blocks or warns when missing |
| Check | Same item paid twice | Done by code |
| Case fact | Delivery date | Belongs to one case; never shared |
| Personal preference | Short sentences | One person only |
| Reason | Why the rating was kept | Saved with the decision, as it is lost most often |

## Five most important design implications

1. **Make the workflow data, not code.** A task is a list of stages, each with its trigger, inputs, output, automation level and approval rule. Test: L1, F2 and C2 must all run without new program code.
2. **Ask what a correction means before learning from it.** Separate plain error, team rule, missing input, personal style, case fact, compromise and expert judgement. Only team rules become skill rules.
3. **Record who asked for each change and why.** A partner's comment, a client's request and the other side's demand look the same in the text but teach different things.
4. **Treat human stages as real stages.** The system prepares questions before a meeting, then turns notes into facts and gaps. It asks for what is missing and never guesses what was said.
5. **Make approval and proof flexible.** Allow limits, committees and independent reviewers; accept a range of right answers in tests; keep rules on money, risk ratings and denials from changing on agreement alone.

**Biggest danger:** a system that learns from corrections can learn the wrong habit, such as softer risk wording or smaller payments, and spread it to everyone with approval.
