"""The only place that changes a case. Every action: may you, is the case still as you saw it, does this step allow it, are facts missing. Then one saved change and one event."""
from ..flow import read_file
from . import ai, definition as df, paper as P
from .gates import advance, approved_version, counts, failing, gate, get, need, not_valid, pick, set_fact, turn, write
from .world import Hidden, copy, lock, manages, now, select


class Stale(Exception):
    """Somebody else changed the case in the meantime."""


# ---------- changes to a document ----------
def use(w, d, c, item, who):
    """Puts one accepted change into the case: the facts, the part, and with them every other part that shows those facts."""
    aid, b = item["artifact"], item["block"]
    old = P.latest(c, aid, b)
    item["undo"] = {"facts": {k: copy(P.current(c, k)) for k in item["facts"]}, "t": old["t"]}
    for k, v in item["facts"].items():
        set_fact(c, k, v, "confirmed", who, note=item["asks"])
    write(w, d, c, aid, b, item["t"] or old["t"], who, {x["id"] for x in old["src"] if x["kind"] != "fact"}, {"by": item["by"], "asks": item["asks"]})
    P.compute(d, c)
    item.update(decision="yes", who=who, n=len(c["out"][aid]["blocks"][b]))


def side_effects(w, d, c, item):
    """(texts after the change, rules it would break), before anybody accepts it."""
    aid, t = item["artifact"], copy(c)
    old = {k["why"] for k in failing(w, d, c, aid)}
    use(w, d, t, copy(item), "app")
    return P.texts(d, t, aid), [k["why"] for k in failing(w, d, t, aid) if k["why"] not in old]


def open_items(c):
    return [i for i in c["items"] if i["decision"] is None]


def ready(w, d, c, aid):
    """The document may go on: written, nothing undecided, no rule broken. Saves it as a version."""
    if not P.out(c, aid)["blocks"]:
        raise ValueError("Write the document first.")
    if open_items(c):
        raise ValueError("Decide the open changes first.")
    bad = failing(w, d, c, aid)
    if bad:
        raise ValueError("Not possible yet. " + " ".join(k["why"] for k in bad))
    P.snap(d, c, aid)


def on_paper(s):
    if not s.get("artifact") or s["does"] not in ("draft", "revise", "deliver"):
        raise ValueError("The document cannot be changed in this step.")


# ---------- what a person does. Each gets a copy of the case ----------
def a_note(w, d, c, s, b, who):
    if s["does"] not in ("capture", "extract"):
        raise ValueError("Notes are added in the steps that collect facts.")
    body = read_file(b.get("name") or "notes.txt", b.get("text"), b.get("b64")).strip()
    if not body or len(body) > 20000:
        raise ValueError("Please add a text of up to 20,000 characters.")
    if len(c["files"]) >= 20:
        raise ValueError("A case holds up to 20 files.")
    name = str(b.get("name") or "").strip()[:80] or f"Notes {sum(f['typed'] for f in c['files']) + 1}"
    c["files"].append({"name": name, "text": body, "from": str(b.get("from") or "")[:80], "at": now(), "typed": not b.get("name")})
    return name


def a_names(w, d, c, s, b, who):
    """The person says which unknown names are private."""
    for n, yes in dict(b.get("names") or {}).items():
        if len(str(n).strip()) > 1:
            c["hide" if yes else "fine"].append(str(n).strip()[:80])


def a_fact(w, d, c, s, b, who):
    k = b.get("key")
    f = df.fact(d, k)
    if not f or any(k in x.get("sets", []) for x in d["stages"] if x["does"] in ("choose", "decide") and x["id"] != s["id"]):
        raise Hidden("That question was not found.")
    cur, how = P.current(c, k), b.get("how")
    if how == "unknown":
        if cur and cur["state"] == "confirmed":
            raise ValueError("This fact is confirmed already.")
        set_fact(c, k, None, "not_known", who)
        return k
    if how == "yes":
        if not cur or cur["state"] != "proposed":
            raise ValueError("There is nothing to confirm.")
        v, src = cur["value"], cur["src"]
    else:
        v, src = P.parse(f, b.get("value", "")), None
    if cur and cur["state"] == "confirmed" and cur["value"] == v:
        raise ValueError("Nothing changed.")
    for aid, o in c["out"].items():  # a fact that stands in a document changes the document, so it is recorded there, with undo
        part = next((p["type"] for p in P.parts(d, c, aid) if k in P.holes((P.latest(c, aid, p["type"]) or {}).get("t"))), None)
        if part:
            item = {"id": f"Q{len(c['items']) + 1}", "artifact": aid, "by": "owner", "asks": f"{f['label']}: {P.fmt(d, k, v)}", "block": part, "t": None, "facts": {k: v}, "question": None, "decision": None, "at": now(), "who": who}
            c["items"].append(item)
            use(w, d, c, item, who)
            return k
    set_fact(c, k, v, "confirmed", who, src)
    P.compute(d, c)
    return k


def a_choose(w, d, c, s, b, who):
    if s["does"] != "choose":
        raise ValueError("There is nothing to choose in this step.")
    need(d, c, s)
    x = next((x for x in select(w, c, s["uses"], P.known(c)) if x["id"] == b.get("item")), None)
    if not x:
        raise Hidden("That item was not found.")
    set_fact(c, s["sets"][0], x["id"], "confirmed", who)
    advance(d, c, pick(d, s["next"], P.known(c)), who, x["title"])


def a_ready(w, d, c, s, b, who):
    """A first draft from the team's ready wording only. Works without the AI."""
    if s["does"] != "draft":
        raise ValueError("This step writes no draft.")
    need(d, c, s)
    wording = {x["block"]: x for x in select(w, c, s.get("uses", []), P.known(c)) if x["kind"] == "clause" and x.get("block")}
    todo = [p["type"] for p in P.parts(d, c, s["artifact"]) if p["type"] in wording]
    if not todo:
        raise ValueError("There is no ready wording for this document yet. Please write it yourself.")
    for p in todo:
        write(w, d, c, s["artifact"], p, wording[p]["text"], "app", {wording[p]["id"]})


def a_edit(w, d, c, s, b, who):
    on_paper(s)
    aid = s["artifact"]
    p = next((p for p in P.parts(d, c, aid) if p["type"] == b.get("block") and p.get("kind") != "table"), None)
    if not p:
        raise Hidden("That part was not found.")
    if any(i["block"] == p["type"] for i in open_items(c)):
        raise ValueError("Decide the open change in this part first.")
    t, old, vals = str(b.get("text") or "").strip().replace("{", "(").replace("}", ")"), P.latest(c, aid, p["type"]), P.known(c)
    if not t or len(t) > 5000:
        raise ValueError("Please write a text of up to 5,000 characters.")
    if old and t == P.fill(d, old["t"], vals):
        raise ValueError("Nothing changed.")
    t = P.link(d, t, P.holes(old["t"]) if old else [], vals)
    write(w, d, c, aid, p["type"], t, who, (), {"by": "owner", "asks": "Edited by hand"})
    if s["does"] == "deliver":
        P.snap(d, c, aid)
    return p["title"]


def a_decide(w, d, c, s, b, who):
    on_paper(s)
    i, how = next((i for i in c["items"] if i["id"] == b.get("item")), None), b.get("how")
    if not i:
        raise Hidden("That change was not found.")
    if how == "undo":
        if i["decision"] == "no":
            i["decision"] = None
            return "undo"
        if i["decision"] != "yes" or len(c["out"][i["artifact"]]["blocks"][i["block"]]) != i["n"]:
            raise ValueError("This part changed again after that, so it cannot be undone. You can edit it.")
        for k, r in i["undo"]["facts"].items():
            set_fact(c, k, r["value"] if r else None, r["state"] if r else "not_known", who, r and r["src"])
        write(w, d, c, i["artifact"], i["block"], i["undo"]["t"], who)
        P.compute(d, c)
        i["decision"] = "no" if i["by"] == "owner" and not i["t"] else None
        return "undo"
    if i["decision"] is not None or how not in ("yes", "no"):
        raise ValueError("This change is already decided.")
    if how == "no":
        i.update(decision="no", who=who)
        return "refused"
    bad = side_effects(w, d, c, i)[1]
    if bad:
        raise ValueError("Not possible. " + " ".join(bad) + " Refuse the change, or edit the part yourself.")
    use(w, d, c, i, who)
    return "accepted"


def a_done(w, d, c, s, b, who):
    if "next" not in s or s["does"] in ("choose", "deliver"):
        raise ValueError("This step ends with a decision.")
    need(d, c, s)
    if s["does"] in ("draft", "revise"):
        ready(w, d, c, s["artifact"])
    P.compute(d, c)
    advance(d, c, pick(d, s["next"], P.known(c)), who)


def a_outcome(w, d, c, s, b, who):
    """A person decides: a choice in the work itself, or an approval of exactly one version."""
    name, why = b.get("name"), str(b.get("reason") or "").strip()[:5000]
    if s["does"] not in ("decide", "approve") or name not in s.get("outcomes", {}):
        raise ValueError("Please choose one of the buttons.")
    need(d, c, s)
    sets = dict(b.get("sets") or {})
    for k in s.get("sets", []):
        if k in sets or not P.current(c, k):
            set_fact(c, k, P.parse(df.fact(d, k), sets.get(k, "")), "confirmed", who)
    by = s["id"]
    if s["does"] == "approve":
        rule, mark, aid = gate(w, d, c, s)[0], P.mark(d, c, s), s.get("artifact")
        if b.get("mark") != mark:
            raise Stale
        if name not in counts(s) and not why:
            raise ValueError("Please say what should change, or why.")
        aid = aid if P.out(c, aid)["blocks"] else None
        c["approvals"].append({"stage": s["id"], "outcome": name, "who": who, "role": rule["role"], "note": why, "at": now(), "mark": mark, "artifact": aid, "n": P.version(d, c, aid)[0] if aid else None})
        by = rule["role"]
    to = pick(d, s["outcomes"][name], P.known(c))
    if to != "end" and df.stage(d, to)["does"] == "revise":
        if not why:
            raise ValueError("Please paste or write what should change.")
        c["inbox"].append({"by": by if by in d["on_revision"] else "owner", "text": why, "at": now(), "read": False})
    advance(d, c, to, who, name, why)
    return name


def a_sent(w, d, c, s, b, who):
    if s["does"] != "deliver":
        raise ValueError("Nothing is sent in this step.")
    need(d, c, s)
    bad = not_valid(d, c, s)
    if bad:
        raise ValueError("Not possible. Not approved in this version: " + ", ".join(df.stage(d, r)["name"] for r in bad))
    broken = [k["why"] for k in failing(w, d, c, s["artifact"])] if s.get("artifact") and P.out(c, s["artifact"])["blocks"] else []
    if broken:  # a rule can change after the approval
        raise ValueError("Not possible. A rule is not met: " + " ".join(broken))
    advance(d, c, pick(d, s["next"], P.known(c)), who, "Done by " + w.people[who]["name"])


def a_again(w, d, c, s, b, who):
    """Asks for the approval that does not fit this version."""
    bad = not_valid(d, c, s)
    if s["does"] != "deliver" or not bad:
        raise ValueError("No approval is missing.")
    if s.get("artifact"):
        ready(w, d, c, s["artifact"])
    advance(d, c, bad[0], who, "Asked for approval again")


def a_restore(w, d, c, s, b, who):
    v = approved_version(d, c, s) if s["does"] == "deliver" else None
    if not v:
        raise ValueError("There is no approved version to go back to.")
    was, o = P.known(c), c["out"][s["artifact"]]
    for k, x in v["vals"].items():
        if k in c["facts"] and was.get(k) != x:
            set_fact(c, k, x, "confirmed", who, note=f"Back to version {v['n']}")
    for k, n in v["revs"].items():
        if len(o["blocks"][k]) - 1 != n:
            o["blocks"][k].append({**copy(o["blocks"][k][n]), "at": now(), "who": who})
    P.compute(d, c)
    P.snap(d, c, s["artifact"])
    return f"version {v['n']}"


def a_leave(w, d, c, s, b, who):
    x = next((x for x in d.get("exits", []) if x["name"] == b.get("name")), None)
    if not x:
        raise ValueError("Please choose one of the buttons.")
    if not x.get("to") and not str(b.get("reason") or "").strip():
        raise ValueError("Please say why.")
    advance(d, c, x.get("to", "end"), who, x["name"], str(b.get("reason") or "")[:500])


FAST = {"note": a_note, "names": a_names, "fact": a_fact, "choose": a_choose, "ready": a_ready, "edit": a_edit, "decide": a_decide, "done": a_done, "outcome": a_outcome, "sent": a_sent, "again": a_again, "restore": a_restore, "leave": a_leave}
SLOW = {"find": (ai.find, ("extract",)), "draft": (ai.draft, ("draft",)), "ask": (ai.message, ("draft", "revise"))}


def act(w, b):
    """Runs one action. Returns the case ID, or None."""
    who, name = b.get("who"), b.get("action")
    if who not in w.people:
        raise PermissionError("Unknown person.")
    if name == "reset":
        if not manages(w, who):
            raise PermissionError("Only a team lead or the admin can reset the demo.")
        with lock:
            w.reset(who)
        return None
    if name == "new":
        return new(w, who, b)
    if name == "hand":
        return hand(w, who, b)
    with lock:
        real = get(w, who, b.get("case"))
        if name not in FAST and name not in SLOW:
            raise ValueError("Unknown action.")
        c, d = copy(real), w.d(real)
        if not c["open"]:
            raise ValueError("This case is finished.")
        if b.get("rev") != c["rev"] or b.get("stage") != c["stage"]:
            raise Stale
        waits = turn(w, d, c)
        if who not in (waits if name == "outcome" else [c["owner"]]):
            raise PermissionError("This is not yours to do. Waiting for: " + (", ".join(w.people[p]["name"] for p in waits) or "nobody"))
        s = df.stage(d, c["stage"])
        if name in FAST:
            w.put(c, who, name, FAST[name](w, d, c, s, b, who) or "")
            return c["id"]
    f, does = SLOW[name]
    if s["does"] not in does:
        raise ValueError("This is not possible in this step.")
    apply = f(w, d, c, s, b)  # the AI call, outside the lock, on a copy
    with lock:
        if c["id"] not in w.cases or w.cases[c["id"]]["rev"] != c["rev"]:
            raise Stale
        w.put(c, who, name, apply())
    return c["id"]


def new(w, who, b):
    with lock:
        d = (w.defs.get(b.get("workflow")) or [None])[-1]
        if not d or d["team"] != w.people[who]["team"] or d["trigger"]["type"] != "person":
            raise Hidden("That kind of work was not found.")
        title = str(b.get("title") or "").strip()[:80]
        if not title:
            raise ValueError("Please give the case a name.")
        c = w.new_case(w.new_id(), d["id"], title, who)
        w.put(c, who, "opened")
        return c["id"]


def hand(w, who, b):
    """A lead gives a case to somebody else in the team. Nobody who had it before can approve it."""
    with lock:
        c = w.cases.get(str(b.get("case")))
        if not c or c["team"] != w.people[who]["team"] or c["team"] not in manages(w, who):
            raise Hidden("That case was not found.")
        to = b.get("to")
        if to not in w.people or w.people[to]["team"] != c["team"]:
            raise ValueError("Please choose somebody from your team.")
        if not c["open"] or to == c["owner"]:
            raise ValueError("Nothing changed.")
        if b.get("rev") != c["rev"]:
            raise Stale
        c = copy(c)
        c["owners"] = sorted({*c.get("owners", []), c["owner"]})
        c["owner"] = to
        if not turn(w, w.d(c), c):
            raise ValueError("Then nobody could approve this case. Please choose somebody else.")
        w.put(c, who, "handed over", to)
        return c["id"]
