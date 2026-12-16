"""The student records system: a real SQLite database (var/campus.db) and the tools that query it.
The rows are fictional. The code that decides which student a tool may read is here, so the model never sees or supplies a student ID."""
import contextlib, hashlib, json, sqlite3, threading
from . import data
from .llm import VAR

DB = VAR / "campus.db"
_lock = threading.Lock()
_ready = False
SCHEMA = """
create table meta(k text primary key, v text);
create table requests(ref text primary key, sid text);
create table results(sid text, paper text, paper_type text, mark int, pass_mark int, days_since_result int);
create table scripts(sid text primary key, viewed int);
create table payments(sid text primary key, paid int);
create table rooms(sid text primary key, room text, days_in_room int, changes_this_semester int);
create table vacancies(block text primary key, free int);"""


def _insert(c, ref, sid, r):
    c.execute("insert or replace into requests values(?,?)", (ref, sid))
    if "mark" in r:
        c.execute("delete from results where sid=?", (sid,))
        c.execute("insert into results values(?,?,?,?,?,?)", (sid, r["paper"], r["paper_type"], r["mark"], r["pass_mark"], r["days_since_result"]))
        c.execute("insert or replace into scripts values(?,?)", (sid, r["answer_script_viewed"]))
        c.execute("insert or replace into payments values(?,?)", (sid, r.get("revaluation_fee_paid", True)))
    if "room" in r:
        c.execute("insert or replace into rooms values(?,?,?,?)", (sid, r["room"], r["days_in_room"], r["changes_this_semester"]))


def _prepare():
    """Builds the database from the fictional data, and rebuilds it only when that data changes."""
    global _ready
    with _lock:
        if _ready:
            return
        rows = data.everyone()
        sig = hashlib.sha256((SCHEMA + json.dumps([rows, data.VACANCIES])).encode()).hexdigest()
        VAR.mkdir(exist_ok=True)
        with contextlib.closing(sqlite3.connect(DB, timeout=20)) as c, c:
            names = [n for n, in c.execute("select name from sqlite_master where type='table'")]
            if "meta" not in names or c.execute("select v from meta where k='sig'").fetchone() != (sig,):
                for n in names:
                    c.execute(f"drop table {n}")
                c.executescript(SCHEMA)
                for ref, sid, r in rows:
                    _insert(c, ref, sid, r)
                c.executemany("insert into vacancies values(?,?)", data.VACANCIES.items())
                c.execute("insert into meta values('sig',?)", (sig,))
        _ready = True


def _one(sql, *args):
    _prepare()
    with contextlib.closing(sqlite3.connect(DB, timeout=20)) as c:
        c.row_factory = sqlite3.Row
        row = c.execute(sql, args).fetchone()
    return dict(row) if row else None


def keep(ref, record):
    """A saved case from an older version may not be in the database yet."""
    if not _one("select 1 x from requests where ref=?", ref):
        with _lock, contextlib.closing(sqlite3.connect(DB, timeout=20)) as c, c:
            _insert(c, ref, "CASE-" + ref, record)


# ---------- the tools ----------
def get_result(sid):
    return _one("select paper, paper_type, mark, pass_mark, days_since_result from results where sid=?", sid)


def get_script_status(sid):
    r = _one("select viewed from scripts where sid=?", sid)
    return r and {"answer_script_viewed": bool(r["viewed"])}


def get_payment_status(sid):
    r = _one("select paid from payments where sid=?", sid)
    return r and {"revaluation_fee_paid": bool(r["paid"])}


def get_room(sid):
    return _one("select room, days_in_room, changes_this_semester from rooms where sid=?", sid)


def get_vacancies(sid, block):
    r = _one("select block, free from vacancies where block=?", str(block).upper().replace("BLOCK", "").strip())
    return r or {"error": f"There is no block called {block}."}


TOOLS = {
    "get_result": (get_result, "The student's paper, paper type, mark, pass mark and days since the result.", {}),
    "get_script_status": (get_script_status, "Whether the student has viewed their answer script.", {}),
    "get_payment_status": (get_payment_status, "Whether the revaluation fee has been received from the student.", {}),
    "get_room": (get_room, "The student's room, days in that room and room changes this semester.", {}),
    "get_vacancies": (get_vacancies, "Free rooms in one hostel block.", {"block": "Block letter, such as A"})}


def spec(name, desc, params):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in params.items()}, "required": list(params)}}}


def specs(names):
    return [spec(n, *TOOLS[n][1:]) for n in names if n in TOOLS]


def call(name, args, ref, allowed):
    """Runs one tool for the student who sent this email. Errors go back to the agent as data."""
    if name not in allowed or name not in TOOLS:
        return {"error": f"The tool {name} is not available for this task."}
    who = _one("select sid from requests where ref=?", ref)
    if not who:
        return {"error": "No student record is linked to this email."}
    fn, _, params = TOOLS[name]
    if any(not args.get(p) for p in params):
        return {"error": "Missing: " + ", ".join(p for p in params if not args.get(p))}
    return fn(who["sid"], **{p: args[p] for p in params}) or {"error": "No record found."}


def missed(ref, allowed, steps):
    """What the employee could see on screen but the agent never looked up."""
    used = {s["tool"] for s in steps}
    return {n: call(n, {}, ref, allowed) for n in allowed if n in TOOLS and n not in used and not TOOLS[n][2]}
