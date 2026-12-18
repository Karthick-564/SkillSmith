"""Work on any kind of case: the workflow is a file, the engine is shared. This is the only part the server calls."""
from . import library, view
from .engine import Stale, act
from .world import Hidden, Work, lock

READ = {"state": lambda w, q: view.state(w, q["who"]), "case": lambda w, q: view.case(w, q["who"], q.get("id", "")), 
        "library": lambda w, q: {**view.library(w, q["who"]), "form": library.form(w, q["who"]), "hints": library.hints(w, q["who"]), "news": library.news(w, q["who"])},
        "item": lambda w, q: {**view.item(w, q["who"], q.get("id", "")), "raw": library.raw(w, w.items[q["id"]]), "may": library.may(w, q["who"], w.items[q["id"]])}, "definitions": lambda w, q: view.kinds(w, q["who"]),
        "firm": lambda w, q: library.firm(w, q["who"]), "team": lambda w, q: library.team(w, q["who"])}


def guard(f):
    """(HTTP code, answer). One place turns every refusal into words."""
    try:
        return 200, f()
    except Hidden as ex:
        return 404, {"error": str(ex)}
    except PermissionError as ex:
        return 403, {"error": str(ex)}
    except Stale:
        return 409, {"error": "Somebody changed this in the meantime. Here is the new version. Your text is still in the box."}
    except (ValueError, KeyError, TypeError, AttributeError) as ex:
        return 400, {"error": str(ex) if isinstance(ex, ValueError) else "That request was not understood."}


def get(w, name, q):
    if q.get("who") not in w.people:
        return 403, {"error": "Unknown person."}
    if name not in READ:
        return 404, {"error": "not found"}
    with lock:
        return guard(lambda: READ[name](w, q))


def post(w, b):
    if str(b.get("action")).startswith("lib_"):
        return guard(lambda: library.act(w, b))

    def run():
        i = act(w, b)
        with lock:
            # after a decision the case may no longer be this person's to see
            return {"case": view.case(w, b["who"], i) if i and view.G.may_see(w, b["who"], w.cases[i]) else None}
    return guard(run)
