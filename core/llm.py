"""Model client for any OpenAI-compatible API. Every answer is saved, so repeats are free and work offline."""
import functools, hashlib, json, os, pathlib, re, sqlite3, threading, time, urllib.error, urllib.request

APP = pathlib.Path(__file__).resolve().parent.parent
VAR = APP / "var"
NO_KEY = "No API key yet. Add GEMINI_API_KEY=... or GROQ_API_KEY=... to the .env file in the project folder, then try again."
GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai"
GROQ = "https://api.groq.com/openai/v1"
_lock = threading.Lock()
_slots = threading.Semaphore(4)
_busy = {}  # model -> time it may be tried again
stats = {"live": 0, "saved": 0, "note": ""}
used = {}  # key -> answer, for this run


class LLMError(Exception):
    pass


class Busy(LLMError):
    pass


def config():
    """Read on every call, so a key added to .env works without a restart."""
    env = {}
    for f in (APP.parent / ".env", APP / ".env"):
        if f.exists():
            for line in f.read_text("utf-8-sig").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip("\"'")

    def get(k, default=""):
        return env.get(k) or os.environ.get(k) or default

    if get("LLM_BASE_URL"):
        base, key, agent, editor = get("LLM_BASE_URL"), get("LLM_API_KEY"), "", ""
    elif get("GROQ_API_KEY") and get("PROVIDER", "gemini" if get("GEMINI_API_KEY") else "groq").lower() == "groq":
        base, key, agent, editor = GROQ, get("GROQ_API_KEY"), "openai/gpt-oss-20b", "openai/gpt-oss-120b"  # separate models, so separate daily limits
    elif get("OPENROUTER_API_KEY") and get("PROVIDER", "gemini" if get("GEMINI_API_KEY") else "openrouter").lower() == "openrouter":
        base, key, agent, editor = "https://openrouter.ai/api/v1", get("OPENROUTER_API_KEY"), "openai/gpt-oss-20b", "openai/gpt-oss-120b"
    else:
        base, key, agent, editor = GEMINI, get("GEMINI_API_KEY"), "gemini-3.1-flash-lite", "gemini-3.8-flash"
    agent = get("AGENT_MODEL", agent)
    return {"base": base.rstrip("/"), "key": key, "agent": agent, "editor": get("EDITOR_MODEL", editor or agent),
            "search": {"base": GEMINI, "key": get("GEMINI_API_KEY")}}


def _db():
    VAR.mkdir(exist_ok=True)
    c = sqlite3.connect(VAR / "answers.db", timeout=20)
    c.execute("create table if not exists answers(k text primary key, v text)")
    return c


def _post(cfg, body, path="/chat/completions"):
    req = urllib.request.Request(cfg["base"] + path, json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + cfg["key"], "User-Agent": "python-client/1.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.load(r)


def _parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise ValueError("no JSON in the answer")
    return json.loads(m.group(0))


def _key(*parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def _saved(k):
    with _lock:
        c = _db()
        row = c.execute("select v from answers where k=?", (k,)).fetchone()
        c.close()
    return json.loads(row[0]) if row else _recorded().get(k)


RECORDED = APP / "recorded" / "answers.json"  # in Git, so the demo also runs on a fresh copy without a key


@functools.lru_cache(1)
def _recorded():
    return json.loads(RECORDED.read_text("utf-8")) if RECORDED.exists() else {}


def export(answers):
    """Adds these answers to the recorded file. Only answers of the fictional demo belong here: the file is public."""
    out = {**_recorded(), **answers}
    RECORDED.parent.mkdir(exist_ok=True)
    RECORDED.write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(out.items())) + "\n}\n", "utf-8")
    _recorded.cache_clear()
    return len(out)


def _save(keys, out):
    with _lock:
        c = _db()
        c.executemany("insert or replace into answers values(?,?)", [(k, json.dumps(out)) for k in keys])
        c.commit()
        c.close()


def ask(role, system, user, schema, sample=0):
    """role is 'agent' or 'editor'. Returns a dict with every required field, plus '_model'.
    If the editor model is busy, the next one in its list takes over."""
    cfg = config()
    models = [cfg[role]]
    if role == "editor":
        models = list(dict.fromkeys([*models, *(["gemini-3.6-flash"] if cfg["base"] == GEMINI else []), cfg["agent"]]))
    first = _key(models[0], system, user, schema, sample)
    out = _saved(first)
    if out:
        stats["saved"] += 1
        used[first] = out
        return out
    if not cfg["key"]:
        raise LLMError(NO_KEY)
    ready = [m for m in models if _busy.get(m, 0) < time.time()] or models[-1:]
    for m in ready:
        try:
            out = {**_call(cfg, m, system, user, schema, tries=1 if m != models[-1] else 7), "_model": m}
            _save({first, _key(m, system, user, schema, sample)}, out)
            used[first] = out
            stats["live"] += 1
            stats["note"] = ""
            return out
        except Busy as ex:
            if m == ready[-1]:
                raise LLMError(str(ex))
            _busy[m] = time.time() + 300
            stats["note"] = f"{m} is busy, trying the next model"


def _call(cfg, model, system, user, schema, tries):
    body = {"model": model, "temperature": 0,
            "messages": [{"role": "system", "content": system + "\nAnswer with one JSON object only."},
                         {"role": "user", "content": user}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "answer", "schema": schema}}}

    def read(res):
        out = _parse(res["choices"][0]["message"]["content"])
        missing = [f for f in schema["required"] if f not in out]
        if missing:
            raise ValueError("missing fields: " + ", ".join(missing))
        return out
    return _request(cfg, model, body, read, tries)


def chat(messages, tools, sample=0):
    """One turn of the agent's tool loop. The model must call at least one tool. Returns the message to append, and real token counts."""
    cfg = config()
    k = _key(cfg["agent"], "chat", messages, tools, sample)
    out = _saved(k)
    if out:
        stats["saved"] += 1
        return out["message"], out["tokens"]
    if not cfg["key"]:
        raise LLMError(NO_KEY)

    def read(res):
        m = res["choices"][0]["message"]
        if not m.get("tool_calls"):
            raise ValueError("no tool call")
        # extra fields inside tool_calls (Gemini's thought signature) must be sent back unchanged
        return {"message": {"role": "assistant", "content": m.get("content") or "", "tool_calls": m["tool_calls"]},
                "tokens": (res.get("usage") or {}).get("total_tokens", 0)}
    out = _request(cfg, cfg["agent"], {"model": cfg["agent"], "temperature": 0, "messages": messages, "tools": tools, "tool_choice": "required"}, read, 7)
    _save([k], out)
    stats["live"] += 1
    stats["note"] = ""
    return out["message"], out["tokens"]


EMBED = "gemini-embedding-001"  # beat gemini-embedding-2 in evals/search_test.py


def embed(texts, model=EMBED):
    """Vectors for meaning-based search, saved per text. Returns None when the provider has no embeddings, so search falls back to keywords."""
    cfg = config()["search"]
    keys = [_key(model, "embed", t) for t in texts]
    got = {k: _saved(k) for k in set(keys)}
    todo = {k: t for k, t in zip(keys, texts) if not got[k]}
    if todo and not cfg["key"]:
        return None
    items = list(todo.items())
    for i in range(0, len(items), 50):
        part = items[i:i + 50]
        vecs = _request(cfg, model, {"model": model, "input": [t for _, t in part], "dimensions": 768}, lambda res: [d["embedding"] for d in sorted(res["data"], key=lambda d: d.get("index", 0))], 5, "/embeddings")
        for (k, _), v in zip(part, vecs):
            n = sum(x * x for x in v) ** .5 or 1
            got[k] = [round(x / n, 5) for x in v]
            _save([k], got[k])
        stats["live"] += 1
    return [got[k] for k in keys]


def _request(cfg, model, body, read, tries, path="/chat/completions"):
    last, slips = "", 0
    for attempt in range(tries):
        wait = 0
        try:
            with _slots:
                return read(_post(cfg, body, path))
        except urllib.error.HTTPError as ex:
            msg = ex.read().decode("utf-8", "replace")
            last = f"{model}: HTTP {ex.code}: {msg[:300]}"
            if ex.code == 429 and re.search(r"per ?day", msg, re.I):
                raise Busy(f"The daily free limit for {model} is used up. Set AGENT_MODEL in .env to another model.")
            if ex.code == 400 and "failed_generation" in msg:  # the model answered in plain text or wrote a broken tool call
                slips += 1
                if slips > 2:
                    break
                body = {**body, "messages": [*body["messages"], {"role": "user", "content": "Answer only by calling one of the tools."}]}
                continue
            if ex.code not in (429, 500, 502, 503, 504):
                raise LLMError(last)
            m = re.search(r"(?:retry|try again) in (?:(\d+)m)?([\d.]+)s", msg)
            wait = min(int(m.group(1) or 0) * 60 + float(m.group(2)) + 1 if m else 4 * (attempt + 1), 65)
        except (ValueError, KeyError, IndexError, TypeError) as ex:
            last = f"{model} gave an unusable answer: {ex}"
        except OSError as ex:
            last, wait = f"Cannot reach {model}: {ex}", 2
        if wait and attempt + 1 < tries:
            stats["note"] = f"Waiting {wait:.0f}s for the API"
            time.sleep(wait)
    raise Busy(last)
