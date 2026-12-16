"""TESTS ONLY. A tiny keyword stand-in for the model, so the plumbing can be checked without an API key.
It proves that the code works. It says nothing about how well a real model follows a skill."""
import json, re


def _rule_hits(text, email, r):
    t = text.lower()
    late, med = r.get("days_since_result", 0) > 10, "certificate" in email.lower()
    if "receipt" in t:
        return r.get("revaluation_fee_paid") is False
    if "script" in t:
        return r.get("answer_script_viewed") is False and not late
    if "below" in t:
        return 0 < r.get("pass_mark", 0) - r.get("mark", 0) <= 3 and not late
    if "late" in t:
        return late and (med or "certificate" not in t)
    return False


def chat(messages, tools, sample=0):
    """Plays the tool loop: look up what the rules mention, then submit."""
    user, names = messages[1]["content"], [t["function"]["name"] for t in tools]
    results = [json.loads(m["content"]) for m in messages if m["role"] == "tool"]

    def say(*calls):
        return {"role": "assistant", "content": "", "tool_calls": [{"id": f"c{len(messages)}_{i}", "type": "function", "function": {"name": n, "arguments": json.dumps(a)}} for i, (n, a) in enumerate(calls)]}, 10
    rules_text = user.split("TASK SKILL")[1].split("POLICY FOUND")[0]
    if not results:
        want = ["get_result" if "get_result" in names else "get_room"]
        want += ["get_script_status"] * ("script" in rules_text) + ["get_payment_status"] * ("receipt" in rules_text)
        return say(*[(n, {}) for n in want])
    r = {k: v for x in results for k, v in x.items()}
    email = user.split("<email>")[1].split("</email>")[0]

    def submit(d, text, rules=(), past=(), ref="E1"):
        shown = re.findall(r"^\[(T\d+)\] Applies only when", user, re.M)
        return say(("submit_reply", {"precedent_check": [{"id": x, "condition_in_this_case": "", "fits": x in past} for x in shown], "reason": "test", "rules_used": list(rules), "precedents_used": list(past), "policy_refs": [ref], "decision": d, "reply": f"Dear [STUDENT], our answer is {d}. {text} Office"}))
    for tid, d in re.findall(r"^\[(T\d+)\] Applies only when .+?Decision: (\w+)", user, re.M):
        if "down all day" in email or "maintenance" in email:
            return submit(d, "", past=[tid])
    for rid, text in re.findall(r"^\[(R\d+)\] (.+)$", user, re.M) + [("", x) for x in re.findall(r"^- (If .+)$", user, re.M)]:
        if _rule_hits(text, email, r):
            d = re.search(r"choose (\w+)", text).group(1)
            if "within E1" in text and r["days_since_result"] <= 15 and "15 days" in user.split("POLICY FOUND")[1]:
                d = "approve"
            return submit(d, text, [rid] if rid else [])
    d = "deny" if r.get("days_since_result", 0) > 10 or r.get("paper_type") == "practical" else "approve"
    return submit(d, "", ref="E1" if "days_since_result" in r else "H1")


def ask(role, system, user, schema, sample=0):
    need = schema["required"]
    if "policy_query" in need:
        hostel = "room" in user.split("<email>")[1].lower()
        return {"skill": "hostel-room-change" if hostel else "exam-cell-revaluation", "plan": ["read", "decide"], "policy_query": "late request"}
    if "kind" in need:
        d = re.search(r"FINAL \((\w+)\)", user).group(1)
        if "send us the payment receipt" in user:
            return {"kind": "rule", "key": "fee-first", "instruction": "If the student asks for revaluation, first call get_payment_status. If it is unpaid, choose ask_info and ask for the receipt."}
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
