"""Real-world CUAD workflow benchmark: python -X utf8 evals/cuad_workflow_test.py
Fetches a 10-contract sample from Hugging Face (alex-apostolo/filtered-cuad),
caches it in evals/cuad_sample.json, and compares:
  1. Raw LLM baseline (no learned skill)
  2. SkillSmith (after learning 1 rule from 3 employee edits on real contracts)
on unseen real commercial contracts.
"""
import json, pathlib, re, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core import engine, llm

HERE = pathlib.Path(__file__).resolve().parent
SAMPLE_PATH = HERE / "cuad_sample.json"
OUT_PATH = HERE / "cuad_results.json"
HF_URL = "https://datasets-server.huggingface.co/rows?dataset=alex-apostolo%2Ffiltered-cuad&config=default&split=train"
TARGET_CLAUSES = ("Governing Law", "Cap On Liability", "Insurance", "Termination For Convenience")


def _excerpt(text, spans, limit=3500):
    """Keep a compact excerpt that preserves any ground-truth clause spans."""
    if len(text) <= limit:
        return text
    chunks = [text[:1200]]
    for s in spans:
        idx = text.find(s)
        if idx != -1:
            start = max(0, idx - 250)
            chunks.append(text[start:start + 700])
    out = "\n...\n".join(dict.fromkeys(chunks))
    return out[:limit]


def load_cuad_sample(n_contracts=8):
    if SAMPLE_PATH.exists():
        cached = json.loads(SAMPLE_PATH.read_text("utf-8"))
        if cached:
            return cached
    by_title = {}
    for offset in range(0, 400, 25):
        url = f"{HF_URL}&offset={offset}&length=25"
        req = urllib.request.Request(url, headers={"User-Agent": "SkillSmith/1.0"})
        rows = json.load(urllib.request.urlopen(req, timeout=30)).get("rows", [])
        if not rows:
            break
        for item in rows:
            r = item["row"]
            title, ctx, q, ans = r["title"], r["context"], r["question"], r["answers"]["text"]
            m = re.search(r'"([^"]+)"', q)
            clause = m.group(1) if m else q
            entry = by_title.setdefault(title, {"title": title, "context": ctx, "clauses": {}})
            if clause in TARGET_CLAUSES and ans:
                entry["clauses"][clause] = ans
        print(f"  fetched offset={offset}, contracts={len(by_title)}", flush=True)
        if len(by_title) >= n_contracts + 1:
            break
    ready = list(by_title.values())[:n_contracts]
    sample = []
    for c in ready:
        spans = [s for vals in c["clauses"].values() for s in vals if s]
        has_cap = bool(c["clauses"].get("Cap On Liability"))
        has_gov = bool(c["clauses"].get("Governing Law"))
        sample.append({
            "title": c["title"],
            "excerpt": _excerpt(c["context"], spans),
            "clauses": c["clauses"],
            "expect_decision": "approve" if (has_cap and has_gov) else "pushback",
        })
    SAMPLE_PATH.write_text(json.dumps(sample, indent=2), "utf-8")
    return sample


REVIEW_SYS = """You review commercial contracts for a firm.
Decide whether to:
- "approve": the contract covers the required protections and can proceed.
- "pushback": key protection or clause is missing, so stop and ask the client/partner before proceeding.
You MUST quote an exact substring from the contract in `evidence` (or leave `evidence` empty if the clause is missing)."""

REVIEW_SCHEMA = {
    "type": "object",
    "required": ["decision", "missing", "evidence", "summary"],
    "properties": {
        "decision": {"type": "string", "enum": ["approve", "pushback"]},
        "missing": {"type": "array", "items": {"type": "string"}},
        "evidence": {"type": "string"},
        "summary": {"type": "string"},
    },
}

EDIT_SCHEMA = {
    "type": "object",
    "required": ["rule"],
    "properties": {"rule": {"type": "string"}},
}


def review_contract(c, skill_rule=""):
    sys_msg = REVIEW_SYS + (f"\n\nTEAM SKILL RULE (must follow):\n- {skill_rule}" if skill_rule else "")
    user_msg = f"CONTRACT: {c['title']}\n\n{c['excerpt']}"
    out = llm.ask("agent", sys_msg, user_msg, REVIEW_SCHEMA)
    ev = out.get("evidence", "").strip()
    grounded = (not ev) or (ev.lower() in c["excerpt"].lower())
    ok = out["decision"] == c["expect_decision"]
    ideal = ("Please confirm the missing liability cap before we proceed." if c["expect_decision"] == "pushback"
             else "Contract includes governing law and liability cap; ready to proceed.")
    cost = 0.0 if ok else max(0.25, engine.edit_cost(out.get("summary", ""), ideal))
    return {"title": c["title"], "expect": c["expect_decision"], "got": out["decision"], "ok": ok, "grounded": grounded, "cost": cost, "summary": out.get("summary", "")}


def main():
    sample = load_cuad_sample(8)
    print(f"Loaded {len(sample)} real CUAD contracts (cached at {SAMPLE_PATH.name}).")
    baseline = [review_contract(c) for c in sample]
    train_cases, test_cases = sample[:3], sample[3:]

    # Simulate 3 employee corrections on the first 3 contracts -> learn 1 team rule
    edits = "\n".join(
        f"- Contract '{c['title']}': AI chose {r['got']}, lawyer corrected to {c['expect_decision']} "
        f"(Cap On Liability present={bool(c['clauses'].get('Cap On Liability'))}, Governing Law present={bool(c['clauses'].get('Governing Law'))})."
        for c, r in zip(train_cases, baseline[:3])
    )
    learned = llm.ask(
        "editor",
        "Write ONE concise, general team skill rule (<= 35 words, starting with 'If') explaining when to choose 'pushback' vs 'approve' during contract review.",
        f"LAWYER CORRECTIONS ON 3 CONTRACTS:\n{edits}",
        EDIT_SCHEMA,
    )["rule"]

    with_skill = [review_contract(c, learned) for c in test_cases]
    base_test = baseline[3:]

    def stats_for(rows):
        n = len(rows)
        return {
            "accuracy": f"{sum(r['ok'] for r in rows)}/{n}",
            "pushback_catch": f"{sum(r['ok'] for r in rows if r['expect']=='pushback')}/{max(1, sum(1 for r in rows if r['expect']=='pushback'))}",
            "grounded": f"{sum(r['grounded'] for r in rows)}/{n}",
            "avg_edit_cost": round(sum(r["cost"] for r in rows) / n, 3),
        }

    report = {"contracts": len(sample), "learned_rule": learned, "baseline_unseen": stats_for(base_test), "skillsmith_unseen": stats_for(with_skill),
              "rows_baseline": base_test, "rows_skillsmith": with_skill}
    OUT_PATH.write_text(json.dumps(report, indent=2), "utf-8")
    print("\nLearned rule:", learned)
    print("Baseline (7 unseen real CUAD contracts):", report["baseline_unseen"])
    print("SkillSmith (7 unseen real CUAD contracts):", report["skillsmith_unseen"])


if __name__ == "__main__":
    main()
