"""Run from the skillsmith folder:  python -m unittest discover tests"""
import json, pathlib, sys, tempfile, threading, unittest, unittest.mock, urllib.error, urllib.request

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent)]
import fake_model
from core import agent, campus, context, data, engine, llm, search

SK = "exam-cell-revaluation"


class Core(unittest.TestCase):
    def setUp(self):
        self.real = agent.ask, engine.ask, agent.chat, llm.embed
        agent.ask = engine.ask = fake_model.ask
        agent.chat, llm.embed = fake_model.chat, lambda texts, model="": None  # no embeddings: keyword search
        self.w = engine.World()

    def tearDown(self):
        agent.ask, engine.ask, agent.chat, llm.embed = self.real

    def correct(self, mail_id, emp, why=""):
        m = next(x for x in data.INBOX if x["id"] == mail_id)
        run = agent.handle(self.w, m, emp)
        d, reply = data.usual_fix(m["dept"], m["record"], m["text"])
        return run, engine.capture(self.w, run, emp, d, agent.restore(reply, m), m["name"], m["sid"], why)

    def learn(self):
        for mid, emp in (("m1", "priya"), ("m2", "arun"), ("m3", "meena")):
            self.correct(mid, emp)
        return engine.propose(self.w, SK, group=engine.groups(self.w)[0])

    def test_scrub(self):
        t = agent.scrub("I am Rohit Menon, TU1234, call 98450 11223 or a.b@c.in about 12 days", "Rohit Menon", "TU1234")
        for leak in ("Rohit", "Menon", "TU1234", "98450", "a.b@"):
            self.assertNotIn(leak, t)
        self.assertIn("12 days", t)

    def test_full_loop(self):
        run, e = self.correct("m1", "priya")
        self.assertEqual((run["decision"], e["decision"]), ("deny", "escalate"))
        self.assertNotIn("Asha", str(self.w.s["edits"]))
        self.assertEqual(len(self.w.s["overrides"]["priya"]), 1)
        self.assertEqual(self.w.live(SK)["rules"], [])  # one person does not change the team skill
        self.correct("m2", "arun"); self.correct("m3", "meena")
        g = engine.groups(self.w)[0]
        self.assertEqual(len(g["emps"]), 3)
        p = engine.propose(self.w, SK, group=g)
        self.assertEqual(p["status"], "waiting", p["verdict"])
        self.assertEqual(self.w.live(SK)["v"], 0)  # nothing is live before the lead approves
        engine.approve(self.w, p["id"])
        self.assertEqual(self.w.live(SK)["v"], 1)
        self.assertEqual(self.w.s["overrides"]["priya"], [])
        m4 = next(x for x in data.INBOX if x["id"] == "m4")
        self.assertEqual(agent.handle(self.w, m4, "sam")["decision"], "escalate")

    def test_broad_rule_is_rejected_though_total_rises(self):
        p = engine.propose(self.w, SK, manual=data.BROAD_RULE)
        self.assertEqual(p["status"], "rejected")
        self.assertTrue(p["result"]["broken"])
        self.assertGreater(p["result"]["new"], p["result"]["old"])

    def test_right_decision_for_the_wrong_reason_fails(self):
        case = {"expect": "ask_info", "must_say": "script"}
        self.assertFalse(engine.grade(case, {"decision": "ask_info", "reply": "Which paper is it?", "steps": []}))
        self.assertTrue(engine.grade(case, {"decision": "ask_info", "reply": "Please get your answer script first.", "steps": []}))
        looked = {**case, "must_call": "get_script_status"}
        self.assertFalse(engine.grade(looked, {"decision": "ask_info", "reply": "Get your script.", "steps": []}))  # a guess is not enough

    def test_same_skill_never_passes(self):
        self.assertFalse(engine.validate(self.w, SK, [], self.w.s["cases"])["ok"])

    def test_stale_proposal_is_blocked(self):
        p = self.learn()
        self.w.s["skills"][SK]["versions"].append({**self.w.live(SK), "v": 1})
        self.w.s["skills"][SK]["live"] = 1
        with self.assertRaises(ValueError):
            engine.approve(self.w, p["id"])

    def test_policy_change_updates_the_rule(self):
        engine.approve(self.w, self.learn()["id"])
        engine.policy_change(self.w, "exam-cell", data.POLICY_UPDATE)
        pend = self.w.s["pending_policy"]
        self.assertEqual(pend["flagged"], ["R1"])
        p = engine.policy_confirm(self.w, {u["case_id"]: u["decision"] for u in pend["updates"]})
        self.assertEqual((p["edit"]["op"], p["status"]), ("UPDATE", "waiting"), p["verdict"])

    def test_policy_no_change_is_tested_not_assumed(self):
        engine.approve(self.w, self.learn()["id"])
        self.w.s["skills"][SK]["versions"][-1]["rules"][0]["text"] = "If the request is late with a medical certificate, choose escalate, but approve when within E1."
        engine.policy_change(self.w, "exam-cell", data.POLICY_UPDATE)
        p = engine.policy_confirm(self.w, {u["case_id"]: u["decision"] for u in self.w.s["pending_policy"]["updates"]})
        self.assertEqual(p["status"], "no change")

    def test_edits(self):
        r = data.HANDWRITTEN
        self.assertEqual([x["id"] for x in engine.apply_edit(r, {"op": "MERGE", "rule_id": "R1", "merge_with": "R3", "text": "If x"})], ["R1", "R2", "R4"])
        self.assertEqual(len(engine.apply_edit(r, {"op": "PRUNE", "rule_id": "R2"})), 3)
        self.assertTrue(engine.lint(r, {"op": "UPDATE", "rule_id": "R9", "text": "If x"}))

    def submit(self, **kw):
        return {"reason": "", "rules_used": [], "precedents_used": [], "policy_refs": ["E1"], "decision": "approve", "reply": "Dear [STUDENT], yes.", **kw}

    def test_self_check(self):
        seen = [{"tool": "get_result", "args": {}, "result": {"mark": 50}}]
        self.assertEqual(agent.verify(self.submit(), {"E1"}, seen, "get_result"), [])
        self.assertIn("get_result", agent.verify(self.submit(), {"E1"}, [], "get_result")[0])  # no decision without the record
        self.assertTrue(agent.verify(self.submit(decision="ask_info"), {"E1"}, [], "get_result"))  # nor a question about it
        self.assertEqual(agent.verify(self.submit(decision="escalate"), {"E1"}, [], "get_result"), [])
        self.assertEqual(len(agent.verify(self.submit(policy_refs=["E99"], reply="We guarantee a pass"), {"E1"}, seen, "get_result")), 2)
        self.assertIn("escalate", agent.verify(self.submit(), {"E1"}, seen, "get_result", covered=False)[0])  # the policy does not cover it
        self.assertIn("missing", agent.verify({"decision": "approve"}, {"E1"}, seen, "get_result")[0])

    def test_each_precedent_must_be_judged(self):
        seen = [{"tool": "get_result", "args": {}, "result": {"mark": 50}}]

        def check(**kw):
            return agent.verify(self.submit(**kw), {"E1"}, seen, "get_result", past=["T1"])
        fits = [{"id": "T1", "condition_in_this_case": "", "fits": True}]
        self.assertIn("precedent_check", check()[0])
        self.assertIn("T1", check(precedent_check=fits)[0])  # it fits, so it must be followed
        self.assertEqual(check(precedent_check=fits, precedents_used=["T1"]), [])
        self.assertIs(agent.submit_tool([]), agent.SUBMIT)

    # ---------- tools ----------
    def loop(self, *turns):
        """Runs the real loop with a scripted model."""
        it = iter(turns)
        sent = []

        def chat(messages, tools, sample=0):
            sent.append(json.loads(json.dumps(messages)))
            return {"role": "assistant", "content": "", "tool_calls": [{"id": str(i), "function": {"name": n, "arguments": a if isinstance(a, str) else json.dumps(a)}} for i, (n, a) in enumerate(next(it))]}, 5
        agent.chat = chat
        return agent.decide(self.w, SK, [], "Please revalue my paper.", "m9"), sent

    def test_tools_read_the_database(self):
        out, sent = self.loop([("get_payment_status", {})], [("get_result", {})], [("submit_reply", self.submit())])
        self.assertEqual([s["tool"] for s in out["steps"]], ["get_payment_status", "get_result"])
        self.assertEqual(out["steps"][0]["result"], {"revaluation_fee_paid": False})
        self.assertIn('"revaluation_fee_paid": false', sent[1][-1]["content"])  # the result went back to the model
        self.assertNotIn("revaluation_fee_paid", sent[0][1]["content"])  # and was not given away at the start
        self.assertEqual((out["turns"], out["tokens"]), (3, 15))

    def test_bad_tool_calls_are_data_not_crashes(self):
        out, _ = self.loop([("get_room", {}), ("drop_tables", {}), ("get_result", "not json")], [("submit_reply", self.submit())])
        self.assertEqual(["error" in s["result"] for s in out["steps"]], [True, True, False])

    def test_submit_must_wait_for_lookups(self):
        out, sent = self.loop([("get_result", {}), ("submit_reply", self.submit())], [("submit_reply", self.submit(decision="deny"))])
        self.assertEqual(out["decision"], "deny")

    def test_failed_check_is_retried_then_a_person_decides(self):
        out, _ = self.loop([("submit_reply", self.submit())], [("get_result", {})], [("submit_reply", self.submit())])
        self.assertEqual((out["decision"], out["checks"]["retries"]), ("approve", 1))
        out, _ = self.loop(*[[("submit_reply", self.submit())]] * 3)
        self.assertEqual(out["decision"], "escalate")
        out, _ = self.loop(*[[("get_result", {})]] * agent.MAX_TURNS)
        self.assertEqual(out["decision"], "escalate")

    def test_agent_cannot_choose_the_student(self):
        for _, _, params in campus.TOOLS.values():
            self.assertFalse({"sid", "student", "student_id"} & set(params))
        self.assertIn("error", campus.call("get_result", {}, "nobody", ["get_result"]))

    def test_a_procedure_is_learned(self):
        """Check the payment first: a fact the agent never looked up becomes a step in the skill."""
        run, e = self.correct("m9", "priya")
        self.assertEqual(run["decision"], "approve")
        self.assertEqual(e["missed"]["get_payment_status"], {"revaluation_fee_paid": False})
        for emp in ("arun", "meena"):
            self.correct("m9", emp)
        p = engine.propose(self.w, SK, group=engine.groups(self.w)[0])
        self.assertEqual(p["status"], "waiting", p["verdict"])
        engine.approve(self.w, p["id"])
        out = agent.handle(self.w, next(m for m in data.INBOX if m["id"] == "m9"), "sam")
        self.assertIn("get_payment_status", [s["tool"] for s in out["steps"]])
        self.assertEqual(out["decision"], "ask_info")

    def test_rule_with_an_unknown_tool_is_refused(self):
        bad = engine.lint([], {"op": "CREATE", "text": "If unpaid, first call get_bank_balance."}, data.SKILLS[SK]["tools"])
        self.assertIn("get_bank_balance", bad[0])

    # ---------- context and precedents ----------
    def endorse_portal(self):
        _, e = self.correct("m10", "priya", "exception")
        engine.endorse(self.w, "T1", "leena", "Applies only when the university portal was down on the last date.")
        return e

    def test_rule_clauses_are_always_in_the_context(self):
        for c in data.CASES:  # a missing cited clause used to fail good rules
            b = context.assemble(self.w, SK, c["text"], data.HANDWRITTEN, self.w.s["policies"])
            have = {i["id"] for i in b["items"] if i["kind"] == "policy" and i["included"]}
            self.assertLessEqual({"E1", "E2", "E6", "E7"}, have)
            self.assertTrue(all(i["why"] for i in b["items"]))

    def test_exception_waits_for_the_lead_and_is_then_reused(self):
        e = self.endorse_portal()
        self.assertEqual(e["kind"], "exception")
        self.assertEqual((engine.groups(self.w), self.w.s["overrides"]), ([], {}))  # not a rule, not a habit
        m11 = next(m for m in data.INBOX if m["id"] == "m11")
        run = agent.handle(self.w, m11, "arun")
        self.assertEqual((run["decision"], run["precedents_used"]), ("approve", ["T1"]))
        self.w.s["traces"][0]["endorsed"] = False
        self.assertEqual(agent.handle(self.w, m11, "arun")["decision"], "deny")

    def test_endorsing_needs_a_condition(self):
        self.correct("m10", "priya", "exception")
        with self.assertRaises(ValueError):
            engine.endorse(self.w, "T1", "leena", " ")
        self.assertNotIn("Omkar", str(self.w.s["traces"]))

    def test_policy_change_makes_precedents_stale(self):
        self.endorse_portal()
        engine.policy_change(self.w, "exam-cell", data.POLICY_UPDATE)
        self.assertTrue(self.w.s["traces"][0]["stale"])
        b = context.assemble(self.w, SK, data.INBOX[10]["text"], [], self.w.s["policies"], "arun")
        self.assertEqual([i["why"] for i in b["items"] if i["kind"] == "precedent"], ["out of date after a policy change"])
        self.assertIn("within 10 days", self.w.s["policy_history"][0]["text"])
        engine.endorse(self.w, "T1", "leena", "the university portal was down on the last date")
        self.assertFalse(self.w.s["traces"][0]["stale"])

    def test_no_leaks_between_people_or_teams(self):
        self.correct("m1", "priya")
        self.w.s["traces"].append({**self.w.s["traces"][0], "id": "T77", "department": "hostel-office", "task": SK, "exception": True, "endorsed": True, "applies_when": "SECRET-HOSTEL"})
        self.w.s["overrides"]["tara"] = [{"key": "k", "skill": SK, "text": "SECRET-TARA", "kind": "rule"}]
        for who in (None, "arun", "leena"):
            b = context.assemble(self.w, SK, data.INBOX[0]["text"], [], self.w.s["policies"], who)
            self.assertFalse([i for i in b["items"] if i["owner"] not in ("", "exam-cell", who)])
            self.assertNotIn("SECRET", json.dumps([b, context.sections(b, "Exam Cell", "x")]))
            self.assertEqual(b["blocked"]["override"], 2)
        self.assertTrue([i for i in context.assemble(self.w, SK, "x", [], self.w.s["policies"], "priya")["items"] if i["kind"] == "override"])

    def test_validation_ignores_precedents(self):
        self.endorse_portal()
        seen = []
        real = context.assemble
        context.assemble = lambda *a, **k: seen.append(real(*a, **k)) or seen[-1]
        try:
            engine.validate(self.w, SK, [], self.w.s["cases"][:3])
        finally:
            context.assemble = real
        self.assertTrue(seen)
        self.assertFalse([i for b in seen for i in b["items"] if i["kind"] in ("precedent", "override")])

    def test_exception_test_runs(self):
        engine.exception_test(self.w)
        x = self.w.s["exceptions"]
        self.assertEqual([len(c["right"]) for c in x["conditions"]], [len(data.EXC_CASES)] * 3)
        self.assertEqual(self.w.s["traces"], [])

    def test_old_state_is_migrated_not_wiped(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "s.db"
            a = engine.World(path)
            a.s["edits"] = [{"id": "ed1", "skill": SK, "key": "", "kind": "no_change", "cost": 0, "version": 0}]
            a.s["cases"] = [{k: v for k, v in c.items() if k != "must_call"} for c in a.s["cases"][:5]] + [
                {"id": "from_ed1", "dept": "exam-cell", "text": "Old case", "record": data.rec(3, 50), "expect": "approve", "source": "made from an employee's edit"}]
            for k in ("traces", "policy_history", "exceptions"):
                del a.s[k]
            a.save()
            b, c = engine.World(path), None
            c = engine.World(path)  # a second run changes nothing
            self.assertEqual(len(b.s["edits"]), 1)
            self.assertEqual(b.s["cases"], c.s["cases"])
            self.assertEqual(len(b.s["cases"]), len(data.CASES) + 1)
            self.assertEqual(campus.call("get_result", {}, "from_ed1", ["get_result"])["mark"], 50)

    def test_retry_sees_why_the_first_edit_failed(self):
        asked = []

        def editor(role, system, user, schema, sample=0):
            if "op" in schema["required"]:
                asked.append(user)
                return {"op": "CREATE", "rule_id": "", "merge_with": "", "policy_refs": [], "reason": "", "text": data.BROAD_RULE if len(asked) == 1 else data.HANDWRITTEN[0]["text"]}
            return fake_model.ask(role, system, user, schema, sample)
        engine.ask = editor
        p = self.learn()
        self.assertEqual([x["status"] for x in self.w.s["proposals"]], ["rejected", "waiting"])
        self.assertEqual(p["status"], "waiting")
        self.assertIn("the right answer is deny", asked[1])

    def test_simulation_and_proof(self):
        engine.simulate(self.w); engine.proof(self.w)
        pts = self.w.s["sim"]["points"]
        self.assertEqual(len(pts), 24)
        self.assertLess(sum(p["learned"] for p in pts), sum(p["control"] for p in pts))
        self.assertEqual(self.w.s["edits"], [])  # the simulation does not touch the live state

    def test_state_survives_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "s.db"
            a = engine.World(path); a.s["policy_rev"] = 5; a.save()
            self.assertEqual(engine.World(path).s["policy_rev"], 5)
            self.assertTrue((pathlib.Path(d) / "skills" / SK / "SKILL.md").exists())

    def test_no_test_email_is_reused(self):
        sets = [{c["text"] for c in x} for x in (data.CASES, data.SEALED, data.weeks(), data.INBOX)]
        for i, a in enumerate(sets):
            for b in sets[i + 1:]:
                self.assertFalse(a & b)


class Permissions(unittest.TestCase):
    """Checks the real HTTP server."""
    @classmethod
    def setUpClass(cls):
        with unittest.mock.patch.object(engine.World, "save"):  # do not touch the real state
            import run
        cls.app, cls.kept = run, run.W
        run.W = engine.World()
        run.W.s["traces"] = [{"id": "T1", "department": "exam-cell", "exception": True, "reason": "", "endorsed": False}]
        run.W.s["overrides"] = {"arun": [{"key": "k", "skill": SK, "text": "private", "kind": "style"}]}
        cls.srv = run.ThreadingHTTPServer(("127.0.0.1", 0), run.Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); cls.app.W = cls.kept

    def go(self, path, body=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_port}/api/{path}", json.dumps(body).encode() if body else None, {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as ex:
            return ex.code, json.load(ex)

    def test_403(self):
        good = {"id": "T1", "applies_when": "the portal was down all day"}
        for who, name, body in (("priya", "endorse", good), ("harish", "endorse", good), ("tara", "draft", {"mail": "m1"}), ("priya", "rollback", {"skill": SK, "v": 0}),
                                ("priya", "policy", {"dept": "exam-cell", "text": "E1: x"}), ("harish", "try_rule", {"skill": SK, "text": "If x"}), ("priya", "reset", {}), ("nobody", "reset", {})):
            self.assertEqual(self.go(name, {**body, "who": who})[0], 403, (who, name))
        self.assertEqual(self.go("endorse", {**good, "who": "leena"})[0], 200)

    def test_state_is_filtered(self):
        self.assertNotIn("private", json.dumps(self.go("state?who=priya")[1]["overrides"]))
        self.assertIn("private", json.dumps(self.go("state?who=arun")[1]["overrides"]))
        self.assertEqual({m["dept"] for m in self.go("state?who=tara")[1]["inbox"]}, {"hostel-office"})
        self.assertEqual(self.go("state?who=tara")[1]["traces"], [])


if __name__ == "__main__":
    unittest.main()
