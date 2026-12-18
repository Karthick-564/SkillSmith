"""Real-world LegalBench (ContractNLI) workflow benchmark:
  python -u -X utf8 evals/legalbench_workflow_test.py
Fetches 12 real NDA excerpts (6 Yes, 6 No) from nguha/legalbench
(`contract_nli_notice_on_compelled_disclosure`, split=test), caches them in
evals/legalbench_sample.json, and compares Raw LLM vs SkillSmith (1 learned rule)
on 9 unseen real cases.
"""
import json, pathlib, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core import engine, llm

HERE = pathlib.Path(__file__).resolve().parent
SAMPLE_PATH = HERE / "legalbench_sample.json"
OUT_PATH = HERE / "legalbench_results.json"
HF_URL = "https://datasets-server.huggingface.co/rows?dataset=nguha%2Flegalbench&config=contract_nli_notice_on_compelled_disclosure&split=test"


def load_sample():
    if SAMPLE_PATH.exists():
        cached = json.loads(SAMPLE_PATH.read_text("utf-8"))
        if cached:
            return cached
    yes, no = [], []
    for offset in range(0, 200, 50):
        req = urllib.request.Request(f"{HF_URL}&offset={offset}&length=50", headers={"User-Agent": "SkillSmith/1.0"})
        rows = json.load(urllib.request.urlopen(req, timeout=20)).get("rows", [])
        if not rows:
            break
        for item in rows:
            r = item["row"]
            rec = {"id": r["index"], "document": r["document_name"], "text": r["text"], "answer": r["answer"],
                   "expect": "approve" if r["answer"] == "Yes" else "pushback"}
            if r["answer"] == "Yes" and len(yes) < 6:
                yes.append(rec)
            elif r["answer"] == "No" and len(no) < 6:
                no.append(rec)
        if len(yes) == 6 and len(no) == 6:
            break
    # Interleave so train[:3] has both Yes and No
    sample = [x for pair in zip(yes, no) for x in pair]
    SAMPLE_PATH.write_text(json.dumps(sample, indent=2), "utf-8")
    return sample


SYS = """You review NDA clauses for a firm.
Decide whether to:
- "approve": the NDA meets the firm's compliance standard.
- "pushback": a required protection is missing or too vague, so ask the client to revise it.
Quote an exact substring from the clause in `evidence` (or empty string if missing)."""

SCHEMA = {
    "type": "object",
    "required": ["decision", "evidence", "note"],
    "properties": {
        "decision": {"type": "string", "enum": ["approve", "pushback"]},
        "evidence": {"type": "string"},
        "note": {"type": "string"},
    },
}


def review(case, rule=""):
    s = SYS + (f"\n\nTEAM SKILL RULE (must follow):\n- {rule}" if rule else "")
    out = llm.ask("agent", s, f"DOCUMENT: {case['document']}\n\nCLAUSE:\n{case['text']}", SCHEMA)
    ev = out.get("evidence", "").strip()
    grounded = (not ev) or (ev.lower() in case["text"].lower())
    ok = out["decision"] == case["expect"]
    ideal = ("Please add a requirement for prompt prior notice before compelled disclosure."
             if case["expect"] == "pushback" else "Notice-on-compelled-disclosure clause is present; approved.")
    cost = 0.0 if ok else max(0.25, engine.edit_cost(out.get("note", ""), ideal))
    return {"id": case["id"], "expect": case["expect"], "got": out["decision"], "ok": ok, "grounded": grounded, "cost": cost}


def main():
    sample = load_sample()
    print(f"Loaded {len(sample)} real LegalBench NDA cases.", flush=True)
    baseline = [review(c) for c in sample]
    train, test = sample[:3], sample[3:]
    edits = "\n".join(
        f"- Doc '{c['document']}': AI chose {r['got']}, lawyer corrected to {c['expect']} (requires notice on compelled disclosure={c['answer']}).\n  Text: {c['text'][:240]}"
        for c, r in zip(train, baseline[:3])
    )
    rule = llm.ask(
        "editor",
        "Write ONE concise team skill rule (<= 35 words, starting with 'If') for reviewing NDA compelled-disclosure clauses.",
        f"LAWYER CORRECTIONS ON 3 CASES:\n{edits}",
        {"type": "object", "required": ["rule"], "properties": {"rule": {"type": "string"}}},
    )["rule"]
    with_skill = [review(c, rule) for c in test]
    base_test = baseline[3:]

    def stats(rows):
        n = len(rows)
        return {
            "accuracy": f"{sum(r['ok'] for r in rows)}/{n}",
            "pushback_catch": f"{sum(r['ok'] for r in rows if r['expect']=='pushback')}/{sum(1 for r in rows if r['expect']=='pushback')}",
            "grounded": f"{sum(r['grounded'] for r in rows)}/{n}",
            "avg_edit_cost": round(sum(r["cost"] for r in rows) / n, 3),
        }

    report = {"total": len(sample), "unseen": len(test), "learned_rule": rule,
              "baseline_unseen": stats(base_test), "skillsmith_unseen": stats(with_skill)}
    OUT_PATH.write_text(json.dumps(report, indent=2), "utf-8")
    print("Learned rule:", rule)
    print(f"Baseline ({len(test)} unseen LegalBench cases):", report["baseline_unseen"])
    print(f"SkillSmith ({len(test)} unseen LegalBench cases):", report["skillsmith_unseen"])


if __name__ == "__main__":
    main()
