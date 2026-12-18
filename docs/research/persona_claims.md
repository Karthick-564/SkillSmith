# Persona 3: insurance claims adjuster, property

Tags: **[sourced: link]**, **[inferred]**, **[assumption]**. Untagged table cells are [inferred]. Ratings: **H** human only, **HA** human-led with AI help, **AR** AI drafts and a human reviews, **A** AI does it with an audit trail. Mainly FEMA flood-insurance training and a US model regulation (states differ), plus one Indian source.

**Why this role adds variety:** many cases at once, started by an event, against legal clocks, with evidence collected on site. The main output is a **decision and a payment**. The document explains the decision.

## 1. Role snapshot

| | |
|---|---|
| Serves | The insurer, with a duty to treat the policyholder fairly |
| Accountable for | Investigating, evaluating and settling claims, within a set authority level [sourced: [O*NET][onet]] |
| What goes wrong | Paying for what is not covered, refusing what is covered, missing a deadline, a thin file |
| What it costs | Money in both directions, complaints, regulator penalties [inferred] |

## 2. Workflow C1: property claim, from report to payment

| Stage | Trigger | Inputs | Who | Knowledge consulted | Output | Judgement points | Review gate | Revision loop | Pain point | Automation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. First report | Fire, storm, flood | Call or form | Policyholder, agent | Policy record | Open claim, acknowledgement within 15 days [sourced: [NAIC model][naic], s. 6] | How urgent? | – | – | Surges after storms | **A** for logging and acknowledging; **H** if people are in danger |
| 2. First contact | Assigned; flood claims: 24–48 hours [sourced: [FEMA][f15]] | Contact details | Adjuster, policyholder | Contact rules | Visit date, what to keep | Is the person coping? | – | Retries must be recorded [sourced: [FEMA][f15]] | People cannot be reached | **H**: a stressed person. AI can schedule |
| 3. Check the cover | File open | Policy, endorsements | Adjuster | Policy wording, guidance bulletins | What may be covered | Does this exclusion apply? | – | Changes when the cause is known | Long wording, many versions | **HA**: AI can find clauses; a wrong reading harms someone |
| 4. Inspect | Visit | Measurements, photos, questions | Adjuster, policyholder, experts | Own experience | Scope of damage, also of *undamaged* parts [sourced: [FEMA][f32]] | Cause? Old or new damage? | – | Return visit | Travel, poor photos | **H** on site; AI can check that photos and rooms are complete |
| 5. Preliminary report and reserve | Within 15 days of assignment in flood claims, best the same day [sourced: [FEMA][f20]] | Visit notes | Adjuster, examiner | Reserve guidance | Report, expected cost | How bad could it get? | Examiner reads it | Reserve updated as facts change [sourced: [FEMA][f19]] | Writing after a day of visits | **AR** for the form; **HA** for the figure |
| 6. Estimate | Scope known | Line items, prices, age of items | Adjuster, contractor | Price lists, depreciation rules | Itemised estimate. Lump-sum depreciation is refused [sourced: [FEMA][f28]] | How worn was it? | Examiner | Contractor or owner disputes lines | Line-by-line detail | **AR**: arithmetic and itemising; condition is judged by a person |
| 7. Recommend, decide | Proof of loss in | Whole file | Adjuster, examiner | Authority limits | Recommendation, then accept or deny within 21 days of proof of loss [sourced: [NAIC model][naic], s. 7] | Enough evidence? Fair? | **Authority limit**. A reviewer can disagree with the adjuster's recommendation [sourced: [FEMA][f38]] | "Explain this", "photo missing" | Queries on thin files | **H** for the decision; AI checks completeness |
| 8. Pay, explain, close | Accepted | Decision | Adjuster, policyholder | Letter rules | Payment within 30 days if not in dispute [sourced: [NAIC model][naic], s. 7], final report | – | Final checks | **Reopens** when hidden damage is found | Reopened claims | **A** for payment steps; **AR** for the letter |

India, as reported in the press: surveyor allocated within 24 hours, report within 15 days, decision 7 days after the report [sourced: [Business Today][bt]]. **Deadlines are local data, never fixed rules in software.**

## 3. Workflow C2: coverage doubt, denial or suspected fraud

Starts *inside* C1 at any stage. It leaves the normal path.

| Stage | Trigger | Inputs | Who | Knowledge consulted | Output | Judgement points | Review gate | Revision loop | Pain point | Automation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Something does not fit | Odd facts | File, past losses | Adjuster | Warning signs, experience | A written concern: facts, no conclusions [sourced: [FEMA][f41]] | Mistake, or worse? | Supervisor | – | Fear of accusing wrongly | **H**: a person decides to raise it. AI may point out facts that conflict, never "fraud" |
| 2. Tell the policyholder | More time needed | Reasons | Adjuster, legal | Notice rules | Letter within 21 days, then every 45 days [sourced: [NAIC model][naic], s. 7] | What can we say? | Supervisor or legal | Each period | Missed dates | **AR** for the letter; **A** for the clock |
| 3. Investigate | Referred | Interviews, records, experts | Investigator, examiner, lawyer | Similar cases, law | Evidence file | Is it reliable? | Legal | Open length | Long waits | **H** for interviews; **HA** to build a timeline |
| 4. Decide on cover | Evidence in | File, policy | Examiner, legal, sometimes a committee | Wording, court cases | Pay, part-pay or deny | Would this stand up before a regulator? | **Higher authority** | Legal asks for more | Grey areas | **H**: serious harm if wrong |
| 5. Denial letter | Deny | Reasons | Adjuster, legal | Required wording | Written denial that names the exact policy clause [sourced: [NAIC model][naic], s. 7] | Clear and fair? | Legal or supervisor | Heavy editing, every word | Template does not fit | **AR**, with a required human sign-off |
| 6. Objection | Policyholder disagrees | New evidence | Policyholder, examiner, regulator | File | Kept or changed. The letter must name the regulator's review [sourced: [NAIC model][naic], s. 7] | Were we wrong? | Someone not involved before | May reopen everything | Reasons were not written down | **H**; AI gathers the history |

**Contradictions:** no single end; the case can return to normal payment, go to court, or wait for months.

## 4. Tacit knowledge: five examples [inferred]

1. "A water line at the same height in every room is a flood. Different heights usually mean a pipe."
2. "Photograph the model plate first. After the clean-up it is gone."
3. "When the owner goes quiet about the kitchen, ask about last year's repair."
4. "That contractor's first estimate is always high by about the same amount."
5. "After a big storm, call everyone once before inspecting anyone. It prevents most complaints."

## 5. Where knowledge lives, and how it fails

| Place | Failure |
|---|---|
| Claim file | Says what was decided, not why; the next adjuster starts again [sourced: [Claims Journal][cj], sponsored article] |
| People | About 20% leave each year, each with nearly six years of experience (Deloitte, as quoted by the same article) [sourced: [Claims Journal][cj]] |
| Policy wording and bulletins | Change after events: adjusters "should always check for new guidance" on advance payments [sourced: [FEMA][f24]] |
| Letter templates | Right state, wrong year [inferred] |

## 6. Where drafts are corrected, and what it reveals

FEMA's training separates **judgmental** from **non-judgmental** errors [sourced: [FEMA][f38], [examples][f39]]. This is the most useful idea in our research for learning from corrections:

| Type | Example | Safe to learn from? [inferred] |
|---|---|---|
| Non-judgmental: plainly wrong | Paying for an ineligible building; paying the same item twice | Yes, as a **check by code** |
| Judgmental: experts may differ | How much depreciation to take | **No fixed rule**. Show a range and past examples |
| Missing evidence | "Where is the photo of the undamaged wall?" | Yes, as a **required input** |
| Wording | Legal rewrites the same sentence in every denial letter | Yes, as a template change, approved by legal |
| Fewer payouts | Many small cuts by one reviewer | **Dangerous**: the system could learn to underpay |

## 7. Why some parts stay human, and what AI can do around them

| Human part | Why | AI around it |
|---|---|---|
| Talking to someone who lost their home | Care and trust | Summarise what they already said, so nobody asks twice |
| Being on site | Smell, touch, odd details | A checklist of rooms and photos still missing |
| Refusing a claim | Serious effect on a person | Quote the clause, check that each reason has evidence |
| Suspecting fraud | Only facts belong in the report [sourced: [FEMA][f41]] | List dates that conflict |

## 8. Duties: verification and risk

- The file must be detailed enough to **reconstruct the insurer's activities** on each claim, and is open to the regulator [sourced: [NAIC model][naic], s. 4].
- Insurers using AI should set controls that fit the possible harm to the consumer, how far humans are involved in the final decision, and how well the outcome can be explained [sourced: [Wisconsin bulletin 2025][wi]].

## 9. Tools today

Claim system, estimating software, price databases, phone camera, laser measure, drones, email and phone, spreadsheets [inferred; software for claims and estimates is listed in [O*NET][onet]].

## 10. Trust

| Builds trust [inferred] | Breaks trust |
|---|---|
| It knows every deadline for this state | One missed deadline |
| It shows the photo or clause behind each line | "The system recommends denial" |
| It says what is missing *before* the visit ends | Asking the owner for the same paper twice |

## A day in the life [illustrative synthesis]

*Invented, not from an interview.* Two days after a storm, Lena has 31 new claims. Lena calls everyone before nine. At the second house the water marks do not match the story. Lena takes more photos and writes down only what is there. In the evening the examiner sends back yesterday's report: no picture of the undamaged wall. Tomorrow Lena drives back 40 km for it.

[onet]: https://www.onetonline.org/link/details/13-1031.00
[naic]: https://www.propertyinsurancecoveragelaw.com/wp-content/uploads/2017/08/MDL-902-1.pdf
[f15]: https://emilms.fema.gov/IS1104/groups/15.html
[f19]: https://emilms.fema.gov/IS1104/groups/19.html
[f20]: https://emilms.fema.gov/IS1104/groups/20.html
[f24]: https://emilms.fema.gov/IS1104/groups/24.html
[f28]: https://emilms.fema.gov/IS1104/groups/28.html
[f32]: https://emilms.fema.gov/IS1104/groups/32.html
[f38]: https://emilms.fema.gov/IS1104/groups/38.html
[f39]: https://emilms.fema.gov/IS1104/groups/39.html
[f41]: https://emilms.fema.gov/IS1104/groups/41.html
[bt]: https://www.businesstoday.in/personal-finance/insurance/story/irdai-new-claim-settlement-rules-insurers-to-settle-claims-within-7-days-surveyors-to-submit-reports-within-15-days-check-other-details-432968-2024-06-11
[cj]: https://www.claimsjournal.com/thought-leadership/siftmed/2026/10/05/340538.htm
[wi]: https://oci.wi.gov/Pages/Regulation/Bulletin20250318AI.aspx
