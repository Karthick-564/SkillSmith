"""Client work: meeting notes -> draft -> client's changes -> send. A stand-in model, so no key is needed."""
import json, pathlib, sys, tempfile, unittest

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent)]
from core import desk, flow
from core.llm import LLMError

FACTS = {"facts": [
    {"label": "Client", "value": "[CLIENT]", "line": 1},
    {"label": "Landlord", "value": "[LANDLORD]", "line": 2},
    {"label": "Term", "value": "Five years from 1 February 2027", "line": 3},
    {"label": "Rent", "value": "Rs 60,000 a month", "line": 3},
    {"label": "Deposit", "value": "3 months' rent", "line": 4},
    {"label": "Repairs", "value": "Tenant inside, landlord roof and outside walls", "line": 5},
    {"label": "Rent", "value": "Rs 90,000 a month", "line": 3},  # not on that line: dropped
    {"label": "Insurance", "value": "Landlord insures", "line": 9}]}  # no such line: dropped
DRAFT = {"paragraphs": [
    {"title": "Parties", "text": "[CLIENT] rents [PREMISES] from [LANDLORD].", "sources": ["F1", "F2", "W1"]},
    {"title": "Rent", "text": "Rent is Rs 60,000 a month for five years from 1 February 2027.", "sources": ["F3", "F4"]},
    {"title": "Deposit", "text": "The deposit is 3 months' rent.", "sources": ["F5", "P7"]},
    {"title": "Insurance", "text": "Who insures the building is still to be confirmed with the client.", "sources": ["P8", "X9"]},
    {"title": "Leaving early", "text": "The tenant may end the lease at year 3 with six months' notice.", "sources": ["W5"]}]}
REPLY = {"requests": [
    {"ask": "Lower the deposit to one month", "paragraph": 3, "topic": "deposit", "title": "Deposit", "new_text": "The deposit is one month's rent."},
    {"ask": "Leave after two years", "paragraph": 5, "topic": "break", "title": "Leaving early", "new_text": "The tenant may end the lease at year 2 with six months' notice."},
    {"ask": "Tenant insures fittings", "paragraph": 0, "topic": "insurance", "title": "Fittings", "new_text": "The landlord insures the building. The tenant insures its own fittings and stock."},
    {"ask": "Nothing", "paragraph": 7, "topic": "other", "title": "", "new_text": "x"}]}  # no such paragraph: skipped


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

    def c(self, who="ira"):
        return desk.view(self.w, who)["work"]["clients"]["K1"]

    def to_reply(self):
        flow.find_facts(self.w, "ira", "K1")
        flow.write(self.w, "ira", "K1")
        flow.send(self.w, "ira", "K1")
        return flow.split(self.w, "ira", "K1", self.c()["sample_reply"], "client")

    def test_F1_a_fact_is_kept_only_if_its_line_says_it(self):
        flow.find_facts(self.w, "ira", "K1")
        c = self.c()
        self.assertEqual([f["value"] for f in c["facts"] if f["label"] == "Rent"], ["Rs 60,000 a month"])
        self.assertEqual(len(c["dropped"]), 2)
        self.assertEqual(c["facts"][0]["value"], "Bluebird Café Ltd")  # the label is put back
        self.assertEqual(c["facts"][0]["quote"], c["lines"][0])

    def test_F2_still_to_ask_is_worked_out_by_code(self):
        flow.find_facts(self.w, "ira", "K1")
        self.assertEqual([a["label"] for a in self.c()["asks"]], ["Property", "Insurance", "Guarantee"])
        flow.answer(self.w, "ira", "K1", "Guarantee", "Maya Chen guarantees the rent")
        self.assertEqual([a["label"] for a in self.c()["asks"]], ["Property", "Insurance"])

    def test_F2b_a_fact_that_says_it_was_not_discussed_is_still_to_ask(self):
        FACTS["facts"].append({"label": "Insurance", "value": "Did not talk about insurance", "line": 7})
        try:
            flow.find_facts(self.w, "ira", "K1")
        finally:
            FACTS["facts"].pop()
        c = self.c()
        self.assertIn("Did not talk about insurance", [f["value"] for f in c["facts"]])  # kept, because line 7 says it
        self.assertIn("Insurance", [a["label"] for a in c["asks"]])

    def test_F3_client_names_never_reach_the_ai(self):
        self.to_reply()
        sent = "\n".join(self.prompts)
        for real in self.w.s["clients"]["K1"]["hide"].values():
            self.assertNotIn(real, sent)
        self.assertIn("[CLIENT]", sent)

    def test_F4_sources_are_labelled_honestly(self):
        flow.find_facts(self.w, "ira", "K1")
        flow.write(self.w, "ira", "K1")
        p = self.c()["paras"]
        self.assertEqual(p[0]["text"], "Bluebird Café Ltd rents Unit 4, 18 Harbour Road from Kestrel Properties.")
        rent = {x["name"]: x["solid"] for x in p[1]["chips"]}
        self.assertTrue(rent["Notes, line 3"])  # code found the numbers
        self.assertFalse({x["name"]: x["solid"] for x in p[0]["chips"]}["Step 1"])  # the AI's claim only: the step's words are not in the paragraph
        self.assertEqual(p[3]["unknown"], ["X9"])  # a made-up source is reported, not shown as a source
        self.assertTrue(p[3]["warn"])

    def test_F5_a_change_that_breaks_a_firm_rule_cannot_be_accepted(self):
        self.assertEqual(self.to_reply(), 3)
        r = self.c()["requests"]
        self.assertTrue(r[0]["conflicts"])
        self.assertIn(["del", "3 months'"], r[0]["diff"])
        with self.assertRaisesRegex(ValueError, "deposit rule"):
            flow.choose(self.w, "ira", "K1", "R1", "yes")
        flow.choose(self.w, "ira", "K1", "R1", "yes", "The deposit is two months' rent.")  # edited, so it passes
        self.assertEqual(self.c()["paras"][2]["text"], "The deposit is two months' rent.")

    def test_F6_accept_and_undo_put_the_text_back_exactly(self):
        self.to_reply()
        before = json.dumps(self.c()["paras"])
        flow.choose(self.w, "ira", "K1", "R2", "yes")
        flow.choose(self.w, "ira", "K1", "R3", "yes")
        c = self.c()
        self.assertIn("year 2", c["paras"][4]["text"])
        self.assertEqual(c["paras"][4]["chips"][0]["name"], "Their email, round 2")
        self.assertIn("Insurance", [a["label"] for a in c["asks"]])  # a change about fittings does not answer who insures the building
        self.assertTrue(c["checks"][2]["ok"])  # the insurance rule is now met
        flow.choose(self.w, "ira", "K1", "R3", "undo")
        flow.choose(self.w, "ira", "K1", "R2", "undo")
        self.assertEqual(json.dumps(self.c()["paras"]), before)

    def test_F7_send_waits_for_every_decision(self):
        self.to_reply()
        with self.assertRaisesRegex(ValueError, "Decide"):
            flow.send(self.w, "ira", "K1", True)
        for r in ("R1", "R2", "R3"):
            flow.choose(self.w, "ira", "K1", r, "no")
        flow.send(self.w, "ira", "K1", True)
        self.assertEqual((self.c()["status"], self.c()["step"]), ("sent", 4))

    def test_F8_three_clients_make_a_suggestion_and_only_the_lead_decides(self):
        self.to_reply()
        self.assertEqual(desk.view(self.w, "ira")["work"]["asking"], [])  # two earlier clients are not enough
        flow.choose(self.w, "ira", "K1", "R2", "yes")
        card = desk.view(self.w, "ira")["work"]["asking"][0]
        self.assertEqual((card["topic"], card["count"], card["step"]), ("break", 3, 5))
        self.assertIn("a client of Joseph", card["who"])  # another lawyer's client is not named
        flow.suggest(self.w, "ira", "break", "Offer the tenant a break at year 2, with six months' notice.")
        self.assertEqual(self.w.s["items"]["S5"]["v"], 1)  # nothing changes before approval
        self.assertEqual(desk.view(self.w, "ira")["work"]["asking"], [])
        a = desk.view(self.w, "nandini")["work"]["approvals"][0]
        self.assertEqual((a["status"], a["may_decide"]), ("waiting", True))
        self.assertEqual(desk.act(self.w, "decide", {"who": "ira", "id": a["id"], "yes": True})[0], 403)
        self.assertEqual(desk.act(self.w, "decide", {"who": "nandini", "id": a["id"], "yes": True})[0], 200)
        self.assertIn("year 2", desk.view(self.w, "ira")["work"]["usual"]["steps"][4])

    def test_F9_offline_changes_nothing(self):
        flow.find_facts(self.w, "ira", "K2")  # facts found while online, so drafting is possible
        self.down = True
        before = json.dumps(self.w.s)
        for name in ("client_facts", "client_write"):
            code, body = desk.act(self.w, name, {"who": "ira", "id": "K2"})
            self.assertEqual(code, 400)
            self.assertIn("cannot be reached", body["error"])
        self.assertEqual(json.dumps(self.w.s), before)

    def test_F10_others_cannot_open_a_client(self):
        self.assertEqual(desk.act(self.w, "client_facts", {"who": "joseph", "id": "K1"})[0], 404)
        self.assertNotIn("K1", desk.view(self.w, "farid")["work"]["clients"])
        self.assertIsNone(desk.view(self.w, "farid")["work"]["usual"])

    def test_F11_migration_keeps_work_and_runs_twice(self):
        with tempfile.TemporaryDirectory() as d:
            w = desk.Desk(pathlib.Path(d) / "legal.db")
            w.s["clients"]["K1"]["notes"] = "my own notes"
            old = {k: v for k, v in w.s.items() if k != "clients"}
            del w.s["clients"]["K2"]
            w.save()
            w2 = desk.Desk(pathlib.Path(d) / "legal.db")
            w2.save()
            w3 = desk.Desk(pathlib.Path(d) / "legal.db")
            self.assertEqual(w3.s["clients"]["K1"]["notes"], "my own notes")
            self.assertIn("K2", w3.s["clients"])
            self.assertEqual(w3.s["items"], old["items"])


if __name__ == "__main__":
    unittest.main()
