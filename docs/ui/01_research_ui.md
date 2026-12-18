# UI research

Tags: **[sourced: link]** I opened the page and found the statement. **[inferred]** my conclusion. **[assumption]** a guess. "Abstract" means only the abstract was read. Findings R1–R25 in `docs/RESEARCH_UI.md` and L1–L12 in `docs/RESEARCH_LEGAL_UI.md` are reused, not repeated.

## What this means for the design

1. The **document** is in the middle. Stages are on the left, "what it uses" on the right, and the chat line is under the document.
2. A small set of **stage views**, filled from the workflow file.
3. Show sources where they matter, and *never* as decoration.
4. Every AI change is a marked change that a person accepts.
5. Changing shared knowledge shows its effects **first**.

## Findings

| Topic | Finding | What we do |
|---|---|---|
| **Case tools** | A claims workspace opens a case on a summary with milestones, open tasks and related cases [sourced, vendor: [Appian][ap]] | The case header shows where it is, who it waits for, and related cases |
| **Redlines** | Word lets people accept or reject each change, jump to the next, and choose all marks, few marks or none [sourced: [Microsoft][wd]] | Same words and order. A switch "Show changes" and "Clean" |
| **AI in editors** | Claude for Word puts every AI edit in as a tracked change that the person accepts or rejects [sourced, vendor: [Claude docs][cw]] | The chat never edits silently |
| | Edits offered *inside* the document, with a warning when an edit adds **new information**, gave more accurate and faster editing than a normal chat in two studies [sourced: [InkSync, abstract][ink]] | Changes appear in the document, not in the chat. A change with an unknown number or name is marked "New: not in the file" |
| **Changing stored knowledge** | In a 12-person study, half of the people first looked at what a change would conflict with, and only then changed the text, even when one-click change was available. The authors recommend showing impact first [sourced: [SemanticCommit, abstract][sc]] | "What this affects" comes **above** the button |
| **Citations** | Trust rose when citations were present, even random ones, and fell when people checked them [sourced: [Ding et al., abstract][ci]] | No count such as "12 sources". Tags only on the blocks they belong to. Words from the source on hover |
| | Explanations did not seem to reduce over-reliance; designs that made people think first did, but [earlier note R15] people liked them least [sourced: [Buçinca et al., abstract][bu]] | One thinking step only, where it counts: the analyst gives the rating and the reason **before** any AI text exists. For an approval, the figures come above the AI's note |
| **Stage trackers** | A task list suits long work that is not finished in one sitting, and where people choose the order [sourced: [GOV.UK][tl]]. Let people do tasks in any order where possible [sourced: [GOV.UK][cm]] | The list shows all stages and lets people look at any of them. Only the current one can be *worked on*, because approvals need order |
| **Novice and expert** | Wizards suit new users and rare processes, and become annoying for repeated use [sourced: [NN/g][wz]] | No wizard. One page with the next step marked; keyboard shortcuts for experts |
| | Shortcuts, hidden from new users, let one design serve both groups [sourced: [NN/g heuristics][hu]] | Ctrl+K search, J and K between changes, A accept, R reject |
| **Density** | Analysts compare numbers, lawyers read long text [inferred from the persona files] | Two densities by block: tables tight, text open. No user setting |
| **Forms** | Ask only what is needed, with a reason (R5) | Facts form: question, why, who can answer, "Not known yet" |
| **Confirmations** | Used too often, they become automatic and lose their power [sourced: [NN/g][cf]] | Undo for personal things. A confirmation only for "I have sent it" |
| **Approvals** | GitHub can cancel an approval when later changes affect what was approved, to stop unreviewed content from slipping in [sourced: [GitHub][gp]]. A reviewer chooses comment, approve or request changes [sourced: [GitHub][gr]] | "No longer valid: the price changed after approval", with the change shown. Two buttons: Approve, Ask for changes |
| **Configuration by non-technical staff** | GOV.UK Forms lets staff send people to a later question or an exit page for each answer, without code [sourced: [GOV.UK Forms][gf]] | Good model for later editing. Now: a read-only map with the reason written on each branch |
| **Trust** | Help people calibrate their trust; they should not trust the system completely [sourced: [Google PAIR][pa]] | Say what was checked by the app, and what nobody checked |
| **Accessibility** | Text contrast at least 4.5:1, large text 3:1 [sourced: [WCAG][a1]]. Targets at least 24 by 24 px, with exceptions [sourced: [WCAG][a2]]. Usable at 320 px width without sideways scrolling, except for content such as data tables [sourced: [WCAG][a3]]. Hover content must be dismissible, hoverable and persistent [sourced: [WCAG][a4]]. Status messages must be announced without moving focus [sourced: [WCAG][a5]] | Rules in `05_design_system.md` |
| **Plain browser features** | `<dialog>` [sourced: [MDN][dl]]. Popover works in current browsers since January 2025, maybe not in older ones [sourced: [MDN][po]]. `prefers-color-scheme` gives the dark theme [sourced: [MDN][pc]] | All three, with a plain panel if popover is missing |
| **Testing** | A five-second test measures first impressions of a page [sourced: [NN/g][fs]] | Used in `07_build_plan.md` |

## What we did not find

- No study of *our* main idea: showing an organisation's rules and know-how as lanes and a case pack. It is our design guess, and must be tested with people.
- Pages of Clio, nCino, Guidewire and Harvey's help refused access or failed, so nothing is claimed about them.
- Vendor pages describe what a product does, not whether it works well.

[ap]: https://docs.appian.com/suite/help/26.10/cc-26.9.2.2/cc-workspace-overview.html
[wd]: https://support.microsoft.com/en-us/office/track-changes-in-word-197ba630-0f5f-4a8e-9a77-3712475e806a
[cw]: https://claude.com/docs/office-agents/word.md
[ink]: https://arxiv.org/abs/2309.15337
[sc]: https://arxiv.org/abs/2504.09283
[ci]: https://arxiv.org/abs/2501.01303
[bu]: https://arxiv.org/abs/2102.09692
[tl]: https://design-system.service.gov.uk/components/task-list/
[cm]: https://design-system.service.gov.uk/patterns/complete-multiple-tasks/
[wz]: https://www.nngroup.com/articles/wizards/
[hu]: https://www.nngroup.com/articles/ten-usability-heuristics/
[cf]: https://www.nngroup.com/articles/confirmation-dialog/
[gp]: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
[gr]: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews
[gf]: https://www.forms.service.gov.uk/features
[pa]: https://pair.withgoogle.com/chapter/explainability-trust/
[a1]: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
[a2]: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
[a3]: https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
[a4]: https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html
[a5]: https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html
[dl]: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog
[po]: https://developer.mozilla.org/en-US/docs/Web/API/Popover_API
[pc]: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-color-scheme
[fs]: https://www.nngroup.com/videos/5-second-usability-test/
