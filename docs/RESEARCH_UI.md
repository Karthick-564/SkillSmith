# Research: how to show organised knowledge

**Tags.** *Sourced*: I opened the page or abstract and the claim is in it. *Inferred*: our conclusion. *Assumption*: a guess to check. Web access worked. Papers were read as abstracts only, except where noted.

## What this means for the design

1. Start with an overview, then narrow down, then show details (R1, R2).
2. Let code decide what is missing, not the model (R12, R13).
3. Say "supplied" and "cited by the agent". Never say "this is why" (R7, R8).
4. Use a table for coverage and a list for connections. A large network drawing is the wrong tool (R10, R11).
5. Every shared item needs a named owner and a review date (R14).

## Findings

| # | Finding | Tag | What we do |
|---|---|---|---|
| R1 | "Overview first, zoom and filter, then details-on-demand" ([Shneiderman 1996](https://www.cs.umd.edu/~ben/papers/Shneiderman1996eyes.pdf)) | Sourced | Coverage table → task page → item page |
| R2 | Progressive disclosure moves advanced features to a second screen. Designs with more than 2 levels "typically have low usability because users often get lost" ([NN/g](https://www.nngroup.com/articles/progressive-disclosure/)) | Sourced | Work view and one "explain" step. Managing is a separate area for leads, not a third level |
| R3 | Facets describe many sides of the content, and also help people understand what exists. They are harder to build and maintain than simple filters ([NN/g](https://www.nngroup.com/articles/filters-vs-facets/)) | Sourced | Few filters: department, task, type, status |
| R4 | People overlook and forget a search scope. The default should be "all" ([NN/g](https://www.nngroup.com/articles/scoped-search/)) | Sourced | Search starts with everything the person may see |
| R5 | Ask only questions you really need, and know why you ask each one ([GOV.UK question pages](https://design-system.service.gov.uk/patterns/question-pages/), [Service Manual](https://www.gov.uk/service-manual/design/form-structure)) | Sourced | Each required input stores its reason, and the form shows it |
| R6 | Let people check answers before submitting, with a way to change them ([GOV.UK](https://design-system.service.gov.uk/patterns/check-answers/)) | Sourced | Supplied answers stay visible next to the draft, with "Change" |
| R7 | In four AI search engines, 51.5% of sentences were fully supported by citations, and 74.5% of citations supported their sentence ([Liu et al. 2023](https://arxiv.org/abs/2304.09848)) | Sourced | Code checks that a cited ID exists. It cannot prove the citation is right, so the source opens in one click |
| R8 | Up to 57% of citations were not faithful: the model cited a source it had not truly relied on ([Wallat et al. 2024](https://arxiv.org/abs/2412.18004)) | Sourced | Separate "Supplied" (recorded by code) from "Cited by the agent" (its own report) |
| R9 | NotebookLM shows the quoted source text on hover, and opens it in context on click ([Google help](https://support.google.com/notebooklm/answer/16179559?hl=en)) | Sourced | Each supplied item shows its text and links to its page |
| R10 | Above 20 nodes, a matrix was easier to read than a network drawing for most tasks. Only path finding favoured the drawing ([Ghoniem et al. 2004](https://doi.org/10.1109/infvis.2004.1)) | Sourced | Coverage is a table. Connections show one hop from one item |
| R11 | DataHub's impact view lists upstream and downstream items, starts at 1 degree, and filters by type and owner ([docs](https://docs.datahub.com/docs/act-on-metadata/impact-analysis)) | Sourced | "Uses" and "Used by" lists, one hop |
| R12 | Ten models showed an "under-clarification bias: LLMs tend to answer prematurely" ([ClarifyMT-Bench 2025](https://arxiv.org/abs/2512.21120)) | Sourced | Do not rely on the agent to ask |
| R13 | Models reached only 40–50% at choosing the right question in logic and planning tasks, even when they could solve the complete version ([QuestBench 2025](https://arxiv.org/abs/2503.22674)) | Sourced | Required inputs are declared per task and checked by code |
| R14 | Every Guru card has a verifier, a verification interval, and "last verified" details ([Guru](https://help.getguru.com/docs/verifying-and-unverifying-cards)) | Sourced | Owner, review date, last checked by |
| R15 | Explanations did not reduce over-reliance on AI. Making people think first did, but they liked it least (N=199, [Buçinca et al. 2021](https://arxiv.org/abs/2102.09692)) | Sourced | The context panel helps checking. We do not claim it prevents mistakes |
| R16 | Requiring corrections for flagged AI errors made people accept wrong suggestions more often (2,784 participants, [2025 preprint](https://arxiv.org/abs/2509.08514)) | Sourced | Approvals stay short: one change, its test result, one decision |
| R17 | Explain what affects trust and decisions, including data sources, not everything ([Google PAIR](https://pair.withgoogle.com/chapter/explainability-trust/)) | Sourced | Keep the panel short. "Left out" items stay folded |
| R18 | Provenance can be described with entities, activities, responsible agents, and what was derived from what ([W3C PROV primer](https://www.w3.org/TR/prov-primer/)) | Sourced | Each history line says who did what, when, and from which edits |
| R19 | The W3C says disclosure suits most sites better than the ARIA tree role, which needs extra keyboard support ([APG](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/examples/treeview-navigation/)) | Sourced | The "tree" is nested `<details>` with links |
| R20 | `<details>` opens and closes without scripts ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/details)) | Sourced | No library needed |
| R21 | Colour must not be the only way to show meaning ([WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)) | Sourced | Every dot has a word beside it |
| R22 | Tables with row and column headers need `<th>` with `scope` ([W3C tutorial](https://www.w3.org/WAI/tutorials/tables/two-headers/)) | Sourced | The coverage table uses both |
| R23 | Showing who taught a rule will make people value it more | Assumption | Check with 3 classmates in the last core stage |
| R24 | Counts without content are safe to show to other departments | Assumption | See `OPEN_QUESTIONS.md` |
| R25 | Our data is small (under 100 items), so plain lists will be fast enough | Inferred | No paging or indexing work |

## Not confirmed

- I could not open Microsoft's 18 guidelines for human-AI interaction (blocked), so they are not used.
- I found no study on whether showing a before-and-after view improves approval quality. Our design there is a guess.
- The sources come from websites, search engines and data catalogues, not university offices.
