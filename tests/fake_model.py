"""TESTS ONLY. A tiny keyword stand-in for the model, so the plumbing can be checked without an API key.
It proves that the code works. It says nothing about how well a real model follows a skill."""
import json, re


def _rule_hits(text, email, r):
    t = text.lower()
    late, med = r.get("days_since_result", 0) > 10, "certificate" in email.lower()
    if "script" in t:
        return r.get("answer_script_viewed") is False and not late
    if "below" in t:
        return 0 < r.get("pass_mark", 0) - r.get("mark", 0) <= 3 and not late
    if "late" in t:
        return late and (med or "certificate" not in t)
    return False


def ask(role, system, user, schema, sample=0):
    need = schema["required"]
    if "policy_query" in need:
        hostel = "room" in user.split("<email>")[1].lower()
        return {"skill": "hostel-room-change" if hostel else "exam-cell-revaluation", "plan": ["read", "decide"], "tools": ["search_policy"], "policy_query": "late request"}
    if "rules_used" in need:
        email = user.split("<email>")[1].split("</email>")[0]
        r = {k.replace(" ", "_"): json.loads(v) for k, v in re.findall(r"^- ([a-z ]+): (.+)$", user.split("STUDENT RECORD")[1], re.M)}
        new_policy = "15 days" in user.split("POLICY FOUND")[1]
        rules = re.findall(r"^\[(R\d+)\] (.+)$", user, re.M) + [("", x) for x in re.findall(r"^- (If .+)$", user, re.M)]
        for rid, text in rules:
            if _rule_hits(text, email, r):
                d = re.search(r"choose (\w+)", text).group(1)
                if "within E1" in text and r["days_since_result"] <= 15 and new_policy:
                    d = "approve"
                return {"reason": "a rule matched", "rules_used": [rid] if rid else [], "decision": d, "reply": f"Dear [STUDENT], our answer is {d}. Exam Cell", "policy_refs": ["E1"]}
        d = "deny" if r.get("days_since_result", 0) > 10 or r.get("paper_type") == "practical" else "approve"
        ref = "E1" if "days_since_result" in r else "H1"
        return {"reason": "policy only", "rules_used": [], "decision": d, "reply": f"Dear [STUDENT], we {d} this. Exam Cell", "policy_refs": [ref]}
    if "kind" in need:
        d = re.search(r"FINAL \((\w+)\)", user).group(1)
        key, text = {"escalate": ("late-medical", "If the request is late and there is a medical certificate, choose escalate."),
                     "ask_info": ("script-first", "If the answer script was not viewed, choose ask_info and ask for a copy first."),
                     "answer": ("near-pass", "If the mark is just below the pass mark, choose answer and suggest re-totalling.")}.get(d, ("other", "If needed, choose " + d + "."))
        return {"kind": "rule", "key": key, "instruction": text}
    if "op" in need:
        blank = {"rule_id": "", "merge_with": "", "policy_refs": [], "reason": "test"}
        if "A policy changed" in user:
            return {**blank, "op": "UPDATE", "rule_id": re.search(r"\[(R\d+)\][^\n]*certificate", user).group(1), "text": "If the request is late with a medical certificate, choose escalate, but approve when within E1.", "policy_refs": ["E1"]}
        if "tidy-up" in user:
            return {**blank, "op": "NOOP", "text": ""}
        return {**blank, "op": "CREATE", "text": re.search(r"^- (If .+)$", user, re.M).group(1), "policy_refs": ["E1"]}
    if "updates" in need:
        cases = [json.loads(x) for x in re.findall(r'^\{"case_id".+$', user, re.M)]
        return {"updates": [{"case_id": c["case_id"], "decision": "approve", "why": "within 15 days"} for c in cases if c["decision"] == "escalate" and c["record"]["days_since_result"] <= 15]}
    raise AssertionError(need)
