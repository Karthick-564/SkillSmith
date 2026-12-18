"""Fictional work types and tasks for the legal desk. No real person, firm or law.

A work type is data, not code: what document it makes, what must be known first, which skill it follows,
which policies apply, and the stages it usually has. A task copies the stages when it starts; the person can add,
skip or remove stages in their own task. Changing a work type itself needs the team's lead."""

# Building blocks for stages. Every stage of every task is one of these.
STAGE_TYPES = {
    "notes": ("Notes & files", "Paste meeting notes or add files. The app lists the facts with the line they came from."),
    "ask": ("Ask the client", "Questions the app works out from what this work needs."),
    "draft": ("Draft", "The AI writes from the skill, the policies and the facts. You check every word."),
    "check": ("Check the policies", "The app checks what it can; you tick the rest."),
    "feedback": ("Feedback", "Changes from the client, a colleague or you. None at all is fine too."),
    "review": ("Review by the lead", "The team lead reads the draft and says it is fine, or what to change."),
    "send": ("Send", "Last checks, then the version is marked as sent."),
    "custom": ("Your own step", "A step you name, ticked off by hand."),
}
OTHER = "Other"
TOPICS = ["deposit", "break", "repairs", "insurance", "rent", "term", "guarantee", "other"]


def _stages(*types):
    return [{"type": t, "name": STAGE_TYPES[t][0]} for t in types]


LEASE_NEEDED = [
    ("Client", "Who is our client?", "The summary is written for them."),
    ("Landlord", "Who is the landlord?", "The summary must name both sides."),
    ("Property", "Which property is it?", "The summary must say which lease it is about."),
    ("Term", "How long is the lease, and from when?", "Every summary gives the length."),
    ("Rent", "What is the rent?", "Every summary gives the rent."),
    ("Deposit", "How much is the deposit?", "The deposit policy must be checked."),
    ("Repairs", "Who repairs what?", "The skill, step 3, needs it."),
    ("Insurance", "Who pays for building insurance?", "The insurance policy says every summary names who insures."),
    ("Guarantee", "Will anyone guarantee the rent personally?", "The skill, step 2, asks this for a new company tenant."),
]
UPDATE_NEEDED = [
    ("Client", "Who is our client?", "The letter is written to them."),
    ("What happened", "What happened since the last update?", "The skill, step 1, starts with it."),
    ("Next step", "What is the next step?", "The skill, step 3, needs it."),
    ("By when", "By when will the next step happen?", "Clients ask this first."),
    ("Needed from client", "Do we need anything from the client?", "The skill, step 4, ends with it."),
]

WORKTYPES = {
    "lease": {"title": "Shop lease summary", "domain": "Legal", "team": "property", "skill": "S5", "policies": [], "doc": "Lease summary", "needed": LEASE_NEEDED,
              "stages": _stages("notes", "ask", "draft", "check", "feedback", "send"),
              # a topic of the client's accepted changes -> a word that finds the skill step it is about
              "topics": {"break": "break", "deposit": "deposit", "insurance": "insur", "repairs": "repair", "guarantee": "guarant", "rent": "rent", "term": "year"}},
    "update": {"title": "Client update letter", "domain": "Legal", "team": "employment", "skill": "S3", "policies": [], "doc": "Client update", "needed": UPDATE_NEEDED,
               "stages": _stages("notes", "draft", "check", "send"), "topics": {}},
    "credit": {"title": "Credit review brief", "domain": "Finance", "team": "finance", "skill": "S6", "policies": [], "doc": "Credit brief",
               "needed": [("Borrower", "Who is the borrower?", "The brief must name the borrowing entity."),
                          ("Facility", "What is the facility amount?", "Required for policy threshold checks."),
                          ("DSCR", "What is the Debt Service Coverage Ratio?", "Must be checked against the 1.25x policy floor."),
                          ("Audited financials", "Are FY26 audited statements attached?", "Required before final approval.")],
               "stages": _stages("notes", "ask", "draft", "check", "review", "send"), "topics": {}},
    "nda": {"title": "Vendor NDA & risk review", "domain": "Legal", "team": "property", "skill": "S7", "policies": [], "doc": "NDA risk memo",
            "needed": [("Counterparty", "Who is the counterparty?", "Both parties must be named."),
                       ("Term", "How long do confidentiality obligations last?", "Must be bounded in years."),
                       ("Liability cap", "Is there a liability cap?", "Policy P10 requires a clear liability cap."),
                       ("Governing law", "Which jurisdiction governs the NDA?", "Policy P10 requires governing law.")],
            "stages": _stages("notes", "ask", "draft", "check", "review", "send"), "topics": {}},
    "retainer": {"title": "Client retainer & credit check", "domain": "Finance", "team": "property", "skill": "S8", "policies": [], "doc": "Retainer brief",
                 "needed": [("Client", "Which entity is paying the retainer?", "Identifies the billing entity."),
                            ("Amount", "What is the retainer amount?", "Triggers Policy P11 if above Rs 2,00,000."),
                            ("KYC", "Are KYC & tax registration IDs verified?", "Mandatory before invoicing.")],
                 "stages": _stages("notes", "ask", "draft", "review", "send"), "topics": {}},
}

WORKFLOW_TEMPLATES = {
    "legal_review": {"title": "Contract / Lease Review", "domain": "Legal", "doc": "Review summary",
                     "stages": _stages("notes", "ask", "draft", "check", "feedback", "review", "send"),
                     "needed": [("Client", "Who is our client?", "The summary is written for them."),
                                ("Counterparty", "Who is the counterparty?", "Both sides must be named."),
                                ("Key risk", "What is the main commercial risk?", "Drives the policy check.")],
                     "steps": "Identify the parties and scope.\nCheck key risk clauses against firm policy.\nFlag missing protections before drafting."},
    "finance_brief": {"title": "Credit / Investment Memo", "domain": "Finance", "doc": "Advisory brief",
                      "stages": _stages("notes", "ask", "draft", "check", "review", "send"),
                      "needed": [("Entity", "Which company or borrower?", "Identifies the account."),
                                 ("Amount", "What is the facility or deal size?", "Determines approval tier."),
                                 ("Audited data", "Are audited financials attached?", "Required by credit policy.")],
                      "steps": "Summarise the deal structure and amount.\nVerify financial ratios against firm thresholds.\nList missing documents as a mandatory hold."},
    "ops_onboarding": {"title": "Vendor Onboarding Approval", "domain": "HR / Ops", "doc": "Onboarding memo",
                       "stages": _stages("notes", "ask", "draft", "check", "review", "send"),
                       "needed": [("Vendor", "Who is the vendor?", "Identifies the supplier."),
                                  ("Data scope", "What internal data will they access?", "Required for security triage."),
                                  ("SOC2 / ISO", "Is a security certificate attached?", "Mandatory before provisioning.")],
                       "steps": "State vendor scope and annual spend.\nVerify security compliance certificate.\nRoute to Ops Lead for final sign-off."},
}

BLUEBIRD_NOTES = """Met Maya Chen, owner of Bluebird Café Ltd. 12 Dec, 30 minutes.
Wants to rent Unit 4, 18 Harbour Road, from Kestrel Properties.
Five years from 1 February 2027. Rent Rs 60,000 a month, reviewed every 2 years.
Landlord asks for a deposit of 3 months' rent.
Happy to do inside repairs. Roof and outside walls: landlord.
Worried about being stuck if trade is slow.
Did not talk about insurance."""

BLUEBIRD_REPLY = """Thanks, this is clear. Three things. Could the deposit be one month? Cash is tight at the start. We would like to be able to leave after two years, not three. And we will insure our own fittings and stock.
Maya"""

RIVERSIDE_NOTES = """Call with Tom Okafor, Riverside Books. 16 Dec, 20 minutes.
Lease of 7 Mill Lane ends in March 2027. Wants to renew for 3 years.
Landlord Orchard Estates wants the rent to go up by 10%."""

NORTHGATE_NOTES = """Call with Northgate Stores HR, 15 Dec.
The meeting with Dara Quill took place on 12 December. Notes of the meeting are agreed by both sides.
Next step: we send a written reply to Dara Quill's lawyer by Friday 19 December.
We need the client's signed approval of the reply before we send it."""

APEX_NOTES = """Call with Apex Logistics CFO, 16 Dec.
Requesting Rs 4.5 Cr working capital facility for 36 months.
Projected DSCR is 1.18x; collateral is warehouse receivables.
FY26 audited balance sheet not yet received from auditor."""

NDA_NOTES = """Received mutual NDA from Redwood AI Labs, 17 Dec.
Confidentiality term: 3 years from signing.
No liability cap mentioned; governing law left blank in draft."""

RETAINER_NOTES = """Onboarding call with Harbour Studio Pvt Ltd, 17 Dec.
Monthly retainer: Rs 2,50,000 for 12 months.
Entity KYC & GST registration verified on portal."""


def _task(owner, kind, title, contact, hide, notes="", sample_reply="", brief="", status="open"):
    return {"owner": owner, "type": kind, "title": title, "contact": contact, "hide": hide, "notes": notes, "files": [], "brief": brief,
            "sample_reply": sample_reply, "status": status, "stages": [{"id": f"G{i + 1}", **s, "state": "todo", "added": False} for i, s in enumerate(WORKTYPES[kind]["stages"])],
            "facts": [], "dropped": [], "paras": [], "requests": [], "messages": [], "sent": [], "review": None, "ticks": {}}


def _done(owner, title, contact, hide, asked):
    """An earlier task that is finished. Its accepted change and its added review stage count towards suggestions."""
    c = _task(owner, "lease", title, contact, hide, status="sent")
    for s in c["stages"]:
        s["state"] = "done" if s["type"] != "ask" else "skipped"
    c["stages"].insert(3, {"id": "G9", "type": "review", "name": "Review by the lead", "state": "done", "added": True})
    c["sent"] = [{"v": 1, "at": "2026-11-20 10:00"}, {"v": 2, "at": "2026-12-02 15:00"}]
    c["requests"] = [{"id": "R1", "by": "client", "round": 1, "ask": asked, "topic": "break", "para": 0, "title": "Leaving early", "before": "", "after": "", "final": "", "decision": "yes", "at": "2026-12-01 11:00"}]
    return c


TASKS = {
    "K1": _task("ira", "lease", "Bluebird Café – shop lease", "Maya Chen",
                {"[CLIENT]": "Bluebird Café Ltd", "[CONTACT]": "Maya Chen", "[FIRST NAME]": "Maya", "[LANDLORD]": "Kestrel Properties", "[PREMISES]": "Unit 4, 18 Harbour Road"},
                BLUEBIRD_NOTES, BLUEBIRD_REPLY, "Summarise the shop lease offer for the client after the first meeting."),
    "K2": _task("ira", "lease", "Riverside Books – lease renewal", "Tom Okafor",
                {"[CLIENT]": "Riverside Books", "[CONTACT]": "Tom Okafor", "[LANDLORD]": "Orchard Estates", "[PREMISES]": "7 Mill Lane"}, RIVERSIDE_NOTES),
    "K3": _done("joseph", "Hill St Bakery – new lease", "Ana Ruiz", {"[CLIENT]": "Hill St Bakery", "[CONTACT]": "Ana Ruiz"}, "Leave after two years, not three"),
    "K4": _done("ira", "Old Quay Florist – new lease", "Ben Hart", {"[CLIENT]": "Old Quay Florist", "[CONTACT]": "Ben Hart"}, "A break at year 2 instead of year 3"),
    "K5": _task("farid", "update", "Northgate Stores – update after the meeting", "Northgate Stores HR",
                {"[CLIENT]": "Northgate Stores", "[EMPLOYEE]": "Dara Quill"}, NORTHGATE_NOTES, brief="Tell the client what happened at the meeting and what comes next."),
    "K6": _task("ananya", "credit", "Apex Logistics – credit facility review", "CFO, Apex Logistics",
                {"[CLIENT]": "Apex Logistics", "[BORROWER]": "Apex Logistics"}, APEX_NOTES, brief="Evaluate the Rs 4.5 Cr working capital request against firm credit policy."),
    "K7": _task("joseph", "nda", "Redwood AI – vendor NDA review", "Meera Patel, Redwood AI",
                {"[CLIENT]": "Redwood AI Labs", "[CONTACT]": "Meera Patel"}, NDA_NOTES, brief="Check the incoming mutual NDA for missing liability cap and governing law."),
    "K8": _task("ira", "retainer", "Harbour Studio – retainer onboarding", "Arjun Rao, Harbour Studio",
                {"[CLIENT]": "Harbour Studio Pvt Ltd", "[CONTACT]": "Arjun Rao"}, RETAINER_NOTES, brief="Verify KYC and route the Rs 2,50,000 retainer for Lead approval."),
}
