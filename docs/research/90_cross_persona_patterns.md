# Cross-persona patterns

Everything here is **[inferred]** from the three persona files unless tagged. Workflows: **L1** contract, **L2** due diligence, **F1** credit memo, **F2** yearly review, **C1** claim, **C2** coverage doubt or denial.

## 1. A common vocabulary of stages

✓ happens · ↻ repeats · – skipped

| Stage | Meaning | L1 | L2 | F1 | F2 | C1 | C2 |
|---|---|---|---|---|---|---|---|
| **Intake** | Something starts the work | Call | Deal | Request | **Date** | **Event** | **Something odd** |
| **Triage** | Accept, refuse, rank, set scope | ✓ | ✓ scope | ✓ | ✓ order | ✓ urgency | ✓ |
| **Converse** | Live talk with a person | ✓ ↻ | – mostly | ✓ some | – often | ✓ on site | ✓ interviews |
| **Gather** | Collect documents and facts | ✓ | ✓ ↻ | ✓ ↻ | ✓ | ✓ | ✓ ↻ |
| **Find knowledge** | Policy, precedent, past work | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Analyse** | Calculate, compare, weigh | some | ✓ main | ✓ main | ✓ | ✓ | ✓ |
| **Produce** | Write the artifact | ✓ main | ✓ | ✓ | short | ✓ report | ✓ letter |
| **Review** | Someone else checks | ✓ | ✓ | ✓ | sample | ✓ | ✓ ↻ |
| **Revise** | Change after comments | ✓ ↻↻ | ✓ | ✓ ↻ | rare | some | ✓ ↻ |
| **Decide** | Someone with authority commits | client signs | client | **committee** | approver | **authority limit** | **higher authority** |
| **Deliver** | Send, sign, pay | sign | report | offer or refusal | often nothing | **payment** | denial |
| **Monitor** | Watch after delivery | – | – | leads to F2 | this *is* F2 | may reopen | objection |
| **Archive** | Keep the record | ✓ | ✓ | ✓ | ✓ | ✓ legal duty | ✓ legal duty |

**Order is not fixed.** L1 can go back from Revise to Converse. C2 starts inside C1. F2 may stop after Analyse. A reopened claim goes from Archive back to Gather.

## 2. Axes of variation

| Axis | Range seen | What a system must allow |
|---|---|---|
| Trigger | Person, date, event, a finding | Tasks that start without a message |
| Artifact | Contract, report, memo with numbers, form, letter, decision, *no document* | More than one output type per task |
| Counterpart | Client, other side's lawyer, committee, examiner, regulator | Different readers, different tone |
| Live conversation | Central (L1, C1) to almost none (L2, F2) | Notes as input; a "waiting for a person" state |
| Number of cases | One deep matter to 30 claims a day | One-task view and queue view |
| Regulation and clocks | Custom deadlines to legal ones that differ by place | Deadlines as data, with their source |
| Revision | Many rounds (L1) to almost none (F2) | Rounds, versions, and who asked |
| Who asks for changes | Client, other side, senior, legal, committee | Record the *source* of every change |
| Knowledge | Precedents, policy, tables, photos, people | Typed sources with owner and date |
| Approval | Partner, money limit, committee, independent team, outside party | Approval rules as settings, more than one step |
| Feedback speed | Minutes (edit) to months (loan fails) | Learning signals can arrive late |
| Confidentiality | Between clients, between teams | Sharing the method without the case |

## 3. Who does what

| Always human | Commonly automatable | Depends |
|---|---|---|
| Screening and sensitive talks | Logging, reminders, trackers | First draft: yes if facts are known, no if terms are open |
| Accepting a risk for the organisation | Arithmetic, covenant tests | Reading documents: depends on the cost of a miss |
| Signing, approving, refusing | Completeness and consistency checks | Choosing a precedent |
| Suspecting or accusing someone | Comparing versions, "what changed" | Ranking of issues |
| Independent review | Filing, assembling the final pack | Letters: routine yes, denial only with sign-off |

AI's limits are hard to see from outside: skilled workers gained up to about 40% on tasks within AI's ability and lost 19 points on a task just beyond it [sourced: [MIT Sloan][jag]]. In a survey of 319 knowledge workers, more confidence in AI went with *less* critical thinking [sourced: [The Register on the CHI 2025 study][chi]]. So the line between these columns must be a visible setting for each stage, not an assumption.

## 4. Learning from corrections

A correction can mean at least **seven** things. Only some should become a shared rule.

| Kind of correction | Example | What to do |
|---|---|---|
| 1. Plain error | Same item paid twice | Make it a **check by code** |
| 2. Unwritten team rule | Partner always changes one clause | **Propose a skill rule**, test, approve |
| 3. Missing input | "Where is the photo?" | Make it a **required input** |
| 4. Personal style | Shorter sentences | Keep it **personal** |
| 5. Fact of this case | New delivery date | **Use once, do not learn** |
| 6. Compromise or pressure | Other side's term; softer risk wording | **Do not learn**; keep a record |
| 7. Expert judgement | How worn was the roof? | Keep as an **example**, not a rule |

The FEMA training's split between judgmental and non-judgmental errors supports separating 1 from 7 [sourced: [FEMA][f38]]. Edits can be turned into readable preferences without training a model, but they depend on context [sourced: [Gao et al.][gao]].

| Helps most | Risky |
|---|---|
| L1 partner review: same comments again and again | L1 negotiation: edits are compromises |
| F1 memo: standing questions of the committee | F1 and F2 ratings: could learn optimism |
| C1 reports: missing evidence | C1 and C2 amounts and denials: could learn to underpay |
| C2 letters: required wording | Anything with few cases and late results |

## 5. Assumptions these personas contradict

The task text describes the current approach as one fixed workflow (one department's email replies). I did not check the code, as instructed.

| # | Likely assumption | Contradicted by |
|---|---|---|
| 1 | One fixed workflow | All six; two workflows differ even for the *same person* |
| 2 | Work starts with an incoming message | F2 (date), C1 (event), C2 (suspicion) |
| 3 | The output is one short text | L2 (report from many findings), F1 (numbers and text), C1 (payment) |
| 4 | One draft, one edit, done | L1 (many rounds), C1 (reopens) |
| 5 | Every correction is a lesson | Section 4: at least three of the seven kinds must not be learned |
| 6 | The employee is the one who corrects | Client, other side, senior, legal, committee |
| 7 | Three people agreeing proves a rule | A partner's single comment can be binding; three officers may share a bias |
| 8 | One lead approves | Committee, money limits, independent team |
| 9 | Saved cases have one right answer | Depreciation, risk ranking and rating allow a range |
| 10 | All needed facts are in the system | L1 and C1: key facts are spoken or seen on site |
| 11 | The result is known at once | Loans and contracts show their quality much later |

[jag]: https://mitsloan.mit.edu/ideas-made-to-matter/how-generative-ai-can-boost-highly-skilled-workers-productivity
[chi]: https://www.theregister.com/2025/02/11/microsoft_study_ai_critical_thinking/
[f38]: https://emilms.fema.gov/IS1104/groups/38.html
[gao]: https://arxiv.org/abs/2404.15269
