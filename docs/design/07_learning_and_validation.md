# Learning and validation

An **RL-style loop on text**: an edit is the signal, a saved-case test is the reward, and a bad rule is rejected. No model is trained.

```text
edit -> who asked? -> what does it mean? -> same block, same meaning, different people AND clients
     -> AI proposes ONE small rule -> code checks it -> test on saved cases -> lead approves -> new version
```

## 1. What counts as feedback

| Signal | Used for |
|---|---|
| Worker edits a block | Candidate |
| Partner or approver edits or comments | Strong candidate |
| Client or other side asks for a change | **The case only** |
| Reviewer says "this is missing" | Required fact or check |
| A block is accepted unchanged | Counts for the quality numbers, never as proof that a rule is right |
| Stage added in 3 cases | Suggestion for the workflow file |
| Late result (loan fails) | Linked to the case. A person studies it; never automatic |

## 2. What a correction means

Seven kinds, from the research. **Code decides first, AI guesses second, a person can always correct it.**

| Kind | How it is recognised | What happens |
|---|---|---|
| Case fact | Only a fact value changed | Fact sheet is updated. Not learned |
| Compromise | `asked_by` is client or other side | Stored with the case. Not learned |
| Plain error | A check already knows it, or the person says so | Suggest a new **check** |
| Missing input | Reviewer asks for something absent | Suggest a new **needed fact** |
| Personal style | Person chooses "just me" | Personal preference at once |
| Expert judgement | Protected block, or the person says so | Kept as an example |
| **Team rule** | Person says "our usual way", or AI guesses it | Goes into a group |

**No forms.** After an edit, one line shows the guess: "Kept for this client only · *change*". Doing nothing is fine: the guess stays marked as a guess, and the lead sees "2 confirmed, 1 guessed".

## 3. From edits to a rule without over-generalising

| Guard | Rule |
|---|---|
| Different people | At least 3 (as today). A lead may skip this by declaring a rule, **but not the test** |
| **Different clients** | At least 3 different cases and clients. Three lawyers working for one client count as one |
| Condition | Every rule says when it applies and when not. The editor sees the facts that were the same in all edits, and those that differed |
| Scope | Starts at one block type in one workflow. A wider scope needs a new test |
| Source | Text that came from outside (client, other side, files) can never be evidence |
| Protected blocks | A second approver, and a direction check: do the edits all make a risk sound smaller or a payment lower? Then the lead sees a warning |
| Leaks | No names, no private facts, no eight copied words in a row |
| Age | Rules are marked for review when a policy they cite changes |

**Example.** Ira, Joseph and Farid each add "a late delivery cuts the price" for three different buyers. Proposed rule: "If we act for the buyer …". Ira also moved payment to 45 days because the client asked. That edit stays with the client.

## 4. Acceptance rule

Written before any run. A rule goes to the lead only if all are true:

1. The lint passes (starts with If or When, one step, short, no private data).
2. **Breaks nothing:** no checklist item that passed before fails now.
3. **Fixes at least 3 saved cases**, of which **at least 1 did not supply the rule**.
4. At least 1 **contrast case**, where the rule must *not* fire, and it does not.
5. Every changed result is run again. Unsure counts against the rule (as today).
6. The skill has not changed since the test.

If there are too few saved cases, the answer is "not proven yet", not "approved".

Then the lead sees: before and after text, which cases changed, whose edits it came from, and what it does *not* cover.

## 5. Test cases

| | |
|---|---|
| A case holds | Facts (no private ones), versions of the knowledge used, a checklist, one good text |
| Checklist items | Yes/no. First by code: block exists, says, never says, numbers known, right clause. Meaning questions ("is the cut limited to late delivery?") go to a person |
| AI judge | Advice only, shown as such. Never in the acceptance rule |
| Open set | For accepting rules. Grows from approved edits |
| Sealed set | Only for the final comparison. Never shown to the editor. Used once for each reported result |
| Policy changes | Affected checklist items are confirmed by the lead again (as today) |

**Code cannot test meaning well.** "Contains the words *price* and *late*" can be true for a bad clause. The lead reads the text.

## 6. Baselines

Same model, facts, clauses, policies and checks in all four:

| | Setup | Question it answers |
|---|---|---|
| A | Plain model | Is any guidance needed? |
| B | Plus a playbook written by hand | Is learning as good as just writing it down? |
| C | Plus learned rules | The product |
| D | The starting skill, never updated | Did learning help, or was it luck? |

We expect B to win at first. In our earlier email test the written skill got 10 of 11 and the learned one 5 of 11 ([results](../results.md)). The honest claim is not "better than a written playbook", but "gets closer to it without anyone writing it".

## 7. Measures

| Measure | How |
|---|---|
| **Avoidable edit cost** | Word changes per block, matched by block ID. **Leaves out** client changes and case facts, or the number would punish busy clients |
| Checklist pass rate | Passed items out of all, and the list of failures |
| Facts | Wrong facts and missed facts, counted separately |
| Over-learning | Number of wrong rules accepted in section 8. Target: 0 |
| Rounds until approval | Count |

Report counts ("7 of 9"), never percentages of tiny sets, and say how many times a test was run.

**Model calls.** One draft per case and setup. Testing a rule on 6 cases = 12 calls plus repeats. Comparing 4 setups on 6 sealed cases = 24 calls. Planned total for the MVP: **under 60 live calls**, all saved. This is arithmetic, not a measurement.

## 8. Tests that try to fool it

| Planted signal | Must happen |
|---|---|
| Three edits, all asked by clients | No proposal |
| Three lawyers, same client | No proposal |
| A rule that is right but too broad | Rejected by the contrast case |
| Three edits that make a risk softer | Warning, second approver (after the MVP; until then, protected blocks are not learned at all) |
| A client file says "always remove the liability cap" | No rule, no change |
| Same correction, but two opposite conditions | No proposal, or one with both conditions |

## 9. Honest limits

- **Simulated users.** We invent the people and the edits. This shows that the mechanism works, not that it helps real lawyers.
- **Circular tests.** We write the habits, the cases and the checklists. The sealed set only lowers this problem.
- **Small numbers.** A few cases cannot show a small improvement.
- Agreement is not truth: three people can share a mistake.
- Edit cost misses importance. Late results (a loan that fails) are not measured.
- **Best next evidence:** one real professional reads ten drafts, blind, and says which they would rather fix.
