# Design system

Plain CSS variables and inline SVG. No outside fonts, no libraries. Contrast was calculated for every pair below, on page and card. All text is at least 5.8:1, and all lines at least 3.3:1. The minimum is 4.5:1 for text and 3:1 for lines ([research](01_research_ui.md)).

## 1. Type and spacing

| Use | Size / line | Font |
|---|---|---|
| Page title | 24 / 32, 600 | System sans |
| Section title | 18 / 26, 600 | System sans |
| Normal text, buttons, inputs | 16 / 24 | System sans |
| Tables, cards, tags | 14 / 20 | System sans; numbers with `tabular-nums`, right aligned |
| Document text | 17 / 28, at most 70 characters wide | `Georgia, "Times New Roman", serif` |

Nothing is smaller than 14 px. Sizes are in `rem`, so browser zoom works.

| Spacing | 4 · 8 · 12 · 16 · 24 · 32 · 48 px |
|---|---|
| Corners | 6 px; tags are fully round |
| Widths | Steps 220, work area flexible, "used" panel 340 |
| Breakpoints | from 1200: three columns · 840 to 1199: two, with "used" as a tab · under 840: one column with tabs |

Tables are tight (row 36 px), documents are open. There is no density setting.

## 2. Colours

| Token | Light | Dark | Use |
|---|---|---|---|
| `--page` | #F7F6F2 | #14171B | Background |
| `--card` | #FFFFFF | #1D2126 | Cards, document |
| `--ink` | #1C1F23 | #ECEDEF | Text |
| `--soft` | #5B616B | #A9B0BA | Second text |
| `--line` | #85898F | #767D88 | Borders of inputs and tags |
| `--main` | #1F3A5F | #9DC1F0 | Main button, links, focus. Button text: white / dark |
| `--good` | #14613A | #7BD6A0 | Done, approved |
| `--wait` | #7A5200 | #EBC063 | Waiting, needs a look |
| `--bad` | #9F1239 | #FF9DB0 | Not met, late, refused |
| `--add` on its background | #14532D on #DCFCE7 | #B9F0CC on #17382A | Added text, underlined |
| `--cut` on its background | #9F1239 on #FFE4E6 | #FFC2CD on #4A1D28 | Removed text, struck through |

The light theme is built first. The dark one comes in stage U6 and follows the computer's setting (`prefers-color-scheme`), with no switch.

## 3. One look per item type

**Shape + word + colour.** The word is always there; colour alone never says anything.

| Type | Shown name | Icon (shape) | Light | Dark |
|---|---|---|---|---|
| `policy` | Must follow | Shield | #1D4ED8 | #93B4FF |
| `skill` | How we do it | Pencil with a tick | #9A4A06 | #F0A868 |
| `clause`, `template` | Ready wording | Quotation marks | #0F6B62 | #62CDBE |
| `precedent` | Past example | Folder with a clock | #7A4B2A | #D6A37E |
| `tool`, computed | Live figures | Bars | #A21A5B | #F48FBE |
| Facts, documents | This case's file | Sheet | #4B5563 | #B4BCC8 |
| `asked_by` | Asked by … | Speech bubble | #6D28D9 | #C3A6FF |
| `test_cases` | Past case for trying | Tick list | `--soft` | `--soft` |

These colours keep the meaning that the current page gave them (policy blue, skill orange, file grey, request purple).

**Form:** the *drawer* is a wide row with a bar and "3 of 4"; the *card* has the icon, name, one line and a mark; the *tag* has the icon and a short name. All three use the same icon and colour.

| Outline of a tag | Means | Words on hover |
|---|---|---|
| **Solid** | The app put it there, or found it in the text | "Put in by the app" or "Found by the app" |
| **Dashed** | Only the AI says that it used this | "The AI says so. The app did not find it" |

The title is always "**Used for this document**". Never "why the AI wrote this", "reasoning" or "thinking".

## 4. States

| State | Look | Words |
|---|---|---|
| Draft | Grey label, dashed frame | "Draft. A person must check it" |
| Active (library) | No mark | – |
| Needs a look | `--wait`, flag icon | "Needs a look: the review date has passed" |
| Waiting for approval | `--wait`, hourglass | "Waiting for Nandini since Tuesday" |
| Approved | `--good`, tick in a circle | "Version 3 approved by Nandini, 18 Dec" |
| No longer valid | `--bad`, broken circle | "Approval was for version 2. Since then: price" |
| Just for me | Hollow person icon, label on the card | "Just for me. The team's version says: …" |
| Team | No mark (this is the normal case) | – |
| Given, not used | Thin outline, full text colour | "Given, not used" |
| Nothing there | Text "none", `--soft` | "None yet" |

"Dimmed" always means a thinner outline, **not** pale text, so it stays readable.

| Step | Icon | Word for a screen reader |
|---|---|---|
| Done / now / later | Filled tick / filled arrow / empty circle | "done", "you are here", "later" |
| Only sometimes | Circle with "?" | "only if the limit is not met" |
| Left out | Dash | "not needed, because …" |

## 5. Words

| Not this | But this |
|---|---|
| Skill, rule | How we do it; way of working |
| Override | Just for me |
| Validator, replay, test set | Tried on past cases |
| Workflow, stage | Kind of work, step |
| Artifact, output | The document's own name |
| Precedent | Past example |
| Fingerprint | The approved version |
| Extracted, proposed fact | Found in your notes |
| Confidence | (not shown) |
| Validation failed | "The payment time is 10 days. Our rule is at least 14" |
| Error 409 | "Grace changed this two minutes ago. Here is the new version" |
| Model, prompt, token, JSON, RL | Never. "The AI" is allowed where it wrote or suggested something |

- Say **who** and **what next**: "Waiting for Nandini", not "Pending".
- A button says what will happen: "Approve version 3", not "OK".
- A refusal has three parts: what is wrong, why, what you can do.
- Never praise the AI, and never say "safe", "correct" or "compliant". Say what was checked.
- Never say that the app sends, signs or pays. "I have sent it" is what the person says.
- **Always visible, on every screen and every download:** "Fictional data. Not legal or financial advice. A person must check every document."

## 6. Accessibility

| Rule | How |
|---|---|
| Everything works with the keyboard | Real `button`, `a`, `input`, `dialog`. Focus ring 3 px in `--main` |
| The focus stays where it was | Only the changed part of the page is redrawn |
| Nothing by colour alone | Icon + word. Added text underlined, removed text struck through, with "added" and "removed" for screen readers |
| Cards on hover | Also on focus and tap; Esc closes; the mouse can move onto the card |
| Size of buttons | At least 24 × 24 px; 44 px high on narrow screens |
| Narrow screens | Works at 320 px. Only tables may scroll sideways, inside their own box |
| News | "Saved", "Draft is ready" in one `role="status"` area, without moving the focus |
| Forms | A label for each input; the error stands at the input and in a list on top |
| Movement | None is needed; `prefers-reduced-motion` is followed |
| Shortcuts | Ctrl+K search. J, K, A, R only while the document has the focus, never while typing; can be switched off |
