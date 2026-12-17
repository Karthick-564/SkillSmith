"""Legal desk. The numbers match the 14 acceptance tests in docs/PLAN.md; see docs/LEGAL_MVP.md."""
import json, pathlib, re, sys, tempfile, threading, unittest, urllib.error, urllib.request

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent)]
from core import desk, desk_data as data
from core.llm import LLMError

PAY = {"pay": "Bank transfer, details on the invoice", "next": "Nothing yet"}


class DeskTest(unittest.TestCase):
    def setUp(self):
        self.real, self.sent, self.down = desk.ask, [], False
        desk.ask = self.fake
        self.w = desk.Desk()

    def tearDown(self):
        desk.ask = self.real

    def fake(self, role, system, user, schema, sample=0):
        """Stands in for the model: proves the plumbing, not the quality of a real draft."""
        if self.down:
            raise LLMError("offline")
        self.sent.append(user)
        if "skill" in schema["required"]:
            return {"skill": "S2" if "eview" in user.split("<task>")[1] else "S1", "why": "It fits."}
        return {"title": "Notice to [TENANT]", "gaps": [], "_model": "fake", "paragraphs": [
            {"text": "Dear [TENANT], you owe Rs 2,55,000.", "sources": ["F3", "P4", "S1"]}, {"text": "Please pay in 14 days. [LAWYER]", "sources": ["[P3]", "Z9"]}]}

    def ready(self, who="ira"):
        t = desk.start(self.w, who, data.EXAMPLES[0])
        return desk.supply(self.w, who, t["id"], PAY)

    def finished(self):
        t = desk.draft(self.w, "ira", self.ready()["id"])
        desk.approve(self.w, "ira", t["id"], "Dear Corner Cafe, you owe Rs 2,55,000. Pay in 14 days.")
        return t

    def skill(self, **f):
        return {"kind": "skill", "title": "Deposit return letter", "description": "Ask for a deposit back.", "text": "Name the deposit.\nSet a date.", "inputs": "Deposit: How much is it?", "uses": ["P1"], "based_on": ["D1"], **f}

    def test_whole_task_and_trace(self):
        t = desk.start(self.w, "ira", data.EXAMPLES[0])
        self.assertEqual((t["skill"], t["matter"], t["status"]), ("S1", "M1", "needs"))
        self.assertEqual({f["key"] for f in t["facts"]}, {"tenant", "premises", "amount", "months"})  # found in the documents
        self.assertEqual([n["key"] for n in t["needs"]], ["pay", "next"])
        desk.supply(self.w, "ira", t["id"], PAY)
        t = desk.draft(self.w, "ira", t["id"])
        self.assertEqual({u["id"] for u in t["draft"]["supplied"]}, {"S1", "P1", "P2", "P3", "P4", "D1", "D2", "N1", "N2"})
        self.assertIn("Corner Cafe", t["draft"]["paragraphs"][0]["text"])
        self.assertEqual(t["draft"]["paragraphs"][1]["sources"], ["P3"])  # the made-up source is removed and reported
        self.assertTrue(any("Z9" in p for p in t["draft"]["problems"]))
        with self.assertRaises(ValueError):  # [LAWYER] is still open
            desk.approve(self.w, "ira", t["id"], "Pay in 14 days. [LAWYER]")
        desk.approve(self.w, "ira", t["id"], "Pay in 14 days. Ira")
        self.assertEqual(t["status"], "approved")

    def test_private_names_and_other_clients_never_reach_the_ai(self):
        desk.draft(self.w, "ira", self.ready()["id"])
        sent = "\n".join(self.sent)
        for m in data.MATTERS.values():
            for real in m["hide"].values():
                self.assertNotIn(real, sent)
        self.assertNotIn("60,000", sent)      # Ira's other client
        self.assertNotIn("1,92,500", sent)    # Joseph's client

    def test_number_that_was_not_supplied_is_pointed_out(self):
        self.assertTrue(desk.problems("Pay Rs 9,999 now", "Amount Rs 2,55,000"))
        self.assertEqual(desk.problems("Pay Rs 255000 now", "Amount Rs 2,55,000"), [])
        self.assertEqual(desk.problems("There is no guaranteed right to renew.", ""), [])
        self.assertTrue(desk.problems("We guarantee a good result.", ""))

    def test_01_policy_change_flags_exactly_its_dependents(self):
        t = self.finished()
        other = desk.start(self.w, "ira", "Review the Bluebird Studio lease")
        self.assertEqual(set(desk.change_policy(self.w, "nandini", "P3", data.POLICY_UPDATE["text"])), {"S1", t["id"]})
        flagged = {x["id"] for x in [*self.w.s["items"].values(), *self.w.s["tasks"]] if desk.outdated(self.w, x)}
        self.assertEqual(flagged, {"S1", t["id"]})
        self.assertNotIn(other["id"], flagged)
        desk.still_correct(self.w, "nandini", "S1")
        self.assertEqual(desk.outdated(self.w, self.w.s["items"]["S1"]), [])
        with self.assertRaises(PermissionError):
            desk.still_correct(self.w, "ira", "S1")

    def test_01b_a_draft_from_before_the_change_cannot_be_approved(self):
        t = desk.draft(self.w, "ira", self.ready()["id"])
        desk.change_policy(self.w, "nandini", "P3", data.POLICY_UPDATE["text"])
        with self.assertRaises(ValueError):
            desk.approve(self.w, "ira", t["id"], "Text", True)

    def test_02_declined_update_stays_flagged(self):
        desk.change_policy(self.w, "nandini", "P3", data.POLICY_UPDATE["text"])
        p = desk.contribute(self.w, "joseph", self.skill(item="S1", based_on=[], uses=["P3", "P4"]))
        desk.decide(self.w, "nandini", p["id"], False)
        self.assertEqual(desk.outdated(self.w, self.w.s["items"]["S1"]), ["P3"])
        self.assertEqual(self.w.s["items"]["S1"]["v"], 1)

    def test_03_and_04_counts_and_links(self):
        self.finished()
        for who in data.PEOPLE:
            v = desk.view(self.w, who)
            self.assertEqual(set(v["items"]), {i for i, x in self.w.s["items"].items() if desk.can_read(who, x)})
            ids = set(self.w.s["items"]) | {t["id"] for t in self.w.s["tasks"]}
            for x in v["items"].values():
                self.assertTrue({y["id"] for k in ("uses", "based_on", "used_by") for y in x[k]} <= ids)
                self.assertEqual(len(x["used_by"]) + x["used_by_hidden"], len(desk.dependents(self.w, x["id"])))
        self.assertEqual(desk.view(self.w, "ira")["elsewhere"], {"employment": {"policy": 1, "skill": 1}})

    def test_05_search_finds_every_type_and_only_what_is_allowed(self):
        t = self.finished()
        for q, i in (("exact amount owed months", "P4"), ("rent ledger last payment", "D2"), ("determination term short sentences", "N2"), ("arrears notice payment plan", "S1"), ("first notice Corner Cafe", t["id"])):
            self.assertIn(i, desk.find(self.w, "ira", q))
        self.assertNotIn("D4", desk.find(self.w, "ira", "bakery"))
        self.assertNotIn("S4", desk.find(self.w, "ira", "final warning letter"))

    def test_06_missing_information_blocks_the_draft_without_a_model_call(self):
        t = desk.start(self.w, "ira", data.EXAMPLES[0])
        n = len(self.sent)
        with self.assertRaises(ValueError):
            desk.draft(self.w, "ira", t["id"])
        self.assertEqual(len(self.sent), n)
        desk.supply(self.w, "ira", t["id"], PAY)
        desk.draft(self.w, "ira", t["id"])
        self.assertIn(PAY["pay"], self.sent[-1])

    def test_07_nothing_is_asked_when_everything_is_in_the_file(self):
        desk.add_document(self.w, "ira", "Client instructions", "How to pay: bank transfer\nApproved next step: nothing yet", "M1")
        self.assertEqual(desk.start(self.w, "ira", data.EXAMPLES[0])["status"], "ready")

    def test_07b_documents_that_disagree_lead_to_a_question(self):
        desk.add_document(self.w, "ira", "Newer ledger", "Amount owed: Rs 3,40,000", "M1")
        need = {n["key"]: n for n in desk.start(self.w, "ira", data.EXAMPLES[0])["needs"]}
        self.assertEqual([o[0] for o in need["amount"]["options"]], ["Rs 2,55,000", "Rs 3,40,000"])

    def test_08_nothing_private_is_in_another_persons_responses(self):
        t = self.finished()
        for who in ("joseph", "nandini", "farid", "grace"):
            seen = json.dumps([desk.view(self.w, who), desk.act(self.w, "find", {"who": who, "q": "Corner Cafe rent ledger"})])
            for private in ("Corner Cafe", "Lakeview", "2,55,000", t["title"][:30]):
                self.assertNotIn(private, seen.replace(json.dumps(data.EXAMPLES)[1:-1], ""), who)
            for name, b in (("draft", {}), ("supply", {"answers": {}}), ("approve", {"text": "x"}), ("still_correct", {})):
                self.assertEqual(desk.act(self.w, name, {"who": who, "id": t["id"], **b})[0], 404)
        self.assertNotIn("Old Mill", json.dumps(desk.view(self.w, "ira")))
        self.assertEqual(desk.view(self.w, "ira")["items"]["S1"]["private_sources"], 1)  # known to exist, not shown
        self.assertNotIn("warning", json.dumps(desk.view(self.w, "ira")["items"]).lower())

    def test_08b_a_shared_skill_cannot_reveal_the_private_source(self):
        for bad in ("Write to Corner Cafe first.", "Ask for Rs 2,55,000.", "Check that the tenant pays for all repairs, including the roof."):
            with self.assertRaisesRegex(ValueError, "Not shared"):
                desk.contribute(self.w, "ira", self.skill(text=bad))
        p = desk.contribute(self.w, "ira", self.skill(scope="organisation"))
        self.assertNotIn(p["id"], [x["id"] for x in desk.view(self.w, "farid")["pending"]])
        self.assertEqual(desk.view(self.w, "nandini")["pending"][0]["new"]["based_on"], [])
        with self.assertRaises(PermissionError):
            desk.decide(self.w, "ira", p["id"], True)  # not by the author
        self.assertNotIn("Deposit return", json.dumps(desk.view(self.w, "farid")))  # not live before approval
        desk.decide(self.w, "nandini", p["id"], True)
        new = desk.view(self.w, "farid")["items"][p["item"]]  # the new skill's ID, set on approval
        self.assertEqual((new["based_on"], new["private_sources"]), ([], 1))

    def test_09_contributors_stay_after_an_update(self):
        p = desk.contribute(self.w, "ira", self.skill(item="S1", based_on=[], uses=["P3", "P4"]))
        desk.decide(self.w, "nandini", p["id"], True)
        x = desk.view(self.w, "joseph")["items"]["S1"]
        self.assertEqual([(c["who"], c["what"]) for c in x["contributors"]], [("joseph", "Created"), ("ira", "Improved")])
        self.assertEqual((x["v"], x["private_sources"] + len(x["based_on"])), (2, 1))

    def test_10_ids_are_never_used_twice(self):
        a = desk.add_document(self.w, "ira", "A", "text", "M1")
        del self.w.s["items"][a]
        self.assertNotEqual(desk.add_document(self.w, "ira", "B", "text", "M1"), a)

    def test_12_migration_keeps_everything_and_can_run_twice(self):
        with tempfile.TemporaryDirectory() as d:
            w = desk.Desk(pathlib.Path(d) / "legal.db")
            doc = desk.add_document(w, "ira", "Mine", "my text", "", "My file", "Secret Ltd")
            desk.change_policy(w, "nandini", "P3", "New text")
            again = desk.Desk(pathlib.Path(d) / "legal.db")
            self.assertEqual(again.s, w.s)
            self.assertEqual(desk.migrate(desk.migrate(again.s)), again.s)
            self.assertEqual((again.s["items"][doc]["text"], again.s["items"]["P3"]["v"]), ("my text", 2))
            older = {k: v for k, v in again.s.items() if k not in ("pending", "seq")}
            self.assertEqual(desk.migrate(older)["items"][doc]["text"], "my text")

    def test_13_without_the_ai_a_skill_is_still_found_and_an_old_draft_is_kept(self):
        t = desk.draft(self.w, "ira", self.ready()["id"])
        self.down = True
        self.assertEqual(desk.act(self.w, "draft", {"who": "ira", "id": t["id"]})[0], 400)
        self.assertEqual(self.w.s["tasks"][0]["status"], "drafted")
        self.assertEqual(desk.start(self.w, "ira", "Write a rent arrears notice to a tenant")["skill"], "S1")

    def test_lp_prompts_are_unchanged(self):
        """Every prompt the demo sends today must stay byte for byte the same, or its saved answer is lost.
        Recorded on main (6eaa30a) before the workspace was built."""
        import hashlib
        got = []

        def capture(role, system, user, schema, sample=0):
            got.append(hashlib.sha256(json.dumps([role, system, user, schema]).encode()).hexdigest()[:16])
            return self.fake(role, system, user, schema)
        desk.ask = capture
        a = desk.start(self.w, "ira", data.EXAMPLES[0])
        desk.supply(self.w, "ira", a["id"], {"pay": "Bank transfer to the account on the last invoice", "next": "Nothing yet"})
        desk.draft(self.w, "ira", a["id"])
        b = desk.start(self.w, "ira", data.EXAMPLES[1])
        desk.supply(self.w, "ira", b["id"], {"side": "The tenant"})
        desk.draft(self.w, "ira", b["id"])
        self.assertEqual(got, ["0d714f461b03fab6", "db0e128ad676312d", "08131f6f634dd8cf", "14eccf979374398e"])

    def test_server(self):
        import run
        old, run.DESK = run.DESK, self.w
        srv = run.ThreadingHTTPServer(("127.0.0.1", 0), run.Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_port}"

        def call(path, body=None):
            try:
                with urllib.request.urlopen(urllib.request.Request(base + path, body and json.dumps(body).encode(), {"Content-Type": "application/json"})) as r:
                    return r.status, r.read().decode()
            except urllib.error.HTTPError as ex:
                return ex.code, ex.read().decode()
        try:
            self.assertIn("Legal desk", call("/legal")[1])
            self.assertIn("Open the legal desk demo", call("/")[1])  # the landing page
            self.assertIn("SkillSmith", call("/app")[1])  # the email demo moved here
            with urllib.request.urlopen(base + "/img/draft.png") as r:
                self.assertEqual(r.read(4), b"\x89PNG")
            for bad in ("/img/../run.py", "/img/nothing.png", "/web/landing.html"):
                self.assertEqual(call(bad)[0], 404)
            self.assertEqual(call("/api/legal/state?who=nobody")[0], 403)
            self.assertEqual(json.loads(call("/api/legal/state?who=ira")[1])["me"], "ira")
            self.assertEqual(call("/api/legal/change_policy", {"who": "ira", "id": "P3", "text": "x"})[0], 403)
            self.assertEqual(call("/api/legal/nonsense", {"who": "ira"})[0], 404)
            self.assertEqual(call("/api/legal/reset", {"who": "ira"})[0], 403)
        finally:
            srv.shutdown()
            srv.server_close()
            run.DESK = old


if __name__ == "__main__":
    unittest.main()
