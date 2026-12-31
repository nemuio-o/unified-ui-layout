# Grid Architecture, Fixed Gutters & Macro Adaptation

Use this reference when building 12-column or 24-column grids, choosing gutter modes, implementing Left-Right vs. Top-Bottom adaptation shells, or writing designer-to-engineer layout handoff specs.

## Contents

1. [12-Column Default vs. 24-Column Opt-In Decision Matrix](#1-12-column-default-vs-24-column-opt-in-decision-matrix)
2. [Fixed Gutter + Fluid Columns & 3 Gutter Modes](#2-fixed-gutter--fluid-columns--3-gutter-modes)
3. [2 Macro Adaptation Patterns (Left-Right vs. Top-Bottom)](#3-2-macro-adaptation-patterns-left-right-vs-top-bottom)
4. [Engineering Handoff 4 Principles (Ant Design)](#4-engineering-handoff-4-principles-ant-design)
5. [Production CSS Grid Templates & Alignment Guards](#5-production-css-grid-templates--alignment-guards)

---

## 1. 12-Column Default vs. 24-Column Opt-In Decision Matrix

Avoid arbitrary column counts. Pick **12 columns** by default and opt into **24 columns** only when dense business layout ratios demand it:

| Criterion | **12-Column Grid (Default)** | **24-Column Grid (Opt-In)** |
| --- | --- | --- |
| **Target Modes** | Mode A (Web Showcase), Mode C (Editorial & Docs), standard Mode B | Dense **Mode B (App / Dashboard)** only |
| **Clean Ratios** | `1:1`, `1:2`, `1:3`, `2:1`, `3:1`, `1:1:1`, `1:1:1:1`, `5:7` | All 12-col ratios **plus** `1:5` (`4/20`), `7:17`, `5:13:6`, `8:10:6`, asymmetric 3-pane KPI+chart+log rows |
| **Compact (`<600px`)** | `4` columns (or `2` ultra-compact `<480px`) | `4` columns (`span 4` full-width blocks on mobile) |
| **Medium (`600–839px`)** | `8` columns | `8` or `12` columns |
| **Expanded+ (`>=840px`)** | `12` columns | `24` columns |

### Universal Grid Invariants (Both 12 & 24)

1. **Grid Scope Boundary (Atlassian)**: Apply the column grid **exclusively inside `<main>`**. Never apply page grid columns to `<header>`, `<nav>`, `<aside>`, or small inline control groups (use `.stack`/`.inline` `gap` tokens there).
2. **Maximum 4 Primary Horizontal Blocks (Ant Design)**: Place at most `1–4` primary content blocks across a single row to keep cognitive load scannable. (Dense KPI strip exceptions may use 6 equal compact stats on `>=1440px` only if each card shows <= 2 data points.)
3. **Never Force Fractional Math**: When a sidebar + work area has a fixed pixel width (`240px` + `1fr`) or irregular split, use CSS Grid track sizing (`240px minmax(0, 1fr)`) or Flexbox instead of shoehorning a fixed nav bar into grid columns.

---

## 2. Fixed Gutter + Fluid Columns & 3 Gutter Modes

### Fixed Gutter Invariant (Ant Design)

As the viewport expands or shrinks within any breakpoint tier, **column widths scale fluidly (`minmax(0, 1fr)`) while the gutter stays strictly fixed** in `px`/`rem`. Never specify grid `gap` in `%` or `vw` (percentage gutters bloat on 4K displays and pinch tightly on tablets).

- **Standard desktop gutter progression**: `16 + 8n` (`16px`, `24px`, `32px`), stepping down to `12px` (`--space-12`) on Compact (`<600px`).

### 3 Gutter Modes (Carbon)

Mix gutter modes deliberately by region on the same page rather than forcing one density everywhere:

| Gutter Mode | Gutter Value | Container & Text Behavior | When to Use |
| --- | --- | --- | --- |
| **Wide** | `32px` (`--space-32`) | Containers stay cleanly inside column boundaries | Editorial/Docs, Web Showcase feature grids, and **mandatory for labeled form inputs and dropdowns** |
| **Narrow (Default App)** | `16px` (`--space-16`) or `24px` (`--space-24`) | Balanced product density; **typography must never hang into gutters** | Standard dashboards, card grids, SaaS settings, multi-pane apps |
| **Condensed** | `1px` + hairline border | Adjacent tiles separated by `1px` (or `0.5px` HiDPI) subtle border | Ultra-dense KPI matrices, overview tile portals, bento data grids |

---

## 3. 2 Macro Adaptation Patterns (Left-Right vs. Top-Bottom)

Structure top-level desktop adaptation around standard target viewports (`1280px`, `1366px`, `1440px` reference artboard, `1920px`):

### Pattern 1: Left-Right Adaptation (Mode B — App & Dashboard)

- **Behavior**: Fix the width of the leading navigation sidebar (`200–260px` expanded, `64–80px` collapsed rail; overlays as drawer `<840px`) and let the right-hand work area (`<main>`) scale fluidly (`flex: 1; min-width: 0`).
- **Inner grid**: The 12-col or 24-col grid runs strictly inside the fluid `<main>` work area, with `24px` (`--space-24`) outer padding on Expanded/Large.
- **Wide-screen safety (`>=1600px`)**: Either cap ultra-wide prose/forms inside `<main>` at `1296px` left-aligned or promote a 3rd supporting pane (`360px`) so text lines never stretch across 1920px.

### Pattern 2: Top-Bottom Adaptation (Mode A — Web Showcase & Mode C — Editorial/Docs)

- **Behavior**: Place navigation in a top bar (`44–64px` high) and define **minimum left/right outer margins** (`16px` Compact, `24px` Medium/Expanded, `32px` Large+).
  - **Above `max-width`**: Content stays fixed at its max-width cap while outer left/right margins expand equally (centered).
  - **Once outer margins hit their minimum floor**: Margins stay pinned at the minimum and the central content columns scale fluidly until the next breakpoint.

### Max-Width Caps by Content Type

| Content Type | Max-Width Cap (incl. margins) | Reading Measure / Notes |
| --- | --- | --- |
| **Editorial & Docs (`Fixed-narrow`)** | `720–864px` (`680px` inner prose column) | Keeps line length at `40–60` EN chars / `32–42` JP chars; required for articles, blogs, API prose |
| **Web Showcase / Standard Portal (`Fixed-wide`)** | `1260–1296px` (inner text column `980px`) | Standard marketing/product showcase; full-bleed hero media may extend to `1680px` |
| **Fluid Uncapped (`Fluid`)** | `100%` | Permitted **only** for Kanban boards, canvas whiteboards, and wide spreadsheets—never structured dashboards or long prose |

---

## 4. Engineering Handoff 4 Principles (Ant Design)

When writing a layout spec, Pre-Code Plan, or design-to-code handoff, specify these 4 items explicitly so engineers never guess spacing or responsive math:

1. **Tag Dynamic vs. Fixed Regions**: State which regions stay fixed (`Left Sider: 240px fixed`, `Supporting Pane: 360px fixed`) and which stretch dynamically (`Main Work Area: fluid 1fr`).
2. **Use Even Pixel Values**: Keep all layout dimensions, paddings, margins, and gutters even (`2n`, aligned to the unified `--space-*` scale; e.g., `16px`, `24px`, `240px`, `360px`, `1296px`). Avoid arbitrary odd numbers like `15px`, `23px`, or `255px`.
3. **Deliver Critical Grid Numbers**: Explicitly list `Columns / Gutter / Margin / Max-Width` for every breakpoint.
4. **Define Every Block by Start → End Column**: Specify blocks by grid line boundaries (`col 1–17`, `col 17–25`) or exact span math summing to `12` or `24`—never vague percentages like `"about 65% width"`.

### Concrete Handoff Example (24-Column Mode B Dashboard @ `1440px`)

```text
Shell: Left-Right Adaptation | Reference Viewport: 1440px
Regions: TopBar (56px fixed H) | SideNav (240px fixed W, collapses to 72px @ <1200px, drawer @ <840px) | Main (fluid 1fr, min 320px)
Main Grid: 24 columns | Fixed Gutter: 24px (Narrow mode) | Outer Padding: 24px | Form sub-region: 32px (Wide mode)
Row 1 (KPI Strip): 4 equal cards -> cols 1–7, 7–13, 13–19, 19–25 (span 6 each; stacks to 2x2 @ Medium, 1x4 @ Compact)
Row 2 (Primary Split): Revenue Chart cols 1–18 (span 17) | Live Activity cols 18–25 (span 7)
Row 3 (Full Table): Data Table cols 1–25 (span 24, internal horizontal scroll wrapper on <840px)
```

---

## 5. Production CSS Grid Templates & Alignment Guards

```css
/* Top-Bottom Centered Container (Mode A / Mode C) */
.container {
  width: 100%;
  max-width: var(--container-max, 1296px);
  margin-inline: auto;
  padding-inline: var(--layout-margin);
}
.container--editorial { --container-max: 864px; }

/* Unified Responsive Grid (12-col default, 24-col dense opt-in) */
.layout-grid {
  --grid-cols: 4;
  display: grid;
  grid-template-columns: repeat(var(--grid-cols), minmax(0, 1fr));
  gap: var(--layout-gutter);
  align-items: stretch;
}
.layout-grid--wide      { gap: var(--space-32); }              /* Mandatory for labeled forms */
.layout-grid--condensed { gap: 1px; background: var(--border-hairline); }

@media (min-width: 600px) { .layout-grid { --grid-cols: 8; } }
@media (min-width: 840px) {
  .layout-grid            { --grid-cols: 12; }
  .layout-grid--24        { --grid-cols: 24; }
}

/* Explicit Start -> End Column Placement (24-col example on Expanded+) */
.region-primary, .region-secondary { grid-column: 1 / -1; min-width: 0; }
@media (min-width: 840px) {
  .region-primary   { grid-column: 1 / 18; }  /* span 17 */
  .region-secondary { grid-column: 18 / 25; } /* span 7  */
}
```

### Edge Alignment & Mobile Stacked Form Guard

- **Equal-Height Sibling Columns**: Always keep `align-items: stretch` on side-by-side card grids and asymmetric pairs (`1.3fr : 0.7fr` or `17 : 7`). Match desktop media heights cleanly and revert to `aspect-ratio` on Compact so top and bottom edges stay aligned.
- **Mobile Stacked Form Safety**: When a horizontal input + CTA row switches to `flex-direction: column` on Compact (`<600px`), override `flex: 1` with `flex: none; width: 100%; min-height: 44px; appearance: none;` (`48px` Android) so `flex-basis: 0%` never collapses inputs vertically.
