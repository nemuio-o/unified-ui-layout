# Spacing Scale, Layout Primitives & Optical Adjustment

Use this reference when defining CSS spacing tokens, building `Stack`/`Inline`/`Bleed` layout primitives, stepping spacing down across breakpoints, or tuning optical alignment.

## Contents

1. [Unified CSS Spacing Token Scale (`--space-0` to `--space-160`)](#1-unified-css-spacing-token-scale---space-0-to---space-160)
2. [3 Usage Ranges & 4 Granularity Tiers](#2-3-usage-ranges--4-granularity-tiers)
3. [Parent `gap` Delegation (`Stack` and `Inline`)](#3-parent-gap-delegation-stack-and-inline)
4. [Immutable Tokens & Breakpoint Step-Down](#4-immutable-tokens--breakpoint-step-down)
5. [Controlled Negative Space (`Bleed` Primitive)](#5-controlled-negative-space-bleed-primitive)
6. [Bounding-Box Measurement & Optical Adjustment](#6-bounding-box-measurement--optical-adjustment)
7. [Cross-System Token Equivalence Appendix](#7-cross-system-token-equivalence-appendix)

---

## 1. Unified CSS Spacing Token Scale (`--space-0` to `--space-160`)

One immutable scale reconciles Fluent 2's 4px grid + optical nudges (`2/6/10`), Atlassian's 8px 3-range system (`0–80px`), and Carbon's extended macro scale (`2px–160px`):

- **Primary rhythm**: `8px` (`0.5rem`) structural baseline with `4px` (`0.25rem`) half-steps for component internals.
- **Optical micro-nudges (`2px`, `6px`, `10px`)**: Permitted **only** for icon-to-text alignment, tight badges, or dense control cells—never for section gaps, card clusters, or grid gutters.
- **Immutability rule**: Token values never change at media queries (`--space-24` is always `1.5rem / 24px`).

```css
:root {
  /* Small Range (0–8px): dense UI, micro alignment, tight controls */
  --space-0: 0;
  --space-2: 0.125rem;    /* 2px  — optical nudge only */
  --space-4: 0.25rem;     /* 4px  — 4px half-step */
  --space-6: 0.375rem;    /* 6px  — optical nudge only */
  --space-8: 0.5rem;      /* 8px  — primary 8px base unit */

  /* Medium Range (12–24px): component internals, cards, buttons, sibling gaps */
  --space-10: 0.625rem;   /* 10px — optical nudge only */
  --space-12: 0.75rem;    /* 12px — 4px half-step */
  --space-16: 1rem;       /* 16px — 2x base (default padding / standard gutter) */
  --space-20: 1.25rem;    /* 20px — 4px half-step */
  --space-24: 1.5rem;     /* 24px — 3x base (pane spacer / desktop gutter) */

  /* Large & Macro Range (32–160px): outer margins, sections, editorial/hero rhythm */
  --space-32: 2rem;       /* 32px — 4x base (desktop outer margin / wide gutter) */
  --space-40: 2.5rem;     /* 40px — 5x base */
  --space-48: 3rem;       /* 48px — 6x base (section break / Android target benchmark) */
  --space-64: 4rem;       /* 64px — 8x base (desktop section separation) */
  --space-80: 5rem;       /* 80px — 10x base (hero / page header separation) */
  --space-96: 6rem;       /* 96px — 12x base (Web Showcase dramatic band) */
  --space-160: 10rem;     /* 160px — 20x base (monumental wide-screen breathing room) */

  /* Controlled Negative Tokens — for .bleed primitive ONLY */
  --space-neg-2: -0.125rem;
  --space-neg-4: -0.25rem;
  --space-neg-6: -0.375rem;
  --space-neg-8: -0.5rem;
  --space-neg-12: -0.75rem;
  --space-neg-16: -1rem;
  --space-neg-20: -1.25rem;
  --space-neg-24: -1.5rem;
  --space-neg-32: -2rem;
}
```

### Master Token Reference Table

| Token | `rem` | `px` | Usage Range | Granularity | Primary Role |
| --- | --- | --- | --- | --- | --- |
| `--space-0` | `0` | `0px` | Small | Component | Flush edge / zero gap |
| `--space-2` | `0.125rem` | `2px` | Small *(optical)* | Component | Micro offset, dense badge padding |
| `--space-4` | `0.25rem` | `4px` | Small | Component | Tight icon–text gap, compact chip padding |
| `--space-6` | `0.375rem` | `6px` | Small *(optical)* | Component | Icon optical alignment, dense table row padding |
| `--space-8` | `0.5rem` | `8px` | Small *(Base 1x)* | Component / Pattern | Default control gap, inline button groups, compact gutter |
| `--space-10` | `0.625rem` | `10px` | Medium *(optical)* | Component | Input/icon optical alignment nudge |
| `--space-12` | `0.75rem` | `12px` | Medium | Component / Pattern | Button padding, tight card gap, Compact grid gutter |
| `--space-16` | `1rem` | `16px` | Medium *(2x)* | Pattern / Layout | Standard card padding, desktop gutter, Compact margin |
| `--space-20` | `1.25rem` | `20px` | Medium | Pattern | Spacious control padding, media gallery gap |
| `--space-24` | `1.5rem` | `24px` | Medium *(3x)* | Pattern / Layout | Pane spacer, spacious card padding, desktop dashboard gutter |
| `--space-32` | `2rem` | `32px` | Large *(4x)* | Layout | Desktop outer margin, form-group break, Wide gutter |
| `--space-40` | `2.5rem` | `40px` | Large *(5x)* | Layout | Subsection rhythm, card cluster separation |
| `--space-48` | `3rem` | `48px` | Large *(6x)* | Layout / Responsive | Major section separation (Compact/Medium) |
| `--space-64` | `4rem` | `64px` | Large *(8x)* | Layout / Responsive | Major section separation (Desktop) |
| `--space-80` | `5rem` | `80px` | Large *(10x)* | Layout / Responsive | Hero / top-level band separation |
| `--space-96` | `6rem` | `96px` | Macro *(12x)* | Layout / Responsive | Web Showcase storytelling band padding |
| `--space-160` | `10rem` | `160px` | Macro *(20x)* | Layout / Responsive | Ultra-wide hero / editorial top-bottom breathing room |

---

## 2. 3 Usage Ranges & 4 Granularity Tiers

Pair Atlassian's **3 usage ranges** with Fluent 2's **4 spacing granularities** so spacing conveys exact structural meaning:

1. **Component (`0–12px`, Small + low Medium)**: Internal micro-gaps binding atomic parts into one perceived control (icon + label `4–8px`, button padding `8px 16px` or `12px 20px`). Never insert gaps between joined halves of a compound control (e.g., split button).
2. **Pattern (`8–24px`, high Small + Medium)**: Repeating spacing inside recurring compositions (form field stack `16px`, card header-to-body `12px`, sibling list cards `16–24px`). Keep sibling spacing strictly identical (**Similarity**).
3. **Layout (`24–160px`, high Medium + Large/Macro)**: Macro hierarchy directing the eye across distinct regions (pane spacer `24px`, form groups `32px`, page sections `48–96px`, hero bands `80–160px`).
4. **Responsive (Step-Down Across Breakpoints)**: Consciously step tokens down on narrower viewports (see Section 4) so macro breathing room never crushes content width.

---

## 3. Parent `gap` Delegation (`Stack` and `Inline`)

Following Carbon and Atlassian's primitive discipline, **components own their internal `padding`, never their external `margin`**. Parent layout containers own sibling separation via CSS `gap`:

- **Why**: Outward child margins leak context into reusable components, cause vertical margin-collapse surprises, and force brittle `:last-child { margin-bottom: 0; }` overrides.
- **No `%` component spacing**: Never use percentage values (`padding: 4%`, `margin-bottom: 2%`) for internal component padding or spacing; percentages are reserved for region splits and min/max widths.

```css
/* Reusable Margin-Free Primitives */
.stack {
  display: flex;
  flex-direction: column;
  gap: var(--stack-gap, var(--space-16));
}

.inline {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--inline-gap, var(--space-8));
}

/* Data-attribute ergonomic variants */
.stack[data-space="8"]  { --stack-gap: var(--space-8); }
.stack[data-space="12"] { --stack-gap: var(--space-12); }
.stack[data-space="16"] { --stack-gap: var(--space-16); }
.stack[data-space="24"] { --stack-gap: var(--space-24); }
.stack[data-space="32"] { --stack-gap: var(--space-32); }
.stack[data-space="48"] { --stack-gap: var(--space-48); }
```

- **Safari + VoiceOver List Gotcha**: When rendering `.stack` or `.inline` on `<ul>`/`<ol>` with `list-style: none`, Safari strips list semantics in VoiceOver. Add `role="list"` on the element.
- **Directional Axis Awareness**: When building themes that support density or RTL localization, prefer logical properties (`padding-inline`, `padding-block`, `row-gap`, `column-gap`) so horizontal and vertical axes can evolve independently.

---

## 4. Immutable Tokens & Breakpoint Step-Down

Never redefine a spacing token's pixel value inside `@media` (e.g., never write `@media (max-width: 600px) { :root { --space-32: 16px; } }`). Instead, keep every `--space-*` constant and **step down 1–2 tokens** on semantic layout variables at narrower breakpoints:

```css
:root {
  --layout-margin: var(--space-16);
  --layout-gutter: var(--space-12);
  --section-gap: var(--space-48);
  --card-padding: var(--space-16);
}

@media (min-width: 600px) {
  :root {
    --layout-margin: var(--space-24);
    --layout-gutter: var(--space-16);
    --section-gap: var(--space-64);
    --card-padding: var(--space-20);
  }
}

@media (min-width: 1200px) {
  :root {
    --layout-margin: var(--space-32);
    --layout-gutter: var(--space-24);
    --section-gap: var(--space-80);
    --card-padding: var(--space-24);
  }
}
```

| Semantic Slot | Compact (`<600px`) | Medium (`600–839px`) | Expanded (`840–1199px`) | Large+ (`>=1200px`) |
| --- | --- | --- | --- | --- |
| Outer page margin | `--space-16` (`16px`) | `--space-24` (`24px`) | `--space-24` (`24px`) | `--space-32` (`32px`) |
| Grid gutter (default) | `--space-12` (`12px`) | `--space-16` (`16px`) | `--space-16` / `--space-24` | `--space-24` (`24px`) |
| Card internal padding | `--space-16` (`16px`) | `--space-16` / `--space-20` | `--space-24` (`24px`) | `--space-24` (`24px`) |
| Section vertical break (App) | `--space-32` (`32px`) | `--space-40` (`40px`) | `--space-48` (`48px`) | `--space-48` / `--space-64` |
| Section vertical break (Showcase) | `--space-48` (`48px`) | `--space-64` (`64px`) | `--space-80` (`80px`) | `--space-96` / `--space-160` |

---

## 5. Controlled Negative Space (`Bleed` Primitive)

Random negative margins (`margin-left: -14px`) break layout predictability and trigger horizontal scrollbars. Follow Atlassian's rule: **route every intentional breakout through a `Bleed` primitive** whose negative token exactly mirrors the enclosing container's padding token.

### Legitimate Use Cases for `Bleed`

1. Full-bleed banner, image, or table touching the inner edge of a padded card or modal.
2. Full-width hairline divider inside a padded panel.
3. Aligning the visual ink edge of a padded icon-only button flush with adjacent paragraph text (`bleed-inline: -8px`).

```css
/* Bleed primitive: matches parent padding token cleanly */
.bleed-inline {
  margin-inline: var(--bleed-inline, var(--space-neg-16));
}

.bleed-block-start {
  margin-block-start: var(--bleed-block, var(--space-neg-16));
}

.bleed-all {
  margin: var(--bleed-all, var(--space-neg-16));
}

/* Guard: parent surface clips full-bleed corners without causing page scroll */
.card-surface {
  padding: var(--card-padding);
  overflow: clip;
}
```

- Always cap negative tokens at `--space-neg-32` (`-32px`) and never apply `.bleed-inline` directly on the root page container unless wrapped in an `overflow-x: clip` shell.

---

## 6. Bounding-Box Measurement & Optical Adjustment

Mathematical perfection sometimes looks visually lopsided. Apply Fluent 2's **bounding-box rule** and Atlassian's **optical adjustment** intentionally:

1. **Measure from Bounding Boxes**: Calculate gaps between element outer boxes (including icon frames and line-height boxes), not raw SVG stroke edges. Standardize icons inside fixed square bounding boxes (`16×16`, `20×20`, `24×24`).
2. **Optical Nudge Triggers** (allowed to step by `2px` / `4px` / `6px`):
   - **Asymmetric shapes**: A play triangle inside a circular button needs `+1–2px` inline-start shift to appear centered.
   - **Visual weight disparity**: A thick solid icon next to light body text often looks closer than an outline icon at the same `8px` gap—nudge to `10px` (`--space-10`) or tighten light icons to `6px` (`--space-6`).
   - **Vertical cap-height vs. line-box**: Large display headings carry top half-leading; tighten top margin by `2–4px` or apply `text-box-trim` (where supported) so headings align crisply with adjacent card images.
   - **Bordered vs. borderless siblings**: A `1px` border adds perceived weight; subtract `1px` from padding on bordered pills when placed beside borderless solid pills of the same target height.
3. **Never Break Alignment Edges**: Optical adjustments must preserve the primary text vertical alignment ruler (`references/audit-and-craft.md`).

---

## 7. Cross-System Token Equivalence Appendix

Use this lookup only when mapping `unified-ui-layout` specs onto an existing component library:

| Unified Token (`px`) | IBM Carbon v11 | Atlassian ADS | Fluent 2 (`@fluentui/tokens`) | Material 3 | Ant Design v5/v6 |
| --- | --- | --- | --- | --- | --- |
| `--space-2` (`2px`) | `$spacing-01` | `space.025` | `spacing*XXS` (`size20`) | `Space 25` | — |
| `--space-4` (`4px`) | `$spacing-02` | `space.050` | `spacing*XS` (`size40`) | `Space 50` | `sizeXXS` |
| `--space-6` (`6px`) | — | `space.075` | `spacing*SNudge` (`size60`) | `Space 75` | — |
| `--space-8` (`8px`) | `$spacing-03` | `space.100` | `spacing*S` (`size80`) | `Space 100` | `sizeXS` |
| `--space-10` (`10px`) | — | — | `spacing*MNudge` (`size100`) | `Space 125` | — |
| `--space-12` (`12px`) | `$spacing-04` | `space.150` | `spacing*M` (`size120`) | `Space 150` | `sizeSM` |
| `--space-16` (`16px`) | `$spacing-05` | `space.200` | `spacing*L` (`size160`) | `Space 200` | `size` / `sizeMS` |
| `--space-20` (`20px`) | — | `space.250` | `spacing*XL` (`size200`) | `Space 250` | `sizeMD` |
| `--space-24` (`24px`) | `$spacing-06` | `space.300` | `spacing*XXL` (`size240`) | `Space 300` | `sizeLG` |
| `--space-32` (`32px`) | `$spacing-07` | `space.400` | `spacing*XXXL` (`size320`) | `Space 400` | `sizeXL` |
| `--space-40` (`40px`) | `$spacing-08` | `space.500` | `size400` (global) | — | — |
| `--space-48` (`48px`) | `$spacing-09` | `space.600` | `size480` (global) | — | `sizeXXL` |
| `--space-64` (`64px`) | `$spacing-10` | `space.800` | — | — | — |
| `--space-80` (`80px`) | `$spacing-11` | `space.1000` | — | — | — |
| `--space-96` (`96px`) | `$spacing-12` | — | — | — | — |
| `--space-160` (`160px`) | `$spacing-13` | — | — | — | — |
