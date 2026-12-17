# Research: a chat workspace surrounded by organised knowledge (/legal)

Web search worked. **Tags.** *Sourced*: the claim is in the linked source (for papers I read the abstract or a search summary of it, not the full text). *Inferred*: our conclusion. *Assumption*: a guess to check. R-numbers are the sourced findings already in `RESEARCH_UI.md`; they are reused here, not reopened.

## What this means for the design

1. One main work area, with supporting panes that fold into tabs or a sheet on narrow screens (L1, L2).
2. Tie each source to the paragraph it supports and make checking cost one hover. Do not list sources decoratively, because a citation raises trust even when it is random (L4, L5, R7–R9).
3. A change asked for in chat touches only one named item. It appears as a diff with its effect, the person keeps or undoes it, and the conversation is not rewound (L3, L8).
4. Reversible personal changes: apply them and offer Undo. Team changes: an explicit "Send to the lead". No extra "Are you sure?" dialogs (L8).
5. Show where you are by hierarchy (firm › team › task), not by history (L7).
6. When something is selected in one panel, highlight it in the others, and make the link visible (L11).
7. If the AI cannot be reached, everything except free-text chat still works (L12).

## Findings

| # | Finding | Tag | What we do |
|---|---|---|---|
| L1 | Supporting-pane layout: the main area takes about two thirds; on an expanded window the supporting pane takes about 30%; on medium windows they split equally; on compact windows the supporting content goes below the main content or into a bottom sheet. Width classes: compact < 600, medium ≥ 600, expanded ≥ 840 ([Android canonical layouts](https://developer.android.com/develop/adaptive-apps/guides/canonical-layouts)) | Sourced | Centre at least 55% on wide screens. Side panes become tabs below 1200 CSS px |
| L2 | List-detail: the list keeps a fixed width and the detail flexes; below "expanded", one pane shows at a time (same Android page; restated by [SAP Fiori for Android](https://www.sap.com/design-system/fiori-design-android/v25-4/layouts/list-detail)) | Sourced | The library pane has a fixed width; the work area flexes |
| L3 | Copilot Edits: accept or undo per change, per file or for everything; a summary of all changed files with their diffs; "Undo pending edits" reverts without rewinding the conversation ([VS Code docs](https://code.visualstudio.com/docs/copilot/chat/review-code-edits), [Visual Studio docs](https://learn.microsoft.com/en-us/visualstudio/ide/copilot-edits)). Edits were limited to a "working set" of files ([VS Code blog, 2024](https://code.visualstudio.com/blogs/2024/11/12/introducing-copilot-edits)) | Sourced | A chat proposal names exactly one item, shows a diff, and has Keep/Send and Discard. The chat history stays |
| L4 | Citations raised self-reported trust even when they were random; random ones scored below relevant ones; people who opened the citations trusted random ones no more than no citations; 1 and 5 citations scored the same (Ding et al., AAAI 2025, [arXiv 2501.01303](https://arxiv.org/abs/2501.01303)) | Sourced | No decorative source lists. Chips sit on the paragraph they belong to and show their text on hover |
| L5 | How sources are displayed and opened (click, hover, list) changes how people explore evidence and use it while writing ([arXiv 2601.14611](https://arxiv.org/abs/2601.14611)). Unfolding citations step by step increased engagement with sources ([arXiv 2510.00361](https://arxiv.org/abs/2510.00361)). "Visibility" and "accessibility" of sources have separate effects ([arXiv 2512.12207](https://arxiv.org/abs/2512.12207)) | Sourced (preprints) | Chip on the paragraph → hover card → card in the side panel → the item's page: four steps, each one optional |
| L6 | In a medical Q&A study, only about a third of participants explored the evidence, whatever the layout ([CL4Health 2025](https://preview.aclanthology.org/moar-dois/2025.cl4health-1.19.pdf)) | Sourced | Problems found by code are shown as checks, not hidden in the evidence panel |
| L7 | Breadcrumbs should show the hierarchy, not the path taken; tests show no downside; the current page comes last and is not a link ([NN/g](https://www.nngroup.com/articles/breadcrumbs/); partly read through summaries) | Sourced, partly | Header: Tamarind Law › Property team › Lease review summary · Ira, lawyer |
| L8 | Use a confirmation only before serious or irreversible actions; people click through frequent confirmations; prefer Undo ([NN/g confirmation dialogs](https://www.nngroup.com/articles/confirmation-dialog/), partly read; [GNOME HIG](https://developer.gnome.org/hig/patterns/feedback/dialogs.html)) | Sourced | Personal change: applied, with Undo. Team change: goes to the lead, which is already a check. Reset keeps its confirmation |
| L9 | A command palette fits the ARIA combobox with a listbox popup: focus stays in the input, `aria-activedescendant` marks the option, arrow keys move, Enter chooses, Escape closes ([W3C APG combobox](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/)) | Sourced | Slash commands in the chat box use this pattern |
| L10 | Chat history: `role="log"` with a name, plus a redundant `aria-live="polite"` for compatibility ([MDN log role](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/log_role), [W3C ARIA23](https://www.w3.org/WAI/WCAG22/Techniques/aria/ARIA23.html)) | Sourced | The chat list uses both |
| L11 | Linked views: brushing and linking has a source, a link and a target, and showing users how views are linked is a known challenge ([Roberts](https://www.cs.kent.ac.uk/pubs/2004/1822/content.pdf), [MyBrush, IEEE TVCG](https://openaccess.city.ac.uk/id/eprint/18383/1/2018_VIS_mybrush.pdf)) | Sourced | One "selected item" for the whole page. Its chip, card and library row all light up, and the link is written out ("S2 follows P5") |
| L12 | Say specifically what the system cannot do; let the user take over control; fall back to non-AI options ([PAIR, Errors + graceful failure](https://pair.withgoogle.com/chapter/errors-failing/)) | Sourced | Without the AI: slash commands, search, direct editing and drafting from saved answers still work, and the chat says so |
| R1, R2 | Overview, then zoom, then details; more than 2 levels of disclosure confuses people | Sourced earlier | Library → item card → item page; no third level |
| R3, R4 | Few facets; the search scope defaults to "all" | Sourced earlier | Filters: team, type, needs review. Search starts with everything you may see |
| R5, R6, R12, R13 | Ask only needed questions, with reasons; let people change answers; models ask too late and pick the wrong question | Sourced earlier | "Needed from you" stays code-driven, in the centre |
| R8, R9 | Many citations are not faithful; NotebookLM shows source text on hover | Sourced earlier | Solid = supplied by the app; dashed = cited by the AI |
| R18, R14 | Provenance as who, what, when and from what; every shared item has an owner and a "last checked" | Sourced earlier | Each card shows owner, version, contributors, approver and last change |
| R19–R22 | `<details>` instead of an ARIA tree; colour is never the only signal; table headers | Sourced earlier | Library = nested `<details>`; each type has a shape and a word |
| I1 | The AI reports sources per paragraph, so **paragraph-level chips are the most precise honest level**. Sentence-level chips would be invented by us | Inferred | Chips per paragraph |
| I2 | A plain-language change may be misread by the model, so the proposal must show exactly what would change (diff) and the code must check it (leaks, links, permission) before anyone confirms | Inferred | The model drafts the proposal; code checks it; a person confirms |
| I3 | The legal desk has no test cases, so a "test result" would be invented | Inferred | The proposal shows "Checks by code" and says "Not tested on saved cases: the legal desk has none" |
| A1 | Demo screens are at least 1366 px wide | Assumption | Three panes from 1200 px |
| A2 | Lawyers will type plain words more often than slash commands | Assumption | Free text is the default; "/" opens the palette |

## Not found

- No study of "change a knowledge base by chat" interfaces. The proposal design is copied from code-editing tools (L3), and that may not carry over to lawyers.
- No study of diff readability for short prose rules. A word-level diff is our guess.
- The eye-tracking result on source layouts was found only in an author's social media post, so it is **not used**.
