"""RL-style loop on skill text. Reward = edit cost and replay score; bad edits are rejected. No model is trained."""
import json, pathlib, re, sqlite3, threading, time
from concurrent.futures import ThreadPoolExecutor
from . import agent, campus, data, search
from .llm import VAR, ask

CONSENSUS = 3   # different employees
MIN_FIXED = 3   # saved cases an edit must fix
lock = threading.RLock()


def copy(x):
    return json.loads(json.dumps(x))


def edit_cost(a, b):
    """Word-level edit distance divided by the longer length. 0 = sent unchanged."""
    a, b = a.split(), b.split()
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        row = new
    return round(row[-1] / max(len(a), len(b), 1), 3)


def fresh():
    now = time.strftime("%Y-%m-%d %H:%M")
    skills = {k: {"live": 0, "versions": [{"v": 0, "rules": [{**r, "why": "Written by hand", "by": "lead"} for r in v["rules"]],
                                           "note": "Starting version", "at": now, "policy_rev": 0}]} for k, v in data.SKILLS.items()}
    return {"policies": copy(data.POLICIES), "policy_rev": 0, "overrides": {}, "edits": [], "proposals": [], "runs": [],
            "cases": copy(data.CASES), "pending_policy": None, "sim": None, "proof": None, "skills": skills,
            "traces": [], "policy_history": [], "exceptions": None}


def migrate(s):
    """Brings state saved by an older version up to date. Safe to run every time; it adds and never deletes what people did."""
    s = {**fresh(), **s}
    have = {c["id"]: c for c in s["cases"]}
    s["cases"] = [{**c, **{k: have[c["id"]].get(k, c[k]) for k in ("expect", "must_say", "must_call")}} if c["id"] in have else c for c in copy(data.CASES)] + [
        c for c in s["cases"] if c["id"] not in {x["id"] for x in data.CASES} and c["source"] != "written by hand"]
    for r in s["runs"]:
        for k, v in {"steps": [], "bundle": None, "precedents_used": [], "turns": 0, "tokens": 0}.items():
            r.setdefault(k, v)
    for p in s["proposals"]:
        for x in (p["result"] or {}).get("rows", []):
            x.setdefault("problems", [])
    for c in [*s["cases"], *[c for p in s["proposals"] for c in p["new_cases"]]]:
        campus.keep(c.get("ref") or c["id"], c["record"])
    return s


class World:
    """All state. The app saves it to SQLite; a simulation uses its own in-memory copy."""

    def __init__(self, path=None):
        self.path = path
        self.s = migrate(self._load() or {})
        self.save()

    def _load(self):
        if not self.path or not pathlib.Path(self.path).exists():
            return None
        c = sqlite3.connect(self.path)
        rows = dict(c.execute("select name, json from docs").fetchall())
        c.close()
        return {k: json.loads(v) for k, v in rows.items()}

    def save(self):
        if not self.path:
            return
        with lock:
            pathlib.Path(self.path).parent.mkdir(exist_ok=True)
            c = sqlite3.connect(self.path, timeout=20)
            c.execute("create table if not exists docs(name text primary key, json text)")
            c.executemany("insert or replace into docs values(?,?)", [(k, json.dumps(v)) for k, v in self.s.items()])
            c.commit()
            c.close()
            for sid in self.s["skills"]:
                d = pathlib.Path(self.path).parent / "skills" / sid
                d.mkdir(parents=True, exist_ok=True)
                (d / "SKILL.md").write_text(self.md(sid), "utf-8")

    def reset(self):
        with lock:
            keep = {k: self.s[k] for k in ("sim", "proof", "exceptions")}
            self.s = {**fresh(), **keep}
            self.save()

    def live(self, skill):
        k = self.s["skills"][skill]
        return k["versions"][k["live"]]

    def md(self, skill, v=None):
        ver = self.live(skill) if v is None else self.s["skills"][skill]["versions"][v]
        return agent.skill_md(skill, data.SKILLS[skill], ver["rules"], ver["v"])

    def autonomy(self, skill):
        """Earned from recent edits. In this version a person still sends every reply."""
        e = [x for x in self.s["edits"] if x["skill"] == skill and x["version"] == self.live(skill)["v"]][-10:]
        clean = sum(x["cost"] == 0 for x in e) / len(e) if e else 0
        return "auto-send ready" if len(e) >= 10 and clean >= .9 else "draft" if len(e) >= 4 and clean >= .6 else "suggest only"


def facts(ref, skill):
    """The whole record, as the employee sees it on screen."""
    out = {}
    for v in campus.missed(ref, data.SKILLS[skill]["tools"], []).values():
        out.update({k: x for k, x in v.items() if k != "error"})
    return out


# ---------- learn from an edit ----------
LABEL_SYS = """An employee corrected an AI draft. Say what KIND of correction it is: rule = a different decision or step for this situation; style = only tone, length or format; fact = a fact or policy was quoted wrongly; one_off = a detail of this one student. If the decision changed, it is a rule.
Then give a short kebab-case key naming the situation. Reuse an existing key when the situation and the correction are the same.
Then write the instruction as one sentence starting with 'If': the condition in the email or record that explains the correction, and the decision to choose. Name a tool to call first only when a fact listed as never looked up is itself the reason for the correction, because the employee's reply talks about it. Otherwise do not mention tools. Do not include a student's name or exact numbers."""
LABEL_SCHEMA = {"type": "object", "required": ["kind", "key", "instruction"], "properties": {
    "kind": {"type": "string", "enum": ["rule", "style", "fact", "one_off"]}, "key": {"type": "string"}, "instruction": {"type": "string"}}}
WHY = {"rule": "How we normally do it", "exception": "A rare exception", "fact": "A fact was wrong", "style": "Only the wording"}


def looked_up(e):
    """What the agent checked, and what the employee could see but the agent never checked."""
    return ("WHAT THE AGENT LOOKED UP\n" + ("\n".join(f"{s['tool']} -> {json.dumps(s['result'])}" for s in e["steps"]) or "(nothing)")
            + "\nWHAT THE EMPLOYEE COULD ALSO SEE, BUT THE AGENT NEVER LOOKED UP\n" + ("\n".join(f"{k} -> {json.dumps(v)}" for k, v in e["missed"].items()) or "(nothing)"))


def capture(w, run, emp, decision, reply, name="", sid="", why=""):
    final, first = agent.scrub(reply, name, sid).strip(), run["reply"].strip()
    ref, skill = run["mail"], run["skill"]
    e = {"id": f"ed{len(w.s['edits']) + 1}", "skill": skill, "version": run["version"], "emp": emp, "draft": first, "final": final, "ref": ref,
         "draft_decision": run["decision"], "decision": decision, "cost": edit_cost(first, final), "kind": "no_change", "key": "", "why": why,
         "instruction": "", "email": run["scrubbed"], "record": facts(ref, skill), "done": False,
         "steps": run["steps"], "missed": campus.missed(ref, data.SKILLS[skill]["tools"], run["steps"])}
    if decision != run["decision"]:
        e["cost"] = max(e["cost"], 0.1)
    if e["cost"] > 0:
        keys = {x["key"]: x["instruction"] for x in w.s["edits"] if x["skill"] == e["skill"] and x["key"]}
        out = ask("agent", LABEL_SYS, f"EXISTING KEYS\n{json.dumps(keys, indent=1) if keys else '(none)'}\n\nEMAIL\n{e['email']}\n\n{looked_up(e)}"
                  f"\n\nDRAFT ({e['draft_decision']})\n{first}\n\nFINAL ({decision})\n{final}", LABEL_SCHEMA)
        e.update(kind=why or out["kind"], key=re.sub(r"[^a-z0-9]+", "-", out["key"].lower()).strip("-"), instruction=out["instruction"])  # a person's reason beats the model's guess
    with lock:
        w.s["edits"].append(e)
        if e["kind"] in ("rule", "style"):  # every edit is personal first
            mine = w.s["overrides"].setdefault(emp, [])
            if not any(o["key"] == e["key"] and o["skill"] == e["skill"] for o in mine):
                mine.append({"key": e["key"], "skill": e["skill"], "text": e["instruction"], "kind": e["kind"]})
        record_trace(w, run, e)
        w.save()
    return e


# ---------- precedents: past decisions that a lead has approved ----------
def record_trace(w, run, e):
    items = (run.get("bundle") or {}).get("items", [])
    used = [p for p in run.get("precedents_used", []) if any(i["id"] == p and i["included"] for i in items)]
    cited = run.get("policy_refs") or [i["id"] for i in items if i["kind"] == "policy" and i["included"]]
    dept = data.SKILLS[e["skill"]]["department"]
    w.s["traces"].append({
        "id": f"T{len(w.s['traces']) + 1}", "department": dept, "team": dept, "task": e["skill"], "employee": e["emp"], "request": e["email"], "facts": e["record"],
        "context_item_ids": [i["id"] for i in items if i["included"]], "decision": e["decision"], "final_reply": e["final"], "exception": e["kind"] == "exception",
        "reason": e["instruction"], "applies_when": "", "policy_clause_ids": cited, "policy_version": w.s["policy_rev"], "edit_cost": e["cost"], "precedents_used": used,
        "approver": "", "endorsed": False, "rejected": False, "stale": False, "stale_why": "", "uses": 0, "created_at": time.strftime("%Y-%m-%d %H:%M")})
    for t in w.s["traces"]:
        t["uses"] += t["id"] in used


def trace(w, tid):
    return next(t for t in w.s["traces"] if t["id"] == tid)


def endorse(w, tid, by, applies_when, reason=""):
    """Only a lead's approval makes a past decision reusable, and the lead must say when it applies."""
    applies_when = agent.scrub(re.sub(r"^\s*(applies )?only when\s+", "", applies_when, flags=re.I)).strip().rstrip(".")
    if len(applies_when.split()) < 4:
        raise ValueError("Write when this exception applies, in a few words. Without that it could spread to similar cases.")
    with lock:
        t = trace(w, tid)
        t.update(endorsed=True, rejected=False, stale=False, stale_why="", exception=True, approver=by, applies_when=applies_when,
                 reason=reason.strip() or t["reason"], policy_version=w.s["policy_rev"])
        w.save()


def reject_trace(w, tid, by, reason=""):
    with lock:
        trace(w, tid).update(endorsed=False, rejected=True, approver=by, reject_reason=reason.strip())
        w.save()


def groups(w):
    """Open corrections grouped by situation, with the number of different employees."""
    g = {}
    for e in w.s["edits"]:
        if e["key"] and not e["done"] and e["kind"] not in ("one_off", "exception"):
            x = g.setdefault((e["skill"], e["key"]), {"skill": e["skill"], "key": e["key"], "kind": e["kind"], "text": e["instruction"], "emps": [], "edits": []})
            x["edits"].append(e["id"])
            if e["emp"] not in x["emps"]:
                x["emps"].append(e["emp"])
    return list(g.values())


# ---------- propose one edit ----------
def apply_edit(rules, ed):
    """Code applies the edit by rule ID. The model never rewrites the file."""
    rules, op = copy(rules), ed["op"]
    ids = [r["id"] for r in rules]
    new = {"text": ed.get("text", ""), "refs": ed.get("refs", []), "why": ed.get("why", ""), "by": ed.get("by", "")}
    if op == "CREATE":
        return rules + [{"id": f"R{max([int(i[1:]) for i in ids] or [0]) + 1}", **new}]
    if op in ("UPDATE", "MERGE", "PRUNE"):
        if ed["rule_id"] not in ids or (op == "MERGE" and (ed.get("merge_with") not in ids or ed["merge_with"] == ed["rule_id"])):
            raise ValueError("the edit names a rule that does not exist")
        gone = {"PRUNE": ed["rule_id"], "MERGE": ed.get("merge_with")}.get(op)
        return [({**r, **new} if r["id"] == ed["rule_id"] else r) for r in rules if r["id"] != gone]
    return rules


def lint(rules, ed, tools=None):
    bad, t = [], ed.get("text", "")
    if tools is not None:
        wrong = [x for x in re.findall(r"\b(?:get|search)_\w+", t) if x not in tools]
        if wrong:
            bad.append("the rule names a tool that does not exist: " + ", ".join(wrong))
    if ed["op"] in ("CREATE", "UPDATE", "MERGE"):
        if not re.match(r"(if|when)\b", t, re.I):
            bad.append("the rule must start with its condition (If or When)")
        if len(t.split()) > 65:
            bad.append("the rule is longer than 65 words")
        if re.search(r"\[(STUDENT|ID|PHONE|EMAIL)\]|TU\d{4}", t):
            bad.append("the rule contains personal data")
    try:
        if len(apply_edit(rules, ed)) > 15:
            bad.append("the skill would have more than 15 rules")
    except ValueError as ex:
        bad.append(str(ex))
    return bad


EDITOR_SYS = """You maintain a short skill file for an office's AI agent. Propose exactly ONE local edit, or NOOP.
CREATE adds a rule. UPDATE rewrites rule_id. MERGE rewrites rule_id to cover both rules and removes merge_with. PRUNE deletes rule_id. NOOP means no edit is needed.
A rule is one sentence of at most 50 words. It starts with 'If' and a precise condition, so that it never fires on other requests. Then it names the decision to choose (approve, deny, ask_info, escalate or answer) and what to tell the student.
If the condition depends on a fact the agent must look up, the rule names the tool to call first, for example: "If X, first call tool_name. If Y, choose Z and tell the student W." Two or three short sentences are fine then. Do not name a tool whose result does not change the decision.
If a rule has two outcomes, give the full condition for each one and keep every condition of the old rule. Never end with a bare "otherwise", because it catches cases the rule was not written for.
Point to a policy ID instead of copying fees or day limits. Never include a student's details. Use an empty string for fields you do not need."""
EDIT_SCHEMA = {"type": "object", "required": ["op", "rule_id", "merge_with", "text", "policy_refs", "reason"], "properties": {
    "op": {"type": "string", "enum": ["CREATE", "UPDATE", "MERGE", "PRUNE", "NOOP"]}, "rule_id": {"type": "string"}, "merge_with": {"type": "string"},
    "text": {"type": "string"}, "policy_refs": {"type": "array", "items": {"type": "string"}}, "reason": {"type": "string"}}}


def failures(p):
    """Why the last edit failed, so the next attempt can be better. Only saved cases, never the sealed ones."""
    rows = (p["result"] or {}).get("rows", [])
    show = [x for x in rows if x["id"] in p["result"]["broken"]][:3] + [x for x in rows if x["used"] and not x["new_ok"] and x["id"] not in p["result"]["broken"]][:3] if rows else []
    return "".join(f"\n   With that edit, \"{x['text']}\" {json.dumps(x['record'])} became {x['new']}; the right answer is {x['expect']}." for x in show)


def ask_editor(w, skill, evidence):
    rules = w.live(skill)["rules"]
    tools = data.SKILLS[skill]["tools"]
    past = [f"{p['edit']['text']} -> {p['verdict']}{failures(p)}" for p in w.s["proposals"] if p["skill"] == skill and p["status"] in ("rejected", "declined")][-4:]
    pol = w.s["policies"][data.SKILLS[skill]["department"]]
    user = ("CURRENT RULES\n" + ("\n".join(f"[{r['id']}] {r['text']}" for r in rules) or "(none)")
            + "\n\nPOLICY\n" + "\n".join(f"[{k}] {v}" for k, v in pol.items())
            + "\n\nTOOLS THE AGENT HAS\n" + "\n".join(f"{n}: {campus.TOOLS[n][1]}" for n in tools if n in campus.TOOLS)
            + "\n\nEARLIER EDITS THAT FAILED\n" + ("\n".join(past) or "(none)") + "\n\nEVIDENCE\n" + evidence)
    for _ in range(2):
        o = ask("editor", EDITOR_SYS, user, EDIT_SCHEMA)
        ed = {"op": o["op"], "rule_id": o["rule_id"].strip("[]"), "merge_with": o["merge_with"].strip("[]"), "text": o["text"].strip(),
              "refs": [p for p in o["policy_refs"] if p in pol], "reason": o["reason"], "model": o.get("_model", "")}
        bad = lint(rules, ed, tools)
        if not bad:
            break
        user += "\n\nYOUR LAST EDIT WAS INVALID: " + "; ".join(bad) + "\n" + json.dumps(o)
    return ed, bad


# ---------- validate by replay ----------
def grade(case, out):
    """Right decision AND, where the case names them, the key word in the reply and the lookup that proves it."""
    need = case.get("must_call")
    return (out["decision"] == case["expect"] and case.get("must_say", "") in out["reply"].lower()
            and (not need or any(s["tool"] == need for s in out["steps"])))


def replay(w, skill, rules, cases, sample=0, policies=None, tick=lambda: None, precedents=False):
    def one(c):
        o = agent.decide(w, skill, rules, c["text"], c.get("ref") or c["id"], policies, sample=sample, precedents=precedents)
        tick()
        return {"decision": o["decision"], "ok": grade(c, o), "used": o["rules_used"], "precedents": o["precedents_used"], "problems": o["checks"]["problems"],
                "tools": [s["tool"] for s in o["steps"]], "tokens": o["tokens"], "reply": o["reply"]}
    search.meaning({c["id"]: c["text"] for c in cases}, "warm up")  # one request for all the emails instead of one each
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(one, cases))


def validate(w, skill, new_rules, cases, need=MIN_FIXED, progress=lambda m: None):
    done = [0]

    def tick():
        done[0] += 1
        progress(f"Replaying saved cases: {done[0]} of {2 * len(cases)}")

    base = w.live(skill)["rules"]
    old, new = replay(w, skill, base, cases, tick=tick), replay(w, skill, new_rules, cases, tick=tick)
    flips = [i for i in range(len(cases)) if old[i]["ok"] != new[i]["ok"]]
    if flips:  # a changed result counts only if it happens again
        progress(f"Checking {len(flips)} changed results once more")
        sub = [cases[i] for i in flips]
        for side, rules in ((old, base), (new, new_rules)):
            again = replay(w, skill, rules, sub, 1)
            for j, i in enumerate(flips):  # unsure counts against the new rule: an old pass stays a pass, a new pass must repeat
                side[i]["ok"] = (side[i]["ok"] or again[j]["ok"]) if side is old else (side[i]["ok"] and again[j]["ok"])
    rows = [{"id": c["id"], "text": c["text"], "expect": c["expect"], "source": c["source"], "old": o["decision"], "new": x["decision"],
             "old_ok": o["ok"], "new_ok": x["ok"], "used": x["used"], "record": c["record"], "tools": x["tools"], "problems": x["problems"]} for c, o, x in zip(cases, old, new)]
    fixed = [r["id"] for r in rows if r["new_ok"] and not r["old_ok"]]
    broken = [r["id"] for r in rows if r["old_ok"] and not r["new_ok"]]
    rules = {}
    for r in new_rules:
        hit = [x for x in rows if r["id"] in x["used"]]
        rules[r["id"]] = {"applied": len(hit), "right": sum(x["new_ok"] for x in hit)}
    if broken:
        verdict = f"Rejected: it broke {len(broken)} case(s) that used to pass" + (f", even though it fixed {len(fixed)}" if fixed else "")
    elif len(fixed) < need:
        verdict = f"Rejected: it fixed {len(fixed)} case(s), and at least {need} are needed"
    else:
        verdict = f"Passed: fixed {len(fixed)} cases and broke none"
    return {"rows": rows, "fixed": fixed, "broken": broken, "old": sum(r["old_ok"] for r in rows), "new": sum(r["new_ok"] for r in rows),
            "total": len(rows), "rules": rules, "ok": not broken and len(fixed) >= need, "verdict": verdict}


def test(w, p, progress=lambda m: None):
    dept = data.SKILLS[p["skill"]]["department"]
    cases = [c for c in w.s["cases"] if c["dept"] == dept] + p["new_cases"]
    live = w.live(p["skill"])
    result = validate(w, p["skill"], apply_edit(live["rules"], p["edit"]), cases, p["need"], progress)
    p.update(base=live["v"], result=result, status="waiting" if result["ok"] else "rejected", verdict=result["verdict"])


def propose(w, skill, evidence="", group=None, manual="", need=MIN_FIXED, source="Typed by the lead", progress=lambda m: None, again=True):
    new_cases, given = [], (evidence, source)
    if group:
        eds = [e for e in w.s["edits"] if e["id"] in group["edits"]]
        n = len(group["emps"])
        source = f"{n} employees made the same correction" if n > 1 else "Promoted by the lead after 1 employee's correction"
        evidence = source + ".\n" + "\n".join(
            f"- {e['instruction']}\n  Email: {e['email']}\n  {looked_up(e)}\n  AI chose {e['draft_decision']}; the employee chose {e['decision']} and wrote: {e['final']}" for e in eds[:4])
        new_cases = [{"id": "from_" + e["id"], "dept": data.SKILLS[skill]["department"], "text": e["email"], "record": e["record"], "ref": e["ref"],
                      "expect": e["decision"], "source": "made from an employee's edit"} for e in eds if e["kind"] == "rule"]
    if manual:
        ed = {"op": "CREATE", "rule_id": "", "merge_with": "", "text": manual, "refs": [], "reason": "Typed by the lead"}
        bad = lint(w.live(skill)["rules"], ed, data.SKILLS[skill]["tools"])
    else:
        progress("The editor model is writing one edit")
        ed, bad = ask_editor(w, skill, evidence)
    ed.update(why=source, by=", ".join(data.EMPLOYEES.get(x, x) for x in group["emps"]) if group else "lead")
    p = {"id": f"pr{len(w.s['proposals']) + 1}", "skill": skill, "base": w.live(skill)["v"], "edit": ed, "key": group["key"] if group else "",
         "edits": group["edits"] if group else [], "source": source, "result": None, "new_cases": new_cases, "need": need, "status": "rejected", "verdict": ""}
    if ed["op"] == "NOOP":
        p.update(status="no change", verdict="No edit needed: " + ed["reason"])
    elif bad:
        p["verdict"] = "Rejected before testing: " + "; ".join(bad)
    else:
        test(w, p, progress)
    with lock:
        w.s["proposals"].append(p)
        w.save()
    if again and not manual and need and p["status"] == "rejected":  # one more try; the test stays exactly as strict
        progress("The first edit failed the test. The editor tries once more, and sees why")
        return propose(w, skill, given[0], group, "", need, given[1], progress, again=False)
    return p


def find(w, pid):
    return next(x for x in w.s["proposals"] if x["id"] == pid)


def approve(w, pid, by="lead"):
    with lock:
        p = find(w, pid)
        live = w.live(p["skill"])
        if p["status"] != "waiting":
            raise ValueError("This proposal is not waiting for approval.")
        if p["base"] != live["v"]:
            raise ValueError("The skill changed since this test. Press 'Test again' first.")
        k = w.s["skills"][p["skill"]]
        k["versions"].append({"v": len(k["versions"]), "rules": apply_edit(live["rules"], p["edit"]), "note": f"{p['edit']['op']}: {p['source']}",
                              "at": time.strftime("%Y-%m-%d %H:%M"), "policy_rev": w.s["policy_rev"], "tested": p["result"]["rules"],
                              "score": [p["result"]["new"], p["result"]["total"]]})
        k["live"] = len(k["versions"]) - 1
        p.update(status="live", approved_by=by)
        have = {c["id"] for c in w.s["cases"]}
        w.s["cases"] += [c for c in p["new_cases"] if c["id"] not in have]
        for e in w.s["edits"]:
            if e["id"] in p["edits"]:
                e["done"] = True
        if p["key"]:  # now a team rule, so it leaves the personal lists
            for emp, mine in w.s["overrides"].items():
                w.s["overrides"][emp] = [o for o in mine if (o["key"], o["skill"]) != (p["key"], p["skill"])]
        w.save()


# ---------- policy change ----------
def policy_change(w, dept, text, progress=lambda m: None):
    if w.s["pending_policy"]:
        raise ValueError("Confirm the earlier policy change first.")
    new = dict(re.findall(r"^\s*([A-Z]\d+)\s*[:.]\s*(.+?)\s*$", text, re.M))
    changed = {k: v for k, v in new.items() if w.s["policies"][dept].get(k) != v}
    if not changed:
        raise ValueError("Nothing changed. Write clauses like 'E1: new text'.")
    before = {k: w.s["policies"][dept].get(k, "(new clause)") for k in changed}
    skill = next(k for k, v in data.SKILLS.items() if v["department"] == dept)
    cases = {c["id"]: c for c in w.s["cases"] if c["dept"] == dept}
    progress("Finding saved answers that the new policy changes")
    out = {"updates": []}
    if cases:
        item = {"type": "object", "required": ["case_id", "decision", "why"], "properties": {"case_id": {"type": "string"}, "decision": {"type": "string", "enum": data.DECISIONS}, "why": {"type": "string"}}}
        out = ask("editor", "A policy changed. For each saved test case, check whether the correct decision changes BECAUSE of the new clause text. List only the cases whose decision changes. Be literal about day limits. If the old and the new clause treat a case the same way, its decision stays as it is, even where the current decision is not what the policy says: that is this team's established practice. "
                  "Decisions: approve = accept; deny = refuse; escalate = pass to the lead; ask_info = the student must get something first; answer = advice only.",
                  "CHANGED CLAUSES\n" + "\n".join(f"[{k}] before: {before[k]}\n     now: {v}" for k, v in changed.items()) + "\n\nCASES\n"
                  + "\n".join(json.dumps({"case_id": c["id"], "email": c["text"], "record": c["record"], "decision": c["expect"]}) for c in cases.values()),
                  {"type": "object", "required": ["updates"], "properties": {"updates": {"type": "array", "items": item}}})
    updates = [{**u, "was": cases[u["case_id"]]["expect"], "text": cases[u["case_id"]]["text"], "record": cases[u["case_id"]]["record"]}
               for u in out["updates"] if u["case_id"] in cases and u["decision"] != cases[u["case_id"]]["expect"]]
    with lock:
        now = time.strftime("%Y-%m-%d %H:%M")
        for k in changed:  # the old wording is kept with its dates
            since = next((h["to"] for h in reversed(w.s["policy_history"]) if (h["dept"], h["id"]) == (dept, k)), "")
            w.s["policy_history"].append({"dept": dept, "id": k, "text": before[k], "from": since, "to": now})
        w.s["policies"][dept].update(changed)  # the agent reads the new policy from now on
        w.s["policy_rev"] += 1
        for t in w.s["traces"]:  # a precedent that relied on the old clause is not used again until a lead confirms it
            hit = sorted(set(t["policy_clause_ids"]) & set(changed))
            if t["department"] == dept and t["exception"] and hit:
                t.update(stale=True, stale_why=", ".join(hit) + " changed")
        w.s["pending_policy"] = {"dept": dept, "skill": skill, "before": before, "after": changed, "updates": updates,
                                 "flagged": [r["id"] for r in w.live(skill)["rules"] if set(r.get("refs", [])) & set(changed)]}
        w.save()


def policy_confirm(w, answers, progress=lambda m: None):
    pend = w.s["pending_policy"]
    if not pend:
        raise ValueError("There is no policy change to confirm.")
    changed = []
    with lock:
        for c in w.s["cases"]:
            if answers.get(c["id"]) in data.DECISIONS and answers[c["id"]] != c["expect"]:
                c.update(expect=answers[c["id"]], must_say="", must_call="")
                changed.append(c)
        w.s["pending_policy"] = None
        w.save()
    progress("Checking whether the current skill already gives the new answers")
    wrong = [(c, r["decision"]) for c, r in zip(changed, replay(w, pend["skill"], w.live(pend["skill"])["rules"], changed)) if not r["ok"]]
    if changed and not wrong:  # tested, not assumed
        p = {"id": f"pr{len(w.s['proposals']) + 1}", "skill": pend["skill"], "base": w.live(pend["skill"])["v"], "edit": {"op": "NOOP", "rule_id": "", "text": ""}, "key": "", "edits": [],
             "source": "Policy change in " + ", ".join(pend["after"]), "result": None, "new_cases": [], "need": 0, "status": "no change",
             "verdict": f"No edit needed: the current skill already gives all {len(changed)} new answers"}
        with lock:
            w.s["proposals"].append(p)
            w.save()
        return p
    ev = "A policy changed. UPDATE the rule that now conflicts with it. Keep every condition of the old rule, and say clearly which decision to choose on each side of the new condition. Cases outside the old rule must not be affected.\n"
    if wrong:
        ev += "With the current rules the agent still gets these wrong, so NOOP is not acceptable:\n" + "\n".join(
            f"- Email: {c['text']} Record: {json.dumps(c['record'])} Agent chose {d}; the lead confirmed {c['expect']}." for c, d in wrong[:2]) + "\n"
    ev += "\n".join(f"[{k}] before: {pend['before'][k]}\n     now: {v}" for k, v in pend["after"].items())
    return propose(w, pend["skill"], evidence=ev, need=max(1, (len(wrong) + 1) // 2), source="Policy change in " + ", ".join(pend["after"]), progress=progress)


# ---------- evidence ----------
def proof(w, progress=lambda m: None):
    """Emails the loop never saw, under the original policy."""
    sk = "exam-cell-revaluation"
    learned = [v for v in w.s["skills"][sk]["versions"] if v["policy_rev"] == 0][-1]
    out, sets = [], [("No skill", []), (f"Learned live so far (v{learned['v']})", learned["rules"])]
    if w.s["sim"]:
        sets.append(("Learned in four simulated weeks", w.s["sim"]["rules"]))
    for name, rules in [*sets, ("Written by hand", data.HANDWRITTEN)]:
        done = [0]

        def tick():
            done[0] += 1
            progress(f"{name}: {done[0]} of {len(data.SEALED)}")
        r = replay(w, sk, rules, data.SEALED, policies=data.POLICIES, tick=tick)
        out.append({"name": name, "ok": sum(x["ok"] for x in r), "total": len(r), "rows": [x["decision"] for x in r], "right": [x["ok"] for x in r],
                    "lookups": round(sum(len(x["tools"]) for x in r) / len(r), 1), "tokens": round(sum(x["tokens"] for x in r) / len(r))})
    with lock:
        w.s["proof"] = {"conditions": out, "cases": [{"text": c["text"], "expect": c["expect"]} for c in data.SEALED]}
        w.save()


GO = "Go only if precedents fix at least 3 of the 4 exceptions that are wrong without them, and get no near miss or normal email wrong that was right without them."


def exception_test(w, progress=lambda m: None):
    """Do precedents help with rare exceptions without spreading to look-alikes? The rule for success (GO) was written before the first run."""
    sk, x = "exam-cell-revaluation", World()
    for n, e in enumerate(data.EXCEPTIONS):  # stored and endorsed through the same code the app uses
        run = {"mail": data.EXC_CASES[0]["id"], "skill": sk, "version": 0, "decision": "deny", "reply": "", "steps": [], "policy_refs": ["E1"]}
        record_trace(x, run, {"skill": sk, "emp": "priya", "email": e["request"], "record": e["record"], "decision": e["decision"], "final": e["reply"],
                              "kind": "exception", "instruction": "", "cost": 1})
        endorse(x, f"T{n + 1}", "leena", e["applies_when"])
    ways, out = [("Policy + skill", data.HANDWRITTEN, False), ("Policy + skill + precedents", data.HANDWRITTEN, True)], []
    for name, rules, use in ways:
        done = [0]

        def tick():
            done[0] += 1
            progress(f"{name}: {done[0]} of {len(data.EXC_CASES)}")
        r = replay(x, sk, rules, data.EXC_CASES, policies=data.POLICIES, tick=tick, precedents=use)
        out.append({"name": name, "right": [q["ok"] for q in r], "rows": [q["decision"] for q in r], "used": [q["precedents"] for q in r], "tokens": round(sum(q["tokens"] for q in r) / len(r)),
                    "groups": {g: [sum(q["ok"] for q, c in zip(r, data.EXC_CASES) if c["group"] == g), sum(c["group"] == g for c in data.EXC_CASES)] for g in ("exception", "near miss", "normal")}})
    skill, full = out
    gain = full["groups"]["exception"][0] - skill["groups"]["exception"][0]
    harm = [c["text"] for c, a, b in zip(data.EXC_CASES, skill["right"], full["right"]) if c["group"] != "exception" and a and not b]
    with lock:
        w.s["exceptions"] = {"conditions": out, "cases": [{k: c[k] for k in ("text", "expect", "group")} for c in data.EXC_CASES], "rule": GO, "gain": gain, "harm": harm, "go": gain >= 3 and not harm}
        w.save()


def simulate(w, progress=lambda m: None):
    """24 emails over 4 weeks with simulated employees and a simulated lead. Same engine, separate copy of the state."""
    sk, emps, pts = "exam-cell-revaluation", list(data.EMPLOYEES), []
    learn, frozen = World(), World()
    for i, c in enumerate(data.weeks()):
        emp, point = emps[i % len(emps)], {"n": i + 1, "week": i // 6 + 1}
        for name, x in (("control", frozen), ("learned", learn)):
            progress(f"Simulated email {i + 1} of 24 ({name})")
            o = agent.decide(x, sk, x.live(sk)["rules"], c["text"], c["id"], who=emp if x is learn else None)
            decision, reply = data.usual_fix("exam-cell", c["record"], c["text"])
            if o["decision"] == decision:
                reply = o["reply"]  # a good draft is sent unchanged
            point[name] = edit_cost(o["reply"], reply)
            if x is learn:
                capture(x, {**o, "skill": sk, "version": x.live(sk)["v"], "scrubbed": c["text"], "mail": c["id"]}, emp, decision, reply)
                for g in groups(x):
                    if len(g["emps"]) >= CONSENSUS and sum(p["key"] == g["key"] for p in x.s["proposals"]) < 4:
                        p = propose(x, sk, group=g, progress=lambda m, n=i + 1: progress(f"Email {n}: {m}"))
                        if p["status"] == "waiting":
                            approve(x, p["id"], "simulated lead")
                            point["event"] = p["edit"]["text"]
        pts.append(point)
    with lock:
        w.s["sim"] = {"points": pts, "rules": learn.live(sk)["rules"], "rejected": sum(p["status"] == "rejected" for p in learn.s["proposals"])}
        w.save()


def health(w):
    def avg(v):
        return round(sum(v) / len(v), 2) if v else None

    def alike(a, b):
        a, b = search.words(a), search.words(b)
        return len(a & b) / max(1, len(a | b))
    out, conflicts, promote, ids = {}, [], [], list(data.SKILLS)
    for sk in ids:
        costs = [x["cost"] for x in w.s["edits"] if x["skill"] == sk]
        last, prev = avg(costs[-5:]), avg(costs[-10:-5])
        alert = ""
        if (w.s["pending_policy"] or {}).get("skill") == sk:
            alert = "A policy change is waiting for the lead."
        elif prev is not None and last > prev + .15:
            alert = "Employees are editing more than before. Check the open corrections."
        tested = w.live(sk).get("tested", {})
        out[sk] = {"replies": len(costs), "unchanged": sum(c == 0 for c in costs), "cost": last, "alert": alert, "autonomy": w.autonomy(sk),
                   "score": w.live(sk).get("score"), "rules": [{**r, **tested.get(r["id"], {})} for r in w.live(sk)["rules"]]}
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            conflicts.append({"a": a, "b": b, "overlap": round(alike(data.SKILLS[a]["description"], data.SKILLS[b]["description"]), 2)})
            promote += [{"a": a, "b": b, "text": r["text"]} for r in w.live(a)["rules"] for q in w.live(b)["rules"] if alike(r["text"], q["text"]) >= .6]
    return {"skills": out, "conflicts": conflicts, "promote": promote}
