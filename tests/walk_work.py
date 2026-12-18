"""The demo path of /work as code: a contract and two loan reviews, from the first note to the end. The tests run it with a stand-in model.
To record the answers for the offline demo (needs a key, about 8 AI calls):  python tests/walk_work.py --record"""
import json, pathlib, sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent)]
from core import llm, work


class Walk:
    def __init__(self, w, say=lambda *a: None):
        self.w, self.say = w, say

    def see(self, who, i):
        code, c = work.get(self.w, "case", {"who": who, "id": i})
        assert code == 200, c
        return c

    def do(self, who, i, action, want=200, **b):
        owner = self.w.cases[i]
        c = {"rev": owner["rev"], "stage": owner["stage"]}
        if action == "outcome":
            seen = work.get(self.w, "case", {"who": who, "id": i})
            c["mark"] = seen[1]["step"]["mark"] if seen[0] == 200 else ""
        code, r = work.post(self.w, {"who": who, "case": i, "action": action, **c, **b})
        self.say(f"{who:8} {i} {owner['stage']:12} {action:8} -> {code} {r.get('error', '')}")
        assert code == want, (who, i, action, code, r)
        return r

    def notes(self, who, i):
        s = self.w.demo["samples"][i]
        self.do(who, i, "note", text=s["notes"], **{"from": s["who"]})
        new = self.see(who, i)["step"]["strangers"]
        if new:
            self.do(who, i, "names", names={n: True for n in new})

    def confirm_found(self, who, i):
        for f in self.see(who, i)["facts"]:
            if f["state"] == "proposed":
                self.do(who, i, "fact", key=f["key"], how="yes")

    def answer(self, who, i, **a):
        while q := next((q for q in self.see(who, i)["needed"] if q["key"] in a), None):  # one answer can open the next question
            self.do(who, i, "fact", key=q["key"], value=a.pop(q["key"]))

    def contract(self):
        me, k = "ira", "K1"
        self.notes(me, k)
        self.do(me, k, "done")
        self.do(me, k, "find")
        self.confirm_found(me, k)
        self.answer(me, k, our_side="buyer", goods="two bread ovens, type BX40", price="900000", payment_days="30", delivery_date="2027-03-01", delivery_place="Kochi, Main Street 4", liability_cap="900000", governing_law="India", warranty_months="24")
        self.do(me, k, "done")
        self.do(me, k, "choose", item="TP1")
        self.do(me, k, "draft")
        self.do(me, k, "ask", text="Make the delivery part shorter.")
        for i in self.open(me, k):
            self.do(me, k, "decide", item=i, how="yes")
        self.do(me, k, "done")
        self.do("nandini", k, "outcome", name="Approve")
        self.do(me, k, "sent")
        self.do(me, k, "outcome", name="Client wants changes", reason=self.w.demo["samples"][k]["message"])
        self.do(me, k, "ask", by="client", text=self.w.demo["samples"][k]["message"])
        for i in self.open(me, k):
            self.do(me, k, "decide", item=i, how="yes")

    def finish_contract(self):
        me, k = "ira", "K1"
        self.answer(me, k, delivery_place="Kochi, Main Street 4 or Harbour Road 9, as the Buyer says")
        self.do(me, k, "done")
        self.do("nandini", k, "outcome", name="Approve")
        self.do(me, k, "sent")
        self.do(me, k, "outcome", name="Client agrees")
        self.do(me, k, "outcome", name="Agreed as it is")
        self.do(me, k, "fact", key="signer", value="Maya Chen, owner")
        self.do(me, k, "sent")

    def open(self, who, i):
        return [b["change"]["id"] for b in self.see(who, i)["doc"]["blocks"] if b["change"]]

    def loan(self, k, rating, why):
        me = "omar"
        self.notes(me, k)
        self.do(me, k, "done")
        self.do(me, k, "find")
        self.confirm_found(me, k)
        self.answer(me, k, total_debt={"L1": "84000000", "L2": "60000000"}[k], earnings="20000000", debt_limit="3.5", debt_means="All bank loans", accounts_due="2026-10-31", accounts_received={"L1": "2026-11-21", "L2": "2026-10-31"}[k])
        self.do(me, k, "done")
        self.do(me, k, "outcome", name="Save my proposal", sets={"new_rating": rating, "rating_reason": why})

    def quiet(self):
        self.loan("L2", 3, "Figures are stable and the limit is met.")
        self.do("lena", "L2", "outcome", name="Approve")

    def trouble(self):
        self.loan("L1", 6, "The debt limit is not met and the accounts were late.")
        self.do("omar", "L1", "fact", key="main_reason", value="The borrower bought a second factory, says its owner.")
        self.do("omar", "L1", "draft")


if __name__ == "__main__" and "--record" in sys.argv:
    w = work.Work()
    x = Walk(w, print)
    before = dict(llm.stats)
    x.contract()
    for f in x.see("ira", "K1")["facts"]:
        print("  ", f["label"], "|", f["value"], "|", f["state"])
    for b in x.see("ira", "K1")["doc"]["blocks"]:
        print("  ", b["title"], "|", b["text"], "|", [(s["id"], s["by"]) for s in b["sources"]])
    x.finish_contract()
    x.quiet()
    x.trouble()
    d = x.see("omar", "L1")["doc"]
    for b in d["blocks"]:
        print("  ", b["title"], "|", b["text"], "|", [(s["id"], s["by"]) for s in b["sources"]])
    print([(k["message"], k["ok"], k["why"]) for k in d["checks"]])
    print("AI calls:", llm.stats["live"] - before["live"], "live,", llm.stats["saved"] - before["saved"], "from saved answers")
    print(llm.export(llm.used), "answers in recorded/answers.json")
