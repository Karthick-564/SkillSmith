"""What the desk stores, as one person may see it: every record, who can open it, what it is linked to, and what the AI would get instead of the real words."""
from . import desk, desk_data as data, flow


def _people(test):
    return [p["name"] for i, p in data.PEOPLE.items() if test(i)]


def folder(w, who, k, c):
    """A client folder: notes, files, facts, the draft, messages and the versions sent."""
    mask, _ = flow.masks(c)
    t, team = flow.wt(w, c), data.PEOPLE[c["owner"]]["dept"]
    parts = [{"name": n, "lines": [x for x in text.splitlines() if x.strip()]} for n, text in flow.docs(c)]
    parts += [{"name": "Facts found", "lines": [f"{f['label']}: {f['value']}" for f in c["facts"]]},
              {"name": "Draft", "lines": [f"{i + 1}. {p['title']}. {p['text']}" for i, p in enumerate(c["paras"])]},
              {"name": "Messages", "lines": [x for m in c["messages"] for x in m["text"].splitlines() if x.strip()]},
              {"name": "Versions sent", "lines": [f"Version {s['v']}, {s['at']}" for s in c["sent"]]}]
    return {"id": k, "kind": "client", "title": c["title"], "masked_title": mask("[CLIENT]" + c["title"][len(c["title"].split(" – ")[0]):]), "about": t["title"], "access": "personal", "owner": data.PEOPLE[c["owner"]]["name"], "v": len(c["sent"]) + 1, "at": c["sent"][-1]["at"] if c["sent"] else "",
            "open_to": _people(lambda i: i == c["owner"] or (data.PEOPLE[i]["role"] == "lead" and data.PEOPLE[i]["dept"] == team)), "size": sum(len(x) for p in parts for x in p["lines"]), "hidden": len(c["hide"]),
            "parts": [{**p, "masked": [mask(x) for x in p["lines"]]} for p in parts], "links": list(dict.fromkeys([t["skill"], *t["policies"]])), "mine": c["owner"] == who, "done": c["status"] == "sent"}


def item(w, who, x):
    """A skill, policy, note, document or personal change."""
    links = [i for i in [*x["uses"], *x["based_on"], x.get("of"), *[p for t in w.s["worktypes"].values() if t["skill"] == x["id"] for p in t["policies"]]]
             if i and i in w.s["items"] and desk.can_read(who, w.s["items"][i])]
    hide = w.s["matters"].get(x["matter"], {}).get("hide", {}) if x["matter"] else {}
    lines = [s for s in x["text"].splitlines() if s.strip()]
    old = [f"Version {h['v']}, {data.PEOPLE[h['by']]['name']}, {h['at']}" for h in x["history"]][::-1]
    return {"id": x["id"], "kind": x["type"], "title": x["title"], "masked_title": desk.mask(x["title"], hide), "about": x["description"], "access": x["scope"], "owner": data.PEOPLE[x["owner"]]["name"], "v": x["v"], "at": x["history"][-1]["at"],
            "open_to": _people(lambda i: desk.can_read(i, x)), "size": len(x["text"]), "hidden": len(hide), "links": list(dict.fromkeys(links)), "mine": x["owner"] == who, "done": False,
            "parts": [{"name": "Text", "lines": lines, "masked": [desk.mask(s, hide) for s in lines]}, {"name": "Versions", "lines": old, "masked": old}]}


def folders(w, who):
    """The client folders this person may open: their own, and for a lead their team's. The admin opens none."""
    me = data.PEOPLE[who]
    return {k: c for k, c in w.s["clients"].items() if c["owner"] == who or (me["role"] == "lead" and data.PEOPLE[c["owner"]]["dept"] == me["dept"])}


def records(w, who):
    return [folder(w, who, k, c) for k, c in folders(w, who).items()] + [item(w, who, x) for x in desk.readable(w, who).values()]


def view(w, who):
    recs, there = records(w, who), bool(w.path and w.path.exists())
    return {"records": recs, "closed": len(w.s["clients"]) + len(w.s["items"]) - len(recs), "file": "var/" + w.path.name if w.path else "", "bytes": w.path.stat().st_size if there else 0}
