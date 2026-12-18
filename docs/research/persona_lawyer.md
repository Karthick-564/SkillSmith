# Persona 1: lawyer, business contracts and deals

Tags: **[sourced: link]**, **[inferred]**, **[assumption]**. Untagged table cells are [inferred]. Ratings: **H** human only, **HA** human-led with AI help, **AR** AI drafts and a human reviews, **A** AI does it with an audit trail. US and UK sources; rules differ elsewhere.

## 1. Role snapshot

| | |
|---|---|
| Serves | Business clients. In deals, also the client's negotiators and sometimes a bank that reads the report [sourced: [Thomson Reuters][tr]] |
| Accountable for | Their own work and work they supervise: "you remain accountable for the work carried out through them" [sourced: [SRA 3.5][sra]] |
| What goes wrong | A missed conflict of interest, a wrong term, an old clause, an invented citation |
| What it costs | Being disqualified from acting [sourced: [MN Rule 1.18][r118]]; a court fine ($5,000 for ChatGPT's fake cases in *Mata v. Avianca*) [sourced: [Wikipedia][mata]]; a negligence claim and a lost client [inferred] |

## 2. Workflow L1: a contract for a client

The reviewers' example. One client, a few conversations, one document that changes many times.

| Stage | Trigger | Inputs | Who | Knowledge consulted | Output | Judgement points | Review gate | Revision loop | Pain point | Automation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Screening call | Enquiry | Names, rough problem | Possible client, lawyer | Conflicts database [sourced: [Manifestly][man]] | Accept, decline or meet | Is there a conflict? Can we do this? Learn only what is needed to decide [sourced: [MN Rule 1.18][r118]] | Conflict check before drafting [sourced: [Manifestly][man]] | Rare | Unpaid time; learning too much | **H**: trust and a duty to limit what is heard. AI can prepare name checks |
| 2. Meeting(s) | Accepted | Client's story, papers | Client, lawyer | Past work for this client, question lists | Notes, goals, deadline | What does the client really need? What was not said? | Client confirms instructions | Often a second meeting | Facts missing from notes | **H** for the talk; **HA** for notes and a list of gaps |
| 3. Find a starting point | Clear goal | Deal type, governing law | Junior, knowledge team | Precedents: same deal, law and client side [sourced: [Manifestly][man]] | Chosen template | Which precedent is closest and still current? | – | – | Many versions; old ones | **HA**: AI can search and compare; the choice carries risk |
| 4. First draft | Template chosen | Notes, template | Junior | Clause library, firm style, statute | Draft contract | Which side should carry each risk? | Self-check: undefined terms, broken cross-references [sourced: [Manifestly][man]] | Several own passes | Definitions and references drift | **AR**: text can be drafted from known facts; every risk choice needs a lawyer |
| 5. Partner review | Draft ready | Draft, cover note on open issues [sourced: [Manifestly][man]] | Partner, junior | Partner's experience | Marked-up draft | Is it safe to send? | Partner approval before the client sees it [sourced: [Manifestly][man]] | One or more rounds; wording, risk, missing points | Same comments on every junior's draft | **H** for approval: duty to supervise [sourced: [MN Rule 5.1][r51]]. AI can pre-check known comments |
| 6. Client changes | Client reads it | Client's comments, call | Client, lawyer | Notes, earlier drafts | New version | Is the change wise? Does it break another clause? | Lawyer; partner if risk changes | **Main loop**: price, dates, scope, "this is not what I meant" | One change affects many clauses | **AR**: AI can apply it and show side effects; the lawyer advises |
| 7. Other side negotiates | Draft sent | Their markup | Both lawyers and clients | Firm's fallback positions, what is usual in the market | Agreed text | What to accept, refuse or trade | Client decides business points | Repeated rounds, with versions and comments piling up [sourced: [BoostDraft][bd]] | Which draft is the latest? | **HA**: negotiation is human; AI can compare and summarise |
| 8. Sign and file | Agreed | Final text, signing authority | Clients, assistant | Signing rules, retention policy | Signed contract, closed file | Can this person sign? | Final check | None | Files scattered | **A** for assembly and filing; **H** for authority |

**Contradiction:** stages 2, 6 and 7 repeat and can happen in any order. A repeat client may skip 1 and 2.

## 3. Workflow L2: due diligence report

Several lawyers read a company's documents for a buyer and report the risks. Many documents, few conversations.

| Stage | Trigger | Inputs | Who | Knowledge consulted | Output | Judgement points | Review gate | Revision loop | Pain point | Automation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Agree the scope | Deal starts | Deal terms, deadline | Client, partner | Past reports, deal type | Scope, report type, threshold | What counts as important? Agreed before reading [sourced: [DFIN][dfin]] | Client agrees | Scope changes with the deal | Unclear scope wastes reading | **H**: a business and risk choice |
| 2. Ask for documents | Scope set | Checklist | Junior, seller's side | Standard request lists | Request list, tracker | What is still missing? | – | Further requests during talks [sourced: [Thomson Reuters][tr]] | Chasing | **AR**: lists and tracking are routine |
| 3. Split the work | Data room opens | Index | Coordinator, often a junior [sourced: [Thomson Reuters][tr]] | Who knows what | Work plan | Who needs to read it? | Partner | As documents arrive | Uneven load | **HA**: AI can sort files and suggest a split; the lead knows people's skills and load |
| 4. Read and extract | Assigned | Contracts, amendments | Juniors, specialists (tax, IP) | Issue checklist | Findings with exact source | Is it unusual? Does an amendment change it? | Second reader on key items | New documents reopen findings | **Biggest time sink**: volume | **AR**: AI finds and quotes clauses; people confirm, because a miss is costly |
| 5. Weigh the risk | Findings in | Findings, deal plan | Senior lawyer | Past deals, market | Ranked issues | Deal-breaker, price point or note? Depends on the deal [sourced: [GC AI][gc]] | Partner | Seniors re-rank juniors' issues | Over-reporting | **HA**: needs the client's purpose |
| 6. Write the report | Issues ranked | Issue records | Juniors, senior | Firm's report format | Report: finding, source, effect, open question, action [sourced: [GC AI][gc]] | How to say it without overclaiming | Partner signs off | One voice from many writers | Merging sections | **AR**: built from checked issue records; a partner must stand behind the words |
| 7. Update and hand over | New facts | Late documents | Team, negotiators | The report | New version; input to the contract | Did this change our advice? | Partner | Until signing | Version control | **HA**; urgent issues go by phone |

## 4. Tacit knowledge: five examples [inferred]

1. "This client hates long contracts. Put the detail in a schedule."
2. "That template came from a deal where we acted for the *seller*. Do not use it for a buyer."
3. "When this client says *urgent*, they mean this month. When their finance head calls, they mean today."
4. "We always ask for a liability cap at fees paid, but we accept twice that."
5. "If the other side's lawyer sends no comment on indemnities, they have not read it yet. Ask."

## 5. Where knowledge lives, and how it fails

| Place | Failure |
|---|---|
| Precedent and document systems | Go out of date; over three years old often means old legal references [sourced: [Manifestly][man]] |
| Shared drives, email, chat | Three people send three versions of one clause [sourced, vendor: [Slite][sl]] |
| Senior lawyers' heads | Not available when they are in court or away [sourced, vendor: [Slite][sl]] |
| Closed matters | Useful, but confidential to another client [inferred] |

## 6. Where drafts are corrected, and what it reveals [inferred]

| Correction | What it usually means | Safe to learn from? |
|---|---|---|
| Partner rewrites the same clause in every junior's draft | A firm position nobody wrote down | Yes, best signal |
| Partner changes tone or order | Personal style | Only for that partner |
| Client changes price or date | A fact of this deal | **No** |
| Other side's change is accepted | A compromise | **No**; at most, a note on what was traded |
| Due diligence issue moved from "high" to "low" | This deal's threshold | Only with its reason |

Study evidence: learning a written description of a user's preference from their edits works without retraining, but preferences "vary based on context" [sourced: [Gao et al.][gao]].

## 7. Why some parts stay human, and what AI can do around them

| Human part | Why | AI around it |
|---|---|---|
| Screening and meetings | Trust, unsaid needs, duty to limit information | Prepare questions; afterwards turn notes into facts and gaps |
| Approval | Accountability cannot be passed on [sourced: [SRA 3.5][sra]] | Check the draft against known partner comments |
| Negotiation | Reading people, trading | Compare versions, list open points |

## 8. Duties: verification and risk

- AI output needs "an appropriate degree of independent verification or review" (ABA Opinion 512) [sourced: [LawNext][ln]].
- Client information must be protected in AI tools; sometimes the client must consent first [sourced: [LawNext][ln]].
- Even specialist legal research tools gave made-up or wrong answers in 17% to 33% of tests [sourced: [Magesh et al.][mag]]. The test was in 2024, so newer tools may differ.

## 9. Tools today

Word with tracked changes [sourced, vendor: [BoostDraft][bd]]; document systems such as iManage and NetDocuments, Westlaw or Lexis, e-signature [sourced: [Manifestly][man]]; data rooms [sourced: [Thomson Reuters][tr]]; email and phone [inferred].

## 10. Trust

| Builds trust [inferred] | Breaks trust |
|---|---|
| Every clause shows its source and date | One invented source |
| It says "I do not know the governing law" | Confident guesses |
| It changes only what was asked | Silent edits elsewhere |
| Clients are never mixed | Another client's words in a draft |

In a trial with 133 patent lawyers, AI raised draft quality, but junior lawyers showed no average gain in their own judgement afterwards [sourced: [Autor et al.][mit]; funded and run by Google]. Juniors still need to see *why* a draft was corrected [inferred].

## A day in the life [illustrative synthesis]

*Invented, not from an interview.* Maya, a third-year associate, starts with a supply contract. The partner has again changed "reasonable efforts" to the firm's preferred wording. At 11 the client calls: the delivery date moved, and "by the way" a second warehouse is involved. Maya finds that the date appears in four clauses. After lunch Maya reads leases for a due diligence report and finds an amendment that cancels yesterday's finding.

[tr]: https://legal.thomsonreuters.com/blog/mergers-and-acquisitions-due-diligence-guide/
[sra]: https://www.sra.org.uk/solicitors/standards-regulations/code-conduct-solicitors/
[r118]: https://www.revisor.mn.gov/court_rules/pr/subtype/cond/id/1.18/
[r51]: https://www.revisor.mn.gov/court_rules/pr/subtype/cond/id/5.1/
[mata]: https://en.wikipedia.org/wiki/Mata_v._Avianca,_Inc.
[man]: https://app.manifest.ly/public/checklists/8859d314c9e7f891f5daf7d8dd071459?modal=true
[bd]: https://boostdraft.com/en/blog/a-step-by-step-look-at-the-contract-redlining-process
[dfin]: https://www.dfinsolutions.com/knowledge-hub/blog/how-create-due-diligence-report
[gc]: https://gc.ai/blog/legal-due-diligence-report
[sl]: https://slite.com/en/learn/legal-knowledge-management
[gao]: https://arxiv.org/abs/2404.15269
[ln]: https://www.lawnext.com/2024/07/in-first-ethics-ruling-on-gen-ai-aba-says-lawyers-must-have-reasonable-understanding-of-the-technology-but-need-not-become-experts.html
[mag]: https://arxiv.org/abs/2405.20362
[mit]: https://economics.mit.edu/sites/default/files/2026-10/Does%20AI%20Assistance%20Enhance%20or%20Erode%20Expertise%20Evidence%20from%20a%20Three-Month%20Field%20Experiment%20in%20Patent%20Drafting.pdf
