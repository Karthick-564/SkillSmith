# Persona 2: commercial credit analyst at a bank

Tags: **[sourced: link]**, **[inferred]**, **[assumption]**. Untagged table cells are [inferred]. Ratings: **H** human only, **HA** human-led with AI help, **AR** AI drafts and a human reviews, **A** AI does it with an audit trail. Mostly US sources; one from India.

**Why this role:** the analyst rarely decides and rarely meets the customer alone. The artifact, a credit memo, is written for an *internal* committee, joins numbers with writing, and is checked again by an independent team.

## 1. Role snapshot

| | |
|---|---|
| Serves | The loan officer, the approver or credit committee, and later the bank's reviewers |
| Accountable for | Analysis that is "sufficient to make an informed credit decision" [sourced: [OCC lending][occ], p. 27]; accurate and timely risk ratings [sourced: [OCC rating][rcr]] |
| What goes wrong | A missed debt, a wrong adjustment to cash flow, a rule exception nobody noticed, a rating that is too kind |
| What it costs | Loan losses, findings from bank examiners, and a customer refused unfairly [inferred] |

## 2. Workflow F1: credit memo for a new business loan

| Stage | Trigger | Inputs | Who | Knowledge consulted | Output | Judgement points | Review gate | Revision loop | Pain point | Automation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Request and first look | Customer asks for a loan | Purpose, amount | Loan officer, customer | Lending policy: which loans the bank offers [sourced: [OCC lending][occ], p. 22] | Go on or stop | Is it worth a full analysis? | Officer | – | Work on hopeless cases | **H** for the talk; **HA** for a policy check |
| 2. Collect documents | Go on | Accounts, tax returns, debt list | Analyst, officer, customer | Document checklist | Complete file | Which gaps matter? | – | Several requests to the customer | Chasing. In the US, an incomplete application also starts a legal notice period [sourced: [Reg B][regb]] | **A** for tracking; **AR** for request letters |
| 3. Enter the accounts in a standard form ("spreading") | File ready | Financial statements | Analyst | Spreading rules, notes to the accounts | Comparable figures, ratios | Is this cost really one-time? | Second look on large loans | Seniors correct adjustments | Manual typing | **AR**: copying is routine; adjustments are judgement |
| 4. Analyse | Figures ready | Ratios, sector data | Analyst | The "5 Cs": character, capacity, capital, collateral, conditions [sourced: [Wipfli][wip]] | Repayment view, stress case | Why did margins fall? Is the owner reliable? | Senior analyst | Questions back to the customer [sourced: [Wipfli][wip]] | Explaining *why*, "frequently overlooked" [sourced: [Wipfli][wip]] | **HA**: AI can calculate and suggest questions; reasons come from people |
| 5. Propose terms and rating | View formed | Analysis, policy | Analyst, officer | Rating guide, similar loans | Terms, covenants, rating, exceptions | Is an exception justified? "A matter of judgment" [sourced: [OCC lending][occ], p. 43] | – | Officer and analyst may disagree | Exceptions found too late | **HA**: code can find exceptions; a person justifies them |
| 6. Write the memo | Terms set | All of the above | Analyst | Bank's memo format, last memo | Credit memo | What does the reader need? | Senior analyst | Make it shorter, explain more, remove old text | Copying old text | **AR**: facts are known; the argument needs review |
| 7. Approval | Memo ready | Memo | Approver or committee, by loan size and risk [sourced: [OCC lending][occ], p. 26] | Experience, risk appetite | Approve, refuse, or approve with conditions | Accept this risk? | **Formal**, recorded | "Come back with…": more data, tighter terms | Waiting for a date | **H**: authority and accountability |
| 8. Tell the customer, close | Decision | Conditions | Officer, legal, operations | Notice rules | Offer, or reasons for refusal | How to say no | Checks after closing [sourced: [OCC lending][occ], p. 36] | Customer negotiates terms, may go back to 5 | Missing signatures | **AR** for letters; **H** for the talk |

For consumers, US rules require *specific* reasons; "did not achieve a qualifying score" is not enough. Business applicants have different notice rules [sourced: [Reg B][regb]].

## 3. Workflow F2: yearly review and monitoring

Starts from a **date**, not a request. Nobody may be asking for anything, and often the best result is "no change".

| Stage | Trigger | Inputs | Who | Knowledge consulted | Output | Judgement points | Review gate | Revision loop | Pain point | Automation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Review falls due | Calendar, at least yearly; large or risky loans more often [sourced: [OCC rating][rcr], p. 9] | Loan list | Analyst | Review policy | Work list | Which first? | – | – | Many due together | **A**: dates and reminders |
| 2. Get new figures | Due date | New accounts, compliance certificate | Customer, officer | Loan agreement | Updated file | Is late news a warning? | – | Reminders | Late accounts | **A** for tracking; **H** for a worried call |
| 3. Test the covenants | Figures in | Ratios, agreement | Analyst | *This loan's* definitions | Pass or breach | How does this contract define "debt"? | Breach may need approval [sourced: [OCC lending][occ], p. 43] | Corrected figures | Each contract differs | **A** for the sum; **HA** for the definition |
| 4. Compare and explain | Tests done | Last memo, new figures | Analyst | History, sector | What changed and why | Blip or trend? | Senior | Call the customer | Last year's text is copied | **AR**: AI drafts "what changed"; a person explains it |
| 5. Keep or change the rating | Explained | Analysis | Analyst, officer | Rating guide | Proposed rating | Downgrade now or wait? | Approver | Officer argues for the customer | Officers can be "too optimistic" [sourced: [OCC lending][occ], p. 40, on problem loans] | **H** for the decision; AI shows the evidence |
| 6. Independent review | Sampling, size or risk | File, memo | Separate review team | Same policy, fresh eyes | Agree or disagree | – | The lower rating normally wins [sourced: [credit review guidance][crr]] | Disputes follow a set process [sourced: [credit review guidance][crr]] | Missing reasons in the file | **H**: independence is the purpose |
| 7. Act or file | Outcome | Decision | Officer, sometimes a problem-loan team | Workout practice | Waiver, new terms, or nothing | Support or exit? | Approver | Until stable | – | **H** to negotiate; **A** to file |

**Contradictions:** F2 can jump from any stage to "problem loan" at once, and it ends with no document for the customer.

## 4. Tacit knowledge: five examples [inferred]

1. "This owner pays family salaries through the firm. Add them back, but ask first."
2. "Their December stock figure always looks high. They buy for one festival."
3. "The committee chair always asks what happens if the biggest customer leaves. Put it on page one."
4. "Accounts that arrive three weeks late for the first time matter more than the ratios."
5. "Policy allows this sector, but after last year nobody will approve it without a guarantee."

## 5. Where knowledge lives, and how it fails

| Place | Failure [inferred unless tagged] |
|---|---|
| Lending policy | Too strict: exceptions become normal and hide real risk [sourced: [OCC lending][occ], p. 22] |
| Last year's memo | Copied, so old statements look new |
| Spreadsheets | Own formulas, broken links |
| Loan agreements | Each has its own definitions |
| Loan officer's head | Background the memo leaves out because "everyone knows this borrower" [sourced: [Wipfli][wip]] |

## 6. Where drafts are corrected, and what it reveals [inferred]

| Correction | What it usually means | Safe to learn from? |
|---|---|---|
| Senior keeps asking for customer concentration | A standing expectation of the committee | Yes, as a required point |
| Senior reverses a cash flow adjustment | A spreading rule, or a fact about this firm | Only after a person says which |
| Officer softens the wording on risk | Sales pressure | **No**: dangerous |
| Independent team lowers the rating | A wrong judgement or a late update | As a case to discuss, never as an automatic rule |
| Committee adds a condition | This loan's risk | Only if the same condition returns often |

Banks are told to compare loans that had exceptions with loans that did not [sourced: [OCC lending][occ], p. 44]. Good feedback here arrives **months later**, not at the moment of editing.

## 7. Why some parts stay human, and what AI can do around them

| Human part | Why | AI around it |
|---|---|---|
| Judging the owner | Character, body language, site visit | Prepare questions from odd figures |
| Approval | Named people hold limits [sourced: [OCC lending][occ], p. 22] | Check completeness and exceptions first |
| Independent review | It must not depend on those who lent [sourced: [credit review guidance][crr]] | Build the file, never the verdict |
| A difficult conversation | Relationship, fairness | Draft clear, specific reasons |

## 8. Duties: verification and risk

- A bank must do its own credit appraisal and must not depend on outside consultants' reports [sourced: [RBI Directions 2025][rbi], para 7].
- The 2026 US guidance on model risk leaves generative AI **out of its scope**, but still expects proper governance and controls [sourced: [SR 26-2][sr]].
- Every number should trace to a document, with a date and the person who adjusted it [inferred].

## 9. Tools today [inferred]

Excel, spreading and loan-origination software, the core banking system, credit bureau reports, Word or a memo template, email.

## 10. Trust

| Builds trust [inferred] | Breaks trust |
|---|---|
| Code does the arithmetic and shows the formula | A ratio that is wrong once |
| "Changed since last year" is marked | Smooth text that hides bad news |
| Exceptions are listed before the committee finds them | Risks made to sound smaller |

## A day in the life [illustrative synthesis]

*Invented, not from an interview.* Omar has four yearly reviews due and one urgent new loan. Three reviews are quiet. In the fourth, the accounts are late and debt has moved to a sister company. The ratio passes, but Omar does not like it. The loan officer says the owner is "just busy". Omar writes two versions of one sentence and sends the plainer one.

[occ]: https://occ.gov/publications-and-resources/publications/comptrollers-handbook/files/lending-loan-portfolio-risk-management/pub-ch-lending-loan-portfolio.pdf
[rcr]: https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/rating-credit-risk/pub-ch-rating-credit-risk.pdf
[crr]: https://www.govinfo.gov/content/pkg/FR-2020-06-01/html/2020-10292.htm
[regb]: https://www.law.cornell.edu/cfr/text/12/1002.9
[wip]: https://www.wipfli.com/insights/articles/fi-ra-elements-of-an-effective-loan-presentation
[rbi]: https://www.rbi.org.in/ScriptS/BS_ViewMasDirections.aspx?id=13153
[sr]: https://www.federalreserve.gov/supervisionreg/srletters/SR2602.pdf
