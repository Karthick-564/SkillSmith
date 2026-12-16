"""Does better search find the right policy clause?   python -X utf8 evals/search_test.py
30 questions with one right clause, and 10 that the policy does not cover. Questions were written before any result was seen.
The "not covered" threshold is chosen on the even questions only and reported on the odd ones."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from core import data, llm, search

Q = [  # (department, question, right clause or "")
    ("exam-cell", "How long do I have to ask for my paper to be checked again?", "E1"),
    ("exam-cell", "I am two weeks late, can you still take my application?", "E1"),
    ("exam-cell", "What is the last date to apply after marks are out?", "E1"),
    ("exam-cell", "Did I miss the cut-off for a recheck?", "E1"),
    ("exam-cell", "How much money do I need for one subject?", "E2"),
    ("exam-cell", "What does revaluation cost?", "E2"),
    ("exam-cell", "Is there a charge per paper?", "E2"),
    ("exam-cell", "Can my chemistry lab exam be marked again?", "E3"),
    ("exam-cell", "I did badly in the workshop practical, please re-mark it.", "E3"),
    ("exam-cell", "Which types of exam are eligible?", "E3"),
    ("exam-cell", "I want all five of my subjects re-marked.", "E4"),
    ("exam-cell", "What is the maximum number of papers I may apply for?", "E4"),
    ("exam-cell", "My application was accepted. What paperwork comes next?", "E5"),
    ("exam-cell", "Where do I fill in the form?", "E5"),
    ("exam-cell", "I think the examiner added my marks wrongly.", "E6"),
    ("exam-cell", "The sum of my question scores does not match the final number.", "E6"),
    ("exam-cell", "Is there something cheaper than a full re-mark that only checks addition?", "E6"),
    ("exam-cell", "I would like to see what I wrote in the exam.", "E7"),
    ("exam-cell", "Can I get a photocopy of my paper?", "E7"),
    ("exam-cell", "How do I view my script?", "E7"),
    ("hostel-office", "I moved in last week, can I shift already?", "H1"),
    ("hostel-office", "How long must I stay before asking for another room?", "H1"),
    ("hostel-office", "What is the minimum stay?", "H1"),
    ("hostel-office", "Is there any free bed in Block A?", "H2"),
    ("hostel-office", "The building I want is full. What then?", "H2"),
    ("hostel-office", "I shifted in August. May I shift again this term?", "H3"),
    ("hostel-office", "How many times can I swap rooms?", "H3"),
    ("hostel-office", "What do I pay to move?", "H4"),
    ("hostel-office", "Is shifting free of cost?", "H4"),
    ("hostel-office", "Price of changing to another block?", "H4"),
    ("exam-cell", "When does the library close on Sundays?", ""),
    ("exam-cell", "Can you send my degree certificate to my home address?", ""),
    ("exam-cell", "I lost my ID card. How do I get a new one?", ""),
    ("exam-cell", "Please change my exam centre to another city.", ""),
    ("exam-cell", "How do I apply for a scholarship?", ""),
    ("exam-cell", "I need a seat in the swimming class.", ""),
    ("hostel-office", "The mess food made me ill.", ""),
    ("hostel-office", "My ceiling fan is broken.", ""),
    ("hostel-office", "Can my parents stay overnight as guests?", ""),
    ("hostel-office", "What time does the main gate close?", "")]


def old(docs, q):  # the search in the first version: shared words, no meaning
    a = search.words(q)
    return sorted(docs, key=lambda c: -len(a & search.words(docs[c])))


def both(docs, q):
    """Reciprocal rank fusion of keywords and meaning."""
    sim, score = search.meaning(docs, q), dict.fromkeys(docs, 0)
    for order in (search.keyword(docs, q), sorted(sim, key=lambda k: -sim[k])):
        for i, k in enumerate(order):
            score[k] += 1 / (60 + i)
    return sorted(docs, key=lambda k: -score[k])


def main():
    llm.embed(list({t for _, q, _ in Q for t in [q]} | {c for d in data.POLICIES.values() for c in d.values()}))
    ways = {"Shared words (first version)": old, "Keywords (BM25)": lambda d, q: [*search.keyword(d, q), *[k for k in d if k not in search.keyword(d, q)]],
            "Keywords + meaning": both, "Meaning (used)": lambda d, q: [x[0] for x in search.rank(d, q)]}
    out, good = {}, [x for x in Q if x[2]]
    for name, f in ways.items():
        pos = [f(data.POLICIES[d], q).index(c) for d, q, c in good]
        out[name] = {"first": sum(p == 0 for p in pos), "top3": sum(p < 3 for p in pos), "of": len(good)}
        print(f"{name:32} right clause first {out[name]['first']}/{len(good)}   in top 3 {out[name]['top3']}/{len(good)}", [good[i][1] for i, p in enumerate(pos) if p >= 3])
    top = [(max(search.meaning(data.POLICIES[d], q).values()), bool(c)) for d, q, c in Q]
    tune, test = top[::2], top[1::2]
    def right(s, t): return sum((v >= t) == ok for v, ok in s)
    th = max((x / 200 for x in range(200)), key=lambda t: (right(tune, t), -t))
    out["not covered"] = {"threshold": th, "tune": [right(tune, th), len(tune)], "test": [right(test, th), len(test)]}
    print("not covered:", out["not covered"])
    print("   covered    ", sorted(round(v, 3) for v, ok in top if ok)); print("   not covered", sorted(round(v, 3) for v, ok in top if not ok))
    (pathlib.Path(__file__).parent / "search_results.json").write_text(json.dumps(out, indent=1), "utf-8")


if __name__ == "__main__":
    main()
