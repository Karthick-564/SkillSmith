"""Model client for any OpenAI-compatible API. Every answer is saved, so repeats are free and work offline."""
import hashlib, json, os, pathlib, re, sqlite3, threading, time, urllib.error, urllib.request

APP = pathlib.Path(__file__).resolve().parent.parent
VAR = APP / "var"
GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai"
_lock = threading.Lock()
_slots = threading.Semaphore(4)
stats = {"live": 0, "saved": 0, "note": ""}


class LLMError(Exception):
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
    elif get("OPENROUTER_API_KEY"):
        base, key, agent, editor = "https://openrouter.ai/api/v1", get("OPENROUTER_API_KEY"), "openai/gpt-oss-20b", "openai/gpt-oss-120b"
    else:
        base, key, agent, editor = GEMINI, get("GEMINI_API_KEY"), "gemini-3.5-flash-lite", "gemini-3.8-flash"
    agent = get("AGENT_MODEL", agent)
    return {"base": base.rstrip("/"), "key": key, "agent": agent, "editor": get("EDITOR_MODEL", editor or agent)}


def _db():
    VAR.mkdir(exist_ok=True)
    c = sqlite3.connect(VAR / "answers.db", timeout=20)
    c.execute("create table if not exists answers(k text primary key, v text)")
    return c


def _post(cfg, body):
    req = urllib.request.Request(cfg["base"] + "/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + cfg["key"]})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def _parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise ValueError("no JSON in the answer")
    return json.loads(m.group(0))


def ask(role, system, user, schema, sample=0):
    """role is 'agent' or 'editor'. Returns a dict that has every required field."""
    cfg = config()
    model = cfg[role]
    k = hashlib.sha256(json.dumps([model, system, user, schema, sample]).encode()).hexdigest()
    with _lock:
        c = _db()
        row = c.execute("select v from answers where k=?", (k,)).fetchone()
        c.close()
    if row:
        stats["saved"] += 1
        return json.loads(row[0])
    if not cfg["key"]:
        raise LLMError("No API key yet. Add GEMINI_API_KEY=... to the .env file in the project folder, then try again.")
    body = {"model": model, "temperature": 0,
            "messages": [{"role": "system", "content": system + "\nAnswer with one JSON object only."},
                         {"role": "user", "content": user}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "answer", "schema": schema}}}
    last = ""
    for attempt in range(7):
        try:
            with _slots:
                out = _parse(_post(cfg, body))
            missing = [f for f in schema["required"] if f not in out]
            if missing:
                raise ValueError("missing fields: " + ", ".join(missing))
            with _lock:
                c = _db()
                c.execute("insert or replace into answers values(?,?)", (k, json.dumps(out)))
                c.commit()
                c.close()
            stats["live"] += 1
            stats["note"] = ""
            return out
        except urllib.error.HTTPError as ex:
            msg = ex.read().decode("utf-8", "replace")
            last = f"{model}: HTTP {ex.code}: {msg[:300]}"
            daily = re.search(r"per ?day", msg, re.I)
            if ex.code == 429 and role == "editor" and cfg["agent"] != model and (daily or attempt >= 1):
                out = ask("agent", system, user, schema, sample)
                stats["note"] = f"{model} is out of quota, so {cfg['agent']} did this step."
                return out
            if ex.code == 429 and daily:
                raise LLMError(f"The daily free limit for {model} is used up. Set AGENT_MODEL in .env to another model.")
            if ex.code not in (429, 500, 502, 503, 504):
                raise LLMError(last)
            m = re.search(r"retry in ([\d.]+)s", msg)
            wait = min(float(m.group(1)) + 1 if m else 4 * (attempt + 1), 65)
            stats["note"] = f"Waiting {wait:.0f}s for the API rate limit"
            time.sleep(wait)
        except (ValueError, KeyError, IndexError, TypeError) as ex:
            last = f"{model} gave an unusable answer: {ex}"
        except OSError as ex:
            last = f"Cannot reach the model: {ex}"
            time.sleep(2)
    raise LLMError(last)
