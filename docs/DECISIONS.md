# Decisions

| Choice | Other option | Reason |
|---|---|---|
| The agent looks facts up with native tool calls, and finishes by calling `submit_reply` | Give it the whole record in the prompt | A skill can now teach steps ("check the payment first"), and the trace shows what was really checked |
| The server decides which student a tool may read. The model never supplies a student ID | Let the model pass an ID | A wrong or malicious email cannot open another student's record |
| Every decision except escalate is refused until the record was looked up | Trust the prompt | It is checked by code. Two models asked students for facts the office already had |
| A clause cited by a live rule is always in the context | Rely on search | In the first version a missing clause made the self-check reject good rules |
| Search by meaning only | Keywords + meaning | Tested on 30 questions: the mix was worse on policies this short. See `evals/search_test.py` |
| If no clause is close enough, the agent may not approve or deny on policy alone | Always answer | A wrong confident answer is worse than asking a person |
| A failed proposal gets one more attempt, and the editor sees which saved cases went wrong | Loosen the test | The test stays as strict as before. Sealed cases are never shown |
| New skill rules are tested without precedents | Test with everything on | Otherwise a precedent hides the problem that the rule should fix |
| Order: organisation rules, matching precedent, skill rule or personal correction, policy | Skill first | An exception has to beat the normal rule, or it is useless |
| A lead must write "applies only when…" to approve a precedent | One-click approval | Without a condition, an exception spreads to similar cases |
| The agent must judge each shown precedent before it decides, and code checks that it did | Mention precedents in the prompt | Two Groq models ignored a precedent that was in their context |
| A changed clause takes its precedents out of use until a lead confirms them | Keep using them | The exception may no longer make sense |
| Roles are checked on the server | Hide buttons only | Hidden buttons protect nothing. There is still no login, so this is role simulation |
