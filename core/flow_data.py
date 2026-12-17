"""Fictional clients for client work: meeting notes -> draft -> client's changes -> send. No real person, firm or law."""

# What a shop lease summary must know. "Still to ask the client" is worked out from this list by code, never by the AI.
NEEDED = [
    ("Client", "Who is our client?", "The summary is written for them."),
    ("Landlord", "Who is the landlord?", "The summary must name both sides."),
    ("Property", "Which property is it?", "The summary must say which lease it is about."),
    ("Term", "How long is the lease, and from when?", "Every summary gives the length."),
    ("Rent", "What is the rent?", "Every summary gives the rent."),
    ("Deposit", "How much is the deposit?", "The deposit rule must be checked."),
    ("Repairs", "Who repairs what?", "Our usual way, step 3, needs it."),
    ("Insurance", "Who pays for building insurance?", "The insurance rule says every summary names who insures."),
    ("Guarantee", "Will anyone guarantee the rent personally?", "Our usual way, step 2, asks this for a new company tenant."),
]
OTHER = "Other"
TOPICS = ["deposit", "break", "repairs", "insurance", "rent", "term", "guarantee", "other"]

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


def _client(owner, title, contact, hide, notes="", sample_reply="", status="open"):
    return {"owner": owner, "title": title, "contact": contact, "hide": hide, "notes": notes, "sample_reply": sample_reply, "status": status,
            "facts": [], "dropped": [], "paras": [], "requests": [], "sent": [], "suggested": []}


def _done(owner, title, contact, hide, asked):
    """An earlier client whose file is finished. Its accepted change counts towards 'Clients keep asking for this'."""
    c = _client(owner, title, contact, hide, status="sent")
    c["sent"] = [{"v": 1, "at": "2026-11-20 10:00"}, {"v": 2, "at": "2026-12-02 15:00"}]
    c["requests"] = [{"id": "R1", "by": "client", "round": 2, "ask": asked, "topic": "break", "para": 0, "title": "Leaving early", "before": "", "after": "", "final": "", "decision": "yes", "at": "2026-12-01 11:00"}]
    return c


CLIENTS = {
    "K1": _client("ira", "Bluebird Café – shop lease", "Maya Chen",
                  {"[CLIENT]": "Bluebird Café Ltd", "[CONTACT]": "Maya Chen", "[FIRST NAME]": "Maya", "[LANDLORD]": "Kestrel Properties", "[PREMISES]": "Unit 4, 18 Harbour Road"},
                  BLUEBIRD_NOTES, BLUEBIRD_REPLY),
    "K2": _client("ira", "Riverside Books – lease renewal", "Tom Okafor",
                  {"[CLIENT]": "Riverside Books", "[CONTACT]": "Tom Okafor", "[LANDLORD]": "Orchard Estates", "[PREMISES]": "7 Mill Lane"}, RIVERSIDE_NOTES),
    "K3": _done("joseph", "Hill St Bakery – new lease", "Ana Ruiz", {"[CLIENT]": "Hill St Bakery", "[CONTACT]": "Ana Ruiz"}, "Leave after two years, not three"),
    "K4": _done("ira", "Old Quay Florist – new lease", "Ben Hart", {"[CLIENT]": "Old Quay Florist", "[CONTACT]": "Ben Hart"}, "A break at year 2 instead of year 3"),
}
