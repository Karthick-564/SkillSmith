"""Who may do what, which approvals still count, and how a case moves from step to step. Code only."""
from . import definition as df, paper as P
from .world import Hidden, now, select


# ---------- who ----------
def gate(w, d, c, s):
    """(rule, people) who decide this step. The first rule that fits wins."""
    vals = P.known(c)
    for r in s["gate"]["by"]:
        hit = df.value(r.get("when", {"is": True}), vals)
        if hit is None:
            raise ValueError("First needed: " + unknown(d, r["when"], vals))
        if hit is True:
            break
    if r.get("recorded_by"):
        return r, [c["owner"]]
    no = {c["owner"]} if "owner" in s["gate"].get("not_by", []) else set()
    no |= set(c.get("owners", []))  # whoever had the case before worked on it too
    no |= {a["who"] for a in c["approvals"] if a["stage"] in s["gate"].get("not_by", [])}
    return r, [p for p, x in w.people.items() if r["role"] in x["roles"].get(c["team"], []) and p not in no]


def unknown(d, expr, vals):
    return ", ".join(df.label(d, k) for k in sorted(df.names(expr) - set(vals)))


def lacking(d, c, s):
    """Facts that must be confirmed before this step can finish."""
    keys = [k for k in s.get("needs", []) if k not in s.get("sets", [])]
    if s.get("artifact") and s["does"] in ("draft", "revise", "deliver"):
        keys += [k for k in sorted(P.used_facts(d, c, s["artifact"])) if (P.current(c, k) or {}).get("state") == "disputed"]
    return P.missing(d, c, dict.fromkeys(keys))


def need(d, c, s):
    m = lacking(d, c, s)
    if m:
        raise ValueError("First needed: " + ", ".join(df.label(d, k) for k in m))


def turn(w, d, c):
    """The people the case waits for."""
    if not c["open"]:
        return []
    s = df.stage(d, c["stage"])
    if s["does"] != "approve" or lacking(d, c, s):
        return [c["owner"]]
    try:
        return gate(w, d, c, s)[1]
    except ValueError:
        return [c["owner"]]


def may_see(w, who, c):
    return who == c["owner"] or who in turn(w, w.d(c), c) or any(a["who"] == who for a in c["approvals"])


def get(w, who, i):
    c = w.cases.get(str(i))
    if not c or not may_see(w, who, c):
        raise Hidden("That case was not found.")
    return c


# ---------- approvals ----------
def counts(s):
    return s.get("counts") or list(s["outcomes"])[:1]


def approval(c, i):
    return next((a for a in reversed(c["approvals"]) if a["stage"] == i), None)


def valid(d, c, i):
    """An approval counts only for exactly what was approved."""
    s, a = df.stage(d, i), approval(c, i)
    return bool(a) and a["outcome"] in counts(s) and a["mark"] == P.mark(d, c, s)


def not_valid(d, c, s):
    return [r for r in s.get("requires", []) if not valid(d, c, r)]


def approved_version(d, c, s):
    """The newest version for which every needed approval is on file, or None."""
    def ok(v, r):
        return any(a["stage"] == r and a["n"] == v["n"] and a["outcome"] in counts(df.stage(d, r)) for a in c["approvals"])
    return next((v for v in reversed(P.out(c, s.get("artifact"))["versions"]) if all(ok(v, r) for r in s.get("requires", []))), None)


# ---------- moving ----------
def pick(d, target, vals):
    for r in df.rules(target):
        hit = df.value(r.get("when", {"is": True}), vals)
        if hit is None:
            raise ValueError("First needed: " + unknown(d, r["when"], vals))
        if hit is True:
            return r["to"]


def advance(d, c, target, who, outcome="", reason=""):
    """Leaves this step and goes on, through automatic steps, until a person is needed."""
    c["runs"].append({"stage": c["stage"], "outcome": outcome, "who": who, "at": now(), "reason": reason})
    for _ in range(20):
        if target == "end":
            c.update(open=False, end=outcome or "Finished")
            return
        c["stage"] = target
        s = df.stage(d, target)
        if s["mode"] != "auto" or lacking(d, c, s):
            return
        P.compute(d, c)
        c["runs"].append({"stage": target, "outcome": "", "who": "app", "at": now(), "reason": ""})
        target = pick(d, s["next"], P.known(c))
    raise ValueError("This kind of work runs in a circle.")


# ---------- writing into a case ----------
def given(w, d, c, s):
    """What a step may use. A step that changes a document also sees what its draft step saw, so that sources stay the same."""
    uses = [u for x in d["stages"] if x["id"] == s["id"] or (s.get("artifact") and x.get("artifact") == s["artifact"]) for u in x.get("uses", [])]
    start = [P.current(c, k)["value"] for x in d["stages"] if x["does"] == "choose" for k in x.get("sets", []) if P.current(c, k)]
    return select(w, c, uses, P.known(c)) + [w.items[i] for i in start if i in w.items]


def own_check(x):
    """The check that somebody set on a rule in the library, in the engine's form."""
    c = x["check"]
    rule = {"least": "ge", "most": "le"}.get(c["type"])
    if rule:
        return {"check": "fact_rule", "level": "block", "policy": x["id"], "message": x["title"], "args": {"rule": {rule: [c["fact"], c["n"]]}}}
    return {"check": "block_never_says" if c["type"] == "never" else "block_must_say", "level": "block", "policy": x["id"], "message": x["title"], "args": {"block": x["block"], "any_of": c["words"]}}


def all_checks(w, d, aid, mat):
    """The checks of the workflow file, as the library has them now, and those of rules that were added later."""
    out, parts = [], {b["type"] for b in df.art(d, aid)["blocks"]}
    for x in d["stages"]:
        if x.get("artifact") == aid:
            for k in x.get("checks", []):
                p = w.items.get(k.get("policy"), {})
                if k not in out and "check" not in p and not p.get("retired"):
                    out.append(k)
    for x in mat:
        if x.get("check"):
            k = own_check(x)
            if ("block" not in k["args"] or k["args"]["block"] in parts) and all(df.fact(d, f) for f in df.names(k["args"].get("rule", {"is": 1}))):
                out.append(k)
    return out


def writer(d, aid):
    """The step that writes this document."""
    return next(x for x in d["stages"] if x.get("artifact") == aid and x["does"] in ("draft", "revise"))


def write(w, d, c, aid, block, t, who, claimed=(), origin=None):
    o = c["out"].setdefault(aid, {"blocks": {}, "versions": []})
    mat = given(w, d, c, writer(d, aid))
    src = P.trace(t, mat, claimed, all_checks(w, d, aid, mat), block)
    o["blocks"].setdefault(block, []).append({"t": t, "src": src, "who": who, "at": now(), "origin": origin})


def set_fact(c, k, value, state, who, src=None, note=""):
    c["facts"].setdefault(k, []).append({"value": value, "state": state, "by": who, "at": now(), "src": src, "note": note})


def results(w, d, c, aid):
    """Every check on a document, whichever step it is in."""
    s = writer(d, aid)
    mat = given(w, d, c, s)
    return P.run_checks(d, c, {**s, "checks": all_checks(w, d, aid, mat)}, mat)


def failing(w, d, c, aid):
    return [k for k in results(w, d, c, aid) if not k["ok"] and k["level"] == "block"]
