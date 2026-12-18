# Options

| | **A. Add more work types to today's `/legal`** | **B. One small engine that reads workflow files** | **C. A free agent that plans its own steps** |
|---|---|---|---|
| Idea | Keep `flow.py` and add entries to `WORKTYPES` | New engine with about ten stage blocks. Reuse the tested functions of both halves | Give the AI tools and a goal; it decides the path |
| Branches, dates, several approvers | No: needs new code each time | **Yes, as data** | Depends on the model each time |
| Shows "not one fixed workflow" | Weakly: same straight line with other words | **Strongly**: two very different files, same code | Strongly, but hard to trust |
| Missing facts, gates, audit | Partly | **By code** | Hard to guarantee |
| Offline demo from saved answers | Yes | Yes: few, fixed prompts | Poor: one changed step changes every later prompt |
| Fit for two juniors | Easy | Good: JSON files and small modules can be split | Hard to debug |
| Risk | Reviewers say "still fixed" | The engine grows too large | Unpredictable in front of reviewers |
| Effort [A] | 2–3 person-days | 9–11 person-days | Unknown |

## Recommendation: B, built beside the old pages

1. It answers the reviewers directly: **the proof is two workflow files and one engine**.
2. It joins our two halves: stages and facts from `/legal`, tested learning from `/app`.
3. Fixed paths suit known work, and AI is still used inside stages ([research](01_research.md), section 1).
4. The old pages stay untouched, so there is a working demo from the first hour.

**How we keep B small**

- About ten stage blocks. If a workflow needs an eleventh, we first try a `decide` step done by a person.
- One tiny condition language, written as JSON. No Python in workflow files.
- No visual designer, no parallel branches, no plug-in system.
- If time runs out, B falls back to A's level: the same files, with a straight path.

**Rejected:** a ready-made workflow library (Camunda, Temporal, LangGraph). They solve scale, which we do not have, and add dependencies that the brief rules out.
