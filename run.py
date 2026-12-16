"""Start SkillSmith:  python run.py   then open http://127.0.0.1:8765"""
import json, pathlib, sys, threading, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from core import agent, data, engine
from core.llm import VAR, LLMError, config, stats

HERE = pathlib.Path(__file__).resolve().parent
W = engine.World(VAR / "state.db")
job = {"name": "", "message": "", "error": "", "running": False, "n": 0}
job_lock = threading.Lock()


def progress(m):
    job["message"] = m


def view():
    s, cfg = W.s, config()
    skills = {k: {**data.SKILLS[k], "live": v["live"], "versions": v["versions"], "md": [W.md(k, i) for i in range(len(v["versions"]))],
                  "tokens": agent.tokens(W.md(k))} for k, v in s["skills"].items()}
    runs = {}
    for r in s["runs"]:
        m = next(x for x in data.INBOX if x["id"] == r["mail"])
        runs[r["mail"]] = {**r, "reply": agent.restore(r["reply"], m)}
    return {"org": data.ORG, "key": bool(cfg["key"]), "models": [cfg["agent"], cfg["editor"]], "stats": stats, "job": dict(job), "employees": data.EMPLOYEES,
            "decisions": data.DECISIONS, "inbox": data.INBOX, "runs": runs, "skills": skills, "edits": s["edits"], "groups": engine.groups(W),
            "overrides": s["overrides"], "proposals": s["proposals"], "policies": s["policies"], "pending_policy": s["pending_policy"],
            "policy_update": data.POLICY_UPDATE, "broad_rule": data.BROAD_RULE, "cases": len(s["cases"]), "consensus": engine.CONSENSUS,
            "health": engine.health(W), "sim": s["sim"], "proof": s["proof"]}


def get_mail(b):
    return next(m for m in data.INBOX if m["id"] == b["mail"])


def do_draft(b):
    progress("The agent is reading the email")
    run = agent.handle(W, get_mail(b), b["emp"])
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
    m = get_mail(b)
    progress("Comparing the draft with what was sent")
    e = engine.capture(W, run, b["emp"], b["decision"], b["reply"], m["name"], m["sid"])
    run["sent"] = {"edit": e["id"], "emp": b["emp"]}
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


FAST = {"approve": lambda b: engine.approve(W, b["id"]), "decline": do_decline, "rollback": do_rollback, "relabel": do_relabel, "reset": lambda b: W.reset()}
SLOW = {"draft": do_draft, "send": do_send, "promote": do_promote, "retest": do_retest,
        "try_rule": lambda b: engine.propose(W, b["skill"], manual=b["text"].strip(), progress=progress),
        "tidy": lambda b: engine.propose(W, b["skill"], need=0, source="Tidy-up asked by the lead", progress=progress,
                                         evidence="The lead asked for a tidy-up. MERGE two rules that overlap or PRUNE one that is redundant, without changing behaviour. NOOP if the skill is already clean."),
        "policy": lambda b: engine.policy_change(W, b["dept"], b["text"], progress),
        "policy_confirm": lambda b: engine.policy_confirm(W, b["answers"], progress),
        "proof": lambda b: engine.proof(W, progress), "simulate": lambda b: engine.simulate(W, progress)}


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
            return self.out(200, (HERE / "web" / "index.html").read_bytes(), "text/html")
        if self.path == "/api/state":
            with engine.lock:
                return self.out(200, view())
        if self.path == "/api/job":
            return self.out(200, {**job, "note": stats["note"]})
        self.out(404, {"error": "not found"})

    def do_POST(self):
        name = self.path.removeprefix("/api/")
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.out(415, {"error": "JSON only"})
        b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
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
        if name not in FAST:
            return self.out(404, {"error": "not found"})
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
