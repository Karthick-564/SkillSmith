# Open questions

The plan uses the defaults, so nothing is blocked.

| # | Question | Default used in the plan | If you say otherwise |
|---|---|---|---|
| 1 | When is the next review, and how many days can each person give? | About 10 working days each | Use the cut line in `PLAN.md` |
| 2 | May other departments see the text of a team's rules, or only counts? | Only counts. Policies are readable by everyone | One line changes in the access rule |
| 3 | Does pushback ask the employee, the student, or both? | The employee first. They can choose "Ask the student instead" | The form stays the same; only the last step changes |
| 4 | Is a real login needed? | No. Keep the person picker and say so | About 2 more person-days [A] |
| 5 | Which demo leads: the law firm or the university? | Both stay, side by side | The other one becomes the second example |

## For the /legal workspace (`LEGAL_UI_PLAN.md`)

Nothing here blocks the plan. Each row has the default I will use.

| # | Question | Default | If you say otherwise |
|---|---|---|---|
| L1 | The earlier evidence-panel work for the normal endpoint is **uncommitted** on branch `evidence-panel` (`index.html`, `run.py`, `core/data.py`, `core/provenance.py`). What should happen to it? | Commit it to `evidence-panel` as a parked branch, never merged, so nothing is lost. The `/legal` work starts from `main` | "Discard": I restore those files from `main` and delete the branch |
| L2 | May I spend model calls on your Gemini key to record the demo's chat answers, once, in stage 5? | Yes, about 6 to 10 calls | The chat demo uses only slash commands, which need no AI |
| L3 | Personal overrides do not exist in the legal desk. Add them as a new item type? | Yes, as section 1 of the plan describes | Drop stage 3; every change goes to the lead |
