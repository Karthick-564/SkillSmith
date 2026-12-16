"""Saved answers are found by the exact prompt. This test fails if any existing prompt changes, because the offline demo would then lose its answers.
To record a new baseline on purpose:  python tests/test_prompts.py --record"""
import hashlib, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import fake_model
from core import agent, data, engine, llm

BASE = HERE / "prompts.json"


def collect():
    """Every prompt sent while drafting all inbox emails, learning one rule and testing it on all saved cases."""
    seen = set()

    def spy(real):
        def f(*a, **k):
            seen.add(hashlib.sha256(json.dumps([a, k], sort_keys=True).encode()).hexdigest()[:16])
            return real(*a, **k)
        return f
    real = agent.ask, engine.ask, agent.chat, llm.embed
    agent.ask = engine.ask = spy(fake_model.ask)
    agent.chat, llm.embed = spy(fake_model.chat), lambda texts, model="": None
    try:
        w = engine.World()
        for m in data.INBOX:
            agent.handle(w, m, "sam" if m["dept"] == "exam-cell" else "tara")
        for mid, emp in (("m1", "priya"), ("m2", "arun"), ("m3", "meena")):
            m = next(x for x in data.INBOX if x["id"] == mid)
            d, reply = data.usual_fix(m["dept"], m["record"], m["text"])
            engine.capture(w, agent.handle(w, m, emp), emp, d, agent.restore(reply, m), m["name"], m["sid"])
        p = engine.propose(w, "exam-cell-revaluation", group=engine.groups(w)[0])
        engine.approve(w, p["id"])
        engine.policy_change(w, "exam-cell", data.POLICY_UPDATE)
    finally:
        agent.ask, engine.ask, agent.chat, llm.embed = real
    return sorted(seen)


class Prompts(unittest.TestCase):
    def test_existing_prompts_are_unchanged(self):
        self.assertEqual(collect(), json.loads(BASE.read_text()))


if __name__ == "__main__":
    if "--record" in sys.argv:
        BASE.write_text(json.dumps(collect(), indent=0))
        print("recorded", len(collect()), "prompts")
    else:
        unittest.main()
