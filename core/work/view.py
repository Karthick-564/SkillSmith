"""What one person may see, in words for the screen. The page draws this and works out no rules itself."""
import datetime
from ..desk import diff
from . import ai, definition as df, engine as E, gates as G, paper as P
from .world import ALL, can_read, fits, look, manages

LIMIT = "Fictional data. Not legal or financial advice. A person must check every document."
DRAWERS = {"policy": "Must follow", "skill": "How we do it", "clause": "Ready wording", "precedent": "Past examples", "figure": "Live figures", "fact": "This case's file"}
DRAWER_OF = {"template": "clause", "personal": "skill"}
MODE = {"human": "person", "assisted": "person + AI", "draft": "AI draft", "auto": "app"}


def name(w, p):
    return w.people[p]["name"] if p in w.people else {"ai": "the AI", "app": "the app", "record": "the record"}.get(p, p)


def team_name(t):
    return "Whole firm" if t == ALL else t.title()


def drawer(kind):
    return DRAWER_OF.get(kind, kind)


def brief(w, x):
    return {"kind": drawer(x["kind"]), "id": x["id"], "v": x["v"], "title": x["title"], "words": x["text"], "owner": name(w, x["owner"]), "mine": x.get("scope") == "personal", "look": look(w, x)}


def role(d, r):
    return d.get("roles", {}).get(r, r)


# ---------- My work, menu, approvals ----------
def waits_for(w, d, c, who):
    if not c["open"]:
        return c["end"]
    t = G.turn(w, d, c)
    return "you" if who in t else " or ".join(name(w, p) for p in t) or "nobody with this role"


def row(w, c, who):
    d = w.d(c)
    s = df.stage(d, c["stage"])
    left = (df.day(c["due"]) - datetime.date.today()).days if c["due"] and c["open"] else None
    return {"id": c["id"], "title": c["title"], "kind": d["title"], "step": s["name"] if c["open"] else c["end"], "needed": len(upcoming(d, c, s)) if c["open"] and s["does"] in ("extract", "compute", "draft", "revise", "deliver") else 0,
            "waiting": waits_for(w, d, c, who), "track": [{"name": x["name"], "state": x["state"], "approval": x["approval"]} for x in steps(w, d, c) if x["state"] != "skipped"], "mine": c["owner"] == who, "owner": name(w, c["owner"]), "open": c["open"], "left": left}


def state(w, who):
    w.reload()
    me = w.people[who]
    seen = sorted((c for c in w.cases.values() if G.may_see(w, who, c)), key=lambda c: (c["due"] or "9999", c["id"]))
    rows = [row(w, c, who) for c in seen]
    decided = [{"case": c["id"], "title": c["title"], "step": df.stage(w.d(c), a["stage"])["name"], "outcome": a["outcome"], "at": a["at"], "n": a["n"]} for c in seen for a in c["approvals"] if a["who"] == who and c["owner"] != who]
    return {"limit": LIMIT, "me": {"id": who, "name": me["name"], "title": me["title"], "team": team_name(me["team"]), "team_id": me["team"], "lead": me["team"] != ALL and me["team"] in manages(w, who), "admin": me["team"] == ALL, "manages": manages(w, who), "decides": bool(me["roles"]) and me["team"] != ALL,
                   "hints": sum(h["state"] == "open" and h["team"] in manages(w, who) for h in w.hints.values())},
            "people": [{"id": p, "name": x["name"], "title": x["title"], "team": team_name(x["team"])} for p, x in w.people.items()],
            "cases": [r for r in rows if r["mine"]], "asked": [r for r in rows if not r["mine"] and r["waiting"] == "you"], "decided": sorted(decided, key=lambda a: a["at"], reverse=True),
            "start": [{"id": i, "title": v[-1]["title"]} for i, v in w.defs.items() if v[-1]["team"] == me["team"] and v[-1]["trigger"]["type"] == "person"]}


# ---------- facts ----------
def question(d, c, k, step=""):
    f, cur = df.fact(d, k), P.current(c, k)
    return {"key": k, "label": f["label"], "ask": f["ask"], "why": f["why"], "type": f["type"], "options": f.get("options", []), "min": f.get("min"), "max": f.get("max"), "who": role(d, f["ask_who"]) if f.get("ask_who") in d.get("roles", {}) else "",
            "step": step, "state": cur["state"] if cur else "new", "note": (cur or {}).get("note", "") if cur and cur["state"] == "disputed" else "", "was": P.fmt(d, k, cur["value"]) if cur and cur["state"] in ("disputed", "proposed") else ""}


def upcoming(d, c, s):
    """What to ask now: the facts this step needs, or the next steps up to the first one that stops without them."""
    now_ = G.lacking(d, c, s)
    if s["does"] in ("draft", "revise"):  # also what would still stand as "to be confirmed"
        now_ += [k for k in P.missing(d, c, [*s.get("wants", []), *sorted(P.used_facts(d, c, s["artifact"]))]) if k not in now_]
    if now_ or s["does"] not in ("capture", "extract"):
        return [(k, s["name"]) for k in dict.fromkeys(now_)]
    out, rest = [], d["stages"][d["stages"].index(s) + 1:]
    for x in rest:
        out += [(k, x["name"]) for k in P.missing(d, c, [k for k in x.get("needs", []) + x.get("wants", []) if k not in x.get("sets", [])]) if k not in [o[0] for o in out] and not any(k in y.get("sets", []) for y in rest)]
        if out and x["does"] in ("compute", "draft", "approve", "decide"):
            break
    return out


def fact_rows(w, d, c):
    out = []
    for f in d["facts"]:
        r = P.current(c, f["key"])
        if r and r["value"] is not None:
            v = r["value"]
            shown = w.items[v]["title"] if v in w.items else P.fmt(d, f["key"], v)
            before = [x for x in c["facts"][f["key"]][:-1] if x["state"] == "confirmed" and x["value"] != v]
            out.append({"key": f["key"], "label": f["label"], "value": shown, "state": r["state"], "by": name(w, r["by"]), "src": r["src"], "before": P.fmt(d, f["key"], before[-1]["value"]) if before else "",
                        "loose": f["type"] in ("choice", "yesno"), "type": f["type"], "options": f.get("options", []), "raw": v if f["type"] in ("date", "choice", "yesno") else shown, "fixed": v in w.items})
    return out


def figures(d, c):
    vals, rows = P.known(c), []
    by = {k: e for s in d["stages"] for k, e in s.get("compute", {}).items()}
    for k, x in d.get("computed", {}).items():
        if c["figures"].get(k) is None or x.get("bad"):
            continue
        # the limit rule, if one exists, says whether this figure is fine
        over = next((c["figures"].get(b) for b, y in d["computed"].items() if y.get("bad") and k in df.names(by.get(b, {"is": 1})) and c["figures"].get(b) == y["bad"]), None)
        rows.append({"label": x["label"], "value": P.fmt(d, k, vals[k]), "limit": P.fmt(d, x["limit"], vals.get(x["limit"])) if x.get("limit") else "", "bad": bool(over), "formula": P.formula(d, by[k], vals), "words": P.formula(d, by[k], vals, False)})
    return rows


# ---------- the document ----------
def source(w, d, c, who, x):
    if x["kind"] == "fact":
        r, g = P.current(c, x["id"]), x["id"] in c["figures"]
        src = (r or {}).get("src")
        return {"kind": "figure" if g else "fact", "id": x["id"], "title": df.label(d, x["id"]), "words": f"{src['doc']}, line {src['line']}: {src['quote']}" if src else "Worked out by the app" if g else f"{P.fmt(d, x['id'], (r or {}).get('value'))}, from {name(w, r['by'])}" if r else "Not known yet", "by": "app", "owner": ""}
    i = w.items[x["id"]]
    return {**brief(w, i), "by": x["by"], "newer": i["v"] > x["v"]}


def paper(w, d, c, who, aid, s, vals):
    a, n = df.art(d, aid), P.version(d, c, aid)
    items = [i for i in c["items"] if i["artifact"] == aid]
    open_ = {i["block"]: i for i in items if i["decision"] is None}
    now_, blocks, titles = P.texts(d, c, aid), [], {b["type"]: b["title"] for b in a["blocks"]}
    for b in P.parts(d, c, aid):
        k, rev = b["type"], P.latest(c, aid, b["type"])
        z = {"id": k, "title": b["title"], "text": now_.get(k, ""), "risk": bool(b.get("risk")), "sources": [source(w, d, c, who, x) for x in rev["src"]] if rev else [], "origin": None, "change": None}
        if b.get("kind") == "table":
            z.update(table=P.table(d, b, vals), columns=b["columns"])
        if rev and rev["origin"]:
            z["origin"] = {"by": role(d, rev["origin"]["by"]) if rev["origin"]["by"] != "owner" else name(w, c["owner"]), "asks": rev["origin"]["asks"]}
        if k in open_:
            i = open_[k]
            after, breaks = E.side_effects(w, d, c, i)
            z["change"] = {"id": i["id"], "by": role(d, i["by"]) if i["by"] != "owner" else name(w, c["owner"]), "asks": i["asks"], "diff": diff(now_[k], after[k]), "also": [titles[x] for x in after if x != k and after[x] != now_.get(x)], "breaks": breaks, "lost": [df.label(d, x) for x in sorted(P.holes(rev["t"]) - P.holes(i["t"]))] if i["t"] else []}
        blocks.append(z)
    done = [{"id": i["id"], "by": role(d, i["by"]) if i["by"] != "owner" else name(w, c["owner"]), "asks": i["asks"], "part": titles.get(i["block"], ""), "decision": i["decision"],
             "undo": i["decision"] == "no" and not (i["by"] == "owner" and not i["t"]) or (i["decision"] == "yes" and len(c["out"][aid]["blocks"][i["block"]]) == i["n"])} for i in items if i["decision"]]
    return {"id": aid, "title": a["title"], "reader": a["reader"], "version": n[0], "saved": n[1], "blocks": blocks, "decided": done[::-1], "checks": G.results(w, d, c, aid), "review": a.get("review_points", []),
            "history": [{"n": v["n"], "changes": P.changes(d, c, aid, v["n"])} for v in P.out(c, aid)["versions"] if not (n[1] and v["n"] == n[0])][::-1]}


# ---------- what was used ----------
def used(w, d, c, who, s, doc):
    """The drawers: used, given but not used, and only the number of things that were not given."""
    vals = P.known(c)
    src = {(drawer(x["kind"]), x["id"]): x for b in (doc or {}).get("blocks", []) for x in b["sources"]}
    where = {k: [b["title"] for b in doc["blocks"] if any((drawer(x["kind"]), x["id"]) == k for x in b["sources"])] for k in src}
    table = {k for b in (doc or {}).get("blocks", []) if b.get("table") for r in next(p for p in df.art(d, doc["id"])["blocks"] if p["type"] == b["id"])["rows"] for k in r[1:] if k}
    shown = set(s.get("shows", []))
    mat = {x["id"]: x for x in (G.given(w, d, c, s) if doc or s.get("uses") else [])}
    offered = {x["id"]: x for y in d["stages"] if y["does"] == "choose" for x in w.items.values() if fits(x, y["uses"], c["team"], c["owner"], vals)}
    chosen = {P.current(c, k)["value"] for y in d["stages"] if y["does"] == "choose" for k in y.get("sets", []) if P.current(c, k)}
    out = []
    for k, title in DRAWERS.items():
        if k in ("fact", "figure"):
            pool = [x for x in vals if (x in c["figures"]) == (k == "figure") and vals[x] not in w.items and not d.get("computed", {}).get(x, {}).get("bad")]
            hit = [x for x in pool if x in table or ("fact", x) in src or (k, x) in src or (not doc and x in shown)]
            cards = [{"kind": k, "id": x, "title": df.label(d, x), "words": P.fmt(d, x, vals[x]), "used": x in hit, "where": where.get((k, x), [])} for x in pool]
            away = 0
        else:
            pool = {i: x for i, x in {**mat, **(offered if doc or s["does"] == "choose" else {})}.items() if drawer(x["kind"]) == k and can_read(w, who, x)}
            cards = [{**brief(w, x), "used": (k, i) in src or i in chosen, "by": src.get((k, i), {}).get("by", "app"), "where": where.get((k, i), []) or (["Starting point"] if i in chosen else []), "follows": [w.items[f]["title"] for f in x.get("follows", {})]} for i, x in pool.items()]
            away = sum(drawer(x["kind"]) == k and x["team"] == c["team"] and i not in pool and can_read(w, who, x) for i, x in w.items.items())
        cards.sort(key=lambda x: not x["used"])
        out.append({"kind": k, "title": title, "cards": cards, "used": sum(x["used"] for x in cards), "given": len(cards), "away": away})
    return out


# ---------- the steps ----------
def reach(d, start):
    seen, todo = set(), [start]
    while todo:
        i = todo.pop()
        if i not in seen and i != "end":
            seen.add(i)
            todo += [r["to"] for _, r in df.exits(df.stage(d, i))]
    return seen


def steps(w, d, c):
    ran = [r["stage"] for r in c["runs"]]
    ahead = reach(d, c["stage"]) if c["open"] else set()
    need = {s["id"] for s in d["stages"] if s["id"] in ahead and "end" not in _around(d, c["stage"], s["id"])}
    out = []
    for s in d["stages"]:
        i, note = s["id"], ""
        if c["open"] and i == c["stage"]:
            st = "now"
        elif s["does"] == "approve" and G.approval(c, i):
            a, ok = G.approval(c, i), G.valid(d, c, i)
            passed = a["outcome"] in G.counts(s)
            st = "done" if ok or not c["open"] else "expired" if passed else "later" if i in ahead else "done"
            note = f"{a['outcome']}: {name(w, a['who'])}" if ok or not c["open"] else (f"was for version {a['n']}" if a["n"] else "facts changed since") if passed else a["outcome"]
        elif i in ran:
            st = "done"
        elif i in ahead:
            st = "later" if i in need else "maybe"
            say = [r["say"] for x in d["stages"] for _, r in df.exits(x) if r["to"] == i and r.get("say")]
            note = "only if: " + say[0] if st == "maybe" and say else "only sometimes" if st == "maybe" else ""
        else:
            st, note = "skipped", "not needed"
        out.append({"id": i, "name": s["name"], "state": st, "note": note, "mode": MODE[s["mode"]], "approval": s["does"] == "approve"})
    return out


def _around(d, start, avoid):
    """Where one can get without passing a step. If 'end' is in it, that step is not always needed."""
    if start == avoid:
        return set()
    seen, todo = set(), [start]
    while todo:
        i = todo.pop()
        if i in seen or i == avoid:
            continue
        seen.add(i)
        if i != "end":
            s = df.stage(d, i)  # stopping early ("We cannot act") does not make the later steps optional
            todo += [r["to"] for _, r in df.exits(s) if r["to"] != "end" or s["does"] == "file" or len(df.exits(s)) == 1]
    return seen


def who_decides(w, d, c, s):
    try:
        r, people = G.gate(w, d, c, s)
    except ValueError as ex:
        return {"role": "", "names": "", "because": str(ex)}
    return {"role": role(d, r["role"]), "names": " or ".join(name(w, p) for p in people) or "nobody with this role", "because": r.get("say", ""), "recorded": bool(r.get("recorded_by"))}


def after(d, i):
    """The next approval on the way, if there is one."""
    seen, todo = set(), [i]
    while todo:
        x = todo.pop(0)
        if x in seen or x == "end":
            continue
        seen.add(x)
        s = df.stage(d, x)
        if s["does"] == "approve" and x != i:
            return s
        todo += [r["to"] for _, r in df.exits(s)]


# ---------- one case ----------
def case(w, who, i):
    c = G.get(w, who, i)
    d = w.d(c)
    s, vals, own = df.stage(d, c["stage"]), P.known(c), c["owner"] == who
    waits = G.turn(w, d, c)
    act = c["open"] and who in waits
    aid = s.get("artifact") if c["open"] else next((a for a in reversed(c["out"]) if c["out"][a]["blocks"]), None)
    has = bool(P.out(c, aid)["blocks"]) if aid else False
    doc = paper(w, d, c, who, aid, s, vals) if has else None
    sample = w.demo["samples"].get(c["id"], {}) if c["demo"] else {}
    shows = [k for k in s.get("shows", []) if vals.get(k) is not None]
    ap = s["does"] == "approve" and not G.lacking(d, c, s)
    last = next((a["n"] for a in reversed(c["approvals"]) if a["who"] == who and a["artifact"] == aid and a["n"]), None)
    bad = G.not_valid(d, c, s) if s["does"] == "deliver" else []
    back = G.approved_version(d, c, s) if bad else None
    next_gate = after(d, s["id"]) if c["open"] and s["does"] in ("decide", "draft", "revise", "compute") else None
    step = {"id": s["id"], "name": s["name"], "does": s["does"], "mode": s["mode"], "act": act, "own": own and c["open"], "note": s.get("note", ""),
            "outcomes": [{"name": n, "ok": s["does"] != "approve" or n in G.counts(s), "why": s["does"] == "approve" and n not in G.counts(s) or any(r["to"] != "end" and df.stage(d, r["to"])["does"] == "revise" for r in df.rules(t))} for n, t in s.get("outcomes", {}).items()],
            "sets": [question(d, c, k) | {"value": str(P.current(c, k)["value"]) if P.current(c, k) else ""} for k in s.get("sets", [])] if s["does"] == "decide" else [],
            "asks": [question(d, c, k) for k in P.missing(d, c, s.get("asks", []))],
            "shows": [{"label": df.label(d, k), "value": P.fmt(d, k, vals[k])} for k in shows if k not in d.get("computed", {})],
            "figures": figures(d, c) if s["does"] == "compute" or any(k in d.get("computed", {}) for k in s.get("shows", [])) else [],
            "options": [{**brief(w, x), "dated": x.get("dated", ""), "example": x["kind"] == "precedent", "fits": [{"label": df.label(d, k), "value": v, "ok": vals.get(k) == v} for k, v in x.get("fits", {}).items()]} for x in w.items.values() if fits(x, s["uses"], c["team"], c["owner"], vals)] if s["does"] == "choose" else [],
            "mark": P.mark(d, c, s) if ap else "", "why_you": who_decides(w, d, c, s) if ap else None, "last_seen": last, "changed": P.changes(d, c, aid, last) if ap and has and last else [],
            "refused": [{"step": df.stage(d, r)["name"], "n": (G.approval(c, r) or {}).get("n"), "by": name(w, (G.approval(c, r) or {}).get("who", ""))} for r in bad], "changed_since": P.changes(d, c, aid, max((v["n"] for v in P.out(c, aid)["versions"] if any(a["n"] == v["n"] and a["stage"] in bad for a in c["approvals"])), default=0)) if bad and has else [],
            "broken": [k["why"] for k in G.failing(w, d, c, aid)] if s["does"] == "deliver" and has else [], "ask_again": " or ".join(name(w, p) for p in G.gate(w, d, c, df.stage(d, bad[0]))[1]) if bad else "", "back_to": back["n"] if back else None,
            "by": [{"id": k, "name": role(d, k)} for k in d["on_revision"] if k != "owner"] if s["does"] == "revise" else [], "inbox": [{**m, "name": role(d, m["by"]) if m["by"] != "owner" else name(w, c["owner"])} for m in c["inbox"]] if s["does"] == "revise" else [],
            "next": {"step": next_gate["name"], **who_decides(w, d, c, next_gate)} if next_gate else None, "strangers": ai.strangers(d, c, "\n".join([f["text"] for f in c["files"]] + [m["text"] for m in c["inbox"]])) if own else [],
            "clock": d.get("clocks", {}).get(s.get("clock"), {}).get("label", ""), "sample": sample if own else {}, "can_ready": s["does"] == "draft" and any(x["kind"] == "clause" for x in G.given(w, d, c, s))}
    return {**row(w, c, who), "rev": c["rev"], "stage": c["stage"], "limit": LIMIT, "steps": steps(w, d, c), "step": step, "doc": doc,
            "needed": [question(d, c, k, n) | {"must": k in G.lacking(d, c, s)} for k, n in upcoming(d, c, s) if s["does"] != "extract" or (P.current(c, k) or {}).get("state") != "proposed"] if c["open"] else [], "facts": fact_rows(w, d, c), "files": [{"name": f["name"], "from": f["from"], "at": f["at"], "lines": [x.strip() for x in f["text"].splitlines() if x.strip()]} for f in c["files"]] if own else [],
            "hidden": sorted(ai.hidden(d, c).values()) if own else [], "used": used(w, d, c, who, s, doc), "exits": [{"name": x["name"], "why": not x.get("to")} for x in d.get("exits", [])] if own and c["open"] else [],
            "returns": next((x["name"] for x in d["stages"] if x["id"] in d["on_revision"].values() and x["does"] in ("revise", "decide", "draft")), ""), "runs": [{"step": df.stage(d, r["stage"])["name"], "stage": r["stage"], "outcome": r["outcome"], "who": name(w, r["who"]), "at": r["at"], "reason": r["reason"]} for r in c["runs"]]}


# ---------- Library ----------
def reads(w, who, team):
    return w.people[who]["team"] in (team, ALL) or team in w.people[who]["roles"] or team == ALL


def try_saved(w, d, s):
    """Writes each saved past case from the ready wording, without the AI, and runs the checks. True = the result is as expected."""
    out = []
    for t in [t for t in w.demo["saved"] if t["workflow"] == d["id"] and t["stage"] == s["id"]]:
        c = w.new_case("T", d["id"], t["title"], "", stage=s["id"])
        for k, v in t["facts"].items():
            G.set_fact(c, k, v, "confirmed", "record")
        E.a_ready(w, d, c, {**s, "needs": []}, {}, "app")
        bad = G.failing(w, d, c, s["artifact"])
        out.append({"title": t["title"], "ok": (not bad) == t["ok"], "why": " ".join(k["why"] for k in bad)})
    return out


def coverage(w, who, d):
    """Steps and document parts against drawers. A gap is something the workflow file says it uses and nobody has written."""
    kinds = ["policy", "skill", "clause", "precedent"]

    def cell(listed, items):
        if not listed:
            return {"n": 0, "state": "unused"}
        return {"n": len(items), "state": "gap" if not items else "look" if any(look(w, x) for x in items) else "ok"}

    def match(x, uses):
        return not x.get("retired") and x["team"] in (d["team"], ALL) and x.get("scope") != "personal" and any(u["kind"] == x["kind"] and set(u.get("tags", [])) <= set(x["tags"]) for u in uses)
    by_step, by_part = [], []
    for s in d["stages"]:
        uses = [u for u in s.get("uses", []) if u["kind"] not in ("case_file", "personal")]
        tries = try_saved(w, d, s)
        writes = s["does"] == "draft"
        if uses or writes:
            by_step.append({"name": s["name"], "cells": [cell(any(drawer(u["kind"]) == k for u in uses), [x for x in w.items.values() if drawer(x["kind"]) == k and match(x, uses)]) for k in kinds]
                            + [{"n": len(tries), "state": ("gap" if not tries else "ok" if all(t["ok"] for t in tries) else "look") if writes else "unused"}], "tries": tries})
    for a in d["artifacts"]:
        uses = [u for s in d["stages"] if s.get("artifact") == a["id"] for u in s.get("uses", [])]
        for b in a["blocks"]:
            if b.get("kind") != "table":
                here = [x for x in w.items.values() if match(x, uses) and x.get("block") == b["type"]]
                by_part.append({"name": b["title"], "doc": a["title"], "risk": bool(b.get("risk")), "cells": [{"n": len(h), "state": "ok" if h and not any(look(w, x) for x in h) else "look" if h else "gap" if k == "clause" else "unused"} for k in kinds[:3] for h in [[x for x in here if drawer(x["kind"]) == k]]]})
    return {"id": d["id"], "team": d["team"], "title": d["title"], "columns": [DRAWERS[k] for k in kinds] + ["Past cases for trying"], "steps": by_step, "parts": by_part, "quiet": len(d["stages"]) - len(by_step)}


def library(w, who):
    w.reload()
    items = [x for x in w.items.values() if can_read(w, who, x)]
    others = {}
    for x in w.items.values():
        if not reads(w, who, x["team"]):
            others[x["team"]] = others.get(x["team"], 0) + 1
    return {"items": [item(w, who, x["id"]) for x in items], "drawers": {k: DRAWERS[k] for k in ("policy", "skill", "clause", "precedent")},
            "coverage": [coverage(w, who, v[-1]) for v in w.defs.values() if reads(w, who, v[-1]["team"])], "others": [{"team": team_name(t), "n": n} for t, n in sorted(others.items())]}


def item(w, who, i):
    x = w.items.get(i)
    if not x or not can_read(w, who, x):
        raise G.Hidden("That item was not found.")
    seen, rest = [], 0
    for c in w.cases.values():
        if any(y["id"] == i and y["kind"] != "fact" for o in c["out"].values() for r in o["blocks"].values() for y in r[-1]["src"]):
            if G.may_see(w, who, c):
                seen.append({"id": c["id"], "title": c["title"]})
            else:
                rest += 1
    d = next((v[-1] for v in w.defs.values() if v[-1]["team"] == x["team"]), None)
    part = next((b["title"] for a in d["artifacts"] for b in a["blocks"] if b["type"] == x.get("block")), "") if d else ""
    return {**brief(w, x), "words": lib.spoken(w, x), "team": team_name(x["team"]), "team_id": x["team"], "retired": bool(x.get("retired")), "places": [{"work": p["work"], "steps": p["steps"]} for p in lib.at(w, x)],
            "only": P.formula(d, x["when"], {}, False) if x.get("when") and d else "", "check": lib.check_of(w, x) if x["kind"] == "policy" else None, "log": [{**g, "by": name(w, g["by"])} for g in x.get("log", [])][::-1], "review": P.fmt({"facts": [{"key": "d", "type": "date"}]}, "d", x["review_by"]), "part": part, "follows": [{"id": f, "title": w.items[f]["title"]} for f in x.get("follows", {})],
            "followed": [{"id": y["id"], "title": y["title"], "look": look(w, y)} for y in w.items.values() if i in y.get("follows", {}) and can_read(w, who, y)], "cases": seen, "others": rest, "from": [name(w, p) for p in x.get("from", [])],
            "history": [{"v": h["v"], "title": h.get("title", x["title"]), "words": lib.spoken(w, {**x, "text": h["text"]}), "by": name(w, h["by"]), "at": h["at"]} for h in x.get("history", [])][::-1],
            "checked": x["kind"] == "policy" and bool(lib.check_of(w, x))}


# ---------- Kinds of work ----------
def knows(w, d, s):
    """What this step may use from the library, drawer by drawer, with the place where more can be added."""
    out = {}
    for u in s.get("uses", []):
        if u["kind"] in ("case_file", "personal"):
            continue
        k = out.setdefault(drawer(u["kind"]), {"kind": drawer(u["kind"]), "title": DRAWERS[drawer(u["kind"])], "place": "", "items": []})
        if u["kind"] == k["kind"]:
            k["place"] = "|".join([d["id"], u["kind"], *sorted(u.get("tags", []))])
        k["items"] += [{"id": x["id"], "title": x["title"], "look": look(w, x), "firm": x["team"] == ALL, "checked": x["kind"] == "policy" and bool(lib.check_of(w, x))} for x in w.items.values()
                       if not x.get("retired") and x.get("scope") != "personal" and x["kind"] == u["kind"] and x["team"] in (d["team"], ALL) and set(u.get("tags", [])) <= set(x["tags"]) and x["id"] not in [y["id"] for y in k["items"]]]
    return list(out.values())


def kinds(w, who):
    w.reload()
    out = []
    for v in w.defs.values():
        d = v[-1]
        if not reads(w, who, d["team"]):
            continue
        nm = {s["id"]: s["name"] for s in d["stages"]} | {"end": "Finished"}
        t = d["trigger"]
        out.append({"id": d["id"], "title": d["title"], "v": len(v), "open": sum(c["open"] and c["workflow"] == d["id"] for c in w.cases.values()),
                    "starts": {"person": "when somebody starts it", "date": f"by itself, {t.get('open_days_before', 0)} days before the date", "case": "from another case"}[t["type"]],
                    "team": d["team"], "may": d["team"] in manages(w, who), "steps": [{"id": s["id"], "name": s["name"], "does": s["does"], "knows": knows(w, d, s), "mode": MODE[s["mode"]], "by": [{"role": role(d, r["role"]), "say": r.get("say", "")} for r in s.get("gate", {}).get("by", [])], "not": "Never the person who did the work" + (", nor anybody who decided earlier." if len(s["gate"].get("not_by", [])) > 1 else ".") if s.get("gate", {}).get("not_by") else "",
                               "next": [{"button": b or "", "say": r.get("say", ""), "to": nm[r["to"]]} for b, r in df.exits(s)], "needs": [df.label(d, k) for k in s.get("needs", [])], "checks": [k["message"] for k in s.get("checks", [])], "clock": d.get("clocks", {}).get(s.get("clock"), {}).get("label", "")} for s in d["stages"]],
                    "exits": [x["name"] for x in d.get("exits", [])]})
    return {"kinds": out, "bad": [{"file": f, "problems": p} for f, p in w.bad.items()]}


from . import library as lib  # noqa: E402  (it uses the functions above)
