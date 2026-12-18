"""What is stored, who may see it, and which knowledge a step gets. Cases live in var/work.db. Team knowledge starts as the file in workflows/data; what people change in it lives in var/work.db too."""
import datetime, json, pathlib, sqlite3, threading, time
from . import definition as df

DATA = df.FOLDER / "data"
ALL = "firm"  # the team of the admins; what it owns counts for every team
lock = threading.RLock()


class Hidden(LookupError):
    """Not found, or not yours. The two look the same from outside."""


def copy(x):
    return json.loads(json.dumps(x))


def now():
    return time.strftime("%Y-%m-%d %H:%M")


def read(name):
    return json.loads((DATA / f"{name}.json").read_text("utf-8"))


class Work:
    """Without a path everything stays in memory (tests)."""

    def __init__(self, path=None, folder=df.FOLDER):
        self.path, self.folder = pathlib.Path(path) if path else None, folder
        self.people, self.items, self.demo = read("people"), {x["id"]: x for x in read("knowledge")}, read("demo")
        self.cases, self.defs, self.hints, self.bad, self.log = {}, {}, {}, {}, []
        if self.path and self.path.exists():
            c = sqlite3.connect(self.path)
            for k, v in c.execute("select name, json from docs"):
                kind, _, i = k.partition(":")
                {"case": self.cases, "def": self.defs, "item": self.items, "hint": self.hints}[kind][i] = json.loads(v)
            c.close()
        self.reload()
        if not self.cases:
            self.seed()

    # ---------- saving ----------
    def _write(self, docs, event=None, gone=()):
        if event:
            self.log.append(event)
        if not self.path:
            return
        self.path.parent.mkdir(exist_ok=True)
        c = sqlite3.connect(self.path, timeout=20)
        with c:  # one transaction: the case and its event are saved together, or neither is
            c.execute("create table if not exists docs(name text primary key, json text)")
            c.execute("create table if not exists events(id integer primary key, at text, person text, case_id text, stage text, what text, detail text)")  # rows are only added
            c.executemany("insert or replace into docs values(?,?)", [(k, json.dumps(v)) for k, v in docs.items()])
            c.executemany("delete from docs where name=?", [(k,) for k in gone])
            if event:
                c.execute("insert into events(at,person,case_id,stage,what,detail) values(?,?,?,?,?,?)", event)
        c.close()

    def put(self, c, who, what, detail=""):
        c["rev"] += 1
        self._write({"case:" + c["id"]: c}, (now(), who, c["id"], c["stage"], what, str(detail)[:500]))
        self.cases[c["id"]] = c

    # ---------- knowledge ----------
    def put_item(self, x, who, what, why=""):
        self._write({"item:" + x["id"]: x}, (now(), who, "", x["id"], "library: " + what, why))
        self.items[x["id"]] = x

    def put_hint(self, h, who, what):
        self._write({"hint:" + h["id"]: h}, (now(), who, "", h["id"], "library: " + what, h["why"]))
        self.hints[h["id"]] = h

    def original(self, who):
        """The library as it was delivered. Suggestions and added items go, except an item that a document still points at: that one is retired."""
        first = {x["id"]: x for x in read("knowledge")}
        used = {y["id"] for c in self.cases.values() for o in c["out"].values() for r in o["blocks"].values() for v in r for y in v["src"] if y["kind"] != "fact"}
        keep = {i: {**x, "retired": True} for i, x in self.items.items() if i not in first and i in used}
        gone = [f"item:{i}" for i in self.items if i not in keep] + [f"hint:{i}" for i in self.hints]
        self._write({"item:" + i: x for i, x in keep.items()}, (now(), who, "", "", "library: as delivered", ""), gone)
        self.items, self.hints = {**first, **keep}, {}

    # ---------- workflow files ----------
    def reload(self):
        """Files may change while the app runs. A changed file becomes a new version; running cases keep the one they started with."""
        with lock:
            good, self.bad = df.load(self.folder)
            for i, d in good.items():
                if not self.defs.get(i) or self.defs[i][-1] != d:
                    self.defs.setdefault(i, []).append(d)
                    self._write({"def:" + i: self.defs[i]})

    def d(self, c):
        return self.defs[c["workflow"]][c["v"] - 1]

    # ---------- cases ----------
    def new_case(self, i, workflow, title, owner, due=None, stage=None, demo=False):
        d = self.defs[workflow][-1]
        return {"id": i, "workflow": workflow, "v": len(self.defs[workflow]), "title": title, "owner": owner, "team": d["team"], "stage": stage or d["stages"][0]["id"], "open": True, "end": "", "due": due,
                "rev": 0, "demo": demo, "files": [], "facts": {}, "figures": {}, "out": {}, "items": [], "inbox": [], "approvals": [], "runs": [], "hide": [], "fine": []}

    def seed(self):
        """The demo cases. Dates count from today, so the list always has something late and something early."""
        for x in self.demo["cases"]:
            if x["workflow"] not in self.defs:
                continue
            due = (datetime.date.today() + datetime.timedelta(x["due_in"])).isoformat()
            c = self.new_case(x["id"], x["workflow"], x["title"], x["owner"], due, x["stage"], True)
            for k, v in x["facts"].items():
                c["facts"][k] = [{"value": v, "state": "confirmed", "by": "record", "at": now(), "src": None}]
            before = [s["id"] for s in self.d(c)["stages"]]
            c["runs"] = [{"stage": s, "outcome": "", "who": x["owner"], "at": now(), "reason": ""} for s in before[:before.index(x["stage"])]]
            self.put(c, "app", "demo case")

    def reset(self, who):
        """Puts the demo cases back. Cases that people started stay."""
        gone = [i for i, c in self.cases.items() if c["demo"]]
        for i in gone:
            del self.cases[i]
        self._write({}, (now(), who, "", "", "demo reset", ""), ["case:" + i for i in gone])
        self.seed()

    def new_id(self):
        n = [int(i[1:]) for i in self.cases if i[0] == "N"]
        return f"N{max(n, default=0) + 1}"


# ---------- knowledge: who may read it, and what a step gets ----------
def can_read(w, who, x):
    me = w.people[who]
    return x["owner"] == who if x.get("scope") == "personal" else x["team"] in (me["team"], ALL) or x["team"] in me["roles"] or me["team"] == ALL


def manages(w, who):
    """The teams whose knowledge this person looks after."""
    if "admin" in w.people[who]["roles"].get(ALL, []):
        return sorted({ALL, *(v[-1]["team"] for v in w.defs.values())})
    return [t for t, r in w.people[who]["roles"].items() if "lead" in r]


def fits(x, uses, team, owner, vals):
    """Is this item meant for a step that lists these 'uses'?"""
    personal = x.get("scope") == "personal"
    return not x.get("retired") and x["team"] in (team, ALL) and (not personal or x["owner"] == owner) and df.value(x.get("when", {"is": True}), vals) is True and any(
        u["kind"] == ("personal" if personal else x["kind"]) and set(u.get("tags", [])) <= set(x["tags"]) for u in uses)


def select(w, c, uses, vals):
    return [x for x in w.items.values() if fits(x, uses, c["team"], c["owner"], vals)]


def look(w, x, today=None):
    """Why this item needs a look, or an empty text."""
    if x["review_by"] < (today or datetime.date.today().isoformat()):
        return f"The review date, {x['review_by']}, has passed."
    old = [w.items[i]["title"] for i, v in x.get("follows", {}).items() if i in w.items and w.items[i]["v"] > v]
    return f"Older than the rule it follows: {', '.join(old)}." if old else ""
