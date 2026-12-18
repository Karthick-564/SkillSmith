# Research for the design

Tags: **[sourced: link]** I opened the page and found the statement; **[inferred]** my conclusion; **[assumption]** a guess. "Abstract" means that I read only the abstract. How the professionals work is in `docs/research/` and is not repeated here.

## 1. Configurable workflows, and fixed path against free agent

| Finding | What we do with it |
|---|---|
| Workflows run AI "through predefined code paths"; agents "dynamically direct their own processes". Workflows give "predictability and consistency for well-defined tasks". Start with "the simplest solution possible" [sourced: [Anthropic][an]] | **Code moves the case from stage to stage. AI works inside a stage.** A lawyer must know what happens next |
| Named patterns: routing, prompt chaining with checks by code between steps, evaluator-optimizer when there are "clear evaluation criteria" [sourced: [Anthropic][an]] | Chaining = stages with checks. Evaluator-optimizer = at most one automatic repair after a failed check |
| BPMN, the standard notation, separates user tasks (person at a system) from manual tasks (no system) [sourced: [course slides, Bolzano][bp]; the official standard refused access] | Our stage modes keep this difference. A meeting is a manual task with a form before and after |
| Full BPMN has many more symbols than we need. A list of stages with conditions is enough for the six workflows we studied [inferred] | JSON definition, no BPMN engine |

**When a free agent is better:** open questions with unknown steps, such as "find anything odd in 300 documents" [inferred]. Our stages may later hold such an agent; the path around it stays fixed.

## 2. Human checkpoints and approval gates

| Finding | What we do |
|---|---|
| AWS Step Functions can pause until "a human approval" returns, for up to a year [sourced: [AWS][aws]] | Waiting is a normal saved state, not an open request |
| LangGraph resumes by running the step again, so anything done before the pause "must be idempotent" [sourced: [LangChain docs][lg]] | Every action can be repeated safely; results are saved before the next step |
| Approval must name exactly what was approved: in our own app, an approval survived a later edit [checked in our code, see `00`, F2] | **An approval is tied to a fingerprint of the document and facts.** Any change cancels it |
| Banks set approval by limits and use independent review (see `persona_finance.md`) | Gates have conditions, several approvers and "not the author" |

## 3. Document assembly and structured documents

| Finding | What we do |
|---|---|
| docassemble works backwards: when a document needs an undefined value, it finds the question that defines it [sourced: [docassemble][da]] | **"Needed from you" comes from what the next stage needs**, not from an AI guess |
| A clause library "stores your approved language options". A playbook says "when to use which clause, which fallback to offer first" and when to stop and escalate [sourced, vendor: [Ironclad][ic]] | Clauses and skills are different kinds of item. A clause holds preferred text and fallbacks |
| Once built, libraries "go stale, often with no one responsible" [sourced, vendor: [Harvey][hc]] | Every item has an owner and a review date |
| Akoma Ntoso, an open standard for legal documents, marks up the parts of a document and its versions [sourced: [OASIS][ak]] | We take the idea (parts with fixed IDs, versions), not the format: it is too large for us |
| A block with a permanent ID makes comparison easy: compare block by block, then word by word inside it [inferred] | Reuse our own word comparison. Export to Word with tracked changes is later work |

## 4. From a human conversation to a fact sheet

| Finding | What we do |
|---|---|
| Models writing meeting summaries "still struggle to maintain relevance and avoid hallucination"; *omission* is one of the nine labelled error types [sourced: [Kirstein et al., abstract][me]] | Each fact needs a quote that code finds in the notes. A person confirms. Omissions are caught by the fixed list of needed facts |
| Finding passages that need more context and filling them from other files raised relevance by about 9% [sourced: [abstract][mt]] | Show gaps next to files that may answer them (later) |
| In medicine, notes are judged by *factual correctness, hallucination and omission rate* for critical facts, and automatic scores behave very differently between datasets [sourced: [Ben Abacha et al., abstract][sc]] | Measure the fact sheet the same way: wrong facts and missed facts, counted separately |
| "Did not talk about insurance" is in the notes but answers nothing | Already handled in our code; keep |

## 5. Evaluating documents

| Finding | What we do |
|---|---|
| Strong AI judges agreed with people in over 80% of chat comparisons, but show position, verbosity and self-enhancement bias, and weak reasoning [sourced: [Zheng et al., abstract][jd]] | An AI judge may advise. **It never decides whether a rule goes live** |
| Splitting a judgement into yes/no questions raised exact agreement with people from 46.4% to 52.2%: better, still low [sourced: [Cook et al., abstract][tk]] | Checklists, with as many items as possible checked by code |
| A study of real professional work relied on blind comparison by experts; its automatic grader is called experimental [sourced: [GDPval][gd]] | We cannot claim "expert quality". A real lawyer's opinion would be worth more than our scores |
| Experts labelled over 13,000 parts of contracts, and models still had "substantial room for improvement" (2021, older models) [sourced: [CUAD, abstract][cu]] | Contract quality needs experts. We test only what our checklist names |
| Edit distance counts changes, not their importance: one changed word ("not") can matter most [inferred] | Report edit cost *and* checklist passes, never one alone |

## 6. Learning from edits, and how it fails

| Finding | What we do |
|---|---|
| Written preferences learned from edits lower later edit cost without training a model, and people can read and change them. But preferences "vary based on context". Tested with a *simulated* user [sourced: [Gao et al., abstract][pr]] | Readable rules with a condition. We share the limit of simulated users |
| Rewriting instructions again and again causes "context collapse": details disappear. Small, structured updates prevent it [sourced: [Zhang et al., abstract][ac]] | Keep our one-edit-at-a-time editor. Code applies it |
| A client's wish is not the firm's practice (see `90_cross_persona_patterns.md`, section 4) | Who asked is recorded and decides what can be learned |
| Failure modes to test [inferred]: one client's wish becomes a rule; a rule is right but too broad; three people share a bias; rules slowly make risk wording softer; text planted in a client file becomes a rule | Each gets a test in `07` |

## 7. Confidentiality, audit and prompt injection

| Finding | What we do |
|---|---|
| "Screened" means isolating a lawyer from a matter through timely procedures [sourced: [MN Rule 1.0][mn]] | A block list for each case that overrides every other right |
| An information barrier needs, among other things, restricted access to electronic records and trained staff [sourced: [Law Society of NSW][ns]] | Software is only one part; we say so |
| An agent must not open a document that it cannot place inside the case; it skips it and says so [sourced, vendor: [Harvey][hw]] | If access is unclear, the answer is no |
| Access can be decided from attributes of the person, the object and the action [sourced: [NIST 800-162][ab]] | One function decides: person, item, action |
| Provenance is information about the "entities, activities, and people involved in producing" something [sourced: [W3C PROV][pv]] | Each block stores its sources, who changed it and at whose request |
| OWASP: instructions can hide in outside files. Keep rights minimal, handle functions in code, mark outside content, and require human approval for high-risk actions [sourced: [OWASP LLM01][ow]] | AI in a stage has **no power to act**: it returns text in a fixed form |
| Marking outside text cut attack success from over 50% to under 2% in one study [sourced: [abstract][sp]]. A design where outside data cannot change the program flow is stronger [sourced: [CaMeL, abstract][ca]] | Do both. Nothing is fully safe |

## 8. Kinds of knowledge

A skill shows only its name and description first, and its full text when needed ("progressive disclosure") [sourced: [Anthropic][sk]]. Our grouping [inferred]:

| Kind | Answers | Changes by |
|---|---|---|
| Policy | What must always hold? | Its owner, with dates |
| Skill (playbook) | How do *we* do this? | Learning, test and approval |
| Clause | What are the approved words? | Owner, or an approved template change |
| Template | What does the whole document look like? | Owner |
| Precedent | What did we do last time, and when does that apply? | Added by a person, cleaned of client data |
| Tool | What is true right now? | Code |
| Case file | What is true for this client? | Never shared |

**Order when they disagree:** policy, then confirmed instructions of this case, then team skill, then personal preference, then clause or template, then precedent. Going against a policy needs a recorded exception from an approver [inferred].

## Not available

The official BPMN page, Red Hat's BPMN guide and Sirion's playbook article refused access. Search summaries were used only to find pages, never as evidence.

[an]: https://www.anthropic.com/engineering/building-effective-agents
[sk]: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
[bp]: https://www.inf.unibz.it/montali/teaching/1415/dpm/slides/8a.bpmn-basics.pdf
[aws]: https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html
[lg]: https://docs.langchain.com/oss/python/langgraph/interrupts
[da]: https://docassemble.org/docs/logic.html
[ic]: https://ironcladapp.com/resources/articles/modern-contract-playbook
[hc]: https://www.harvey.ai/blog/clause-library
[hw]: https://www.harvey.ai/blog/agents-and-ethical-walls
[ak]: https://docs.oasis-open.org/legaldocml/akn-core/v1.0/os/part1-vocabulary/akn-core-v1.0-os-part1-vocabulary.html
[me]: https://arxiv.org/abs/2407.11919
[mt]: https://arxiv.org/abs/2410.14545
[sc]: https://arxiv.org/abs/2305.17364
[jd]: https://arxiv.org/abs/2306.05685
[tk]: https://arxiv.org/abs/2410.03608
[gd]: https://arxiv.org/html/2510.04374
[cu]: https://arxiv.org/abs/2103.06268
[pr]: https://arxiv.org/abs/2404.15269
[ac]: https://arxiv.org/abs/2510.04618
[mn]: https://www.revisor.mn.gov/court_rules/pr/subtype/cond/id/1.0/
[ns]: https://www.lawsociety.com.au/sites/default/files/2026-11/20261102_PSU_EstablishingInformationBarriers_1.pdf
[ab]: https://csrc.nist.gov/pubs/sp/800/162/upd2/final
[pv]: https://www.w3.org/TR/prov-overview/
[ow]: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
[sp]: https://arxiv.org/abs/2403.14720
[ca]: https://arxiv.org/abs/2503.18813
