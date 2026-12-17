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
        self.assertEqual((st["status"], st["allowed"]), ("staged", ["mine", "team"]))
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

    # ---------- stage 3: personal changes ----------
    def keep(self, who="ira", text=S2_NEW):
        st = desk.stage(self.w, who, "S2", text)
        self.assertEqual(st["allowed"], ["mine", "team"])
        return self.w.s["items"][desk.confirm(self.w, who, st["id"], "mine")["result"]]

    def test_L3_a_personal_change_reaches_only_its_owner(self):
        t = self.lease()
        before = desk.material(self.w, t)
        o = self.keep()
        self.assertEqual((o["id"][0], o["scope"], o["of"], self.w.s["items"]["S2"]["v"], self.w.s["pending"]), ("O", "personal", "S2", 1, []))
        t = desk.my_task(self.w, "ira", t["id"])  # "What will be used" shows it at once
        self.assertIn(o["id"], [f["id"] for f in t["found"]])
        self.assertIn("Say who pays for insurance.", desk.material(self.w, t))
        j = desk.start(self.w, "joseph", data.EXAMPLES[1])
        self.assertNotIn(o["id"], [f["id"] for f in j["found"]])
        self.assertNotIn(o["id"], desk.view(self.w, "nandini")["items"])  # not even the lead
        self.assertEqual(self.code("undo_mine", "joseph", id=o["id"]), 404)
        desk.undo_mine(self.w, "ira", o["id"])
        self.assertEqual(desk.material(self.w, desk.my_task(self.w, "ira", t["id"])), before)
        self.assertEqual(desk.view(self.w, "ira")["staged"][0]["status"], "undone")

    def test_L3b_a_second_change_updates_it_and_undo_goes_back_one_step(self):
        o = self.keep()
        o2 = self.keep(text=S2_NEW + "\nKeep it under one page.")
        self.assertEqual((o2["id"], o2["v"]), (o["id"], 2))
        desk.undo_mine(self.w, "ira", o["id"])
        self.assertEqual((self.w.s["items"][o["id"]]["v"], self.w.s["items"][o["id"]]["text"]), (1, S2_NEW))

    def test_L3c_changing_what_must_be_known_needs_the_lead(self):
        st = desk.stage(self.w, "ira", "S2", S2_NEW, "Our client is: Tenant or landlord?")
        self.assertEqual(st["allowed"], ["team"])
        self.assertEqual(self.code("confirm", "ira", id=st["id"], **{"as": "mine"}), 400)

    def test_L3d_the_team_skill_moving_on_is_shown(self):
        o = self.keep()
        p = desk.contribute(self.w, "joseph", {"item": "S2", "title": "Lease review summary", "description": "Review a lease.", "text": "New team steps.", "inputs": "Our client is: Who?"})
        desk.decide(self.w, "nandini", p["id"], True)
        self.assertTrue(desk.view(self.w, "ira")["items"][o["id"]]["behind"])

    def test_L5_search_finds_every_type_and_only_what_is_allowed(self):
        o = self.keep()
        t = desk.draft(self.w, "ira", self.lease()["id"])
        for i, q in [("P5", "lease review points"), ("S2", "lease review summary"), ("N1", "tone rent paid"), ("D3", "Bluebird draft lease"), (o["id"], "insurance"), (t["id"], "main risks")]:
            self.assertIn(i, desk.find(self.w, "ira", q), q)
        self.assertNotIn(o["id"], desk.find(self.w, "joseph", "insurance"))
        self.assertNotIn("D3", desk.find(self.w, "joseph", "Bluebird draft lease"))
        self.assertNotIn("S4", desk.find(self.w, "ira", "final warning letter"))

    def test_L7_migration_adds_the_new_parts_and_keeps_old_work(self):
        old = desk.fresh()
        del old["staged"]
        old["tasks"].append({"id": "T9", "owner": "ira"})
        m = desk.migrate(desk.migrate(old))
        self.assertEqual((m["staged"], m["tasks"]), ([], [{"id": "T9", "owner": "ira"}]))

    # ---------- stage 4: chat ----------
    def test_L1b_a_chat_request_becomes_a_proposal_and_changes_nothing(self):
        self.chat_out = {"intent": "change", "item": "S2", "new_text": S2_NEW, "reply": "Added a step about insurance."}
        before = self.snapshot()
        m = desk.chat(self.w, "ira", "Add that the summary must say who pays for insurance")
        self.assertEqual(self.snapshot(), before)
        st = desk.view(self.w, "ira")["staged"][0]
        self.assertEqual((m["staged"], st["source"], st["status"], st["text"]), (st["id"], "chat", "staged", S2_NEW))
        desk.confirm(self.w, "ira", st["id"], "team")
        self.assertEqual((self.w.s["pending"][-1]["status"], self.w.s["items"]["S2"]["v"]), ("waiting", 1))

    def test_L4d_a_chat_policy_change_by_a_lawyer_cannot_be_saved(self):
        self.chat_out = {"intent": "change", "item": "P5", "new_text": "A lease review covers rent only.", "reply": "Changed."}
        m = desk.chat(self.w, "ira", "Make the review policy only about rent")
        st = desk.view(self.w, "ira")["staged"][0]
        self.assertEqual(st["allowed"], [])
        self.assertEqual(self.code("confirm", "ira", id=m["staged"], **{"as": "policy"}), 403)
        self.assertEqual(self.w.s["items"]["P5"]["v"], 1)

    def test_L8_without_the_ai_commands_work_and_free_text_changes_nothing(self):
        t = desk.draft(self.w, "ira", self.lease()["id"])
        self.down = True
        before = self.snapshot()
        self.assertIn("cannot be reached", desk.chat(self.w, "ira", "Add a step about insurance")["text"])
        self.assertEqual(self.snapshot(), before)
        self.assertIn("P5", desk.chat(self.w, "ira", "/find lease review points")["chips"])
        w = desk.chat(self.w, "ira", "/why P5", t["id"])["text"]
        self.assertIn("This skill must follow it", w)
        self.assertIn("paragraph 1", w)
        self.assertIn("own report", w)
        self.assertIn("not supplied", desk.chat(self.w, "ira", "/why S1", t["id"])["text"])
        self.assertEqual(desk.chat(self.w, "ira", "/change S2")["edit"], "S2")
        self.assertIn("not found", desk.chat(self.w, "ira", "/open S4")["text"])  # another team's skill
        self.assertIn("Commands", desk.chat(self.w, "ira", "/nonsense")["text"])

    def test_L9_only_real_items_this_person_may_open_become_links(self):
        self.chat_out = {"intent": "question", "item": "none", "new_text": "", "reply": "Use S2 with P5. See also S4 and S99."}
        m = desk.chat(self.w, "ira", "Which skill is for leases?")
        self.assertEqual(m["chips"], ["S2", "P5"])
        self.assertIn("named S4, S99", m["text"])
        self.assertEqual(m["kind"], "ai")

    def test_L9b_client_names_are_hidden_from_the_chat_model(self):
        sent = []
        real = self.fake

        def spy(role, system, user, schema, sample=0):
            sent.append(user)
            return real(role, system, user, schema)
        desk.ask = spy
        self.chat_out = {"intent": "unclear", "item": "none", "new_text": "", "reply": "Which item?"}
        desk.chat(self.w, "ira", "Make S1 better for Corner Cafe")
        self.assertNotIn("Corner Cafe", sent[0])
        self.assertNotIn("Bluebird", sent[0])  # no client documents in the chat prompt

    def test_LP_recorded_chat_prompts_are_unchanged(self):
        """The demo's chat answers are saved in var/answers.db under these prompts. Change a prompt and the offline demo loses them."""
        import hashlib
        got = []

        def capture(role, system, user, schema, sample=0):
            got.append(hashlib.sha256(json.dumps([role, system, user, schema]).encode()).hexdigest()[:16])
            return {"intent": "unclear", "item": "none", "new_text": "", "reply": "x"}
        desk.ask = capture
        for m in ["Add that the summary must say who pays for insurance", "Which skill do I use to review a lease?", "Change the lease review policy so it also covers insurance"]:
            desk.chat(desk.Desk(), "ira", m)
        self.assertEqual(got, ["255a6bc52cd204e9", "812ef56ce0aeffe5", "ca433cb6c2fac7be"])


if __name__ == "__main__":
    unittest.main()
