"""Documents and facts: reading values, filling in blocks, where each block comes from, checks and fingerprints. Code only, no AI."""
import datetime, hashlib, json, re
from ..desk import diff
from ..flow import NOT_SAID, nums, said_in, words
from . import definition as df

MONTHS = "january february march april may june july august september october november december".split()
OPEN = "[to be confirmed: "
KNOWN_WORDS = set(MONTHS) | set("monday tuesday wednesday thursday friday saturday sunday rs inr eur usd india indian english buyer seller client ai i vat gst".split())


# ---------- facts ----------
def current(c, k):
    return c["facts"].get(k, [None])[-1]


def known(c):
    """Confirmed facts and worked out figures. Only these count."""
    return {k: r[-1]["value"] for k, r in c["facts"].items() if r[-1]["state"] == "confirmed"} | {k: v for k, v in c["figures"].items() if v is not None}


def applies(f, vals):
    return df.value(f.get("when", {"is": True}), vals) is True


def missing(d, c, keys):
    vals = known(c)
    return [k for k in keys if k not in vals and (f := df.fact(d, k)) and applies(f, vals)]


def parse(f, raw):
    """A typed or found value in its proper type. Raises with words for the person."""
    raw, t = str(raw).strip(), f["type"]
    if not raw:
        raise ValueError("Please fill in an answer.")
    if t in ("number", "money"):
        m = re.search(r"-?\d[\d,]*(\.\d+)?", raw)
        if not m:
            raise ValueError(f"{f['label']}: please give a number.")
        n = float(m.group(0).replace(",", ""))
        n = int(n) if n == int(n) else n
        if not f.get("min", 0) <= n <= f.get("max", 10 ** 15):
            raise ValueError(f"{f['label']}: please give a number from {f.get('min', 0)} to {f.get('max', 10 ** 15)}.")
        return n
    if t == "date":
        m = re.search(r"(\d{1,2})\.? ([A-Za-z]+) (\d{4})", raw)
        try:
            return (datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1))) if m else df.day(raw)).isoformat()
        except ValueError:
            raise ValueError(f"{f['label']}: please give a date, for example 1 March 2027.")
    if t in ("yesno", "choice"):
        o = next((o for o in f.get("options", ["yes", "no"]) if o.lower() == raw.lower()), None)
        if not o:
            raise ValueError(f"{f['label']}: please choose one of the answers.")
        return o
    if len(raw) > 1000:
        raise ValueError("Please keep the answer under 1,000 characters.")
    return raw.replace("{", "(").replace("}", ")")


def says(f, v, line):
    """Does this line of the file really say it? A choice is an interpretation, so it is only marked for the person."""
    if f["type"] in ("number", "money"):
        return float(v) in [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", line)] or str(v) in nums(line)
    if f["type"] == "date":
        x = df.day(v)
        return v in line or ({str(x.day), str(x.year)} <= nums(line) and MONTHS[x.month - 1][:3] in line.lower())
    return f["type"] in ("choice", "yesno") or (said_in(v, line) and not NOT_SAID.search(line))


def fmt(d, k, v):
    """A value as a reader should see it."""
    f, g = df.fact(d, k) or {}, d.get("computed", {}).get(k, {})
    t = f.get("type") or g.get("format")
    if v is None:
        return "not known"
    if t == "money":
        return f"Rs {v:,}"
    if t == "date":
        x = df.day(v)
        return f"{x.day} {MONTHS[x.month - 1].title()} {x.year}"
    if t == "days":
        return f"{v} day" + ("" if v == 1 else "s")
    if t == "percent":
        return f"{v:+.0%}"
    return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def compute(d, c):
    """Works out every figure of the steps already run, so a corrected number never leaves an old result behind."""
    ran = {r["stage"] for r in c["runs"]} | {c["stage"]}
    for s in d["stages"]:
        if s.get("compute") and s["id"] in ran:
            for k, e in s["compute"].items():
                v = df.value(e, known(c) | c["figures"])
                c["figures"][k] = ("yes" if v else "no") if isinstance(v, bool) else round(v, 4) if isinstance(v, float) else v


def formula(d, e, vals, real=True):
    """A formula in words, with the real numbers or with the names."""
    if not isinstance(e, dict):
        return (fmt(d, e, vals.get(e)) if real else df.label(d, e)) if isinstance(e, str) else str(e)
    (op, args), = e.items()
    if op == "is":
        return str(args)
    sign = {"div": " / ", "sub": " - ", "add": " + ", "mul": " x ", "eq": " is ", "gt": " over ", "ge": " at least ", "lt": " under ", "le": " at most "}.get(op, f" {op} ")
    return sign.join(f"({formula(d, a, vals, real)})" if isinstance(a, dict) and "is" not in a else formula(d, a, vals, real) for a in args)


# ---------- blocks ----------
def holes(t):
    return set(re.findall(r"\{(\w+)\}", t or ""))


def parts(d, c, aid):
    """The blocks this document has, for these facts."""
    return [b for b in df.art(d, aid)["blocks"] if applies(b, known(c))]


def fill(d, t, vals):
    return re.sub(r"\{(\w+)\}", lambda m: fmt(d, m.group(1), vals[m.group(1)]) if m.group(1) in vals else OPEN + df.label(d, m.group(1)) + "]", t)


def link(d, t, keys, vals):
    """Typed values become places in braces again, so a fact that still stands in the text stays linked to the fact sheet. Longest first: "30" is not found inside "300"."""
    for k in sorted(set(keys) - holes(t), key=lambda k: -len(fmt(d, k, vals.get(k)))):
        shown = fmt(d, k, vals[k]) if k in vals else OPEN + df.label(d, k) + "]"
        t = re.sub(r"(?<![\w{,])" + re.escape(shown) + r"(?![\w}])", lambda m: "{" + k + "}", t, count=1)
    return re.sub(r"\bRs\.? ?(?=\{(\w+)\})", lambda m: "" if (df.fact(d, m.group(1)) or {}).get("type") == "money" else m.group(0), t)  # the app writes "Rs" itself


def table(d, b, vals):
    return [[r[0], *[fmt(d, k, vals.get(k)) if k else "" for k in r[1:]]] for r in b["rows"]]


def text(d, b, rev, vals):
    if b.get("kind") == "table":
        return "\n".join(" | ".join(r) for r in table(d, b, vals))
    return fill(d, rev["t"], vals) if rev else ""


def out(c, aid):
    return c["out"].get(aid) or {"blocks": {}, "versions": []}


def latest(c, aid, b):
    r = out(c, aid)["blocks"].get(b)
    return r[-1] if r else None


def texts(d, c, aid, v=None):
    """{block: text}, for now or for a saved version."""
    vals = v["vals"] if v else known(c)
    revs = {b: out(c, aid)["blocks"][b][n] for b, n in v["revs"].items()} if v else {b: r[-1] for b, r in out(c, aid)["blocks"].items()}
    return {b["type"]: text(d, b, revs.get(b["type"]), vals) for b in df.art(d, aid)["blocks"] if applies(b, vals)}


def used_facts(d, c, aid):
    """Facts and figures that stand in the document."""
    got = set()
    for b in parts(d, c, aid):
        got |= {k for r in b["rows"] for k in r[1:] if k} if b.get("kind") == "table" else holes((latest(c, aid, b["type"]) or {}).get("t"))
    return got


def mark(d, c, s):
    """The fingerprint an approval belongs to: the text, the facts in it, and the facts that decide who approves. Without a document: every confirmed fact."""
    vals, aid = known(c), s.get("artifact")
    if aid and out(c, aid)["blocks"]:
        gate = set().union(*[df.names(r["when"]) for x in d["stages"] if x.get("artifact") == aid for r in x.get("gate", {}).get("by", []) if "when" in r], set())
        body = [texts(d, c, aid), {k: vals.get(k) for k in used_facts(d, c, aid) | gate}]
    else:
        body = vals
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def snap(d, c, aid):
    """Saves the document as a version, if it changed."""
    o, fp = c["out"][aid], mark(d, c, {"artifact": aid})
    if not o["versions"] or o["versions"][-1]["fp"] != fp:
        o["versions"].append({"n": len(o["versions"]) + 1, "fp": fp, "revs": {b: len(r) - 1 for b, r in o["blocks"].items()}, "vals": known(c)})


def version(d, c, aid):
    """(number, is it saved as a version)"""
    v = out(c, aid)["versions"]
    same = bool(v) and v[-1]["fp"] == mark(d, c, {"artifact": aid})
    return len(v) + (not same), same


def changes(d, c, aid, n):
    """What is different now from version n: [{title, diff, by}]"""
    v = next((v for v in out(c, aid)["versions"] if v["n"] == n), None)
    if not v:
        return []
    a, b = texts(d, c, aid, v), texts(d, c, aid)
    return [{"block": x["type"], "title": x["title"], "diff": diff(a.get(x["type"], ""), b.get(x["type"], "")), "by": ((latest(c, aid, x["type"]) or {}).get("origin") or {}).get("by", "")}
            for x in df.art(d, aid)["blocks"] if a.get(x["type"], "") != b.get(x["type"], "")]


# ---------- where a block comes from ----------
def share(item, t):
    w = words(re.sub(r"\{\w+\}", " ", item["text"]))
    return len(w & words(re.sub(r"\{\w+\}", " ", t))) / len(w) if w else 0


def trace(t, given, claimed, checks, block):
    """Sources of one block. 'app' = code put it there or found it. 'ai' = only the AI says so."""
    src = [{"kind": "fact", "id": k, "by": "app"} for k in sorted(holes(t))]
    for x in given:
        ruled = x["kind"] == "policy" and any(k.get("policy") == x["id"] and (k["args"].get("block") == block or holes(t) & df.names(k["args"].get("rule", {"is": 1}))) for k in checks)
        found = ruled or (x["kind"] != "policy" and x.get("block", block) == block and share(x, t) >= .6)
        if found or x["id"] in claimed:
            src.append({"kind": x["kind"], "id": x["id"], "v": x["v"], "by": "app" if found else "ai"})
    return src


# ---------- checks ----------
def run_checks(d, c, s, given):
    """[{level, ok, message, why, block, policy}] for the checks that the workflow file lists."""
    aid, vals = s["artifact"], known(c)
    ts, titles = texts(d, c, aid), {b["type"]: b["title"] for b in df.art(d, aid)["blocks"]}
    tables = {b["type"] for b in df.art(d, aid)["blocks"] if b.get("kind") == "table"}
    done = []
    for k in s.get("checks", []):
        a, why, block = k.get("args", {}), "", k.get("args", {}).get("block")
        low = ts.get(block, "").lower()
        if k["check"] == "required_blocks":
            empty = [titles[b] for b, t in ts.items() if not t.strip()]
            why = "Still empty: " + ", ".join(empty) if empty else ""
        elif k["check"] == "no_unknown_numbers":
            ok = set().union(*[nums(x) for x in [f["text"] for f in c["files"]] + [g["text"] for g in given] + [fmt(d, f, v) for f, v in vals.items()] + [str(v) for v in vals.values()] + [m["text"] for m in c["inbox"]]], set())
            bad = [f"{titles[b]}: {', '.join(sorted(nums(t) - ok))}" for b, t in ts.items() if b not in tables and nums(t) - ok]
            why = "Not in the case's file: " + "; ".join(bad) if bad else ""
        elif k["check"] == "no_empty_placeholders":
            bad = sorted(h for b in ts for h in holes((latest(c, aid, b) or {}).get("t")) if not df.fact(d, h) and h not in d.get("computed", {}))
            why = "Some places are not filled in: " + ", ".join(bad) if bad else ""
        elif k["check"] == "fact_rule":
            why = "" if df.value(a["rule"], vals) is not False else " and ".join(f"{df.label(d, n)} is {fmt(d, n, vals.get(n))}" for n in sorted(df.names(a["rule"]) & set(vals))) + ". The rule is: " + formula(d, a["rule"], vals, False).lower() + "."
        elif k["check"] == "block_never_says":
            hit = [x for x in a["any_of"] if x.lower() in low]
            why = f"{titles[block]} says '{hit[0]}'." if hit else ""
        elif k["check"] == "block_must_say":
            need = df.value(a.get("when", {"is": True}), vals) is True and not any(x.lower() in low for x in a["any_of"])
            why = f"{titles[block]} must say '{a['any_of'][-1]}'." if need else ""
        else:
            why = f"This check is not known: {k['check']}."  # never passes in silence
        done.append({"level": k["level"], "ok": not why, "message": k["message"], "why": why, "block": block, "policy": k.get("policy")})
    still = [titles[b] for b, t in ts.items() if OPEN in t]
    if still:
        done.append({"level": "warn", "ok": False, "message": "Nothing is left to confirm", "why": "To be confirmed in: " + ", ".join(still), "block": None, "policy": None})
    return done


# ---------- names that nobody listed ----------
def strangers(body, hidden):
    """Capitalised words inside a sentence that look like a name, so the person can hide them before the AI reads the file."""
    found, covered = [], " ".join(hidden).lower()
    for m in re.finditer(r"(?<=[a-z,] )[A-Z][a-z]+(?: [A-Z][a-z]+)*", body):
        n = m.group(0)
        if not set(n.lower().split()) <= KNOWN_WORDS and n.lower() not in covered and n not in found:
            found.append(n)
    return found
