# Build plan

Days are person-days and **guesses [A]**. A is experienced, B and C are juniors.

## 1. The honest sum

| Part | Days |
|---|---|
| Work under the pages: safe base 1.0, engine 1.5, contract 2.0, loan review 1.0, learning 1.5, recording 1.0 | 8.0 |
| This design, all of it (section 2) | 9.0 |
| **All** | **17.0** |
| We have: 3 people for 3 to 4 days | 9 to 12 |

`docs/design/09_mvp_plan.md` said 11.0 days with simple pages included. The organisation of the data, which the reviewers ask for most, costs more than was planned there. **So this plan replaces that one: the learning loop in `/work` moves after the cut line.** Until then it is shown in `/app`, where it already works.

## 2. Stages

Each stage ends with all tests passing and a demo that works. `/legal` and `/app` keep running all the time.

| # | Stage | Days | Who | You can show |
|---|---|---|---|---|
| U0 | **Frame**: colours, helpers, safe file route, two invented server answers to build against | 0.5 | B | An empty but correct page |
| U1 | **Work**: My work, case, step list, facts form, figures, decision, simple step views, approvals | 2.0 | B | Both workflows clicked through, no AI |
| U2 | **Document**: clauses, edit, tags, marked changes, chat line, "cannot send" | 1.5 | B | Notes → draft → client's change → second approval |
| U3 | **Organisation**: "used" panel, Library with coverage, item page, kinds of work as a list | 1.5 | C | Everything the organisation knows, and where it was used |
| | **CUT LINE**: 5.5 days of pages + 6.5 under them (no learning; 1.0 for recording and rehearsal) = **12.0** | | | |
| U4 | **Changing the library**: by chat and by hand, "just for me", note after an edit | 1.5 | C, A | "Always offer a price cut" becomes a checked proposal |
| U5 | **Ways of working to approve** (needs the learning loop, 1.5) | 1.0 | B | Three lawyers' corrections become one tested rule |
| U6 | **Polish**: map, dark theme, search, shortcuts | 1.0 | C | |

**Four days reach the cut line with no spare time.** If we are late, drop in this order: coverage by document part → phone layout of the Library → the page for one item (use the card) → chat line (Edit and the client's message stay). **Never drop:** gates and the refusal to send, the facts form, the used panel, coverage by step, direct editing.

**With only 3 days:** the contract with AI and the used panel. The loan review is clicked through with numbers but without its AI note. No Library page except coverage.

## 3. Four days, three people

| Day | A (engine) | B (pages) | C (data, then organisation) |
|---|---|---|---|
| 1 | Faults F1 and F2; engine start | U0, start U1 | Workflow files with the 8 additions; people, rules, examples |
| 2 | Engine done; gates and versions | U1 | Formulas, loan note, checks |
| 3 | Draft and change requests | U2 | U3: used panel, coverage |
| 4 | Recording; fixes | U2 done; fixes | U3 done; rehearsal |

| Days | A | B | C |
|---|---|---|---|
| Under the pages | 1.0 + 1.5 + 1.0 (contract) | – | 1.0 (contract) + 1.0 (loan) |
| Pages | – | 4.0 | 1.5 |
| Recording, rehearsal | 0.5 | – | 0.5 |
| **Sum** | **4.0** | **4.0** | **4.0** |

**So that nobody waits:** on day 1, A and B write the two invented server answers (contract, loan) together. B builds against them; A makes the engine give the same shape. One test compares both.

## 4. Tests

| # | Test | How |
|---|---|---|
| UT1 | **Two workflows, one page**: every step of the contract and of the loan review is drawn, with the right view, questions and buttons | A browser page `web/work/test.html` draws all invented answers and lists pass or fail |
| UT2 | A third tiny workflow with 3 steps and unknown names is drawn after adding one file | Same page |
| UT3 | The page code contains no workflow, step, fact or document name | Python: read all IDs and names from `workflows/*.json`, search in `web/work/*.js`. Names that are ordinary words, such as `draft`, are allowed only as a block name |
| UT4 | Each role sees only its buttons, and the same action sent directly gets 403 or 404 | Python, all roles × all actions |
| UT5 | An author cannot approve; after a change, sending is refused | Python |
| UT6 | `<script>` in notes, names and file names is shown as text | Python for the data, test page for the drawing |
| UT7 | Coverage: one gap, one old item, one unused drawer are found, for two workflows | Python |
| UT8 | A tag is solid only if code supplied or found the source | Python |
| UT9 | The route for page files refuses `../` and names not on the list | Python |
| UT10 | A file without a label is refused, naming the place | Python |
| UT11 | Typing keeps focus and text while an AI answer arrives | By hand |
| UT12 | 320, 840 and 1280 px; keyboard only; 200% zoom; dark theme when built | By hand, with a list |
| UT13 | All 91 old tests pass; `python run.py` works offline from the recorded answers | Before each push |

## 5. Demo, 5 minutes

| Time | Show | Say |
|---|---|---|
| 0:00 | Library: coverage of the contract. One gap, one old item | "This is what the team knows, where it is used, and what is missing." |
| 0:40 | A contract, Client meeting | "The app takes no part here. It prepares the questions." |
| 1:00 | Notes pasted. Facts with their lines. **Two things are missing** | "It asks before it writes." |
| 1:35 | The draft. Point at a tag, then a card in the panel. Change one clause by hand, one by chat | "Solid: the app put it there. Dashed: only the AI says so." |
| 2:30 | The client wants 45 days. Accept. **Sending is refused.** Nandini sees only the change, approves | "An approval counts for one version." |
| 3:20 | Switch to Omar. **Same page, other work**: a date started it, figures, 4.2 against 3.5, his decision and reason, no AI suggestion | "We did not build a second page. One file is different." |
| 4:10 | Add one small step to the workflow file, reload, open a new case: the step is there | "A new kind of work needs no new page." |
| 4:35 | `/app`: a correction that became a tested rule | "The learning part works here, and moves into this page next." |
| 4:50 | Limits | "Invented data, simulated users, no login, no legal or financial advice." |

## 6. Checks with people and by ourselves

**Five-second test** (3 to 5 people who did not build it). Show the Case screen for five seconds, hide it, and ask:
1. What is this page for? 2. What should you do next? 3. What was on the right side?

*Good enough:* most people name the document or the missing facts, and say that the right side shows what was used. Such a small group shows big problems only. It proves nothing.

**Tasks to walk through**, one person per role, speaking aloud, no help:

| Who | Task | Watch for |
|---|---|---|
| Lawyer | "What do you still need from the client?" | Found without opening another screen |
| Lawyer | "Which rule is behind the payment clause? Is it a rule or a habit?" | Tells *must follow* from *how we do it* |
| Lawyer | "Make the delivery clause shorter, in two ways" | Finds Edit and the chat line |
| Lawyer | "Send the changed contract" | Understands why it is refused |
| Analyst | "Why does this loan go to Grace?" | Reads the reason |
| Analyst | "Where does 4.2 come from?" | Opens the formula |
| Lead | "What is missing in our knowledge for contracts?" | Reads the gap in the coverage |
| Any | "What does a dashed outline mean?" | Says "the AI says so", not "wrong" |

**Pass over the ten usability heuristics** ([NN/g](https://www.nngroup.com/articles/ten-usability-heuristics/)), two people, separately, then together:

| Heuristic | We look at |
|---|---|
| Status is visible | "Waiting for …" on each case; AI work in progress |
| Words of the user | No word from the left column in `05_design_system.md`, section 5 |
| Control and freedom | Undo, "Forget it", older versions |
| Consistency | Same icon and name for a type on all screens |
| Prevent errors | Cannot send; input types; changed number is marked |
| Recognise, not recall | Source words on hover; reasons beside questions |
| Fast for experts | Shortcuts, search |
| Nothing too much | No empty source rows; at most one main button per screen |
| Help with errors | What, why, what to do |
| Help | One short line in each empty screen |
