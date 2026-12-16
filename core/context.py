"""Chooses what the agent may read for one email. Every item records its source, scope, score and why it was kept or dropped.
Order: access filter (in code, before any search) -> rank -> limits."""
from . import data, search

MAX_PRECEDENTS, POLICY_K, MAX_TOKENS = 4, 5, 1500
MIN_ALIKE = 0.70  # a precedent must be at least this similar to the email


def tokens(t):
    return round(len(t) / 4)  # rough estimate, used only for the size limit


def may_see(item, dept, who):
    """The one access rule. who is None in tests and replays, so nothing personal can enter them."""
    if item["scope"] == "organisation":
        return True
    if item["scope"] == "department":
        return item["owner"] == dept
    return who is not None and item["owner"] == who


def candidates(w, rules, skill, policies, use_precedents):
    """Everything stored anywhere, before the access filter."""
    yield from ({"kind": "org", "id": f"O{i + 1}", "text": t, "scope": "organisation", "owner": ""} for i, t in enumerate(data.ORG_RULES))
    for d, clauses in policies.items():
        yield from ({"kind": "policy", "id": k, "text": t, "scope": "department", "owner": d} for k, t in clauses.items())
    for s, meta in data.SKILLS.items():
        for r in rules if s == skill else w.live(s)["rules"]:
            yield {"kind": "rule", "id": r["id"], "text": r["text"], "refs": r.get("refs", []), "scope": "department", "owner": meta["department"], "skill": s}
    for emp, mine in w.s["overrides"].items():
        yield from ({"kind": "override", "id": f"{emp}:{o['key']}", "text": o["text"], "scope": "personal", "owner": emp, "skill": o["skill"]} for o in mine)
    if use_precedents:
        for t in w.s["traces"]:
            if t["exception"]:
                yield {"kind": "precedent", "id": t["id"], "text": f"Applies only when {t['applies_when']}. Decision: {t['decision']}. Reply sent then: {t['final_reply']}",
                       "ask": t["request"], "scope": "department", "owner": t["department"], "skill": t["task"], "endorsed": t["endorsed"], "stale": t["stale"]}


def assemble(w, skill, text, rules, policies, who=None, query="", use_precedents=True):
    dept, items, blocked = data.SKILLS[skill]["department"], [], {}
    for c in candidates(w, rules, skill, policies, use_precedents):
        if may_see(c, dept, who):
            items.append({**c, "included": False, "score": None, "why": ""})
        else:
            blocked[c["kind"]] = blocked.get(c["kind"], 0) + 1

    def keep(i, why):
        i.update(included=True, why=why)

    for i in items:
        if i["kind"] == "org":
            keep(i, "always included")
        elif i["kind"] in ("rule", "override"):
            if i["skill"] == skill:
                keep(i, "rule of the chosen skill" if i["kind"] == "rule" else "your own correction")
            else:
                i["why"] = "belongs to another task"

    clauses = {i["id"]: i for i in items if i["kind"] == "policy"}
    found = search.rank({k: i["text"] for k, i in clauses.items()}, text)
    best = max([s for _, s in found if s is not None] or [1])
    if query and best < search.NOT_COVERED:  # the router's search words may be clearer than the email
        best = max([s for _, s in search.rank({k: i["text"] for k, i in clauses.items()}, query) if s is not None] or [1])
    cited = {p for i in items if i["kind"] == "rule" and i["included"] for p in i["refs"]}
    for k, s in found:
        clauses[k]["score"] = s
        if k in cited:
            keep(clauses[k], "cited by a skill rule")
        elif k in data.PINNED.get(dept, []):
            keep(clauses[k], "always needed for this task")
    for k, _ in found:
        if not clauses[k]["included"]:
            if sum(i["included"] for i in clauses.values()) < POLICY_K:
                keep(clauses[k], "close in meaning to the email")
            else:
                clauses[k]["why"] = f"less relevant, over the limit of {POLICY_K}"

    past = {i["id"]: i for i in items if i["kind"] == "precedent"}
    for i in past.values():
        i["why"] = "for another task" if i["skill"] != skill else "not approved by a lead" if not i["endorsed"] else "out of date after a policy change" if i["stale"] else ""
    n = 0
    for k, s in search.rank({k: i["ask"] for k, i in past.items() if not i["why"]}, text):
        past[k]["score"] = s
        if s is not None and s < MIN_ALIKE:
            past[k]["why"] = "not similar enough"
        elif n >= MAX_PRECEDENTS:
            past[k]["why"] = f"over the limit of {MAX_PRECEDENTS}"
        else:
            n += 1
            keep(past[k], "similar to an approved exception")

    size = sum(tokens(i["text"]) for i in items if i["included"])
    for i in sorted((i for i in past.values() if i["included"]), key=lambda i: i["score"] or 0):
        if size > MAX_TOKENS:
            i.update(included=False, why="over the size limit")
            size -= tokens(i["text"])
    return {"items": items, "blocked": blocked, "covered": best >= search.NOT_COVERED, "size": size, "limit": MAX_TOKENS}


def sections(bundle, office, text):
    """The bundle as the agent reads it. Nothing else is added except what its tools return."""
    def part(kind, line):
        return "\n".join(line(i) for i in bundle["items"] if i["kind"] == kind and i["included"])
    return {
        "Office": office,
        "Organisation rules": part("org", lambda i: "- " + i["text"]),
        "Approved precedents": part("precedent", lambda i: f"[{i['id']}] {i['text']}") or "(none)",
        "Task skill": part("rule", lambda i: f"[{i['id']}] {i['text']}") or "(no rules yet)",
        "Personal overrides": part("override", lambda i: "- " + i["text"]) or "(none)",
        "Policy found": part("policy", lambda i: f"[{i['id']}] {i['text']}") + ("" if bundle["covered"] else "\n(No clause clearly covers this email.)"),
        "Student email": f"<email>\n{text}\n</email>"}
