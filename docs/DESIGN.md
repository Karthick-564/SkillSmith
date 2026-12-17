# Design: SkillSmith pages

Taken from the legal desk (`web/legal.html`), so the landing page and the product look like one thing. No outside design system was used.

## Colours

| Name | Value | Use |
|---|---|---|
| Ink | `#1C1F23` | Text |
| Muted | `#5B616B` | Second lines, captions |
| Paper | `#F7F6F2` | Page background |
| White | `#FFFFFF` | Cards, screenshots |
| Line | `#E4E2DC` | Borders |
| Navy (the one accent) | `#1F3A5F` | Primary button, links, the final call to action |
| Policy blue / Skill amber / Client file grey / Feedback purple | `#1D4ED8` / `#B45309` / `#4B5563` / `#6D28D9` | Only where they mean a kind of source, as in the product |

No gradients, no emoji icons, no decorative shapes.

## Type

- Headings and document text: `"Source Serif 4", Georgia, serif`. A law firm's documents are set in a serif; so are our big headings.
- Everything else: `Inter, system-ui, "Segoe UI", sans-serif`. No web fonts are downloaded: the demo must work offline.
- Scale (px): 13, 15, 17, 20, 28, 40, 52. Body 17 on the landing page, 14 in the product.

## Space, shape, shadow

- Spacing steps (px): 4, 8, 12, 16, 24, 32, 48, 72, 112.
- One radius: 10px (8px for buttons). One shadow, for screenshots only: `0 1px 2px rgba(0,0,0,.05), 0 12px 32px rgba(28,31,35,.08)`.
- Content width 1120px; text columns at most 62 characters.

## Components

- Primary button: navy, white text, 8px radius, at least 44px high. The label says what happens ("Open the legal desk demo").
- Secondary: a text link, never a second filled button.
- Screenshots: real captures of the demo with the recorded AI answers, white, 1px line border, the one shadow, and a caption that says what is real.
