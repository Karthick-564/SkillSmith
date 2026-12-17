"""Legal desk workspace: staged changes, personal changes and chat. Numbers L1 to L10 match docs/LEGAL_UI_PLAN.md."""
import json, pathlib, sys, unittest

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent)]
from core import desk, desk_data as data
from core.llm import LLMError

S2_NEW = data.ITEMS["S2"]["text"] + "\nSay who pays for insurance."


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.real, self.down, self.chat_out = desk.ask, False, None
        desk.ask = self.fake
        self.w = desk.Desk()

    def tearDown(self):
        desk.ask = self.real

    def fake(self, role, system, user, schema, sample=0):
        if self.down:
            raise LLMError("offline")
        if "intent" in schema["required"]:
            return self.chat_out
        if "skill" in schema["required"]:
            return {"skill": "S2" if "eview" in user.split("<task>")[1] else "S1", "why": "It fits."}
        return {"title": "Summary for [CLIENT]", "gaps": [], "_model": "fake", "paragraphs": [{"text": "The rent is Rs 60,000.", "sources": ["F2", "S2", "P5"]}]}

    def lease(self, who="ira"):
        t = desk.start(self.w, who, data.EXAMPLES[1])
        return desk.supply(self.w, who, t["id"], {"side": "The tenant", "rent": "Rs 60,000"})

    def snapshot(self):
        return json.dumps([self.w.s["items"], self.w.s["pending"], self.w.s["tasks"]], sort_keys=True)

    def code(self, name, who, **b):
        return desk.act(self.w, name, {"who": who, **b})[0]

    # ---------- stage 2: a change is shown first and applied only when confirmed ----------
    def test_L1_a_team_change_waits_for_the_lead(self):
        st = desk.stage(self.w, "ira", "S2", S2_NEW)
        self.assertEqual((st["status"], st["allowed"]), ("staged", ["team"]))
        self.assertIn(["add", "\nSay who pays for insurance."], st["diff"])
        self.assertEqual(self.w.s["items"]["S2"]["v"], 1)
        desk.confirm(self.w, "ira", st["id"], "team")
        p = self.w.s["pending"][-1]
        self.assertEqual((p["status"], p["item"], self.w.s["items"]["S2"]["v"]), ("waiting", "S2", 1))
        self.assertEqual(desk.view(self.w, "ira")["staged"][0]["result"], p["id"])  # the person can follow its status
        desk.decide(self.w, "nandini", p["id"], True)
        self.assertEqual((self.w.s["items"]["S2"]["v"], self.w.s["items"]["S2"]["text"]), (2, S2_NEW))

    def test_L2_preparing_a_change_changes_nothing(self):
        before = self.snapshot()
        desk.stage(self.w, "ira", "S2", S2_NEW, "Our client is: Tenant or landlord?\nMonthly rent: What is the monthly rent?\nInsurance: Who pays for insurance?")
        desk.stage(self.w, "nandini", "P5", "A lease review covers rent, insurance and repairs.")
        self.assertEqual(self.snapshot(), before)
        st = desk.view(self.w, "ira")["staged"][0]
        self.assertIn("Insurance", " ".join(st["effect"]["team"]))  # "Needed from you" will ask one more thing
        x = desk.stage(self.w, "ira", "S2", S2_NEW)
        desk.discard(self.w, "ira", x["id"])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.code("confirm", "ira", id=x["id"], **{"as": "team"}), 400)

    def test_L2b_a_change_that_reveals_a_client_is_blocked(self):
        st = desk.stage(self.w, "ira", "S2", S2_NEW + " Like for Corner Cafe.")
        self.assertEqual(st["allowed"], [])
        self.assertFalse(st["checks"][0]["ok"])
        self.assertEqual(self.code("confirm", "ira", id=st["id"], **{"as": "team"}), 400)
        self.assertEqual(self.w.s["pending"], [])

    def test_L4_lead_actions_give_403_to_others(self):
        desk.change_policy(self.w, "nandini", "P5", "A lease review covers rent and insurance.")
        st = desk.stage(self.w, "ira", "P5", "Ira's own policy text.")
        self.assertEqual(st["allowed"], [])
        p = desk.contribute(self.w, "ira", {"kind": "note", "title": "A note", "text": "Check the dates twice."})
        self.assertEqual(self.code("decide", "ira", id=p["id"], yes=True), 403)
        self.assertEqual(self.code("change_policy", "ira", id="P5", text="x"), 403)
        self.assertEqual(self.code("still_correct", "ira", id="S2"), 403)
        self.assertEqual(self.code("reset", "ira"), 403)
        self.assertEqual(self.code("confirm", "ira", id=st["id"], **{"as": "policy"}), 403)
        self.assertEqual(self.code("decide", "grace", id=p["id"], yes=True), 404)  # another team's lead does not see it
        self.assertEqual(self.w.s["items"]["P5"]["v"], 2)

    def test_L4b_the_lead_saves_a_policy_and_its_dependents_are_flagged(self):
        t = desk.draft(self.w, "ira", self.lease()["id"])
        st = desk.stage(self.w, "nandini", "P5", "A lease review covers rent, insurance and repairs.")
        self.assertIn("S2", " ".join(st["effect"]["policy"]))
        self.assertIn("1 that you cannot open", " ".join(st["effect"]["policy"]))  # Ira's draft
        self.assertEqual(self.code("confirm", "nandini", id=st["id"], **{"as": "policy"}), 200)
        self.assertEqual(self.w.s["items"]["P5"]["v"], 2)
        self.assertEqual(desk.outdated(self.w, self.w.s["items"]["S2"]), ["P5"])
        self.assertEqual(desk.outdated(self.w, t), ["P5"])

    def test_L4c_only_the_owner_can_confirm(self):
        st = desk.stage(self.w, "ira", "S2", S2_NEW)
        self.assertEqual(self.code("confirm", "joseph", id=st["id"], **{"as": "team"}), 404)
        self.assertEqual(self.code("preview", "farid", id="S2", text=S2_NEW), 404)  # cannot read another team's skill
        self.assertEqual(self.code("preview", "ira", id="D1", text="x"), 400)  # documents are not changed here


if __name__ == "__main__":
    unittest.main()
