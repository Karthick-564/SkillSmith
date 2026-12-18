"""Workflow files: load them, refuse broken ones, and work out their conditions. A workflow is data; nothing here knows any workflow by name."""
import datetime, json, pathlib

FOLDER = pathlib.Path(__file__).resolve().parent.parent.parent / "workflows"
# block -> the loosest way of working that code allows. A file may be stricter, never looser.
MODES = ["human", "assisted", "draft", "auto"]
BLOCKS = {"capture": "human", "extract": "assisted", "choose": "assisted", "compute": "auto", "draft": "draft", "revise": "draft", "decide": "human", "approve": "human", "deliver": "human", "file": "auto"}
TYPES = {"text", "number", "money", "date", "yesno", "choice"}
OPS = {"all", "any", "not", "eq", "ne", "gt", "ge", "lt", "le", "known", "add", "sub", "mul", "div", "is"}


def day(v):
    return datetime.date.fromisoformat(v)


def value(expr, facts):
    """Works out a condition or a formula. A missing fact gives None ("unknown"), which is never the same as "no"."""
    if isinstance(expr, str):
        return facts.get(expr)
    if not isinstance(expr, dict):
        return expr
    (op, args), = expr.items()
    if op == "is":
        return args
    if op == "known":
        return facts.get(args) is not None
    if op == "not":
        v = value(args, facts)
        return None if v is None else not v
    vals = [value(a, facts) for a in args]
    if op == "any":
        return True if any(v is True for v in vals) else None if None in vals else False
    if op == "all":
        return False if any(v is False for v in vals) else None if None in vals else True
    a, b = vals
    if a is None or b is None:
        return None
    if op in ("eq", "ne"):
        return (a == b) == (op == "eq")
    if op == "sub" and isinstance(a, str):
        return (day(a) - day(b)).days
    if op == "div" and not b:
        return None
    return {"gt": lambda: a > b, "ge": lambda: a >= b, "lt": lambda: a < b, "le": lambda: a <= b, "add": lambda: a + b, "sub": lambda: a - b, "mul": lambda: a * b, "div": lambda: a / b}[op]()


def names(expr):
    """Every fact that a condition or formula looks at."""
    if isinstance(expr, str):
        return {expr}
    if not isinstance(expr, dict) or "is" in expr:
        return set()
    (_, args), = expr.items()
    return set().union(*map(names, args)) if isinstance(args, list) else names(args)


def operators(expr):
    if not isinstance(expr, dict):
        return set()
    if len(expr) != 1:
        return {"?"}
    (op, args), = expr.items()
    return {op} | (set() if op == "is" else set().union(*map(operators, args if isinstance(args, list) else [args])))


def rules(target):
    """A 'next' is a stage name or a list of rules. Always returns rules."""
    return [{"to": target}] if isinstance(target, str) else target


def exits(s):
    """Every place a stage can lead to: [(button or None, rule)]."""
    out = [(None, r) for r in rules(s["next"])] if "next" in s else []
    return out + [(name, r) for name, t in s.get("outcomes", {}).items() for r in rules(t)]


def stage(d, i):
    return next(s for s in d["stages"] if s["id"] == i)


def fact(d, key):
    return next((f for f in d["facts"] if f["key"] == key), None)


def label(d, key):
    return (fact(d, key) or d.get("computed", {}).get(key) or {"label": key})["label"]


def art(d, i):
    return next(a for a in d["artifacts"] if a["id"] == i)


def problems(d):
    """Everything wrong with a workflow file, in plain words. An empty list means it may be used."""
    out = []
    for k in ("id", "version", "title", "team", "trigger", "facts", "artifacts", "stages"):
        if k not in d:
            return [f"'{k}' is missing."]
    ids = [s.get("id") for s in d["stages"]]
    if not ids or len(set(ids)) != len(ids):
        return ["Every step needs its own id."]
    keys = {f["key"] for f in d["facts"]} | set(d.get("computed", {}))
    arts, by, roles = {a["id"] for a in d["artifacts"]}, {s["id"]: s for s in d["stages"]}, d.get("roles", {})

    def expr(e, at):
        for o in operators(e) - OPS:
            out.append(f"{at}: unknown operator '{o}'.")
        for k in names(e) - keys:
            out.append(f"{at}: unknown fact '{k}'.")
    for f in d["facts"]:
        for k in ("label", "ask", "why"):
            if not f.get(k):
                out.append(f"Fact '{f['key']}': '{k}' is missing.")
        if f.get("type") not in TYPES:
            out.append(f"Fact '{f['key']}': unknown type.")
        if f.get("type") == "choice" and not f.get("options"):
            out.append(f"Fact '{f['key']}': a choice needs options.")
        if "when" in f:
            expr(f["when"], f"Fact '{f['key']}'")
    for k, c in d.get("computed", {}).items():
        if not c.get("label"):
            out.append(f"Figure '{k}': 'label' is missing.")
    for a in d["artifacts"]:
        for b in a["blocks"]:
            if not b.get("title"):
                out.append(f"{a['title']}: part '{b['type']}' has no title.")
            if b.get("kind") == "table" and not (b.get("columns") and b.get("rows")):
                out.append(f"{a['title']}: table '{b['type']}' has no columns or rows.")
            if "when" in b:
                expr(b["when"], a["title"])
    for s in d["stages"]:
        at, does = f"Step '{s.get('name') or s['id']}'", s.get("does")
        if not s.get("name"):
            out.append(f"Step '{s['id']}': 'name' is missing.")
        if does not in BLOCKS:
            out.append(f"{at}: unknown kind of step '{does}'.")
            continue
        if s.get("mode") not in MODES or MODES.index(s["mode"]) > MODES.index(BLOCKS[does]):
            out.append(f"{at}: this kind of step may not be '{s.get('mode')}'.")
        if not exits(s):
            out.append(f"{at}: nothing comes after it.")
        for _, r in exits(s):
            if r["to"] != "end" and r["to"] not in by:
                out.append(f"{at}: leads to '{r['to']}', which does not exist.")
        for t in [s.get("next")] + list(s.get("outcomes", {}).values()):
            if isinstance(t, list):
                if "when" in t[-1] or any("when" not in r for r in t[:-1]):
                    out.append(f"{at}: only the last rule may have no condition.")
                out += [f"{at}: a rule has no 'say'." for r in t if not r.get("say")]
                for r in t:
                    expr(r.get("when", {"is": 1}), at)
        for k in s.get("needs", []) + s.get("wants", []) + s.get("sets", []) + s.get("shows", []) + s.get("asks", []):
            if k not in keys:
                out.append(f"{at}: unknown fact '{k}'.")
        for k, e in s.get("compute", {}).items():
            expr(e, at)
            if k not in d.get("computed", {}):
                out.append(f"{at}: figure '{k}' has no label.")
        for c in s.get("checks", []):
            if not c.get("message"):
                out.append(f"{at}: check '{c['check']}' has no message.")
        if s.get("artifact") and s["artifact"] not in arts:
            out.append(f"{at}: unknown document '{s['artifact']}'.")
        if s.get("clock") and not d.get("clocks", {}).get(s["clock"], {}).get("label"):
            out.append(f"{at}: the clock has no label.")
        if does in ("draft", "revise") and not s.get("artifact"):
            out.append(f"{at}: it must name a document.")
        if does == "deliver" and s.get("artifact") and not s.get("requires"):
            out.append(f"{at}: a document cannot go out without an approval ('requires').")
        for r in s.get("requires", []):
            if by.get(r, {}).get("does") != "approve":
                out.append(f"{at}: '{r}' is not an approval step.")
        if does == "approve":
            g = s.get("gate", {}).get("by", [])
            if not g or "when" in g[-1]:
                out.append(f"{at}: it needs approvers, and the last rule must have no condition.")
            for r in g:
                if r["role"] not in roles:
                    out.append(f"{at}: role '{r['role']}' has no name.")
                if len(g) > 1 and not r.get("say"):
                    out.append(f"{at}: a rule for the approver has no 'say'.")
                expr(r.get("when", {"is": 1}), at)
            for x in s.get("counts", []):
                if x not in s.get("outcomes", {}):
                    out.append(f"{at}: unknown outcome '{x}'.")
    if out:
        return out
    # reachable, and able to finish
    def walk(start, step):
        seen, todo = set(), [start]
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                todo += step(i)
        return seen
    after = {i: [r["to"] for _, r in exits(s)] for i, s in by.items()} | {"end": []}
    start = [ids[0]] + [x["to"] for x in d.get("exits", []) if "to" in x]
    seen = set().union(*(walk(i, after.get) for i in start))
    out += [f"Step '{by[i]['name']}' can never be reached." for i in ids if i not in seen]
    back = walk("end", lambda i: [k for k, v in after.items() if i in v])
    out += [f"From step '{by[i]['name']}' the work can never finish." for i in ids if i not in back]
    auto = {i for i in ids if by[i]["mode"] == "auto"}
    for i in auto:
        if i in set().union(set(), *(walk(n, lambda k: [x for x in after[k] if x in auto]) for n in after[i] if n in auto)):
            out.append(f"Step '{by[i]['name']}' is in a loop without a person.")
    return out


def load(folder=FOLDER):
    """Returns ({id: definition}, {file name: problems})."""
    good, bad = {}, {}
    for f in sorted(pathlib.Path(folder).glob("*.json")):
        try:
            d = json.loads(f.read_text("utf-8"))
            p = problems(d)
        except (ValueError, KeyError, TypeError, AttributeError) as ex:
            p = [f"The file cannot be read: {type(ex).__name__} {ex}"]
        if p:
            bad[f.name] = p
        else:
            good[d["id"]] = d
    return good, bad
