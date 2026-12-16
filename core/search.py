"""Policy and precedent search: by meaning (embeddings), or by keywords (SQLite full-text search) when there are no embeddings."""
import re, sqlite3
from . import llm

STOP = set("the a an to of for and or my i is in it on be with this that please was can have".split())
NOT_COVERED = 0.59  # below this, no clause matches. Chosen and checked in evals/search_test.py


def words(t):
    return set(re.findall(r"[a-z0-9]+", t.lower())) - STOP


def keyword(docs, query):
    """IDs by BM25, best first. Only documents that share a word with the query."""
    q = words(query)
    if not q or not docs:
        return []
    try:
        c = sqlite3.connect(":memory:")
        c.execute("create virtual table d using fts5(id unindexed, body, tokenize='porter unicode61')")
        c.executemany("insert into d values(?,?)", docs.items())
        rows = c.execute("select id from d where d match ? order by bm25(d), id", (" OR ".join(f'"{w}"' for w in sorted(q)),)).fetchall()
        c.close()
        return [r[0] for r in rows]
    except sqlite3.OperationalError:  # this Python has no FTS5
        score = {k: len(q & words(v)) for k, v in docs.items()}
        return sorted((k for k in docs if score[k]), key=lambda k: -score[k])


def meaning(docs, query):
    """{id: similarity from -1 to 1}, or {} when embeddings are not available."""
    vecs = llm.embed([query, *docs.values()]) if docs and query.strip() else None
    if not vecs:
        return {}
    return {k: sum(a * b for a, b in zip(vecs[0], v)) for k, v in zip(docs, vecs[1:])}


def rank(docs, query):
    """[(id, similarity or None)], best first. Uses meaning; falls back to keywords when there are no embeddings.
    Joining the two was tested and was worse on policies this short (see evals/search_test.py)."""
    sim = meaning(docs, query)
    if sim:
        return [(k, round(sim[k], 3)) for k in sorted(docs, key=lambda k: (-sim[k], k))]
    kw = keyword(docs, query)
    return [(k, None) for k in kw + [k for k in docs if k not in kw]]
