# Brief for the UI designer

**Users:** lawyers, credit analysts, leads and approvers. Not developers. They must never see JSON, "AI model", "token" or "prompt".

**The main rule:** one page for all workflows. Stage names, questions and labels come from the workflow file. Only the *block* decides the layout, so design **ten stage views, not one page per job**.

## Objects and states

| Object | States |
|---|---|
| Case | Waiting for you · waiting for someone else · running · closed |
| Stage | Done · now · next · skipped (with reason) · not reached |
| Fact | Suggested · confirmed · sources disagree · not known yet · not needed |
| Block | New · changed · needs a look (a fact changed) · breaks a policy · accepted |
| Change request | Open · accepted · refused · became a question |
| Approval | Not asked · waiting · approved · **no longer valid** (what changed) · changes asked |
| Rule suggestion | Collecting · testing · rejected (why) · waiting for the lead · live |

## The ten stage views

| Block | The person sees |
|---|---|
| capture | Questions to ask, then a place for notes and files |
| extract | Facts beside their source lines; "Needed from you" |
| choose | A few options, with side, law, date and reason |
| compute | Results with the formula and the source of each number |
| draft | Blocks with sources; warnings beside the text |
| revise | Who asked · before and after · what else it affects · accept or refuse |
| decide | Evidence, the choices, a reason field |
| approve | Exactly one version, changes since the last one, approve or send back |
| deliver | Valid approvals, then "I have sent it". The app does not send |
| file | What was kept |

## Journeys to design

| Who | Journey |
|---|---|
| Lawyer | Prepare questions → paste notes → confirm facts → answer gaps → read draft → send to partner → client's changes → approval again → sign |
| Partner | Open a request → see only what changed → approve or comment |
| Credit analyst | "Due this month" → figures → test result → rating and reason → done (quiet), or note → approver → independent review |
| Approver | Why it came to me (amount, breach) → evidence → decide |
| Lead | Suggested rule → whose edits → before and after → test result → approve or decline |

**Three moments that must be very clear:** what is missing and why; *why sending is refused* after a change; that a client's wish was **not** learned.

## Learning must not feel like work

After an edit, one quiet line: "Kept for this client only · change". No pop-ups and no forms.

## Constraints

- Plain HTML, CSS and JavaScript. No build step, no outside fonts or libraries; it must work offline.
- Laptop first, usable on a phone. Keyboard use, visible focus, state never by colour alone.
- Every AI text is marked as a draft, and shows its sources.
- Always visible: "Fictional data. Not legal or financial advice. A person must check every document."
- Waiting for AI can take several seconds: show what is happening, and keep the page usable.
- If the AI is not available, every stage can still be done by hand.
- Show who you are and your role. The picker is for the demo only.

**Read first:** `06_workflows_configured.md`, then the demo in `09_mvp_plan.md`.
