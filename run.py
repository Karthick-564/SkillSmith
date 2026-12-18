"""Start SkillSmith:  python run.py   then open http://127.0.0.1:8765"""
import json, pathlib, sys, threading, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit
from core import agent, data, desk, engine, work as cases
from core.llm import VAR, LLMError, config, stats

HERE = pathlib.Path(__file__).resolve().parent
W = engine.World(VAR / "state.db")
DESK = desk.Desk(VAR / "legal.db")  # the legal desk keeps its own state
WORK = cases.Work(VAR / "work.db")  # cases of any kind of work, at /work
job = {"name": "", "message": "", "error": "", "running": False, "n": 0}
job_lock = threading.Lock()


def progress(m):
    job["message"] = m


def view(who):
    """What this person may see. Other teams' emails, edits and precedents, and other people's overrides, are left out here, not hidden in the page."""
    s, cfg, me = W.s, config(), data.PEOPLE[who]
    lead = me["role"] != "employee"

    def mine(dept):
        return me["role"] == "admin" or dept == me["dept"]
    skills = {k: {**data.SKILLS[k], "live": v["live"], "versions": v["versions"], "md": [W.md(k, i) for i in range(len(v["versions"]))]} for k, v in s["skills"].items()}
    inbox = {m["id"]: m for m in data.INBOX if mine(m["dept"])}
    runs = {r["mail"]: {**r, "reply": agent.restore(r["reply"], inbox[r["mail"]])} for r in s["runs"] if r["mail"] in inbox}
    of = {k: v["department"] for k, v in data.SKILLS.items()}
    pend = s["pending_policy"]
    return {"org": data.ORG, "key": bool(cfg["key"]), "models": [cfg["agent"], cfg["editor"]], "stats": stats, "job": dict(job), "people": data.PEOPLE, "me": who,
            "decisions": data.DECISIONS, "why": engine.WHY, "inbox": [{**m, "record": engine.facts(m["id"], next(k for k in of if of[k] == m["dept"]))} for m in inbox.values()],
            "runs": runs, "skills": skills, "edits": [e for e in s["edits"] if mine(of[e["skill"]])], "groups": [g for g in engine.groups(W) if mine(of[g["skill"]])],
            "overrides": {e: [x for x in o if e == who or (lead and mine(of[x["skill"]]))] for e, o in s["overrides"].items()},
            "proposals": [p for p in s["proposals"] if mine(of[p["skill"]])], "traces": [t for t in s["traces"] if mine(t["department"])],
            "policies": s["policies"], "policy_history": s["policy_history"], "pending_policy": pend if pend and mine(pend["dept"]) else None,
            "policy_update": data.POLICY_UPDATE, "broad_rule": data.BROAD_RULE, "cases": len(s["cases"]), "consensus": engine.CONSENSUS,
            "health": engine.health(W), "sim": s["sim"], "proof": s["proof"], "exceptions": s["exceptions"]}


# ---------- who may do what (checked here, on the server) ----------
TEAM = {"draft", "send", "fix"}                      # anyone in the email's department
ADMIN_OR_LEAD = {"reset", "proof", "simulate", "exceptions"}
# every other action changes what the team's agent does, so it needs that department's lead


def allow(name, b):
    me = data.PEOPLE.get(b.get("who"))
    if not me:
        raise PermissionError("Unknown person.")
    if me["role"] == "admin":
        return
    if name in ADMIN_OR_LEAD:
        if me["role"] != "lead":
            raise PermissionError("Only a lead or an admin can do this.")
        return
    skill = b.get("skill") or ("id" in b and name in ("approve", "decline", "retest") and engine.find(W, b["id"])["skill"])
    dept = (get_mail(b)["dept"] if name in TEAM else engine.trace(W, b["id"])["department"] if name in ("endorse", "reject_trace")
            else (W.s["pending_policy"] or {}).get("dept", me["dept"]) if name == "policy_confirm" else b["dept"] if name == "policy" else data.SKILLS[skill]["department"])
    if dept != me["dept"]:
        raise PermissionError(f"This belongs to the {data.OFFICES[dept]}.")
    if name not in TEAM and me["role"] != "lead":
        raise PermissionError("Only this department's lead can do this.")


def get_mail(b):
    return next(m for m in data.INBOX if m["id"] == b["mail"])


def do_draft(b):
    progress("The agent is reading the email")
    run = agent.handle(W, get_mail(b), b["who"])
    with engine.lock:
        W.s["runs"] = [r for r in W.s["runs"] if r["mail"] != b["mail"]] + [run]
        W.save()


def do_send(b):
    run = next(r for r in W.s["runs"] if r["mail"] == b["mail"])
    if run.get("sent"):
        raise ValueError("This reply was already sent.")
    if "skill" not in run:
        raise ValueError("The agent did not pick a skill for this email, so there is nothing to learn from.")
    if b["decision"] not in data.DECISIONS:
        raise ValueError("Unknown decision.")
    if b.get("why") and b["why"] not in engine.WHY:
        raise ValueError("Unknown reason.")
    m = get_mail(b)
    progress("Comparing the draft with what was sent")
    e = engine.capture(W, run, b["who"], b["decision"], b["reply"], m["name"], m["sid"], b.get("why", ""))
    run["sent"] = {"edit": e["id"], "emp": b["who"]}
    W.save()
    g = next((g for g in engine.groups(W) if e["key"] and g["key"] == e["key"] and g["skill"] == e["skill"]), None)
    tried = any(p["key"] == e["key"] and p["status"] in ("waiting", "rejected") for p in W.s["proposals"])
    if g and len(g["emps"]) >= engine.CONSENSUS and not tried:
        engine.propose(W, g["skill"], group=g, progress=progress)


def do_promote(b):
    g = next(g for g in engine.groups(W) if g["key"] == b["key"] and g["skill"] == b["skill"])
    engine.propose(W, g["skill"], group=g, progress=progress)


def do_relabel(b):
    """A person can join two situations that the model named differently."""
    with engine.lock:
        for e in W.s["edits"]:
            if e["skill"] == b["skill"] and e["key"] == b["key"]:
                e["key"] = b["into"]
        W.save()


def do_retest(b):
    engine.test(W, engine.find(W, b["id"]), progress)
    W.save()


def do_decline(b):
    p = engine.find(W, b["id"])
    if p["status"] != "waiting":
        raise ValueError("This proposal is not waiting for approval.")
    p.update(status="declined", verdict="Declined by the lead: " + (b.get("reason") or "no reason given"))
    W.save()


def do_rollback(b):
    k = W.s["skills"][b["skill"]]
    if not 0 <= int(b["v"]) < len(k["versions"]):
        raise ValueError("No such version.")
    k["live"] = int(b["v"])
    W.save()


FAST = {"approve": lambda b: engine.approve(W, b["id"], b["who"]), "decline": do_decline, "rollback": do_rollback, "relabel": do_relabel, "reset": lambda b: W.reset(),
        "endorse": lambda b: engine.endorse(W, b["id"], b["who"], b.get("applies_when", ""), b.get("reason", "")),
        "reject_trace": lambda b: engine.reject_trace(W, b["id"], b["who"], b.get("reason", ""))}
SLOW = {"draft": do_draft, "send": do_send, "promote": do_promote, "retest": do_retest,
        "try_rule": lambda b: engine.propose(W, b["skill"], manual=b["text"].strip(), progress=progress),
        "tidy": lambda b: engine.propose(W, b["skill"], need=0, source="Tidy-up asked by the lead", progress=progress,
                                         evidence="The lead asked for a tidy-up. MERGE two rules that overlap or PRUNE one that is redundant, without changing behaviour. NOOP if the skill is already clean."),
        "policy": lambda b: engine.policy_change(W, b["dept"], b["text"], progress),
        "policy_confirm": lambda b: engine.policy_confirm(W, b["answers"], progress),
        "proof": lambda b: engine.proof(W, progress), "simulate": lambda b: engine.simulate(W, progress),
        "exceptions": lambda b: engine.exception_test(W, progress)}


def work(name, b):
    try:
        SLOW[name](b)
    except (LLMError, ValueError, KeyError, StopIteration) as ex:
        job["error"] = str(ex) or "That item was not found."
    except Exception as ex:  # keep the demo alive, show what happened
        traceback.print_exc()
        job["error"] = f"{type(ex).__name__}: {ex}"
    finally:
        job["running"] = False


IMAGES = {p.name for p in (HERE / "web" / "img").glob("*.png")}  # only these files are served

LEGAL = ("app.css", "core.js", "ask.js", "tasks.js", "storage.js", "flows.js", "know.js", "fonts/schibsted.woff2", "fonts/stix.woff2", "fonts/stix-italic.woff2")  # only these files are served
PAGES = {"": ("work.html", "text/html"), **{n: ("work/" + n, "font/woff2" if n.endswith(".woff2") else "text/css" if n.endswith(".css") else "text/html" if n.endswith(".html") else "text/javascript")
                                           for n in ("work.css", "ui.js", "app.js", "steps.js", "doc.js", "library.js", "manage.js", "appr.js", "fonts/archivo.woff2", "fonts/stix.woff2", "fonts/stix-italic.woff2", "test.html", "test.js", "fixtures.json")}}


class Handler(BaseHTTPRequestHandler):
    def out(self, code, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            return self.out(200, (HERE / "web" / "landing.html").read_bytes(), "text/html")
        if self.path == "/app":
            return self.out(200, (HERE / "web" / "index.html").read_bytes(), "text/html")
        if self.path.startswith("/img/") and self.path[5:] in IMAGES:
            return self.out(200, (HERE / "web" / "img" / self.path[5:]).read_bytes(), "image/png")
        if self.path == "/legal":
            return self.out(200, (HERE / "web" / "legal.html").read_bytes(), "text/html")
        u = urlsplit(self.path)
        if u.path.removeprefix("/legal/") in LEGAL:
            f = u.path.removeprefix("/legal/")
            return self.out(200, (HERE / "web" / ("work/" if f.startswith("fonts/stix") else "legal/") / f).read_bytes(), "font/woff2" if f.endswith(".woff2") else "text/css" if f.endswith(".css") else "text/javascript")
        if u.path == "/work" or u.path.startswith("/work/"):
            f = PAGES.get(u.path[6:])
            return self.out(200, (HERE / "web" / f[0]).read_bytes(), f[1]) if f else self.out(404, {"error": "not found"})
        if u.path.startswith("/api/work/"):
            return self.out(*cases.get(WORK, u.path.removeprefix("/api/work/"), dict(parse_qsl(u.query))))
        if self.path.startswith("/api/legal/state"):
            who = self.path.partition("?who=")[2]
            return self.out(200, desk.view(DESK, who)) if who in desk.data.PEOPLE else self.out(403, {"error": "Unknown person."})
        if self.path.startswith("/api/state"):
            who = self.path.partition("?who=")[2] or "priya"
            if who not in data.PEOPLE:
                return self.out(403, {"error": "Unknown person."})
            with engine.lock:
                return self.out(200, view(who))
        if self.path == "/api/job":
            return self.out(200, {**job, "note": stats["note"]})
        self.out(404, {"error": "not found"})

    def do_POST(self):
        name = self.path.removeprefix("/api/")
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.out(415, {"error": "JSON only"})
        size = int(self.headers.get("Content-Length", 0))
        if size > 8_000_000:
            return self.out(413, {"error": "That is too large."})
        b = json.loads(self.rfile.read(size) or b"{}")
        if name == "work/act":
            return self.out(*cases.post(WORK, b if isinstance(b, dict) else {}))
        if name.startswith("legal/"):
            return self.out(*desk.act(DESK, name.removeprefix("legal/"), b))
        if name not in SLOW and name not in FAST and name != "fix":
            return self.out(404, {"error": "not found"})
        try:
            allow(name, b)
        except PermissionError as ex:
            return self.out(403, {"error": str(ex)})
        except (KeyError, StopIteration):
            return self.out(400, {"error": "That item was not found."})
        with job_lock:
            if job["running"]:
                return self.out(409, {"error": "Please wait for the current step to finish."})
            if name in SLOW:
                job.update(name=name, message="Starting", error="", running=True, n=job["n"] + 1)
                threading.Thread(target=work, args=(name, b), daemon=True).start()
                return self.out(202, {"ok": True})
        if name == "fix":  # what a simulated employee would send
            m = get_mail(b)
            f = data.usual_fix(m["dept"], m["record"], m["text"], "15 days" in W.s["policies"]["exam-cell"]["E1"])
            return self.out(200, {"decision": f[0], "reply": agent.restore(f[1], m)} if f else {"error": "Only Exam Cell corrections are prepared. Please type your own."})
        try:
            FAST[name](b)
            self.out(200, {"ok": True})
        except (ValueError, KeyError, StopIteration) as ex:
            self.out(400, {"error": str(ex) or "That item was not found."})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = 8765
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    c = config()
    print(f"SkillSmith is running at http://127.0.0.1:{port}\nAgent model: {c['agent']}   Editor model: {c['editor']}   API key: {'found' if c['key'] else 'MISSING (see README.md)'}\nPress Ctrl+C to stop.")
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://127.0.0.1:{port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
