# Decisions

**[A]** marks a guess that may be wrong.

| # | Choice | Alternatives | Reason |
|---|---|---|---|
| 1 | One small engine that reads workflow files | More work types in `/legal`; a free agent | Proves "not one fixed workflow" while staying predictable and testable offline |
| 2 | Own JSON format | BPMN, YAML, a workflow library | Standard library reads JSON. BPMN is far larger than we need |
| 3 | Ten stage blocks | Free-form stages; many special ones | All three files fit. Teams' own steps use `decide` |
| 4 | Conditions as JSON lists | Python `eval`, text formulas | Safe to load from a file, and checkable |
| 5 | A missing fact makes a condition unknown | Treat as "no" | "No breach" must never come from missing data |
| 6 | Code moves the case; AI never chooses the path | AI router | Trust, audit and replay |
| 7 | New folder, page and database beside the old ones | Rewrite `/legal` in place | Always a working demo; recorded prompts stay valid |
| 8 | Two pages with similar features for a while | Merge now | Cheaper now. Remove `/legal` when `/work` covers it [A] |
| 9 | Blocks with permanent IDs | Paragraph positions (today) | Positions move when a paragraph is added; edits and rules then point to the wrong one |
| 10 | `{fact}` placeholders filled by code | AI writes values into the text | One date changes everywhere, and AI cannot mistype a number |
| 11 | Typing over a block removes its placeholder | Find the value again in the new text | Simple and honest. The block is marked when the fact changes |
| 12 | Approval tied to a fingerprint, limited to facts that matter | All facts; or a date | With all facts, adding the signer cancelled the approval. The walk-through in `06` found this |
| 13 | No approval is kept for "small" changes | Keep it for changes of wording only | Code cannot tell small from serious ("not"). Costs extra clicks |
| 14 | The client's "yes" is an approval recorded by the lawyer | A tick box | It must also belong to one version |
| 15 | Who asked decides what can be learned | Ask AI each time | Facts beat guesses. It fixes fault F3 |
| 16 | 3 people **and** 3 clients | Only people (today) | Stops one client's wish from becoming a rule. The number 3 is kept from today [A] |
| 17 | A lead may declare a rule, but not skip the test | Lead can do anything | One partner's word can be binding; a bad wording still needs a test |
| 18 | Contrast case required | Only "breaks nothing" | Finds rules that are too broad even when the saved cases are few |
| 19 | AI judge is advice only | Judge in the acceptance rule | Known bias and low exact agreement in the research |
| 20 | Contract and loan review for the demo | Contract and credit memo | The loan review differs more: date, sums, no document, independent review |
| 21 | No learning on loan ratings | Learn everywhere | Could learn optimism; results come months later |
| 22 | The system has no "send" function | Send after approval | Removes the risk completely |
| 23 | Recorded answers go to GitHub as a file | Commit `var/answers.db` | Only demo answers; readable; `var/` stays private. Invented data only |
| 24 | Several small tables | One JSON blob per topic (today) | Facts, versions and approvals need history and safe updates |
| 25 | Old data is imported later, read only | Convert now | Not needed for the demo, and it is the riskiest step |
| 26 | No login in the MVP | Password login | About 1 to 2 days [A] that the reviewers will not see. Stated openly |
| 27 | Second workflow before learning | Learning first | Answers the criticism first; `/app` already shows learning |
