"""Tasks on the legal desk: client file -> draft -> feedback -> send, with stages the person can change. A stand-in model, so no key is needed."""
import base64, io, json, pathlib, re, sys, tempfile, unittest, zipfile

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent)]
from core import assistant, desk, flow, storage
from core.llm import LLMError

FACTS = {"facts": [
    {"label": "Client", "value": "[CLIENT]", "line": 1},
    {"label": "Landlord", "value": "[LANDLORD]", "line": 2},
    {"label": "Term", "value": "Five years from 1 February 2027", "line": 3},
    {"label": "Rent", "value": "Rs 60,000 a month", "line": 3},
    {"label": "Deposit", "value": "3 months' rent", "line": 4},
    {"label": "Repairs", "value": "Tenant inside, landlord roof and outside walls", "line": 5},
    {"label": "Insurance", "value": "Did not talk about insurance", "line": 7},  # kept, but it is no answer
    {"label": "Rent", "value": "Rs 90,000 a month", "line": 3},  # not on that line: dropped
    {"label": "Guarantee", "value": "Maya guarantees", "line": 40}]}  # no such line: dropped
DRAFT = {"paragraphs": [
    {"title": "Parties", "text": "[CLIENT] rents [PREMISES] from [LANDLORD].", "sources": ["F1", "F2", "W1"]},
    {"title": "Rent", "text": "Rent is Rs 60,000 a month for five years from 1 February 2027.", "sources": ["F3", "F4"]},
    {"title": "Deposit", "text": "The deposit is 3 months' rent.", "sources": ["F5", "P7"]},
    {"title": "Insurance", "text": "Who insures the building is still to be confirmed with the client.", "sources": ["P8", "X9"]},
    {"title": "Leaving early", "text": "The tenant may end the lease at year 3 with six months' notice.", "sources": ["W5"]}]}
REPLY = {"requests": [
    {"ask": "Lower the deposit to one month", "paragraph": 3, "topic": "deposit", "title": "Deposit", "new_text": "The deposit is one month's rent."},
    {"ask": "Leave after two years", "paragraph": 5, "topic": "break", "title": "Leaving early", "new_text": "The tenant may end the lease at year 2 with six months' notice."},
    {"ask": "Tenant insures fittings", "paragraph": 0, "topic": "insurance", "title": "Fittings", "new_text": "The tenant insures its own fittings and stock."},
    {"ask": "Nothing", "paragraph": 7, "topic": "other", "title": "", "new_text": "x"}]}  # no such paragraph: skipped


def docx(*paras):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", "<w:document><w:body>" + "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras) + "</w:body></w:document>")
    return base64.b64encode(b.getvalue()).decode()


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.real, self.down, self.prompts = flow.ask, False, []
        flow.ask = self.fake
        self.w = desk.Desk()

    def tearDown(self):
        flow.ask = self.real

    def fake(self, role, system, user, schema, sample=0):
        self.prompts.append(user)
        if self.down:
            raise LLMError("offline")
        return {"facts": FACTS, "paragraphs": DRAFT, "requests": REPLY}[schema["required"][0]]

    def t(self, who="ira", k="K1"):
        return desk.view(self.w, who)["work"]["tasks"][k]

    def code(self, name, who, **b):
        return desk.act(self.w, name, {"who": who, **b})[0]

    def drafted(self):
        flow.find_facts(self.w, "ira", "K1")
        flow.write(self.w, "ira", "K1")

    def feedback(self):
        self.drafted()
        return flow.split(self.w, "ira", "K1", self.t()["sample_reply"], "client")

    # ---------- client file ----------
    def test_T1_a_fact_is_kept_only_if_its_line_says_it(self):
        flow.find_facts(self.w, "ira", "K1")
        t = self.t()
        self.assertEqual([f["value"] for f in t["facts"] if f["label"] == "Rent"], ["Rs 60,000 a month"])
        self.assertEqual(len(t["dropped"]), 2)
        self.assertEqual((t["facts"][0]["value"], t["facts"][0]["where"]), ("Bluebird Café Ltd", "Meeting notes, line 1"))
        self.assertEqual(t["stages"][0]["state"], "done")

    def test_T2_needed_from_you_is_worked_out_by_code(self):
        flow.find_facts(self.w, "ira", "K1")
        self.assertEqual([a["label"] for a in self.t()["needed"]], ["Property", "Insurance", "Guarantee"])  # "did not talk about" is no answer
        flow.answer(self.w, "ira", "K1", "Guarantee", "Maya Chen guarantees the rent")
        self.assertEqual([a["label"] for a in self.t()["needed"]], ["Property", "Insurance"])

    def test_T3_files_are_read_and_numbered_after_the_notes(self):
        flow.add_file(self.w, "ira", "K1", "offer.txt", "Offer letter\nThe deposit is 3 months' rent.")
        flow.add_file(self.w, "ira", "K1", "lease.docx", b64=docx("Clause 1", "The landlord insures the building."))
        ls = self.t()["lines"]
        self.assertEqual((len(ls), ls[7]["file"], ls[10]["text"]), (11, "offer.txt", "The landlord insures the building."))
        with self.assertRaisesRegex(ValueError, "PDF"):
            flow.add_file(self.w, "ira", "K1", "lease.pdf", "x")
        flow.find_facts(self.w, "ira", "K1")
        self.assertIn("--- lease.docx ---\n10. Clause 1", self.prompts[-1])

    def test_T4_client_names_never_reach_the_ai(self):
        self.feedback()
        sent = "\n".join(self.prompts)
        for real in self.w.s["clients"]["K1"]["hide"].values():
            self.assertNotIn(real, sent)
        self.assertIn("[CLIENT]", sent)

    # ---------- draft ----------
    def test_T5_sources_sit_in_fixed_rows_and_are_labelled_honestly(self):
        self.drafted()
        p = self.t()["paras"]
        self.assertEqual(p[0]["text"], "Bluebird Café Ltd rents Unit 4, 18 Harbour Road from Kestrel Properties.")
        self.assertEqual(set(p[0]["rows"]), {"policy", "skill", "file", "feedback"})
        self.assertFalse(p[0]["rows"]["skill"][0]["solid"])  # the step's words are not in the paragraph: the AI's claim only
        self.assertTrue(p[1]["rows"]["file"][0]["solid"])
        self.assertEqual(len(p[1]["rows"]["file"]), 1)  # two facts from line 3 are one source
        self.assertIn("X9", p[3]["warn"][0])
        uses = {u["name"]: u["paras"] for u in self.t()["uses"]}
        self.assertEqual(uses["Deposit rule"], [3])

    def test_T6_a_manual_edit_is_saved_recorded_and_undone(self):
        self.drafted()
        flow.edit_para(self.w, "ira", "K1", 5, "The tenant may end the lease at year 2.")
        t = self.t()
        self.assertEqual((t["paras"][4]["rows"]["feedback"][0]["name"], len(t["edits"]), t["requests"]), ("Your edit", 1, []))
        with self.assertRaisesRegex(ValueError, "deposit"):
            flow.edit_para(self.w, "ira", "K1", 3, "The deposit is one month's rent.")
        flow.choose(self.w, "ira", "K1", t["edits"][0]["id"], "undo")
        self.assertEqual((self.t()["paras"][4]["text"], self.t()["edits"]), (DRAFT["paragraphs"][4]["text"], []))

    def test_T7_a_personal_skill_version_is_used_for_the_next_draft(self):
        flow.find_facts(self.w, "ira", "K1")
        st = desk.stage(self.w, "ira", "S5", self.w.s["items"]["S5"]["text"] + "\nPut the rent first.")
        desk.confirm(self.w, "ira", st["id"], "mine")
        flow.write(self.w, "ira", "K1")
        self.assertIn("Put the rent first.", self.prompts[-1])
        self.assertTrue(self.t()["skill"]["own"])
        self.assertEqual(self.w.s["items"]["S5"]["v"], 1)  # the team's skill did not change

    # ---------- feedback ----------
    def test_T8_a_change_that_breaks_a_policy_cannot_be_accepted(self):
        self.assertEqual(self.feedback(), 3)
        r = self.t()["requests"]
        self.assertTrue(r[0]["conflicts"])
        self.assertIn(["del", "3 months'"], r[0]["diff"])
        with self.assertRaisesRegex(ValueError, "deposit policy"):
            flow.choose(self.w, "ira", "K1", "R1", "yes")
        flow.choose(self.w, "ira", "K1", "R1", "yes", "The deposit is two months' rent.")
        self.assertEqual(self.t()["paras"][2]["text"], "The deposit is two months' rent.")

    def test_T9_accept_and_undo_put_the_text_back_exactly(self):
        self.feedback()
        before = json.dumps(self.t()["paras"])
        for r in ("R2", "R3"):
            flow.choose(self.w, "ira", "K1", r, "yes")
        t = self.t()
        self.assertEqual(t["paras"][4]["rows"]["feedback"][0]["name"], "From the client, round 1")
        self.assertIn("Insurance", [a["label"] for a in t["needed"]])  # fittings do not answer who insures the building
        for r in ("R3", "R2"):
            flow.choose(self.w, "ira", "K1", r, "undo")
        self.assertEqual(json.dumps(self.t()["paras"]), before)

    def test_T10_feedback_is_optional_and_can_say_no_changes(self):
        self.drafted()
        flow.no_changes(self.w, "ira", "K1", "client")
        t = self.t()
        self.assertEqual((t["messages"][-1]["approved"], t["requests"]), (True, []))
        self.assertEqual(next(s for s in t["stages"] if s["type"] == "feedback")["state"], "done")
        with self.assertRaisesRegex(ValueError, "insures the building"):  # a broken policy stops the final version
            flow.send(self.w, "ira", "K1", True)
        self.assertEqual((self.t()["status"] == "sent", self.t()["sent"]), (False, []))
        flow.edit_para(self.w, "ira", "K1", 4, "The landlord insures the building.")
        flow.send(self.w, "ira", "K1", True)  # no feedback round needed first
        self.assertEqual(self.t()["status"], "sent")

    def test_T11_send_waits_for_every_decision(self):
        self.feedback()
        with self.assertRaisesRegex(ValueError, "Decide"):
            flow.send(self.w, "ira", "K1", True)

    # ---------- stages ----------
    def test_T12_stages_can_be_added_anywhere_skipped_and_removed(self):
        flow.add_stage(self.w, "ira", "K1", 3, "review")
        flow.add_stage(self.w, "ira", "K1", 0, "custom", "Conflict check")
        names = [s["name"] for s in self.t()["stages"]]
        self.assertEqual(names[:5], ["Conflict check", "Notes & files", "Ask the client", "Draft", "Review by the lead"])
        with self.assertRaisesRegex(ValueError, "name"):
            flow.add_stage(self.w, "ira", "K1", 0, "custom")
        g = {s["name"]: s["id"] for s in self.t()["stages"]}
        flow.set_stage(self.w, "ira", "K1", g["Ask the client"], "skipped")
        flow.set_stage(self.w, "ira", "K1", g["Conflict check"], "remove")
        with self.assertRaisesRegex(ValueError, "not needed"):
            flow.set_stage(self.w, "ira", "K1", g["Draft"], "remove")
        self.assertEqual([s["state"] for s in self.t()["stages"]][:2], ["todo", "skipped"])
        self.assertEqual(len(self.w.s["worktypes"]["lease"]["stages"]), 6)  # the work type did not change

    def test_T13_a_stage_three_tasks_added_becomes_a_suggestion_only_the_lead_decides(self):
        self.assertEqual(desk.view(self.w, "ira")["work"]["stage_cards"], [])  # two earlier tasks are not enough
        flow.add_stage(self.w, "ira", "K1", 3, "review")
        card = desk.view(self.w, "ira")["work"]["stage_cards"][0]
        self.assertEqual((card["name"], card["after"], card["count"]), ("Review by the lead", "draft", 3))
        flow.suggest_stage(self.w, "ira", "lease", "Review by the lead")
        a = desk.view(self.w, "nandini")["work"]["approvals"][0]
        self.assertEqual((a["kind"], a["status"]), ("stage", "waiting"))
        self.assertEqual(self.code("review_decide", "ira", id=a["id"], yes=True), 403)
        self.assertEqual(self.code("review_decide", "nandini", id=a["id"], yes=True), 200)
        k = flow.new_task(self.w, "ira", {"type": "lease", "client": "Acme Books"})
        self.assertEqual([s["name"] for s in self.t(k=k)["stages"]][3], "Review by the lead")
        self.assertEqual(len(self.t()["stages"]), 7)  # a running task keeps its own stages

    def test_T14_review_by_the_lead(self):
        self.drafted()
        flow.request_review(self.w, "ira", "K1")
        r = desk.view(self.w, "nandini")["work"]["reviews"]
        self.assertEqual((r[0]["id"], len(r[0]["paras"])), ("K1", 5))
        self.assertEqual(self.code("task_review_decide", "joseph", id="K1", ok=True), 403)
        self.assertEqual(self.code("task_review_decide", "farid", id="K1", ok=True), 404)
        self.assertEqual(self.code("task_review_decide", "nandini", id="K1", ok=False, note="Add the guarantee."), 200)
        self.assertEqual((self.t()["review"]["status"], self.t()["review"]["note"]), ("changes", "Add the guarantee."))

    def test_T14b_the_leads_yes_counts_only_for_the_text_the_lead_read(self):
        self.drafted()
        flow.edit_para(self.w, "ira", "K1", 4, "The landlord insures the building.")
        flow.request_review(self.w, "ira", "K1")
        flow.edit_para(self.w, "ira", "K1", 5, "The tenant may end the lease at year 2.")
        self.assertEqual(self.code("task_review_decide", "nandini", id="K1", ok=True), 400)  # changed while the lead was reading
        flow.request_review(self.w, "ira", "K1")
        self.assertEqual(self.code("task_review_decide", "nandini", id="K1", ok=True), 200)
        flow.edit_para(self.w, "ira", "K1", 5, "The tenant may end the lease at any time.")
        self.assertEqual(self.t()["review"]["status"], "old")
        with self.assertRaisesRegex(ValueError, "Ask for a review again"):
            flow.send(self.w, "ira", "K1", True)

    # ---------- suggestions to the skill ----------
    def test_T15_three_clients_make_a_skill_suggestion_and_only_the_lead_decides(self):
        self.feedback()
        self.assertEqual(desk.view(self.w, "ira")["work"]["asking"], [])
        flow.choose(self.w, "ira", "K1", "R2", "yes")
        card = desk.view(self.w, "ira")["work"]["asking"][0]
        self.assertEqual((card["topic"], card["count"], card["step"]), ("break", 3, 5))
        self.assertIn("a client of Joseph", card["who"])
        flow.suggest(self.w, "ira", card["key"], "Offer the tenant a break at year 2, with six months' notice.")
        self.assertEqual(self.w.s["items"]["S5"]["v"], 1)
        a = next(x for x in desk.view(self.w, "nandini")["work"]["approvals"] if x["kind"] == "skill")
        self.assertEqual(self.code("review_decide", "ira", id=a["id"], yes=True), 403)
        self.assertEqual(self.code("review_decide", "nandini", id=a["id"], yes=True), 200)
        self.assertIn("year 2", self.w.s["items"]["S5"]["text"])

    # ---------- new tasks, policies, other work types ----------
    def test_T16_a_new_task_hides_the_names_it_is_given(self):
        k = flow.new_task(self.w, "ira", {"type": "lease", "client": "Acme Books", "contact": "Rita Moss", "private": "Old Town Estates; Unit 2"})
        self.assertEqual(self.code("task_new", "ira", type="update", client="X"), 400)  # another team's work type
        flow.save_notes(self.w, "ira", k, "Rita Moss of Acme Books wants Unit 2 from Old Town Estates.")
        flow.find_facts(self.w, "ira", k)
        for real in ("Acme Books", "Rita Moss", "Old Town Estates", "Unit 2"):
            self.assertNotIn(real, self.prompts[-1])

    def test_T17_only_the_lead_adds_a_policy_and_it_is_used(self):
        self.assertEqual(self.code("task_policy", "ira", kind="lease", title="Notice", text="Say how much notice each side must give."), 403)
        self.assertEqual(self.code("task_policy", "nandini", kind="lease", title="Notice", text="Say how much notice each side must give."), 200)
        self.drafted()
        self.assertIn("Notice: Say how much notice", self.prompts[-1])
        t = self.t()
        self.assertFalse(next(c for c in t["checks"] if c["text"] == "Policies you check yourself")["ok"])
        flow.tick(self.w, "ira", "K1", t["policies"][-1]["id"], True)
        self.assertTrue(next(c for c in self.t()["checks"] if c["text"] == "Policies you check yourself")["ok"])

    def test_T18_the_same_screens_serve_another_work_type(self):
        t = self.t("farid", "K5")
        self.assertEqual((t["work"], t["skill"]["id"], [p["id"] for p in t["policies"]]), ("Client update letter", "S3", ["P2"]))
        self.assertEqual([s["type"] for s in t["stages"]], ["notes", "draft", "check", "send"])
        self.assertNotIn("K5", desk.view(self.w, "ira")["work"]["tasks"])
        self.assertEqual([x["kind"] for x in desk.view(self.w, "farid")["work"]["worktypes"]], ["update"])

    # ---------- safety ----------
    def test_T19_offline_changes_nothing(self):
        flow.find_facts(self.w, "ira", "K2")
        self.down = True
        before = json.dumps(self.w.s)
        for name in ("task_facts", "task_write"):
            code, body = desk.act(self.w, name, {"who": "ira", "id": "K2"})
            self.assertEqual((code, "cannot be reached" in body["error"]), (400, True))
        self.assertEqual(json.dumps(self.w.s), before)

    def test_T20_others_cannot_open_a_task(self):
        self.assertEqual(self.code("task_facts", "joseph", id="K1"), 404)
        self.assertEqual(self.code("task_stage_add", "nandini", id="K1", at=0, type="review"), 404)
        self.assertNotIn("K1", desk.view(self.w, "farid")["work"]["tasks"])

    def test_T21_migration_keeps_work_and_replaces_the_first_version(self):
        with tempfile.TemporaryDirectory() as d:
            w = desk.Desk(pathlib.Path(d) / "legal.db")
            w.s["clients"]["K1"]["notes"] = "my own notes"
            w.s["clients"]["K9"] = {"owner": "ira", "title": "old format"}  # saved by the first version: no stages
            del w.s["worktypes"]["update"]
            w.save()
            desk.Desk(pathlib.Path(d) / "legal.db").save()
            w3 = desk.Desk(pathlib.Path(d) / "legal.db")
            self.assertEqual(w3.s["clients"]["K1"]["notes"], "my own notes")
            self.assertNotIn("K9", w3.s["clients"])
            self.assertIn("update", w3.s["worktypes"])

    def test_T22_team_board_and_reassign_only_lead(self):
        v_lead = desk.view(self.w, "nandini")["work"]
        self.assertTrue(any(m["id"] == "ira" for m in v_lead["team_members"]))
        self.assertTrue(any(t["id"] == "K1" for t in v_lead["team_tasks"]))
        self.assertEqual(desk.view(self.w, "ira")["work"]["team_tasks"], [])
        self.assertEqual(self.code("task_reassign", "ira", id="K1", owner="joseph"), 403)
        self.assertEqual(self.code("task_reassign", "nandini", id="K1", owner="joseph"), 200)
        self.assertEqual(self.w.s["clients"]["K1"]["owner"], "joseph")
        self.assertEqual(self.code("task_move_col", "nandini", id="K1", col="lead"), 200)
        self.assertEqual(desk.view(self.w, "nandini")["work"]["team_tasks"][0]["col"] in ("pushback", "draft", "lead", "done"), True)

    def test_T23_workflow_stage_builder_and_new_worktype(self):
        self.assertEqual(self.code("worktype_stages", "ira", kind="lease", stages=[{"type": "notes", "name": "Notes"}, {"type": "send", "name": "Send"}]), 403)
        self.assertEqual(self.code("worktype_stages", "nandini", kind="lease", stages=[{"type": "notes", "name": "Notes", "gate": "auto"}, {"type": "review", "name": "Partner Gate", "gate": "lead"}, {"type": "send", "name": "Send", "gate": "auto"}]), 200)
        self.assertEqual(len(self.w.s["worktypes"]["lease"]["stages"]), 3)
        self.assertEqual(self.code("worktype_new", "ira", template="ops_onboarding"), 403)
        code, body = desk.act(self.w, "worktype_new", {"who": "nandini", "template": "ops_onboarding", "title": "Vendor Onboarding"})
        self.assertEqual(code, 200)
        self.assertIn(body["kind"], self.w.s["worktypes"])
        self.assertEqual(self.w.s["worktypes"][body["kind"]]["domain"], "HR / Ops")

    def test_T24_clients_directory_and_vault_update(self):
        v_ira = desk.view(self.w, "ira")["work"]
        self.assertTrue(any(c["id"] == "K1" for c in v_ira["clients_dir"]))
        self.assertFalse(any(c["id"] == "K5" for c in v_ira["clients_dir"]))
        self.assertEqual(self.code("client_update", "farid", id="K1", contact="X"), 403)
        self.assertEqual(self.code("client_update", "ira", id="K1", contact="Maya C.", tags=["retail", "urgent"], hide={"[CLIENT]": "Bluebird Café Ltd", "[LANDLORD]": "Kestrel Properties"}), 200)
        c1 = next(c for c in desk.view(self.w, "ira")["work"]["clients_dir"] if c["id"] == "K1")
        self.assertEqual((c1["contact"], c1["tags"]), ("Maya C.", ["retail", "urgent"]))

    def test_T25_skill_meta_and_policy_toggle(self):
        v = desk.view(self.w, "nandini")["work"]
        self.assertTrue(v["worktypes"][0]["skill"]["description"])
        self.assertTrue(any(p["id"] == "P7" for p in v["all_policies"]))
        self.assertEqual(self.code("skill_meta", "ira", id="S5", description="x"), 403)
        self.assertEqual(self.code("skill_meta", "nandini", id="S5", description="Updated lease summary rule."), 200)
        self.assertEqual(desk.view(self.w, "nandini")["work"]["worktypes"][0]["skill"]["description"], "Updated lease summary rule.")
        self.assertEqual(self.code("policy_toggle", "ira", kind="lease", policy="P1"), 403)
        self.assertEqual(self.code("policy_toggle", "nandini", kind="lease", policy="P1"), 200)
        p1 = next(p for p in desk.view(self.w, "nandini")["work"]["all_policies"] if p["id"] == "P1")
        self.assertTrue(any(u["kind"] == "lease" for u in p1["used_by"]))


class AssistantTest(unittest.TestCase):
    """The assistant, the storage view and the firm's admin."""
    def setUp(self):
        self.real, self.w, self.sent, self.out = assistant.ask, desk.Desk(), [], {"reply": "Nothing.", "sources": [], "action": "none", "target": "", "text": ""}
        assistant.ask = lambda role, system, user, schema: self.sent.append(user) or self.out

    def tearDown(self):
        assistant.ask = self.real

    def say(self, text, who="ira", about=None):
        code, b = desk.act(self.w, "ask", {"who": who, "text": text, "about": about})
        self.assertEqual(code, 200)
        return b["reply"]

    def code(self, name, who, **b):
        return desk.act(self.w, name, {"who": who, **b})[0]

    def test_plain_questions_need_no_ai(self):
        self.assertEqual(self.say("What is waiting for me?")["cards"], ["K1", "K2", "K8"])
        m = self.say("Find the facts for Bluebird")
        self.assertEqual((m["act"]["do"], m["act"]["target"]), ("find_facts", "K1"))
        self.assertEqual(self.say("Write the draft for Bluebird")["act"]["do"], "find_facts")  # the facts come first
        self.assertIn("Nandini", self.say("Who can open Bluebird?")["text"])
        self.assertEqual(self.say("Which policies apply to the shop lease summary?")["cards"], ["P7", "P8", "S5"])
        self.assertEqual(self.say("Start a task for Corner Shop")["act"]["text"], "Corner Shop")
        self.assertIn("You are Ira, a lawyer in the Property team", self.say("who am i")["text"])
        self.assertIn("team lead", self.say("Who am I?", who="nandini")["text"])
        self.assertEqual(self.sent, [])

    def test_private_names_never_reach_the_ai(self):
        self.out = {**self.out, "reply": "[K1 CLIENT] wants five years [K1].", "sources": ["K1", "K5", "X9"]}
        m = self.say("Sum up Bluebird and the talk with maya chen")
        self.assertEqual((m["by"], m["text"], m["cards"]), ("ai", "Bluebird Café Ltd wants five years.", ["K1"]))  # K5 belongs to another team
        for real in ("Bluebird", "Maya", "Kestrel", "18 Harbour Road", "Riverside", "Corner Cafe", "Lakeview", "Northgate"):
            self.assertNotIn(real.lower(), self.sent[0].lower())

    def test_nothing_changes_until_the_button(self):
        self.out = {**self.out, "reply": "I have updated the draft.", "action": "change_draft", "target": "K1", "text": "x"}
        self.assertIsNone(self.say("Shorten the repairs")["act"])  # there is no draft yet
        self.w.s["clients"]["K1"]["paras"] = [{"title": "Repairs", "text": "Long.", "sources": [], "unknown": []}]
        before = json.dumps(self.w.s["clients"])
        m = self.say("Shorten the repairs")
        self.assertEqual((m["act"]["text"], json.dumps(self.w.s["clients"])), ("Shorten the repairs", before))
        self.assertNotIn("updated", m["text"])
        self.out = {**self.out, "action": "write_draft", "target": "K7"}
        self.assertIsNone(self.say("Do the work of Joseph")["act"])
        self.out = {**self.out, "action": "change_skill", "target": "S5", "text": "One step."}
        old = self.w.s["items"]["S5"]["text"]
        self.assertEqual(self.say("Make the skill one step")["act"]["do"], "change_skill")
        self.assertEqual(self.w.s["items"]["S5"]["text"], old)

    def sent_ids(self):
        return set(re.findall(r"^\[([A-Z]\d+)\] ", self.sent[-1], re.M))

    def ask_in(self, scope, who="ira", about=None, text="Sum up the work"):
        code, b = desk.act(self.w, "ask", {"who": who, "text": text, "about": about, "scope": scope})
        return code, b.get("reply")

    def test_this_task_sends_only_that_folder_and_its_rules(self):
        for scope in ("this", "auto"):
            code, m = self.ask_in(scope, about="K1")
            got, c = self.sent_ids(), self.w.s["clients"]["K1"]
            self.assertEqual((code, m["seen"]["scope"]), (200, "this"))
            self.assertEqual({i for i in got if i[0] == "K"}, {"K1"})  # never another client, not even Ira's own K2
            self.assertTrue({flow.wt(self.w, c)["skill"], *flow.policies(self.w, c)} <= got)
            self.assertEqual(m["seen"]["in"], len(got))
            self.assertNotIn("kestrel", self.sent[-1].lower())
        self.assertEqual(self.ask_in("this")[0], 400)  # nothing is open
        self.assertEqual(self.ask_in("this", about="K5")[0], 400)  # another team's client is not "open" for Ira

    def test_only_my_work_and_the_counts(self):
        code, m = self.ask_in("mine")
        own = {r["id"] for r in storage.records(self.w, "ira") if r["mine"]}
        self.assertEqual((code, self.sent_ids()), (200, own))
        recs = storage.records(self.w, "ira")
        self.assertEqual((m["seen"]["in"] + m["seen"]["out"], m["seen"]["closed"]), (len(recs), len(self.w.s["clients"]) + len(self.w.s["items"]) - len(recs)))

    def test_all_stays_inside_what_may_be_opened(self):
        for who in desk.data.PEOPLE:
            code, m = self.ask_in("all", who=who, text="What does the deposit rule say?")
            may = {r["id"] for r in storage.records(self.w, who)}
            self.assertEqual(code, 200)
            self.assertTrue(self.sent_ids() <= may, who)
        self.ask_in("all", who="nandini", text="Sum up Bluebird")
        got = self.sent_ids()
        self.assertIn("K1", got)
        self.assertLess(len({i for i in got if i[0] == "K"}), len(storage.folders(self.w, "nandini")))  # the lead's other folders stay out

    def test_without_the_ai_it_searches(self):
        def down(*a):
            raise LLMError("offline")
        assistant.ask = down
        self.assertIn("P7", self.say("Is there anything on a deposit of two months")["cards"])

    def test_storage_shows_only_what_may_be_opened(self):
        for who in desk.data.PEOPLE:
            v = desk.view(self.w, who)["storage"]
            for r in v["records"]:
                self.assertIn(desk.data.PEOPLE[who]["name"], r["open_to"])
            self.assertEqual(len(v["records"]) + v["closed"], len(self.w.s["clients"]) + len(self.w.s["items"]))
        k1 = next(r for r in desk.view(self.w, "ira")["storage"]["records"] if r["id"] == "K1")
        self.assertNotIn("Bluebird", k1["masked_title"] + json.dumps(k1["parts"][0]["masked"], ensure_ascii=False))

    def test_admin_manages_every_team_and_opens_no_client(self):
        v = desk.view(self.w, "asha")
        self.assertEqual(len(v["work"]["worktypes"]), len(self.w.s["worktypes"]))
        self.assertEqual((v["work"]["tasks"], v["work"]["clients_dir"], [r for r in v["storage"]["records"] if r["kind"] == "client"]), ({}, [], []))
        for name in ("Bluebird", "Apex", "Northgate"):
            self.assertNotIn(name, json.dumps(v["work"], ensure_ascii=False))
        self.assertEqual(self.code("policy_new", "asha", team="firm", title="Dates", text="Write the year.", kinds=["lease", "credit"]), 200)
        p = next(i for i, x in self.w.s["items"].items() if x["title"] == "Dates")
        self.assertTrue(p in self.w.s["worktypes"]["lease"]["policies"] and p in self.w.s["worktypes"]["credit"]["policies"])
        self.assertTrue(any(x["id"] == p for x in desk.view(self.w, "farid")["work"]["all_policies"]))
        self.assertEqual(self.code("policy_new", "vikram", team="property", title="a", text="b"), 403)
        self.assertEqual(self.code("policy_new", "ira", title="a", text="b"), 403)
        self.assertEqual(self.code("skill_new", "ira", title="a", description="b", text="c"), 403)
        self.assertEqual(self.code("skill_new", "nandini", title="Short lease", description="Leases under a year.", text="Say the last day.", kind="lease"), 200)
        t = self.w.s["worktypes"]["lease"]
        self.assertEqual(self.w.s["items"][t["skill"]]["title"], "Short lease")
        self.assertTrue({"P7", "P8"} <= set(t["policies"]))  # the rules stay when the skill changes
        self.assertEqual(self.code("worktype_skill", "nandini", kind="lease", skill="S6"), 404)

    def test_a_card_cannot_be_moved_to_sent(self):
        self.assertEqual(self.code("task_move_col", "nandini", id="K1", col="done"), 400)
        self.assertEqual(self.w.s["clients"]["K1"]["status"], "open")


if __name__ == "__main__":
    unittest.main()
