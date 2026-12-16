"""Run from the skillsmith folder:  python -m unittest discover tests"""
import pathlib, sys, tempfile, unittest

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent)]
import fake_model
from core import agent, data, engine

SK = "exam-cell-revaluation"


class Core(unittest.TestCase):
    def setUp(self):
        self.real = agent.ask, engine.ask
        agent.ask = engine.ask = fake_model.ask
        self.w = engine.World()

    def tearDown(self):
        agent.ask, engine.ask = self.real

    def correct(self, mail_id, emp):
        m = next(x for x in data.INBOX if x["id"] == mail_id)
        run = agent.handle(self.w, m, emp)
        d, reply = data.usual_fix(m["dept"], m["record"], m["text"])
        return run, engine.capture(self.w, run, emp, d, agent.restore(reply, m), m["name"], m["sid"])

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

    def test_edits(self):
        r = data.HANDWRITTEN
        self.assertEqual([x["id"] for x in engine.apply_edit(r, {"op": "MERGE", "rule_id": "R1", "merge_with": "R3", "text": "If x"})], ["R1", "R2"])
        self.assertEqual(len(engine.apply_edit(r, {"op": "PRUNE", "rule_id": "R2"})), 2)
        self.assertTrue(engine.lint(r, {"op": "UPDATE", "rule_id": "R9", "text": "If x"}))

    def test_self_check_escalates(self):
        self.assertTrue(agent.verify({"decision": "approve", "policy_refs": ["E99"], "reply": "We guarantee a pass"}, {"E1": ""}))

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


if __name__ == "__main__":
    unittest.main()
