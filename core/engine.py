"""RL-style loop on skill text. Reward = edit cost and replay score; bad edits are rejected. No model is trained."""
import json, pathlib, re, sqlite3, threading, time
from concurrent.futures import ThreadPoolExecutor
from . import agent, data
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
            "cases": copy(data.CASES), "pending_policy": None, "sim": None, "proof": None, "skills": skills}


class World:
    """All state. The app saves it to SQLite; a simulation uses its own in-memory copy."""

    def __init__(self, path=None):
        self.path = path
        self.s = self._load() or fresh()
        self.save()

    def _load(self):
        if not self.path or not pathlib.Path(self.path).exists():
            return None
        c = sqlite3.connect(self.path)
        rows = dict(c.execute("select name, json from docs").fetchall())
        c.close()
        return {k: json.loads(v) for k, v in rows.items()} if set(rows) == set(fresh()) else None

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
            keep = {k: self.s[k] for k in ("sim", "proof")}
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


# ---------- learn from an edit ----------
LABEL_SYS = """An employee corrected an AI draft. Say what KIND of correction it is: rule = a different decision or step for this situation; style = only tone, length or format; fact = a fact or policy was quoted wrongly; one_off = a detail of this one student. If the decision changed, it is a rule.
Then give a short kebab-case key naming the situation. Reuse an existing key when the situation and the correction are the same.
Then write the instruction as one sentence starting with 'If': the condition in the email or record that explains the correction, and the decision to choose. Do not include a student's name or exact numbers."""
LABEL_SCHEMA = {"type": "object", "required": ["kind", "key", "instruction"], "properties": {
    "kind": {"type": "string", "enum": ["rule", "style", "fact", "one_off"]}, "key": {"type": "string"}, "instruction": {"type": "string"}}}


def capture(w, run, emp, decision, reply, name="", sid=""):
    final, first = agent.scrub(reply, name, sid).strip(), run["reply"].strip()
    e = {"id": f"ed{len(w.s['edits']) + 1}", "skill": run["skill"], "version": run["version"], "emp": emp, "draft": first, "final": final,
         "draft_decision": run["decision"], "decision": decision, "cost": edit_cost(first, final), "kind": "no_change", "key": "",
         "instruction": "", "email": run["scrubbed"], "record": run["record"], "done": False}
    if decision != run["decision"]:
        e["cost"] = max(e["cost"], 0.1)
    if e["cost"] > 0:
        keys = {x["key"]: x["instruction"] for x in w.s["edits"] if x["skill"] == e["skill"] and x["key"]}
        out = ask("agent", LABEL_SYS, f"EXISTING KEYS\n{json.dumps(keys, indent=1) if keys else '(none)'}\n\nEMAIL\n{e['email']}\n\nRECORD\n{json.dumps(e['record'])}"
                  f"\n\nDRAFT ({e['draft_decision']})\n{first}\n\nFINAL ({decision})\n{final}", LABEL_SCHEMA)
        e.update(kind=out["kind"], key=re.sub(r"[^a-z0-9]+", "-", out["key"].lower()).strip("-"), instruction=out["instruction"])
    with lock:
        w.s["edits"].append(e)
        if e["kind"] in ("rule", "style"):  # every edit is personal first
            mine = w.s["overrides"].setdefault(emp, [])
            if not any(o["key"] == e["key"] and o["skill"] == e["skill"] for o in mine):
                mine.append({"key": e["key"], "skill": e["skill"], "text": e["instruction"], "kind": e["kind"]})
        w.save()
    return e


def groups(w):
    """Open corrections grouped by situation, with the number of different employees."""
    g = {}
    for e in w.s["edits"]:
        if e["key"] and not e["done"] and e["kind"] != "one_off":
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


def lint(rules, ed):
    bad, t = [], ed.get("text", "")
    if ed["op"] in ("CREATE", "UPDATE", "MERGE"):
        if not re.match(r"(if|when)\b", t, re.I):
            bad.append("the rule must start with its condition (If or When)")
        if len(t.split()) > 50:
            bad.append("the rule is longer than 50 words")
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
A rule is one sentence of at most 40 words. It starts with 'If' and a precise condition, so that it never fires on other requests. Then it names the decision to choose (approve, deny, ask_info, escalate or answer) and what to tell the student.
Point to a policy ID instead of copying fees or day limits. Never include a student's details. Use an empty string for fields you do not need."""
EDIT_SCHEMA = {"type": "object", "required": ["op", "rule_id", "merge_with", "text", "policy_refs", "reason"], "properties": {
    "op": {"type": "string", "enum": ["CREATE", "UPDATE", "MERGE", "PRUNE", "NOOP"]}, "rule_id": {"type": "string"}, "merge_with": {"type": "string"},
    "text": {"type": "string"}, "policy_refs": {"type": "array", "items": {"type": "string"}}, "reason": {"type": "string"}}}


def ask_editor(w, skill, evidence):
    rules = w.live(skill)["rules"]
    past = [f"{p['edit']['text']} -> {p['verdict']}" for p in w.s["proposals"] if p["skill"] == skill and p["status"] in ("rejected", "declined")][-4:]
    pol = w.s["policies"][data.SKILLS[skill]["department"]]
    user = ("CURRENT RULES\n" + ("\n".join(f"[{r['id']}] {r['text']}" for r in rules) or "(none)")
            + "\n\nPOLICY\n" + "\n".join(f"[{k}] {v}" for k, v in pol.items())
            + "\n\nEARLIER EDITS THAT FAILED\n" + ("\n".join(past) or "(none)") + "\n\nEVIDENCE\n" + evidence)
    for _ in range(2):
        o = ask("editor", EDITOR_SYS, user, EDIT_SCHEMA)
        ed = {"op": o["op"], "rule_id": o["rule_id"].strip("[]"), "merge_with": o["merge_with"].strip("[]"), "text": o["text"].strip(),
              "refs": [p for p in o["policy_refs"] if p in pol], "reason": o["reason"]}
        bad = lint(rules, ed)
        if not bad:
            break
        user += "\n\nYOUR LAST EDIT WAS INVALID: " + "; ".join(bad) + "\n" + json.dumps(o)
    return ed, bad


# ---------- validate by replay ----------
def replay(w, skill, rules, cases, sample=0, policies=None, tick=lambda: None):
    def one(c):
        o = agent.decide(w, skill, rules, c["text"], c["record"], policies, sample=sample)
        tick()
        return {"decision": o["decision"], "ok": o["decision"] == c["expect"], "used": [u.strip("[]") for u in o["rules_used"]]}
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
    if flips:  # a changed result must hold in 2 of 3 runs
        progress(f"Checking {len(flips)} changed results twice more")
        sub = [cases[i] for i in flips]
        for side, rules in ((old, base), (new, new_rules)):
            again = [replay(w, skill, rules, sub, s) for s in (1, 2)]
            for j, i in enumerate(flips):
                side[i]["ok"] = side[i]["ok"] + again[0][j]["ok"] + again[1][j]["ok"] >= 2
    rows = [{"id": c["id"], "text": c["text"], "expect": c["expect"], "source": c["source"], "old": o["decision"], "new": x["decision"],
             "old_ok": o["ok"], "new_ok": x["ok"], "used": x["used"]} for c, o, x in zip(cases, old, new)]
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


def propose(w, skill, evidence="", group=None, manual="", need=MIN_FIXED, source="Typed by the lead", progress=lambda m: None):
    new_cases = []
    if group:
        eds = [e for e in w.s["edits"] if e["id"] in group["edits"]]
        n = len(group["emps"])
        source = f"{n} employees made the same correction" if n > 1 else "Promoted by the lead after 1 employee's correction"
        evidence = source + ".\n" + "\n".join(
            f"- {e['instruction']}\n  Email: {e['email']}\n  Record: {json.dumps(e['record'])}\n  AI chose {e['draft_decision']}; the employee chose {e['decision']} and wrote: {e['final']}" for e in eds[:4])
        new_cases = [{"id": "from_" + e["id"], "dept": data.SKILLS[skill]["department"], "text": e["email"], "record": e["record"],
                      "expect": e["decision"], "source": "made from an employee's edit"} for e in eds if e["kind"] == "rule"]
    if manual:
        ed = {"op": "CREATE", "rule_id": "", "merge_with": "", "text": manual, "refs": [], "reason": "Typed by the lead"}
        bad = lint(w.live(skill)["rules"], ed)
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
        out = ask("editor", "A policy changed. For each saved test case, check whether the correct decision changes BECAUSE of the new clause text. List only the cases whose decision changes. Be literal about day limits. "
                  "Decisions: approve = accept; deny = refuse; escalate = pass to the lead; ask_info = the student must get something first; answer = advice only.",
                  "CHANGED CLAUSES\n" + "\n".join(f"[{k}] before: {before[k]}\n     now: {v}" for k, v in changed.items()) + "\n\nCASES\n"
                  + "\n".join(json.dumps({"case_id": c["id"], "email": c["text"], "record": c["record"], "decision": c["expect"]}) for c in cases.values()),
                  {"type": "object", "required": ["updates"], "properties": {"updates": {"type": "array", "items": item}}})
    updates = [{**u, "was": cases[u["case_id"]]["expect"], "text": cases[u["case_id"]]["text"], "record": cases[u["case_id"]]["record"]}
               for u in out["updates"] if u["case_id"] in cases and u["decision"] != cases[u["case_id"]]["expect"]]
    with lock:
        w.s["policies"][dept].update(changed)  # the agent reads the new policy from now on
        w.s["policy_rev"] += 1
        w.s["pending_policy"] = {"dept": dept, "skill": skill, "before": before, "after": changed, "updates": updates,
                                 "flagged": [r["id"] for r in w.live(skill)["rules"] if set(r.get("refs", [])) & set(changed)]}
        w.save()


def policy_confirm(w, answers, progress=lambda m: None):
    pend = w.s["pending_policy"]
    if not pend:
        raise ValueError("There is no policy change to confirm.")
    changed = 0
    with lock:
        for c in w.s["cases"]:
            if answers.get(c["id"]) in data.DECISIONS and answers[c["id"]] != c["expect"]:
                c["expect"] = answers[c["id"]]
                changed += 1
        w.s["pending_policy"] = None
        w.save()
    ev = "A policy changed. UPDATE the rule that now conflicts with it, or choose NOOP if every rule still holds. Keep the part of the old rule that still applies.\n"
    ev += "\n".join(f"[{k}] before: {pend['before'][k]}\n     now: {v}" for k, v in pend["after"].items())
    return propose(w, pend["skill"], evidence=ev, need=max(1, (changed + 1) // 2), source="Policy change in " + ", ".join(pend["after"]), progress=progress)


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
        out.append({"name": name, "ok": sum(x["ok"] for x in r), "total": len(r), "rows": [x["decision"] for x in r]})
    with lock:
        w.s["proof"] = {"conditions": out, "cases": [{"text": c["text"], "expect": c["expect"]} for c in data.SEALED]}
        w.save()


def simulate(w, progress=lambda m: None):
    """24 emails over 4 weeks with simulated employees and a simulated lead. Same engine, separate copy of the state."""
    sk, emps, pts = "exam-cell-revaluation", list(data.EMPLOYEES), []
    learn, frozen = World(), World()
    for i, c in enumerate(data.weeks()):
        emp, point = emps[i % len(emps)], {"n": i + 1, "week": i // 6 + 1}
        for name, x in (("control", frozen), ("learned", learn)):
            progress(f"Simulated email {i + 1} of 24 ({name})")
            over = x.s["overrides"].get(emp, []) if x is learn else []
            o = agent.decide(x, sk, x.live(sk)["rules"], c["text"], c["record"], overrides=over)
            decision, reply = data.usual_fix("exam-cell", c["record"], c["text"])
            if o["decision"] == decision:
                reply = o["reply"]  # a good draft is sent unchanged
            point[name] = edit_cost(o["reply"], reply)
            if x is learn:
                capture(x, {**o, "skill": sk, "version": x.live(sk)["v"], "scrubbed": c["text"], "record": c["record"]}, emp, decision, reply)
                for g in groups(x):
                    if len(g["emps"]) >= CONSENSUS and sum(p["key"] == g["key"] for p in x.s["proposals"]) < 2:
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
        a, b = agent.words(a), agent.words(b)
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
