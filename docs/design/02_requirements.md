# Requirements

Source codes: **RD** reviewers' direction. **P-L, P-F, P-C** lawyer, finance and claims persona files. **X** `90_cross_persona_patterns.md`. **R1–R8** section of `01_research.md`. **F1–F7** fault in `00_current_audit.md`. **K** constraint in the brief.

## Must

| # | Requirement | From |
|---|---|---|
| M1 | A workflow is data. A new one needs no new program code, as long as it uses the existing stage blocks and check kinds | RD, X |
| M2 | Stages can be skipped, repeated and entered late; a path can branch on facts | X 1, P-L L1, P-F F2 |
| M3 | Work can start from a person, a date, or another case | X 2, P-F F2, P-C C2 |
| M4 | Each stage says how far AI may go: human only, human with AI help, AI draft with human review, automatic | RD, X 3 |
| M5 | Human conversations are never automated. The system prepares before and records after | RD, P-L 7 |
| M6 | Code works out which facts are missing for the *next* stage, and asks | R3, P-L |
| M7 | A fact from a file is used only if code finds the quoted words, and a person confirms it | R4 |
| M8 | A document is made of blocks with permanent IDs, types, sources and history | R3, X |
| M9 | A change request says who asked, shows its side effects, and changes nothing until a person accepts it | RD, P-L stage 6 |
| M10 | **Nothing is sent or signed without a person. A required approval counts only for the exact version approved** | K, F1, F2 |
| M11 | Approvals support conditions (amount, risk), more than one approver, and "not the author" | P-F, P-C |
| M12 | Only corrections that mean "our way" can become team rules. Client, other-side and case changes cannot | X 4, F3, R6 |
| M13 | A proposed rule is tested on saved cases, breaks none, and is approved by a lead | K |
| M14 | A case is visible only to its members. "Not found" and "not yours" look the same | R7 |
| M15 | The old pages, data and recorded prompts keep working. `var/` is never wiped | K |
| M16 | The demo runs offline from saved answers on *any* team computer | K, F4 |
| M17 | Numbers are calculated by code, not by AI | P-F 10 |
| M18 | The screen says: fictional data, not legal or financial advice | K |

## Should

| # | Requirement | From |
|---|---|---|
| S1 | One fact changes, and all blocks that use it are updated or marked | P-L "day in the life" |
| S2 | Policy exceptions are recorded, with a reason and an approver | P-F stage 5, 7 |
| S3 | Knowledge items have an owner and a review date | R3, P-L 5 |
| S4 | Compare against a plain model, a written playbook, and a copy that never learns | K |
| S5 | A worker can add, skip or move a stage in one case; repeated additions become a suggestion | existing feature |
| S6 | An event list for each case that can rebuild what happened | P-C 8, R7 |
| S7 | Deadlines are data, with a place and a source | P-C, X |
| S8 | Rules on protected matters (risk, payments, refusals) need a second approver | X 4 |

## Could

| # | Requirement | From |
|---|---|---|
| C1 | Late feedback (a loan fails months later) can be linked to the old case | P-F 6 |
| C2 | Word export with tracked changes | P-L 9 |
| C3 | A page to build workflows without editing JSON | M1 |
| C4 | Login with a password | F5 |
| C5 | Queue view for many small cases | P-C |

## Not now

Training a model. Email, e-signature or bank connections. Real client data. Reading PDFs and photos. A visual workflow designer.
