"""Who looks after the team's knowledge, and how it changes: write, see the effect, publish. Every change is a new version with a name on it.
Admins look after every team, leads after their own. Everybody else suggests, or keeps a way of working for themselves."""
import copy as shallow, datetime, hashlib, json, re
from ..desk import diff
from ..flow import nums
from . import ai, definition as df, engine as E, gates as G, paper as P, view as V
from .world import ALL, Hidden, can_read, copy, fits, lock, manages, now

KINDS = ("policy", "skill", "clause", "precedent")
FIRM_KINDS = ("policy", "skill")  # ready wording needs the facts of one kind of work


# ---------- where an item can be used ----------
def latest(w):
    return [v[-1] for v in w.defs.values()]


def places(w):
    """Steps that use the same kind of item with the same tags are one place."""
    out = {}
    for d in latest(w):
        for s in d["stages"]:
            for u in s.get("uses", []):
                if u["kind"] in (*KINDS, "personal"):
                    i = "|".join([d["id"], u["kind"], *sorted(u.get("tags", []))])
                    out.setdefault(i, {"id": i, "team": d["team"], "kind": u["kind"], "tags": sorted(u.get("tags", [])), "work": d["title"], "steps": []})["steps"].append(s["name"])
    return list(out.values())


def at(w, x):
    kind = "personal" if x.get("scope") == "personal" else x["kind"]
    return [p for p in places(w) if p["kind"] == kind and x["team"] in (p["team"], ALL) and set(p["tags"]) <= set(x["tags"])]


def labels(w, team):
    """{name that people read: fact} for the kinds of work of one team."""
    mine = [d for d in latest(w) if d["team"] == team]
    return {f["label"]: f["key"] for d in mine for f in d["facts"]} | {x["label"]: k for d in mine for k, x in d.get("computed", {}).items()}


def spoken(w, x):
    back = {k: n for n, k in labels(w, x["team"]).items()}
    return re.sub(r"\{(\w+)\}", lambda m: f"[{back.get(m.group(1), m.group(1))}]", x["text"])


# ---------- checks that the app makes for a rule ----------
def built_in(w, i):
    return next((k for d in latest(w) for s in d["stages"] for k in s.get("checks", []) if k.get("policy") == i), None)


def check_of(w, x):
    """The rule's check as a form. 'fixed' = it is more than the form can say, so it stays as the workflow file has it."""
    if "check" in x:
        return x["check"]
    k = built_in(w, x["id"])
    if not k:
        return None
    a = k["args"]
    if k["check"] == "fact_rule" and len(a["rule"]) == 1:
        (op, v), = a["rule"].items()
        if op in ("ge", "le") and isinstance(v[0], str) and isinstance(v[1], (int, float)):
            return {"type": "least" if op == "ge" else "most", "fact": v[0], "n": v[1]}
    if k["check"] in ("block_never_says", "block_must_say") and not a.get("when") and a["block"] == x.get("block"):
        return {"type": "never" if k["check"] == "block_never_says" else "must", "words": a["any_of"]}
    return {"type": "fixed", "say": k["message"]}


def read_check(w, b, x):
    c = b.get("check") or {}
    t = c.get("type")
    if not t:
        return None
    if t in ("least", "most"):
        f = next((f for d in latest(w) if d["team"] == x["team"] for f in d["facts"] if f["key"] == c.get("fact") and f["type"] in ("number", "money")), None)
        if not f:
            raise ValueError("Please choose the number that the app should check.")
        return {"type": t, "fact": f["key"], "n": P.parse(f, c.get("n", ""))}
    if t in ("never", "must"):
        words = c["words"].split(",") if isinstance(c.get("words"), str) else c.get("words") or []
        words = [str(s).strip()[:80] for s in words if str(s).strip()][:10]
        if not words:
            raise ValueError("Please write the words that the app should look for.")
        if not x.get("block"):
            raise ValueError("To look for words, first choose the part of the document.")
        return {"type": t, "words": words}
    raise ValueError("That check is not known.")


# ---------- the draft of a change ----------
def read_item(w, who, b):
    """(new item, old item or None) from what a person typed. Raises with words for the person."""
    old = w.items.get(str(b.get("id") or ""))
    if b.get("id") and (not old or not can_read(w, who, old)):
        raise Hidden("That item was not found.")
    if old:
        x = copy(old)
        if "retired" in b:
            if bool(x.get("retired")) == bool(b["retired"]):
                raise ValueError("Nothing changed.")
            return {**x, "retired": bool(b["retired"])}, old
    else:
        x = start(w, who, b)
    x["title"] = str(b.get("title") or "").strip()[:80]
    if not x["title"]:
        raise ValueError("Please give it a short name.")
    x["text"] = read_text(w, b.get("text"), x)
    read_places(w, b, x, old)
    if x["kind"] == "policy" and (b.get("check") or {}).get("type") != "fixed":
        c = read_check(w, b, x)
        if c != check_of(w, x):
            x["check"] = c
    if b.get("review_by"):
        x["review_by"] = df.day(str(b["review_by"])).isoformat()
    elif not old:
        x["review_by"] = in_a_year()
    if old and all(x.get(k) == old.get(k) for k in {*x, *old} - {"check"}) and check_of(w, x) == check_of(w, old):
        raise ValueError("Nothing changed.")
    return x, old


def start(w, who, b):
    mine, kind, team = bool(b.get("mine")), b.get("kind"), str(b.get("team") or "")
    if kind not in KINDS or mine and kind != "skill":
        raise ValueError("Please choose what you want to add.")
    if team not in teams(w) and not (team == ALL and kind in FIRM_KINDS and not mine):
        raise ValueError("Please choose a team.")
    if mine and team != w.people[who]["team"]:
        raise ValueError("A way of working just for you belongs to your own team's work.")
    n = [int(i[1:]) for i in w.items if re.fullmatch(r"U\d+", i)]
    return {"id": f"U{max(n, default=0) + 1}", "kind": kind, "team": team, "owner": who, "v": 0, "tags": []} | ({"scope": "personal"} if mine else {})


def read_places(w, b, x, old):
    """Which steps use it, for which part of the document, and only when."""
    want = [str(p) for p in b.get("places") or []]
    if not old or sorted(want) != sorted(p["id"] for p in at(w, old)):
        kind = "personal" if x.get("scope") == "personal" else x["kind"]
        hit = [p for p in places(w) if p["id"] in want and p["kind"] == kind and x["team"] in (p["team"], ALL)]
        if not hit:
            raise ValueError("Please choose at least one step that should use it.")
        x["tags"] = sorted({t for p in hit for t in p["tags"]})
    part = str(b.get("part") or "")
    if part and part not in {p["id"] for p in parts(w) if x["team"] in (p["team"], ALL)}:
        raise ValueError("Please choose a part from the list.")
    if x["kind"] == "clause" and not part:
        raise ValueError("Ready wording belongs to one part of a document. Please choose the part.")
    x.pop("block", None)
    if part:
        x["block"] = part
    if b.get("when") == "keep":
        return
    x.pop("when", None)
    if b.get("when"):
        k, _, v = str(b["when"]).partition("=")
        if not any(c["key"] == k and v in c["options"] and x["team"] == c["team"] for c in choices(w)):
            raise ValueError("Please choose the condition from the list.")
        x["when"] = {"eq": [k, {"is": v}]}


def read_text(w, raw_text, x):
    t = str(raw_text or "").strip()
    if not t or len(t) > 2000:
        raise ValueError("Please write a text of up to 2,000 characters.")
    for c in w.cases.values():  # many people read this, so no private name from a case
        if x["team"] in (c["team"], ALL):
            for n in ai.hidden(w.d(c), c).values():
                if len(n) > 2 and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", t + " " + x["title"], re.I):
                    raise ValueError(f"'{n}' is a private name from a case. Please write it without the name.")
    t = t.replace("{", "(").replace("}", ")")
    if x["kind"] not in ("clause", "template"):
        return t
    known = labels(w, x["team"])

    def put(m):
        if m.group(1) not in known:
            raise ValueError(f"The app knows no fact with the name [{m.group(1)}]. Please use the list of facts.")
        return "{" + known[m.group(1)] + "}"
    return re.sub(r"\[([^\]]+)\]", put, t)


def in_a_year():
    return (datetime.date.today() + datetime.timedelta(365)).isoformat()


def teams(w):
    return sorted({d["team"] for d in latest(w)})


def parts(w):
    return [{"id": b["type"], "team": d["team"], "title": b["title"], "doc": a["title"]} for d in latest(w) for a in d["artifacts"] for b in a["blocks"] if b.get("kind") != "table"]


def choices(w):
    return [{"team": d["team"], "key": f["key"], "label": f["label"], "options": f.get("options") or ["yes", "no"]} for d in latest(w) for f in d["facts"] if f["type"] in ("choice", "yesno")]


def form(w, who):
    """Everything the form can offer."""
    me, mine = w.people[who]["team"], manages(w, who)
    return {"teams": [{"id": t, "name": V.team_name(t)} for t in [ALL, *teams(w)] if t in mine or t == me], "places": places(w), "parts": parts(w), "choices": choices(w),
            "numbers": [{"team": d["team"], "key": f["key"], "label": f["label"]} for d in latest(w) for f in d["facts"] if f["type"] in ("number", "money")],
            "facts": [{"team": t, "label": n} for t in teams(w) for n in labels(w, t)]}


def raw(w, x):
    """One item as the form shows it."""
    e = (x.get("when") or {}).get("eq")
    simple = isinstance(e, list) and isinstance(e[1], dict) and any(c["key"] == e[0] and c["team"] == x["team"] for c in choices(w))
    return {"id": x["id"], "kind": x["kind"], "team": x["team"], "title": x["title"], "text": spoken(w, x), "places": [p["id"] for p in at(w, x)], "part": x.get("block", ""), "mine": x.get("scope") == "personal",
            "when": f"{e[0]}={e[1]['is']}" if simple else "keep" if x.get("when") else "", "check": check_of(w, x) if x["kind"] == "policy" else None, "review_by": x["review_by"]}


# ---------- the effect, before anybody publishes ----------
def touched(w, t, who, x, old):
    """(open cases that this would reach, how many more that this person may not open)."""
    cases, more = [], 0
    for c in w.cases.values():
        d = w.d(c)
        uses, vals = [u for s in d["stages"] for u in s.get("uses", [])], P.known(c)
        if not c["open"] or not (fits(x, uses, c["team"], c["owner"], vals) or old and fits(old, uses, c["team"], c["owner"], vals)):
            continue
        bad = []
        for aid, o in c["out"].items():
            if o["blocks"]:
                was = {k["why"] for k in G.failing(w, d, c, aid)}
                bad += [k["why"] for k in G.failing(t, d, c, aid) if k["why"] not in was]
        step = df.stage(d, c["stage"])["name"]
        if G.may_see(w, who, c) or c["team"] == w.people[who]["team"] and c["team"] in manages(w, who):
            cases.append({"id": c["id"] if G.may_see(w, who, c) else "", "title": c["title"], "step": step, "breaks": bad})
        elif bad:
            cases.append({"id": "", "title": f"A case of the {V.team_name(c['team'])} team", "step": step, "breaks": bad})
        else:
            more += 1
    return cases, more


def effect(w, who, x, old):
    """What would be different. Nothing is saved: the try runs on a copy of the library."""
    t = shallow.copy(w)
    t.items = {**w.items, x["id"]: x}
    live = not x.get("retired")
    cases, more = touched(w, t, who, x, old)
    tried = []
    for d in latest(w):
        for s in d["stages"] if x["team"] in (d["team"], ALL) else []:
            if s["does"] == "draft":
                tried += [{"title": b["title"], "was": a["ok"], "ok": b["ok"], "why": b["why"]} for a, b in zip(V.try_saved(w, d, s), V.try_saved(t, d, s))]
    here = {p["id"] for p in at(w, x)}

    def twin(y):
        return (y["id"] != x["id"] and not y.get("retired") and y["kind"] == x["kind"] and x.get("block") and y.get("block") == x["block"] and y.get("scope") == x.get("scope")
                and here & {p["id"] for p in at(w, y)} and can_read(w, who, y) and (y.get("when") == x.get("when") or not y.get("when") or not x.get("when")))
    followers = [{"id": y["id"], "title": y["title"]} for y in w.items.values() if x["id"] in y.get("follows", {}) and not y.get("retired") and can_read(w, who, y)] if old and (old["text"] != x["text"] or not live) else []
    return {"new": not old, "retire": not live, "title": x["title"], "diff": diff(spoken(w, old) if old else "", spoken(w, x)) if live else [], "places": [{"work": p["work"], "steps": p["steps"]} for p in at(w, x)] if live else [],
            "cases": cases, "more": more, "tried": tried, "twins": [{"id": y["id"], "title": y["title"], "words": spoken(w, y)} for y in w.items.values() if live and twin(y)], "followers": followers, "notes": warnings(w, x, old) if live and x["kind"] == "policy" else [],
            "worse": any(c["breaks"] for c in cases) or any(a["was"] and not a["ok"] for a in tried), "mark": mark(w, x)}


def warnings(w, x, old):
    c, out = check_of(w, x), []
    if not c:
        return ["The app cannot check this rule by itself. The AI gets it for every draft, and a person must look."]
    if c["type"] in ("least", "most") and str(c["n"]) not in {n.replace(",", "") for n in nums(x["text"])}:
        out.append(f"The app checks the number {c['n']:,}, but the text does not say it.")
    if c["type"] == "fixed" and old and old["text"] != x["text"]:
        out.append(f"The app's own check stays as it is: {c['say']}. It belongs to the workflow file.")
    return out


def mark(w, x):
    """What was looked at. If anything in the library moved since, it has to be looked at again."""
    state = sorted((i, y["v"], bool(y.get("retired"))) for i, y in w.items.items())
    return hashlib.sha256(json.dumps([{k: v for k, v in x.items() if k not in ("log", "history")}, state], sort_keys=True).encode()).hexdigest()[:20]


# ---------- saving ----------
def may(w, who, x):
    return x["owner"] == who if x.get("scope") == "personal" else x["team"] in manages(w, who)


def save(w, who, x, old, what, why, by=None):
    x = copy(x)
    if what in ("added", "changed"):
        x["v"] += 1
        if old:
            last = next((g for g in reversed(old.get("log", [])) if g["v"] == old["v"]), {"by": old["owner"], "at": ""})
            x.setdefault("history", []).append({"v": old["v"], "text": old["text"], "title": old["title"], "by": last["by"], "at": last["at"]})
    if by:
        x["from"] = sorted({*x.get("from", []), by})
    x.setdefault("log", []).append({"v": x["v"], "what": what, "by": who, "at": now(), "why": why})
    w.put_item(x, who, what, why)
    return x["id"]


def a_effect(w, who, b):
    x, old = read_item(w, who, dict(b.get("item") or {}))
    return {"effect": effect(w, who, x, old), "may": may(w, who, x)}


def a_publish(w, who, b, by=None):
    x, old = read_item(w, who, dict(b.get("item") or {}))
    if not may(w, who, old or x):
        raise PermissionError("Only a lead of this team or the admin can publish this. You can suggest it.")
    if b.get("mark") != mark(w, x):
        raise E.Stale
    why = str(b.get("why") or "").strip()[:500]
    if effect(w, who, x, old)["worse"] and not why:
        raise ValueError("Something that worked would no longer pass. Please say why you publish it anyway.")
    what = "added" if not old else "changed" if bool(x.get("retired")) == bool(old.get("retired")) else "retired" if x["retired"] else "put back"
    return {"id": save(w, who, x, old, what, why, by), "what": what}


def a_fresh(w, who, b):
    """Somebody read it again and it is still right."""
    old = w.items.get(str(b.get("id") or ""))
    if not old or not can_read(w, who, old):
        raise Hidden("That item was not found.")
    if not may(w, who, old):
        raise PermissionError("Only the people who look after this can say so.")
    x = {**copy(old), "review_by": max(old["review_by"], in_a_year())}
    if x.get("follows"):
        x["follows"] = {i: w.items[i]["v"] for i in x["follows"] if i in w.items}
    return {"id": save(w, who, x, old, "read again", ""), "what": "read again"}


def a_suggest(w, who, b):
    draft = dict(b.get("item") or {})
    x, old = read_item(w, who, draft)
    if x.get("scope") == "personal" or x["team"] not in (w.people[who]["team"], ALL):
        raise PermissionError("You can suggest changes for your own team.")
    why = str(b.get("why") or "").strip()[:500]
    if not why:
        raise ValueError("Please say why, so that the lead can decide.")
    h = {"id": f"H{max([int(i[1:]) for i in w.hints], default=0) + 1}", "by": who, "at": now(), "team": x["team"], "kind": x["kind"], "title": x["title"], "item": {**draft, "kind": x["kind"], "team": x["team"]}, "v": old["v"] if old else 0, "why": why, "state": "open", "answer": ""}
    w.put_hint(h, who, "suggested")
    return {"hint": h["id"]}


def a_answer(w, who, b):
    """The lead or the admin publishes a suggestion, as it is or changed, or refuses it with a reason."""
    h = copy(w.hints.get(str(b.get("hint"))) or {})
    if not h or h["team"] not in manages(w, who):
        raise Hidden("That suggestion was not found.")
    if h["state"] != "open":
        raise ValueError("This suggestion is already decided.")
    out = {}
    if b.get("yes"):
        out = a_publish(w, who, {**b, "item": b.get("item") or h["item"], "why": b.get("why") or h["why"]}, h["by"])
        h["state"] = "published"
    else:
        h["answer"] = str(b.get("why") or "").strip()[:500]
        if not h["answer"]:
            raise ValueError("Please say why, so that the person knows.")
        h["state"] = "refused"
    w.put_hint({**h, "who": who}, who, h["state"])
    return {**out, "hint": h["id"]}


def a_original(w, who, b):
    """For the demo: the library as it was delivered."""
    if ALL not in manages(w, who):
        raise PermissionError("Only the admin can do this.")
    w.original(who)
    return {}


ACTIONS = {"lib_effect": a_effect, "lib_publish": a_publish, "lib_fresh": a_fresh, "lib_suggest": a_suggest, "lib_answer": a_answer, "lib_original": a_original}


def act(w, b):
    if b.get("who") not in w.people:
        raise PermissionError("Unknown person.")
    if b.get("action") not in ACTIONS:
        raise ValueError("Unknown action.")
    with lock:
        return ACTIONS[b["action"]](w, b["who"], b)


# ---------- what the screens get ----------
def hints(w, who):
    out = []
    for h in w.hints.values():
        decide = h["team"] in manages(w, who)
        if decide or h["by"] == who:
            old = w.items.get(h["item"].get("id") or "")
            out.append({"id": h["id"], "title": h["title"], "kind": h["kind"], "team": V.team_name(h["team"]), "by": V.name(w, h["by"]), "mine": h["by"] == who, "at": h["at"], "why": h["why"], "state": h["state"], "answer": h["answer"], "item": h["item"], "new": not old,
                        "moved": bool(old and old["v"] != h["v"]), "decide": decide and h["state"] == "open", "who": V.name(w, h["who"]) if h.get("who") else ""})
    return out[::-1]


def news(w, who, n=12):
    """The newest changes to items that this person may read."""
    out = [{**g, "id": x["id"], "title": x["title"], "kind": V.drawer(x["kind"]), "team": V.team_name(x["team"]), "by": V.name(w, g["by"])} for x in w.items.values() if x.get("scope") != "personal" and can_read(w, who, x) for g in x.get("log", [])]
    return sorted(out, key=lambda g: g["at"], reverse=True)[:n]


def firm(w, who):
    """The admin's first page: every team, what it has written down, and what is missing. Cases are counted, never named."""
    if ALL not in manages(w, who):
        raise PermissionError("Only the admin can see the whole firm.")
    out, today = [], datetime.date.today().isoformat()
    for t in [ALL, *teams(w)]:
        own = [x for x in w.items.values() if x["team"] == t and not x.get("retired")]
        open_team = [x for x in own if x.get("scope") != "personal"]
        own_work = [d for d in latest(w) if d["team"] == t]
        cases = [c for c in w.cases.values() if c["open"] and c["team"] == t]
        out.append({"id": t, "name": V.team_name(t), "leads": [x["name"] for x in w.people.values() if ("admin" if t == ALL else "lead") in x["roles"].get(t, [])], "people": sum(x["team"] == t for x in w.people.values()),
                    "kinds": {k: sum(V.drawer(x["kind"]) == k for x in open_team) for k in KINDS}, "private": len(own) - len(open_team), "look": [{"id": x["id"], "title": x["title"], "why": V.look(w, x)} for x in open_team if V.look(w, x)],
                    "gaps": [{"work": d["title"], "step": s["name"], "kind": k["kind"], "name": k["title"], "place": k["place"]} for d in own_work for s in d["stages"] for k in V.knows(w, d, s) if not k["items"]], "work": [d["title"] for d in own_work],
                    "open": len(cases), "late": sum(bool(c["due"]) and c["due"] < today for c in cases)})
    return {"teams": out, "drawers": {k: V.DRAWERS[k] for k in KINDS}, "hints": [h for h in hints(w, who) if h["decide"]], "news": news(w, who),
            "people": [{"name": x["name"], "title": x["title"], "team": V.team_name(x["team"]), "roles": [f"{r.replace('_', ' ')} ({V.team_name(t)})" for t, rs in x["roles"].items() for r in rs]} for x in w.people.values()]}


def team(w, who):
    """A lead's view of the team's cases: who has what, where it stands, what it waits for. What is in a case stays with the people who work on it."""
    t = w.people[who]["team"]
    if t == ALL or t not in manages(w, who):
        raise PermissionError("Only a team lead can see the team's cases.")
    rows = []
    for c in sorted((c for c in w.cases.values() if c["team"] == t), key=lambda c: (c["due"] or "9999", c["id"])):
        r = V.row(w, c, who)
        rows.append({**{k: r[k] for k in ("id", "title", "kind", "step", "waiting", "open", "left", "needed", "track")}, "who": c["owner"], "rev": c["rev"], "see": G.may_see(w, who, c)})
    return {"team": V.team_name(t), "people": [{"id": p, "name": x["name"], "title": x["title"], "cases": [r for r in rows if r["who"] == p and r["open"]], "done": sum(r["who"] == p and not r["open"] for r in rows)} for p, x in w.people.items() if x["team"] == t]}
