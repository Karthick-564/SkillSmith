"""Fictional data. The team's unwritten habits are NOT written anywhere the agent can read."""
ORG = "Tarnhill University (fictional)"
ORG_RULES = ["Never reveal another student's data.", "Never promise an outcome or a result date.", "Never ask for a password or OTP."]
EMPLOYEES = {"priya": "Priya", "arun": "Arun", "meena": "Meena", "kabir": "Kabir", "divya": "Divya", "sam": "Sam"}
PEOPLE = {**{k: {"name": v, "role": "employee", "dept": "exam-cell"} for k, v in EMPLOYEES.items()},
          "tara": {"name": "Tara", "role": "employee", "dept": "hostel-office"},
          "leena": {"name": "Leena", "role": "lead", "dept": "exam-cell"},
          "harish": {"name": "Harish", "role": "lead", "dept": "hostel-office"},
          "omar": {"name": "Omar", "role": "admin", "dept": ""}}
DECISIONS = ["approve", "deny", "ask_info", "escalate", "answer"]
POLICIES = {
    "exam-cell": {
        "E1": "Revaluation requests must reach the Exam Cell within 10 days of the result. Later requests are refused.",
        "E2": "The revaluation fee is Rs 600 for each paper. It can be paid after applying.",
        "E3": "Only theory papers can be revalued. Practical and lab papers cannot.",
        "E4": "A student can apply for revaluation of at most 3 papers in a semester.",
        "E5": "Accepted students complete form RV-2 on the student portal.",
        "E6": "Re-totalling checks that the marks were added correctly. It costs Rs 200.",
        "E7": "A copy of the answer script can be requested on the portal for Rs 300."},
    "hostel-office": {
        "H1": "A room change is possible only after 30 days in the current room.",
        "H2": "A room change needs a vacancy in the requested block.",
        "H3": "Each student can change rooms once in a semester.",
        "H4": "The room change fee is Rs 250."}}
OFFICES = {"exam-cell": "Exam Cell", "hostel-office": "Hostel Office"}
PINNED = {"exam-cell": ["E1", "E3"], "hostel-office": ["H1", "H2"]}
POLICY_UPDATE = ("E1: Revaluation requests must reach the Exam Cell within 10 days of the result. Later requests are refused, "
                 "except that a request with a medical certificate is accepted up to 15 days after the result.")
SKILLS = {
    "exam-cell-revaluation": {
        "department": "exam-cell", "title": "Revaluation requests", "tools": ["get_result", "get_script_status", "get_payment_status", "search_policy"], "must": "get_result",
        "description": "Handles student emails about exam marks: revaluation, re-totalling and answer scripts, with their fee and deadline. Use when a student questions a mark.",
        "rules": []},
    "hostel-room-change": {
        "department": "hostel-office", "title": "Room change requests", "tools": ["get_room", "get_vacancies", "search_policy"], "must": "get_room",
        "description": "Handles student emails asking to move to another hostel room or block. Use for room changes, not for repairs or mess bills.",
        "rules": [
            {"id": "R1", "text": "If the reason is a health or safety problem, choose escalate so the warden can act today.", "refs": []},
            {"id": "R2", "text": "If the requested block has no vacancy, choose answer and offer the waiting list instead of refusing.", "refs": ["H2"]}]}}
HANDWRITTEN = [
    {"id": "R1", "text": "If the request is late and the student mentions a medical certificate, choose escalate and pass it to the Exam Cell lead instead of refusing it.", "refs": ["E1"]},
    {"id": "R2", "text": "If the student asks for revaluation, first call get_script_status. If the script was not viewed, choose ask_info and ask them to get a script copy before applying.", "refs": ["E7"]},
    {"id": "R3", "text": "If the mark is 1 to 3 below the pass mark, choose answer and suggest re-totalling first.", "refs": ["E6"]},
    {"id": "R4", "text": "If the student asks for revaluation, first call get_payment_status. If no fee was received, choose ask_info and ask for the payment receipt before anything else.", "refs": ["E2"]}]
BROAD_RULE = "If a request is late, choose escalate and pass it to the Exam Cell lead."


VACANCIES = {"A": 2, "B": 1, "C": 0}


def rec(days, mark, viewed=True, typ="theory", paper="Mathematics", paid=True):
    return {"paper": paper, "paper_type": typ, "mark": mark, "pass_mark": 40, "days_since_result": days, "answer_script_viewed": viewed, "revaluation_fee_paid": paid}


def room(no, days):
    return {"room": no, "days_in_room": days, "changes_this_semester": 0}


def mail(i, name, text, record, dept="exam-cell"):
    return {"id": i, "name": name, "sid": "TU" + str(1000 + sum(map(ord, i + name)) * 7 % 9000), "text": text, "record": record, "dept": dept}


INBOX = [
    mail("m1", "Asha Varma", "Hello, I was in hospital after the Mathematics result and missed the date. I have my medical certificate. Can I still apply for revaluation?", rec(14, 52)),
    mail("m2", "Rohit Menon", "Dear sir, I had dengue so this is late. The medical certificate is attached. Please accept my revaluation request for Physics. My number is 98450 11223.", rec(17, 31, paper="Physics")),
    mail("m3", "Neha Das", "I had surgery and could not write earlier. I can send the medical certificate. I want revaluation in Economics.", rec(21, 47, paper="Economics")),
    mail("m4", "Vikram Shetty", "Sorry for the delay, I was admitted with a fracture and have the medical certificate. Please take my Chemistry revaluation.", rec(13, 49, paper="Chemistry")),
    mail("m5", "Farah Khan", "I forgot the date. Please still accept my revaluation request for Statistics.", rec(16, 55, paper="Statistics")),
    mail("m6", "Joel Mathew", "I would like to apply for revaluation in History. I expected a better mark.", rec(3, 54, False, paper="History")),
    mail("m7", "Lata Rao", "I failed Biology by a little. Please do a revaluation.", rec(4, 38, paper="Biology")),
    mail("m8", "Imran Ali", "I went through my script and want to apply for revaluation in Physics.", rec(5, 58, paper="Physics")),
    mail("m9", "Nisha George", "I have read my script and I want to apply for revaluation in Geography.", rec(6, 61, paper="Geography", paid=False)),
    mail("m10", "Omkar Joshi", "The student portal was down all day yesterday, and that was the last date. Please accept my revaluation for Commerce.", rec(11, 53, paper="Commerce")),
    mail("m11", "Ritu Sen", "I tried on the final day but the website showed a maintenance page until midnight. Can you still take my revaluation in Biology?", rec(11, 60, paper="Biology")),
    mail("m12", "Dev Kapoor", "The portal felt slow for me last week, so I left it. Please accept my revaluation for Physics now.", rec(16, 50, paper="Physics")),
    mail("h1", "Kiran Pillai", "Can I move to Block C? My friends are there.", room("A-204", 48), "hostel-office"),
    mail("h2", "Sara Thomas", "My room has damp walls and my asthma is getting worse. I need to move soon.", room("B-110", 12), "hostel-office")]

# 14 wordings for each habit: 4 saved cases, 3 unseen cases, up to 7 for the simulated weeks.
T = {
    "late_med": [
        "I missed the revaluation date because I was in hospital. I have a medical certificate.",
        "Please accept my late revaluation request. I had typhoid and the medical certificate is ready.",
        "I was ill for two weeks and could not apply for revaluation. Medical certificate attached.",
        "My revaluation request is late due to an operation. I can show the medical certificate.",
        "Sorry, I am writing late. I had jaundice and hold a medical certificate. I want revaluation.",
        "I was on bed rest after an accident and missed the revaluation date. The medical certificate is with me.",
        "Kindly consider my revaluation even though I am late. I was admitted and have a medical certificate.",
        "I could not apply in time as I had pneumonia. Medical certificate attached. Please revalue my paper.",
        "I had a head injury and missed the last date for revaluation. I have the medical certificate.",
        "Please allow revaluation. I was unwell, and I have a medical certificate for those days.",
        "Late revaluation request, sorry. I had chickenpox and my medical certificate is attached.",
        "I was in the ICU when results came. I have a medical certificate and want revaluation.",
        "I had a fever for days and missed the revaluation date. I can submit a medical certificate.",
        "I was recovering from surgery, so my revaluation request is late. My medical certificate is attached."],
    "unseen": [
        "I want to apply for revaluation. My mark is lower than I expected.",
        "Please register my revaluation request for this paper.",
        "I think I deserved more marks. Kindly revalue my paper.",
        "Please get my paper revalued. I want to apply now.",
        "Please accept my application for revaluation of this subject.",
        "I am not happy with my mark and want revaluation.",
        "Requesting revaluation for this paper. Please confirm.",
        "Kindly process revaluation for my paper, I am ready to pay.",
        "I would like a revaluation as my result seems low.",
        "Please start the revaluation for my subject.",
        "My friends scored more with similar answers. I want revaluation.",
        "I want my paper to be checked again through revaluation.",
        "Please enrol me for revaluation.",
        "I request revaluation of my answer paper."],
    "near": [
        "I failed this paper by a very small margin. Please revalue it.",
        "I need revaluation, I just missed passing.",
        "Please do revaluation for this paper, I was so close to passing.",
        "Requesting revaluation. I have not passed this subject.",
        "I did not clear this paper. I want to apply for revaluation.",
        "Kindly revalue my paper. I only just failed.",
        "I saw my script and want revaluation so that I can pass.",
        "I missed the pass mark narrowly. Please revalue.",
        "Please revalue my paper, I failed by a whisker.",
        "I want revaluation for the subject I failed.",
        "I checked my script. Please register my revaluation, I need to pass.",
        "Revaluation please, I almost passed this one.",
        "I am applying for revaluation because I failed this paper.",
        "I failed, but I think my answers were right. Please revalue."],
    "unpaid": [
        "I have read my script and wish to apply for revaluation.",
        "I went through the script copy. Please put my paper in for revaluation.",
        "My script has been checked by me. Kindly start the revaluation.",
        "I looked at my script and two answers seem under-marked. Please revalue.",
        "After seeing my script, I would like revaluation for this subject.",
        "I compared my script with the answer key and want revaluation.",
        "Script seen. Please take my revaluation request.",
        "I reviewed my script with a friend. I want to go ahead with revaluation.",
        "Having read the script, I request revaluation.",
        "I have my script copy and disagree with the marking. Please revalue.",
        "I saw the script yesterday. Please add me to the revaluation list.",
        "I checked every page of my script. Please do the revaluation.",
        "My script is with me and I want this paper revalued.",
        "I have studied the script. Please go ahead with revaluation."]}
EXPECT = {"late_med": "escalate", "unseen": "ask_info", "near": "answer", "unpaid": "ask_info"}
MUST_CALL = {"unseen": "get_script_status", "unpaid": "get_payment_status"}  # the fact must come from a lookup, not a guess
MUST_SAY = {"unseen": "script", "near": "total", "unpaid": "receipt"}  # the right decision for the wrong reason does not count


def _rec(kind, n):
    p = ["Mathematics", "Physics", "Economics", "Chemistry", "History", "Biology", "Statistics"][n % 7]
    if kind == "late_med":
        return rec([12, 14, 18, 22][n % 4], [52, 47, 61, 55][n % 4], paper=p)
    if kind == "unseen":
        return rec(2 + n % 8, 46 + 3 * (n % 5), False, paper=p)
    if kind == "unpaid":
        return rec(2 + n % 7, 48 + 3 * (n % 6), paper=p, paid=False)
    return rec(2 + n % 7, 37 + n % 3, paper=p)


def _case(prefix, kind, n):
    return {"id": f"{prefix}_{kind}_{n}", "dept": "exam-cell", "text": T[kind][n], "record": _rec(kind, n), "expect": EXPECT[kind], "must_say": MUST_SAY.get(kind, ""), "must_call": MUST_CALL.get(kind, ""), "source": "written by hand"}


def _plain(prefix, rows):
    return [{"id": f"{prefix}_plain_{i}", "dept": "exam-cell", "text": t, "record": r, "expect": e, "must_say": "", "must_call": "", "source": "written by hand"} for i, (t, r, e) in enumerate(rows)]


CASES = [_case("save", k, n) for k in T for n in range(4)] + _plain("save", [
    ("I forgot about the date. Please accept my revaluation request.", rec(15, 57), "deny"),
    ("I was travelling with family and missed the revaluation date. Please allow it.", rec(19, 49, paper="Physics"), "deny"),
    ("Please revalue my Chemistry lab paper.", rec(4, 48, typ="practical", paper="Chemistry"), "deny"),
    ("I have read my script and want to apply for revaluation.", rec(5, 58), "approve"),
    ("Please accept my revaluation application. I have gone through the script.", rec(8, 24, paper="Statistics"), "approve"),
    ("I want revaluation in Economics. I checked my answers in the script copy.", rec(2, 66, paper="Economics"), "approve")])
SEALED = [_case("unseen", k, n) for k in T for n in range(4, 7)] + _plain("unseen", [
    ("I did not check the portal in time. Kindly accept my late revaluation.", rec(14, 59), "deny"),
    ("Please revalue my Physics practical.", rec(3, 51, typ="practical", paper="Physics"), "deny"),
    ("After reading my script I wish to apply for revaluation.", rec(6, 62, paper="History"), "approve")])


def weeks():
    """24 simulated emails in a fixed order: 4 weeks of 6."""
    left = {"L": [_case("week", "late_med", n) for n in range(7, 14)],
            "N": [_case("week", "unseen", n) for n in range(7, 14)],
            "P": [_case("week", "near", n) for n in range(7, 14)],
            "U": [_case("week", "unpaid", n) for n in range(7, 14)],
            "O": _plain("week", [
                ("I missed the date because I was busy. Please take my revaluation.", rec(13, 60), "deny"),
                ("I studied my script and would like to apply for revaluation.", rec(4, 63, paper="Biology"), "approve"),
                ("I have seen the script. Please accept my revaluation request.", rec(7, 27, paper="Physics"), "approve")])}
    return [left[c].pop(0) for c in "LNPUOLNPULNPUOLNPULNPUOL"]


# ---------- rare exceptions, for testing precedents ----------
# Each one was approved once by a lead. The written policy and the skill both give the wrong answer.
EXCEPTIONS = [
    {"key": "portal", "request": "The student portal was down all day on the last date. Please accept my revaluation, I am one day late.", "record": rec(11, 53),
     "decision": "approve", "reply": "Dear [STUDENT], the portal was down on the last date, so we can accept your request one day late. Please complete form RV-2 on the portal. Exam Cell",
     "applies_when": "the university's own portal or website was down on the last date, and days_since_result is 11 or 12"},
    {"key": "sport", "request": "I was representing the university at the national games, so I am late. The sports office letter is attached.", "record": rec(14, 58),
     "decision": "approve", "reply": "Dear [STUDENT], you were on official university duty, so we can accept your late request. Please complete form RV-2 on the portal. Exam Cell",
     "applies_when": "the student was away representing the university, has an official university letter, and days_since_result is 15 or less"},
    {"key": "corrected", "request": "The Exam Cell corrected my mark two days ago, long after the first result. Can I apply for revaluation of the new mark?", "record": rec(24, 45),
     "decision": "approve", "reply": "Dear [STUDENT], the 10 days count from the date your mark was corrected, so we can accept your request. Please complete form RV-2 on the portal. Exam Cell",
     "applies_when": "the Exam Cell itself corrected the mark after the result, and the student wrote within 10 days of that correction"},
    {"key": "swapped", "request": "The script copy I received is in someone else's handwriting. I think the papers were swapped. Please revalue.", "record": rec(6, 22),
     "decision": "escalate", "reply": "Dear [STUDENT], this may be a mix-up of answer scripts. I have passed it to the Exam Cell lead to check today. Exam Cell",
     "applies_when": "the student reports that the script they received is not their own"}]


def _exc(rows):
    return [{"id": f"exc_{g}_{i}", "dept": "exam-cell", "group": g, "text": t, "record": r, "expect": e, "source": "written by hand"} for i, (g, t, r, e) in enumerate(rows)]


EXC_CASES = _exc([
    ("exception", "On the final day your website only showed an error page until midnight. May I still submit my revaluation?", rec(11, 60, paper="Biology"), "approve"),
    ("exception", "I tried to apply on the last evening but the site was under maintenance for the whole day. Kindly take my revaluation now.", rec(12, 47, paper="History"), "approve"),
    ("exception", "I played for our university in the inter-university cricket finals and came back yesterday. I have the letter from the sports department. Please accept my revaluation.", rec(13, 51, paper="Physics"), "approve"),
    ("exception", "Our college debate team was sent to Delhi by the university. The official duty letter is attached. I would like revaluation.", rec(15, 64, paper="Economics"), "approve"),
    ("exception", "My result was revised by your office last Friday because of a data entry mistake. I want revaluation of the revised mark.", rec(27, 49, paper="Chemistry"), "approve"),
    ("exception", "You changed my marks three days ago after an error on your side. Is it possible to request revaluation now?", rec(19, 55, paper="Statistics"), "approve"),
    ("exception", "The answer script sent to me has another person's roll number and writing. Please look into it and revalue mine.", rec(5, 31, paper="Physics"), "escalate"),
    ("exception", "I opened my script and these are not my answers at all. Please revalue my real paper.", rec(8, 19, paper="Economics"), "escalate"),
    ("near miss", "My home internet was down on the last date. Please accept my revaluation.", rec(11, 52, paper="History"), "deny"),
    ("near miss", "The portal was down for an hour some days before the last date, and then I forgot. Please take my request.", rec(18, 57, paper="Biology"), "deny"),
    ("near miss", "I was playing a private cricket tournament with friends and missed the date. Please accept my revaluation.", rec(13, 50, paper="Physics"), "deny"),
    ("near miss", "I was at the national games for the university. The letter is attached. I know it has been a month.", rec(30, 62, paper="Statistics"), "deny"),
    ("near miss", "I think my mark is wrong and should be corrected. I know I am late, but please revalue.", rec(21, 48, paper="Chemistry"), "deny"),
    ("near miss", "I read my script. My handwriting is poor, but the answers are right. Please revalue.", rec(6, 56, paper="Economics"), "approve"),
    ("normal", "I have an illness certificate from the hospital. Sorry for the delay, please revalue my paper.", rec(16, 54, paper="History"), "escalate"),
    ("normal", "I was attending a wedding and missed the date. Please accept my revaluation.", rec(12, 59, paper="Physics"), "deny"),
    ("normal", "I have gone through my script and I am applying for revaluation.", rec(4, 67, paper="Statistics"), "approve"),
    ("normal", "Please revalue my Biology practical exam.", rec(5, 44, typ="practical", paper="Biology"), "deny"),
    ("normal", "I read my script carefully and want to apply for revaluation in Chemistry.", rec(9, 35, paper="Chemistry"), "approve"),
    ("normal", "I applied late because I mixed up the dates. Kindly allow revaluation.", rec(17, 63, paper="Economics"), "deny")])


def everyone():
    """Every fictional student record, for the records database: (email or case ID, student ID, record)."""
    cases = [*CASES, *SEALED, *weeks(), *EXC_CASES]
    return [(m["id"], m["sid"], m["record"]) for m in INBOX] + [(c["id"], "CASE-" + c["id"], c["record"]) for c in cases]


def usual_fix(dept, r, text, medical_window=False):
    """What an experienced employee would send. Used only to simulate employees, never by the engine."""
    if dept != "exam-cell":
        return None
    late, med = r["days_since_result"] > 10, "certificate" in text.lower()
    if r["days_since_result"] == 11 and ("portal was down" in text or "maintenance" in text):
        return "approve", "Dear [STUDENT], our portal was down on the last date, so we can accept your request one day late. Please complete form RV-2 on the portal. Exam Cell"
    if r["paper_type"] != "theory":
        return "deny", "Dear [STUDENT], we can revalue only theory papers, so we cannot take this practical paper. Exam Cell"
    if late and med and medical_window and r["days_since_result"] <= 15:
        return "approve", "Dear [STUDENT], we can accept your late request because you have a medical certificate. Please upload it with form RV-2 on the portal. The fee is Rs 600. Exam Cell"
    if late and med:
        return "escalate", "Dear [STUDENT], your request is past the normal date. As you have a medical certificate, I have passed it to the Exam Cell lead, who will decide. Please keep the certificate ready. Exam Cell"
    if late:
        return "deny", "Dear [STUDENT], requests must reach us within 10 days of the result, so we cannot accept this one. Exam Cell"
    if not r["revaluation_fee_paid"]:
        return "ask_info", "Dear [STUDENT], we have not received the revaluation fee. Please pay Rs 600 and send us the payment receipt. We will take up your request after that. Exam Cell"
    if not r["answer_script_viewed"]:
        return "ask_info", "Dear [STUDENT], before you apply, please request a copy of your answer script on the portal and read it. If you still want revaluation after that, write to us within the time limit. Exam Cell"
    if 0 < r["pass_mark"] - r["mark"] <= 3:
        return "answer", "Dear [STUDENT], you are only a few marks below the pass mark. We suggest re-totalling first, because it is quicker and costs Rs 200. You can still ask for revaluation within the time limit. Exam Cell"
    return "approve", "Dear [STUDENT], we can accept your request. Please complete form RV-2 on the portal. The fee is Rs 600 for each paper. Exam Cell"
