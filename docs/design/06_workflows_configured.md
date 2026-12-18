# Three workflows, one engine

All three are data for the same ten stage blocks. Firms, people, rules and numbers are invented. Not legal or financial advice.

| | Contract (lawyer, L1) | Yearly loan review (credit analyst, F2) | Coverage doubt (claims adjuster, C2) |
|---|---|---|---|
| Starts from | A person | **A date** | **Another case** |
| First stage | Screening call | Waiting for figures | A written concern |
| Main output | Contract with clauses | **A decision**; a note only if something changed | Letters |
| Numbers | Few | Calculated by code | Deadlines |
| Changes asked by | Client, other side, partner | Approver, independent reviewer | Legal |
| Approval | Partner **and** client, for the same version | By loan size and result, then an independent team | Higher authority, then legal |
| Can end with no document | No | **Yes** | Yes, if the claim is paid |

## 1. Supply contract

```text
screen -> meet -> facts -> start_point -> draft -> partner -> to_client -> client_ok -> other_side -> sign -> file
 H         H       HA       HA             AR  ^     H   |      H            H  |          H  |        H       A
                                               |         v                      v             v
                                               +------ revise (AR) <------------+-------------+
```

```json
{"id": "supply_contract", "version": 1, "title": "Supply contract for a client", "team": "commercial",
 "trigger": {"type": "person"},
 "facts": [
  {"key": "client", "label": "Client", "type": "text", "private": true, "ask": "Who is our client?", "why": "The contract names both sides."},
  {"key": "other_side", "label": "Other side", "type": "text", "private": true, "ask": "Who is the other side?", "why": "Needed for the conflict check."},
  {"key": "conflict_clear", "label": "Conflict check", "type": "yesno", "ask": "Is the conflict check clear?", "why": "We may not act without it.", "ask_who": "worker"},
  {"key": "our_side", "label": "We act for", "type": "choice", "options": ["buyer", "seller"], "ask": "Is our client the buyer or the seller?", "why": "It decides who carries each risk."},
  {"key": "goods", "label": "Goods", "type": "text", "ask": "What is being supplied?", "why": "The contract describes it."},
  {"key": "price", "label": "Price", "type": "money", "ask": "What is the price, and for what quantity?", "why": "Price clause."},
  {"key": "payment_days", "label": "Days to pay", "type": "number", "ask": "How many days to pay after the invoice?", "why": "Payment clause and payment policy."},
  {"key": "delivery_date", "label": "First delivery", "type": "date", "ask": "When does delivery start?", "why": "Used in several clauses."},
  {"key": "delivery_place", "label": "Delivery place", "type": "text", "ask": "Where are the goods delivered? More than one place?", "why": "Clients often mention a second place late."},
  {"key": "liability_cap", "label": "Liability cap", "type": "money", "ask": "What is the most that each side should pay if things go wrong?", "why": "Policy CP1 asks for a cap."},
  {"key": "governing_law", "label": "Governing law", "type": "text", "ask": "Which country's law applies?", "why": "Never guessed."},
  {"key": "warranty_months", "label": "Warranty", "type": "number", "ask": "How many months of warranty?", "why": "Only if we act for the buyer.", "when": {"eq": ["our_side", {"is": "buyer"}]}},
  {"key": "start_item", "label": "Starting point", "type": "text", "ask": "Which template or precedent do we start from?", "why": "It must fit our side and the law."},
  {"key": "signer", "label": "Who signs", "type": "text", "private": true, "ask": "Who signs, and may they sign?", "why": "Checked by a person at signing. Not part of the contract text."}],
 "artifacts": [{"id": "contract", "title": "Supply contract", "reader": "client and other side", "blocks": [
  {"type": "parties", "title": "Parties"}, {"type": "goods", "title": "Goods"}, {"type": "price", "title": "Price and payment"},
  {"type": "delivery", "title": "Delivery"}, {"type": "warranty", "title": "Warranty", "when": {"eq": ["our_side", {"is": "buyer"}]}},
  {"type": "liability", "title": "Liability", "risk": true}, {"type": "law", "title": "Governing law"}, {"type": "signatures", "title": "Signatures"}]}],
 "stages": [
  {"id": "screen", "name": "Screening call", "kind": "triage", "mode": "human", "does": "decide", "who": "owner", "locked": true,
   "sets": ["client", "other_side", "conflict_clear"], "outcomes": {"New client, go on": "meet", "Known client, go on": "facts", "We cannot act": "end"}},
  {"id": "meet", "name": "Client meeting", "kind": "converse", "mode": "human", "does": "capture", "who": "owner", "next": "facts"},
  {"id": "facts", "name": "Facts and gaps", "kind": "gather", "mode": "assisted", "does": "extract", "who": "owner",
   "needs": ["conflict_clear"], "uses": [{"kind": "case_file"}], "next": "start_point"},
  {"id": "start_point", "name": "Choose a starting point", "kind": "find", "mode": "assisted", "does": "choose", "who": "owner",
   "needs": ["our_side", "governing_law"], "uses": [{"kind": "template", "tags": ["supply"]}, {"kind": "precedent", "tags": ["supply"]}], "sets": ["start_item"], "next": "draft"},
  {"id": "draft", "name": "First draft", "kind": "produce", "mode": "draft", "does": "draft", "who": "owner", "artifact": "contract",
   "needs": ["goods", "price", "payment_days", "delivery_date", "delivery_place", "liability_cap", "start_item"], "wants": ["warranty_months"],
   "uses": [{"kind": "policy", "tags": ["contract"]}, {"kind": "skill", "id": "S11"}, {"kind": "clause", "tags": ["supply"]}, {"kind": "personal"}],
   "checks": [
    {"check": "required_blocks", "level": "block"}, {"check": "no_unknown_numbers", "level": "warn"}, {"check": "no_empty_placeholders", "level": "block"},
    {"check": "fact_rule", "level": "block", "policy": "CP2", "args": {"rule": {"ge": ["payment_days", 14]}}},
    {"check": "block_never_says", "level": "block", "policy": "CP1", "args": {"block": "liability", "any_of": ["unlimited"]}}],
   "next": "partner"},
  {"id": "partner", "name": "Partner review", "kind": "review", "mode": "human", "does": "approve", "who": "lead", "artifact": "contract", "locked": true,
   "gate": {"by": [{"role": "lead"}], "not_by": ["owner"]}, "outcomes": {"Approve": "to_client", "Ask for changes": "revise"}},
  {"id": "to_client", "name": "Send to the client", "kind": "deliver", "mode": "human", "does": "deliver", "who": "owner", "artifact": "contract", "requires": ["partner"], "next": "client_ok"},
  {"id": "client_ok", "name": "Client's answer", "kind": "decide", "mode": "human", "does": "approve", "who": "owner", "artifact": "contract", "locked": true,
   "gate": {"by": [{"role": "client", "recorded_by": "owner"}]}, "outcomes": {"Client agrees": "other_side", "Client wants changes": "revise"}},
  {"id": "other_side", "name": "Other side", "kind": "converse", "mode": "human", "does": "decide", "who": "owner",
   "outcomes": {"Agreed as it is": "sign", "They want changes": "revise"}},
  {"id": "revise", "name": "Changes", "kind": "revise", "mode": "draft", "does": "revise", "who": "owner", "artifact": "contract",
   "uses": [{"kind": "policy", "tags": ["contract"]}, {"kind": "clause", "tags": ["supply"]}],
   "checks": [{"check": "fact_rule", "level": "block", "policy": "CP2", "args": {"rule": {"ge": ["payment_days", 14]}}},
              {"check": "block_never_says", "level": "block", "policy": "CP1", "args": {"block": "liability", "any_of": ["unlimited"]}}], "next": "partner"},
  {"id": "sign", "name": "Signing", "kind": "deliver", "mode": "human", "does": "deliver", "who": "owner", "artifact": "contract", "needs": ["signer"], "requires": ["partner", "client_ok"], "next": "file"},
  {"id": "file", "name": "Close the file", "kind": "archive", "mode": "auto", "does": "file", "next": "end"}],
 "on_revision": {"client": "revise", "other_side": "revise", "lead": "revise", "owner": "revise"},
 "exits": [{"name": "Another meeting", "who": "owner", "to": "meet"}],
 "protected": ["liability"]}
```

### How the human-only stages work

| | Screening call and client meeting |
|---|---|
| **Before** (prepare) | The engine lists facts that later stages need and nobody has confirmed. It shows them as questions with the reason. For the screening call it shows only three, because a lawyer should learn no more than needed at that point |
| **During** | **Nothing.** The system does not join, record, speak or suggest |
| **After** (capture) | The lawyer pastes notes or adds a file |
| **Structure** | AI suggests facts with the line they came from. Code drops any fact whose line does not say it. The lawyer confirms |
| **Gaps** | "Did not talk about warranty" stays a gap. The list becomes the questions for the next call |

### One change, step by step

1. The partner approved version 2 and it went to the client. The client writes: "Could we pay after 45 days? And there is a second warehouse."
2. The case goes to `revise`. AI proposes one change to block *price*. The warehouse has no address, so it becomes a **question**, not a text.
3. The lawyer accepts the change. Version 3 has a new fingerprint, so the partner's approval no longer counts.
4. `to_client` refuses to run until the partner approves version 3.
5. The edit is stored with `asked_by: client`, so it **cannot** become a team rule.

## 2. Yearly loan review

```text
figures -> read -> test -> rating -+-> explain (AR) --> sign_off -+-> independent -> act -+-> file
  H         HA      A       H      |                      H   ^   |       H           H   |     A
                                   +-- nothing changed -------+   +-- nothing changed ----|---> file
                                                                                          +-> waiver -> waiver_ok -> waiver_send -> file
```

```json
{"id": "loan_review", "version": 1, "title": "Yearly loan review", "team": "credit",
 "trigger": {"type": "date", "fact": "review_due", "open_days_before": 30},
 "facts": [
  {"key": "borrower", "label": "Borrower", "type": "text", "private": true, "ask": "Who is the borrower?", "why": "From the loan record.", "ask_who": "record"},
  {"key": "loan_amount", "label": "Loan amount", "type": "money", "ask": "What is the loan amount?", "why": "It decides who approves.", "ask_who": "record"},
  {"key": "current_rating", "label": "Rating now (1 best, 8 worst)", "type": "number", "ask": "What is the current rating?", "why": "To compare.", "ask_who": "record"},
  {"key": "debt_limit", "label": "Highest debt to earnings allowed", "type": "number", "ask": "Which limit is in this loan agreement?", "why": "Each agreement has its own."},
  {"key": "debt_means", "label": "What counts as debt", "type": "text", "ask": "How does this agreement define debt?", "why": "A wrong definition makes the test wrong."},
  {"key": "accounts_due", "label": "Accounts due", "type": "date", "ask": "When were the accounts due?", "why": "Late accounts are a warning."},
  {"key": "accounts_received", "label": "Accounts received", "type": "date", "ask": "When did they arrive?", "why": "Late accounts are a warning."},
  {"key": "total_debt", "label": "Total debt", "type": "money", "ask": "Total debt, by this agreement's definition?", "why": "Covenant test."},
  {"key": "earnings", "label": "Earnings before interest, tax and depreciation", "type": "money", "ask": "What are the earnings?", "why": "Covenant test."},
  {"key": "last_debt", "label": "Total debt last year", "type": "money", "ask": "Total debt last year?", "why": "To show the change.", "ask_who": "record"},
  {"key": "main_reason", "label": "Why it changed", "type": "text", "ask": "Why did the figures change? Who said so?", "why": "The most often missing part of a review.", "ask_who": "customer"},
  {"key": "new_rating", "label": "Proposed rating", "type": "number", "ask": "Which rating do you propose?", "why": "A person decides."},
  {"key": "rating_reason", "label": "Reason for the rating", "type": "text", "ask": "Why this rating, also if it stays the same?", "why": "Next year's reader needs it."}],
 "artifacts": [
  {"id": "note", "title": "Review note", "reader": "approver", "blocks": [
   {"type": "result", "title": "Result on one line"}, {"type": "figures", "title": "Figures", "kind": "table"},
   {"type": "what_changed", "title": "What changed and why"}, {"type": "risks", "title": "Risks", "risk": true}, {"type": "proposal", "title": "Proposal"}]},
  {"id": "waiver_letter", "title": "Waiver letter", "reader": "borrower", "blocks": [
   {"type": "breach", "title": "What was not met"}, {"type": "waiver", "title": "What we accept this time", "risk": true}, {"type": "conditions", "title": "Conditions"}]}],
 "stages": [
  {"id": "figures", "name": "Wait for the new figures", "kind": "gather", "mode": "human", "does": "capture", "who": "owner",
   "clock": "accounts_reminder", "next": "read"},
  {"id": "read", "name": "Read the figures", "kind": "gather", "mode": "assisted", "does": "extract", "who": "owner", "uses": [{"kind": "case_file"}], "next": "test"},
  {"id": "test", "name": "Test the covenants", "kind": "analyse", "mode": "auto", "does": "compute", "locked": true,
   "needs": ["debt_limit", "debt_means", "total_debt", "earnings", "last_debt", "accounts_due", "accounts_received"],
   "compute": {"debt_ratio": {"div": ["total_debt", "earnings"]}, "breach": {"gt": ["debt_ratio", "debt_limit"]},
               "days_late": {"sub": ["accounts_received", "accounts_due"]}, "debt_growth": {"div": [{"sub": ["total_debt", "last_debt"]}, "last_debt"]}},
   "next": "rating"},
  {"id": "rating", "name": "Keep or change the rating", "kind": "decide", "mode": "human", "does": "decide", "who": "owner", "locked": true,
   "needs": ["current_rating"], "sets": ["new_rating", "rating_reason"],
   "outcomes": {"Save my proposal": [
     {"when": {"any": [{"eq": ["breach", {"is": "yes"}]}, {"gt": ["days_late", 14]}, {"gt": ["debt_growth", 0.1]}, {"ne": ["new_rating", "current_rating"]}]}, "to": "explain"},
     {"to": "sign_off"}]}},
  {"id": "explain", "name": "Write the review note", "kind": "produce", "mode": "draft", "does": "draft", "who": "owner", "artifact": "note",
   "needs": ["main_reason", "rating_reason"], "uses": [{"kind": "policy", "tags": ["credit"]}, {"kind": "skill", "id": "S21"}, {"kind": "template", "tags": ["review"]}],
   "checks": [{"check": "required_blocks", "level": "block"}, {"check": "no_unknown_numbers", "level": "block"},
              {"check": "block_must_say", "level": "block", "policy": "LP3", "args": {"block": "result", "when": {"eq": ["breach", {"is": "yes"}]}, "any_of": ["breach", "not met"]}}],
   "next": "sign_off"},
  {"id": "sign_off", "name": "Approval", "kind": "review", "mode": "human", "does": "approve", "who": "approver", "artifact": "note", "locked": true,
   "gate": {"by": [{"when": {"any": [{"gt": ["loan_amount", 50000000]}, {"eq": ["breach", {"is": "yes"}]}, {"gt": ["new_rating", "current_rating"]}]}, "role": "credit_approver"}, {"role": "lead"}], "not_by": ["owner"]},
   "outcomes": {"Approve": [{"when": {"any": [{"eq": ["breach", {"is": "yes"}]}, {"gt": ["new_rating", "current_rating"]}]}, "to": "independent"}, {"to": "file"}], "Ask for changes": "rating"}},
  {"id": "independent", "name": "Independent review", "kind": "review", "mode": "human", "does": "approve", "who": "reviewer", "artifact": "note", "locked": true,
   "gate": {"by": [{"role": "independent_reviewer"}], "not_by": ["owner", "sign_off"]}, "outcomes": {"Agree": "act", "Disagree": "rating"}},
  {"id": "act", "name": "What do we do?", "kind": "decide", "mode": "human", "does": "decide", "who": "owner", "outcomes": {"No action": "file", "Accept the breach this time": "waiver"}},
  {"id": "waiver", "name": "Waiver letter", "kind": "produce", "mode": "draft", "does": "draft", "who": "owner", "artifact": "waiver_letter",
   "uses": [{"kind": "clause", "tags": ["waiver"]}], "checks": [{"check": "required_blocks", "level": "block"}], "next": "waiver_ok"},
  {"id": "waiver_ok", "name": "Approve the letter", "kind": "review", "mode": "human", "does": "approve", "who": "approver", "artifact": "waiver_letter", "locked": true,
   "gate": {"by": [{"role": "credit_approver"}], "not_by": ["owner"]}, "outcomes": {"Approve": "waiver_send", "Ask for changes": "waiver"}},
  {"id": "waiver_send", "name": "Send the letter", "kind": "deliver", "mode": "human", "does": "deliver", "who": "owner", "artifact": "waiver_letter", "requires": ["waiver_ok"], "next": "file"},
  {"id": "file", "name": "File and set next year's date", "kind": "archive", "mode": "auto", "does": "file", "next": "end"}],
 "on_revision": {"approver": "rating", "reviewer": "rating"},
 "exits": [{"name": "Move to the problem loan team", "who": "owner", "starts": "problem_loan"}],
 "protected": ["risks", "new_rating", "waiver"]}
```

**Two loans, same file**

| | Quiet loan | Loan in trouble |
|---|---|---|
| Debt / earnings | 60,000,000 / 20,000,000 = 3.0, limit 3.5 | 84,000,000 / 20,000,000 = 4.2, limit 3.5: **breach** |
| Accounts late | 0 days | 21 days |
| Path | figures, read, test, rating, sign_off, file | … rating, **explain**, sign_off by the *credit approver*, **independent**, act, waiver … |
| AI draft | None | Review note, waiver letter |
| Result | "No change", with the reason saved | Decision, note and letter |

**Human-only parts here:** the call to a worried owner, the rating, both approvals. Before the call, the system shows the odd figures as questions ("Debt rose by 40%. Why?"). It never proposes the rating by itself, because officers can be too optimistic, and a rating learned from edits could copy that.

## 3. Coverage doubt on a claim (short)

```json
{"id": "coverage_doubt", "version": 1, "title": "Coverage doubt", "team": "claims",
 "trigger": {"type": "case", "from": "property_claim"},
 "facts": [
  {"key": "concern", "label": "What does not fit", "type": "text", "ask": "Which facts do not fit? Facts only, no conclusions.", "why": "Only facts belong in the file."},
  {"key": "clause", "label": "Policy clause", "type": "text", "ask": "Which exact clause applies?", "why": "A denial must name it."},
  {"key": "evidence", "label": "Evidence", "type": "text", "ask": "Which evidence supports each reason?", "why": "Someone else must be able to follow it."}],
 "artifacts": [{"id": "update_letter", "title": "Letter: we need more time", "reader": "policyholder", "blocks": [{"type": "why_longer", "title": "Why it takes longer"}, {"type": "next_date", "title": "When we write again"}]},
  {"id": "denial_letter", "title": "Decision letter", "reader": "policyholder", "blocks": [{"type": "decision", "title": "Our decision", "risk": true}, {"type": "reasons", "title": "Reasons and clause", "risk": true}, {"type": "rights", "title": "How to object"}]}],
 "stages": [
  {"id": "concern", "name": "Write down the concern", "kind": "intake", "mode": "human", "does": "decide", "who": "owner", "sets": ["concern"], "outcomes": {"Look into it": "tell", "It was a mistake": "end"}},
  {"id": "tell", "name": "Letter: more time", "kind": "produce", "mode": "draft", "does": "draft", "who": "owner", "artifact": "update_letter", "clock": "tell_policyholder",
   "checks": [{"check": "block_never_says", "level": "block", "args": {"block": "why_longer", "any_of": ["fraud", "suspect"]}}], "next": "tell_ok"},
  {"id": "tell_ok", "name": "Check the letter", "kind": "review", "mode": "human", "does": "approve", "who": "lead", "artifact": "update_letter", "gate": {"by": [{"role": "lead"}], "not_by": ["owner"]}, "outcomes": {"Approve": "tell_send", "Ask for changes": "tell"}},
  {"id": "tell_send", "name": "Send the letter", "kind": "deliver", "mode": "human", "does": "deliver", "who": "owner", "artifact": "update_letter", "requires": ["tell_ok"], "next": "look"},
  {"id": "look", "name": "Interviews and evidence", "kind": "converse", "mode": "human", "does": "capture", "who": "owner", "next": "cover"},
  {"id": "cover", "name": "Decide on cover", "kind": "decide", "mode": "human", "does": "approve", "who": "higher_authority", "locked": true, "needs": ["clause", "evidence"],
   "gate": {"by": [{"role": "higher_authority"}], "not_by": ["owner"]}, "outcomes": {"Pay": "end", "Refuse": "letter", "Need more": "look"}},
  {"id": "letter", "name": "Decision letter", "kind": "produce", "mode": "draft", "does": "draft", "who": "owner", "artifact": "denial_letter", "uses": [{"kind": "skill", "id": "S31"}, {"kind": "policy", "tags": ["claims"]}],
   "checks": [{"check": "required_blocks", "level": "block"}], "next": "legal"},
  {"id": "legal", "name": "Legal review", "kind": "review", "mode": "human", "does": "approve", "who": "legal", "artifact": "denial_letter", "locked": true, "gate": {"by": [{"role": "legal"}], "not_by": ["owner"]}, "outcomes": {"Approve": "send", "Ask for changes": "letter"}},
  {"id": "send", "name": "Send the decision", "kind": "deliver", "mode": "human", "does": "deliver", "who": "owner", "artifact": "denial_letter", "requires": ["cover", "legal"], "next": "objection"},
  {"id": "objection", "name": "Does the policyholder object?", "kind": "monitor", "mode": "human", "does": "decide", "who": "owner", "outcomes": {"No": "file", "Yes": "fresh_look"}},
  {"id": "fresh_look", "name": "Review by someone not involved", "kind": "review", "mode": "human", "does": "approve", "who": "higher_authority", "locked": true, "gate": {"by": [{"role": "higher_authority"}], "not_by": ["owner", "cover"]}, "outcomes": {"Decision stays": "file", "Open again": "look"}},
  {"id": "file", "name": "Close the file", "kind": "archive", "mode": "auto", "does": "file", "next": "end"}],
 "on_revision": {"legal": "letter", "lead": "tell"}, "exits": [], "protected": ["decision", "reasons"]}
```

`clock` names a knowledge item such as `{"kind": "clock", "id": "tell_policyholder", "place": "Example State", "days": 20, "repeat_days": 45, "source": "fictional rule"}`. Another place needs another item, not another workflow.

## 4. What was checked

I ran the three files above through a small throwaway script (not part of the repo) that follows the rules in `05_data_model.md`. This shows that the *design* is consistent. It does not show that the product works.

| Check | Result |
|---|---|
| All three files pass the refusal rules | Yes, 12 stages each |
| Four files broken on purpose: automatic approval, signing without approval, a loop without a person, a stage that does not exist | All four refused |
| Contract: client changes, second approval, signing, end | Walks to the end |
| Contract: sending a changed version without the partner; changing the price after approval | Both refused |
| Contract: adding the signer after approval | Allowed, because the signer is not in the document |
| Quiet loan | Ends without a document, approved by the lead |
| Loan in trouble | The lead cannot approve; credit approver and independent reviewer must |
| Coverage doubt: refusing without a clause and evidence | Stopped, both are asked for |

**Not expressible in this schema:** two stages at the same time (several lawyers reading different documents, as in due diligence), and a vote by a committee with minutes. Both need new engine work, and are left out on purpose.
