# User journeys

Screens: **My work**, **Case**, **Approvals**, **Library**, **Kinds of work** (see `03_information_architecture.md`). In *Case*, the view name is in brackets. **H** = a person must stay in control. People and cases are invented.

## 1. Lawyer: contract for a client (L1)

| # | Ira does | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | Opens a new contract, writes the two names, confirms the conflict check | Case (decide) | Learning too much too early: only 3 questions | **H** |
| 2 | Before the meeting: prints or opens the questions | Case (capture) | Forgotten questions | – |
| 3 | Meets the client. **The app does nothing** | – | – | **H** |
| 4 | Pastes notes; checks each suggested fact beside its line | Case (extract) | Facts lost in notes | **H** confirms |
| 5 | Sees "2 things needed": warranty, delivery place. Answers one, marks the other "asked the client" | Case (extract) | Silent guesses | **H** |
| 6 | Picks a starting document. Sees side, law and date for each | Case (choose) | A seller's template used for a buyer | **H** |
| 7 | Reads the draft. Hovers a tag, sees the exact words. Rewrites one clause by typing | Case (draft) | Checking where things came from | **H** |
| 8 | Types "make the delivery clause shorter". Accepts the marked change | Case (draft, chat line) | Small edits by hand | **H** accepts |
| 9 | Sends it to the partner | Case (approve) | – | **H** partner |
| 10 | Client wants 45 days. Pastes the message; sees one change, its side effect and a new question | Case (revise) | One change breaks another clause | **H** |
| 11 | Tries to send. "The partner approved version 2. This is version 3" | Case (deliver) | The wrong version goes out | **H** |
| 12 | Approval again, client agrees, signing, close | Case | Scattered files | **H** signs |

## 2. Lawyer: due diligence report (L2)

| # | Step | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | Partner agrees the scope and the threshold | Case (decide) | Reading without a goal | **H** |
| 2 | Juniors add documents; facts appear with their lines | Case (extract) | Volume | **H** confirms |
| 3 | Rank issues, with a reason | Case (decide) | Over-reporting | **H** |
| 4 | Draft the report from confirmed findings | Case (draft) | Merging many writers | **H** partner |

**Limit:** several people reading at the same time is not possible in this version. One person works on one case at a time.

## 3. Credit analyst: new loan (F1)

| # | Step | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | Go on or stop | Case (decide) | Work on hopeless cases | **H** |
| 2 | Missing papers shown as "Needed", with who can give them | Case (extract) | Chasing | – |
| 3 | Ratios with formula and source | Case (compute) | Typing mistakes | **H** decides adjustments |
| 4 | Writes *why* the figures moved | Case (extract) | The most often missing part | **H** |
| 5 | Memo drafted, exceptions listed first | Case (draft) | Copied old text | **H** |
| 6 | Approver decides by amount | Approvals | Waiting without knowing for whom | **H** |

## 4. Credit analyst: yearly review (F2)

| # | Omar does | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | Opens My work: four reviews came **by themselves**, sorted by date | My work | Many due together | – |
| 2 | Quiet loan: ratio 3.0, limit 3.5. Gives the reason, saves "no change" | Case (compute, decide) | Long notes nobody reads | **H** rating |
| 3 | The lead approves. **No document is made** | Approvals | Useless paper | **H** |
| 4 | Loan in trouble: 4.2, limit 3.5, accounts 21 days late. The screen lists "ask the owner" | Case (compute) | Odd figures noticed too late | – |
| 5 | Calls the owner. Writes the reason | – | – | **H** |
| 6 | Chooses the rating and gives the reason **before** any AI text is shown | Case (decide) | Being led by the AI | **H** |
| 7 | Note drafted; goes to the credit approver, then to an independent reviewer | Case, Approvals | "Why did this come to me?" is answered on the page | **H** |

## 5. Claims adjuster: property claim (C1)

| # | Step | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | 31 new claims, sorted by urgency and deadline | My work | Missed deadlines | **H** decides who is first |
| 2 | Opens the list of rooms and photos before the visit | Case (capture) | Driving back for a photo | – |
| 3 | Visits the house | – | – | **H** |
| 4 | Adds notes on the phone; sees what is still missing **before leaving** | Case (capture, narrow) | Same | **H** |
| 5 | Report from confirmed facts; examiner checks | Case (draft), Approvals | Evening typing | **H** decides payment |

## 6. Claims adjuster: coverage doubt (C2)

| # | Step | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | Writes which facts do not fit. The form says "Facts only" | Case (decide) | Accusing wrongly | **H** |
| 2 | Letter "we need more time". The word "fraud" is stopped by a check | Case (draft) | Careless wording | **H** lead |
| 3 | Higher authority decides on cover | Approvals | – | **H** |
| 4 | Denial letter names the clause; legal approves | Case, Approvals | Template does not fit | **H** |
| 5 | An objection goes to someone new; earlier people cannot be chosen | Approvals | Judging one's own decision | **H** |

## 7. Lead: a learned way of working

| # | Nandini does | Screen | Pain removed | Control |
|---|---|---|---|---|
| 1 | Sees "1 suggestion from your team" | My work | Same comment on every draft | – |
| 2 | Reads: "3 lawyers, 3 clients, same change to *Delivery*" and the new sentence | Approvals | Nobody wrote the rule down | – |
| 3 | Looks at before and after, *when it applies*, *when not* | Approvals | Rules that are too broad | – |
| 4 | Reads "Tried on 6 past cases: fixes 3, breaks 0", and opens one | Approvals | Trusting a feeling | – |
| 5 | Sees what it affects: "new contracts for buyers; 2 open cases keep the old way" | Approvals | Surprises | – |
| 6 | Approves, changes the words (it is tried again), or says no with a reason | Approvals | – | **H** |
| 7 | Later: finds it in the Library with the names of the three lawyers; can go back one version | Library | – | **H** |

**What she never sees:** client names from cases she is not part of.
