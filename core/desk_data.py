"""Fictional law firm for the legal desk. No real client, case or law appears here; the rules are the firm's own invented policies."""
FIRM = "Tamarind Law (fictional firm)"
TEAMS = {"property": "Property team", "employment": "Employment team", "finance": "Finance & Credit team", "firm": "Whole firm"}
PEOPLE = {
    "ira": {"name": "Ira", "role": "lawyer", "dept": "property"},
    "joseph": {"name": "Joseph", "role": "lawyer", "dept": "property"},
    "nandini": {"name": "Nandini", "role": "lead", "dept": "property"},
    "farid": {"name": "Farid", "role": "lawyer", "dept": "employment"},
    "grace": {"name": "Grace", "role": "lead", "dept": "employment"},
    "ananya": {"name": "Ananya", "role": "analyst", "dept": "finance"},
    "vikram": {"name": "Vikram", "role": "lead", "dept": "finance"},
    "asha": {"name": "Asha", "role": "admin", "dept": "firm"}}  # looks after every team's skills and policies, but opens no client folder

# "hide": the real words never go to the AI. Each one is replaced by its label, and put back in the finished draft.
MATTERS = {
    "M1": {"title": "Corner Cafe, unpaid rent", "owner": "ira", "hide": {"[CLIENT]": "Lakeview Holdings", "[TENANT]": "Corner Cafe", "[PREMISES]": "Shop 4, 12 Lake Road"}},
    "M2": {"title": "Bluebird Studio, new lease", "owner": "ira", "hide": {"[CLIENT]": "Bluebird Studio", "[LANDLORD]": "Orchard Estates", "[PREMISES]": "Unit 9, Mill Yard"}},
    "M3": {"title": "Old Mill Bakery, unpaid rent", "owner": "joseph", "hide": {"[CLIENT]": "Harbour Properties", "[TENANT]": "Old Mill Bakery", "[PREMISES]": "2 Quay Street"}},
    "M4": {"title": "Northgate Stores, staff dispute", "owner": "farid", "hide": {"[CLIENT]": "Northgate Stores", "[EMPLOYEE]": "Dara Quill"}}}


def _doc(title, matter, text):
    owner = MATTERS[matter]["owner"]
    return {"type": "document", "title": title, "text": text, "scope": "personal", "owner": owner, "dept": PEOPLE[owner]["dept"], "matter": matter}


def _policy(title, text, dept, by, scope="department"):
    return {"type": "policy", "title": title, "text": text, "scope": scope, "owner": by, "dept": dept}


def _in(key, label, question, reason, options=()):
    return {"key": key, "label": label, "question": question, "reason": reason, "options": list(options)}


ITEMS = {
    "P1": _policy("Reply date", "Every letter to the other side gives a clear date or number of days for a reply.", "property", "nandini", "organisation"),
    "P2": _policy("No promises", "Never tell anyone that a result is certain, and never threaten a step the client has not approved.", "employment", "grace", "organisation"),
    "P3": _policy("Time to pay", "A rent arrears notice gives the tenant at least 14 days to pay before any further step.", "property", "nandini"),
    "P4": _policy("Exact amount", "A rent arrears notice states the exact amount owed, the months it covers and how to pay.", "property", "nandini"),
    "P5": _policy("Lease review points", "A lease review covers rent, length, renewal, ending early, repairs and deposit, and says which of these the lease does not mention.", "property", "nandini"),
    "P6": _policy("Final warnings", "A final warning letter needs the Employment lead's approval before it is sent.", "employment", "grace"),
    "D1": _doc("Corner Cafe lease, key terms", "M1", "Tenant: Corner Cafe\nPremises: Shop 4, 12 Lake Road\nMonthly rent: Rs 85,000, due on the 5th\nLease ends: 31 March 2028\nNotices: in writing, delivered to the premises"),
    "D2": _doc("Corner Cafe rent ledger", "M1", "Unpaid months: September, October and November 2026\nAmount owed: Rs 2,55,000\nLast payment received: 4 August 2026"),
    "D3": _doc("Bluebird Studio draft lease", "M2", "Tenant: Bluebird Studio\nLandlord: Orchard Estates\nPremises: Unit 9, Mill Yard\nMonthly rent: Rs 60,000, rising 7% each year\nLength: 5 years\nEnding early: only the landlord may end the lease early, with 3 months' notice\nRepairs: the tenant pays for all repairs, including the roof\nDeposit: 6 months' rent"),
    "D4": _doc("Old Mill Bakery notice, sent", "M3", "Notice to Old Mill Bakery at 2 Quay Street for Harbour Properties. Amount owed: Rs 1,92,500 for May to July 2026. The bakery paid in full 9 days after this letter."),
    "D5": _doc("Northgate Stores update, sent", "M4", "Update to Northgate Stores about Dara Quill: the meeting is done, the notes are agreed, and the next step is a written reply by Friday."),
    "N1": {"type": "note", "title": "Tone that gets rent paid", "scope": "department", "owner": "joseph", "dept": "property", "based_on": ["D4"],
           "text": "Open a rent arrears notice politely and state the amount in the first paragraph. Offer a call before mentioning any further step."},
    "N2": {"type": "note", "title": "Plain words for letters", "scope": "organisation", "owner": "grace", "dept": "employment",
           "text": "Use short sentences. Write 'ending the lease' and not 'determination of the term'. Put one point in each paragraph."},
    "S1": {"type": "skill", "title": "Rent arrears notice", "description": "Write a first notice or letter to a tenant who has not paid rent.", "scope": "department", "owner": "joseph", "dept": "property",
           "text": "State the unpaid amount and the months it covers in the first paragraph.\nGive the time to pay that the firm's policy requires.\nSay exactly how to pay.\nOffer a call to agree a payment plan.\nMention a further step only if the client has approved it.",
           "inputs": [_in("tenant", "Tenant", "Who is the tenant?", "The notice is addressed to them."),
                      _in("premises", "Premises", "Which premises does the lease cover?", "The notice must say which lease it is about."),
                      _in("amount", "Amount owed", "What exact amount is unpaid?", "Firm policy needs the exact amount."),
                      _in("months", "Unpaid months", "Which months are unpaid?", "Firm policy needs the months."),
                      _in("pay", "How to pay", "How should the tenant pay?", "Firm policy needs this in the notice."),
                      _in("next", "Approved next step", "What has the client approved if the tenant does not pay?", "The letter must not threaten a step the client has not approved.", ["Nothing yet", "End the lease", "Start a claim for the money"])],
           "uses": ["P3", "P4"], "based_on": ["D4"]},
    "S2": {"type": "skill", "title": "Lease review summary", "description": "Review a lease and summarise its main terms and risks for the client.", "scope": "department", "owner": "nandini", "dept": "property",
           "text": "Give one short paragraph for each point in the firm's review policy.\nAfter each point, say if it helps our client, is neutral, or is a risk, and give the reason from the lease itself.\nEnd with the three changes to ask for first.",
           "inputs": [_in("side", "Our client is", "Is our client the tenant or the landlord?", "A term that is good for one side is a risk for the other.", ["The tenant", "The landlord"]),
                      _in("rent", "Monthly rent", "What is the monthly rent?", "The summary starts with it.")],
           "uses": ["P5"], "based_on": []},
    "S3": {"type": "skill", "title": "Client update letter", "description": "Write a short update to a client about what happened in their case and what comes next.", "scope": "organisation", "owner": "grace", "dept": "employment",
           "text": "Say what happened, in one paragraph.\nSay what it means for the client, without promising a result.\nSay the next step, who does it and by when.\nEnd with the one thing you need from the client, or say that nothing is needed.",
           "inputs": [_in("happened", "What happened", "What happened since the last update?", "The update is about this."),
                      _in("step", "Next step", "What is the next step, and by when?", "Clients ask this first.")],
           "uses": ["P2"], "based_on": []},
    "S4": {"type": "skill", "title": "Final warning letter", "description": "Write a final warning letter to an employee.", "scope": "department", "owner": "grace", "dept": "employment",
           "text": "Name the earlier warnings and their dates.\nState what must change and by when.\nSay who approved the letter.",
           "inputs": [_in("warnings", "Earlier warnings", "Which earlier warnings were given, and when?", "The letter must name them.")], "uses": ["P6"], "based_on": []}}
# Client work (core/flow.py). "flow": True keeps these out of the older task prompts, so their recorded answers still replay.
ITEMS |= {
    "P7": {**_policy("Deposit rule", "A shop lease deposit is never less than two months' rent.", "property", "nandini"), "flow": True},
    "P8": {**_policy("Insurance rule", "Every lease summary says who insures the building.", "property", "nandini"), "flow": True},
    "S5": {"type": "skill", "title": "Shop lease summary", "description": "Our usual way to write a shop lease summary for a client after the first meeting.", "scope": "department", "owner": "nandini", "dept": "property", "flow": True,
           "text": "Start with the parties and the property.\nFor a new company tenant, ask whether anyone guarantees the rent personally.\nSplit repairs into inside and outside, and say who does each.\nSay who pays for insurance in its own paragraph.\nOffer the tenant a break at year 3, with six months' notice.\nKeep each point to one short paragraph in plain words.",
           "inputs": [], "uses": ["P7", "P8"], "based_on": []},
    "P9": {**_policy("Audit rule", "Facilities above Rs 2 Cr require audited FY statements before approval.", "finance", "vikram"), "flow": True},
    "S6": {"type": "skill", "title": "Credit review brief", "description": "Standard workflow to evaluate a corporate credit facility and flag covenant risks.", "scope": "department", "owner": "vikram", "dept": "finance", "flow": True,
           "text": "State the borrower, facility amount, and purpose in paragraph one.\nCheck DSCR against the 1.25x firm threshold and highlight any shortfall.\nList proposed collateral and personal or parent guarantees.\nNote any missing audited statements as a mandatory hold.\nKeep each point concise and grounded in the financial packet.",
           "inputs": [], "uses": ["P9"], "based_on": []},
    "P10": {**_policy("Liability cap rule", "Every vendor NDA or service agreement must state a clear liability cap and governing law.", "property", "nandini"), "flow": True},
    "S7": {"type": "skill", "title": "Vendor NDA & risk review", "description": "Review incoming counterparty NDAs for confidentiality term, liability cap, and governing law.", "scope": "department", "owner": "nandini", "dept": "property", "flow": True,
           "text": "Identify both parties, mutual vs. one-way scope, and confidential term.\nVerify whether a liability cap and governing law are explicitly stated.\nFlag any uncapped indemnity or perpetual restriction for Lead review.\nSummarise recommended redlines in plain bullet points.",
           "inputs": [], "uses": ["P10"], "based_on": []},
    "P11": {**_policy("KYC & retainer cap", "Retainers above Rs 2,00,000 require verified entity KYC and Lead sign-off before invoicing.", "property", "nandini"), "flow": True},
    "S8": {"type": "skill", "title": "Client retainer & credit check", "description": "Onboard a new client retainer, verify KYC/billing terms, and route high-value retainers for approval.", "scope": "department", "owner": "nandini", "dept": "property", "flow": True,
           "text": "State the client entity, retainer fee, and billing cycle.\nCheck whether KYC and tax registration IDs are present.\nRoute retainers above Rs 2,00,000 to the Team Lead for sign-off.\nConfirm payment terms in one short closing paragraph.",
           "inputs": [], "uses": ["P11"], "based_on": []}}
POLICY_UPDATE ={"id": "P3", "text": "A rent arrears notice gives the tenant at least 21 days to pay before any further step."}
EXAMPLES = ["Write a first notice to the Corner Cafe about the rent they have not paid.", "Review the Bluebird Studio lease and tell me the main risks."]
