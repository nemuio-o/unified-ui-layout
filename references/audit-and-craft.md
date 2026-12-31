# Grouping Craft, Typography, Touch Targets & P0–P3 Audit

Use this reference when deciding between implicit/tonal/explicit grouping, refining Japanese/English typography, checking touch targets and Safe Area, isolating optional Apple Liquid Glass, or running the pre-delivery P0–P3 audit.

## Contents

1. [4 Spatial Perception Principles & Grouping Escalation Ladder](#1-4-spatial-perception-principles--grouping-escalation-ladder)
2. [Visual Restraint, Concentric Radii & Optional Glass Isolation](#2-visual-restraint-concentric-radii--optional-glass-isolation)
3. [Alignment Craft: Center Objects, Left-Align Text](#3-alignment-craft-center-objects-left-align-text)
4. [Bilingual Typography (Japanese & English)](#4-bilingual-typography-japanese--english)
5. [Touch Targets, Safe Area & Calm Motion](#5-touch-targets-safe-area--calm-motion)
6. [Automated Static Check (`scripts/audit_layout.py`)](#6-automated-static-check-scriptsaudit_layoutpy)
7. [Pre-Delivery Checklist (P0–P3) & Audit Report Format](#7-pre-delivery-checklist-p0p3--audit-report-format)

---

## 1. 4 Spatial Perception Principles & Grouping Escalation Ladder

### 4 Spatial Perception Principles (M3)

1. **Proximity**: Tighter spacing binds related items (`4–12px` between label and field, icon and text); wider spacing separates distinct concepts (`24–48px` between sections).
2. **Similarity**: Sibling items of the same class must share identical padding, gap, alignment, and geometry so users infer shared function at a glance.
3. **Rhythm**: Repeat predictable intervals from the unified `--space-*` scale so vertical and horizontal scanning feels calm rather than erratic.
4. **Continuity**: Align titles, leading text edges, and list baselines along shared **Rulers** so the eye flows effortlessly across scrolling panes and breakpoints.

### Grouping Escalation Ladder (Implicit → Tonal → Explicit)

Always begin at **Level 1** and escalate only when visual hierarchy demands a stronger boundary:

| Level | Mechanism | When to Use | Guardrail |
| --- | --- | --- | --- |
| **1. Implicit (Default)** | Proximity, whitespace, shared ruler alignment | Editorial sections, form groups, photo + caption, inline tool clusters, long-form AI/prose streams | Zero boxes, zero dividers; let `--space-*` contrast carry hierarchy |
| **2. Tonal Separation** | Surface stepping (`#FFFFFF` card on `#F5F5F7` canvas light; `#1C1C1E`/`#242426` on `#000000`/`#121214` dark) | Dashboard KPI cards, grouped settings lists, sidebar vs. main canvas, bento tiles | **Omit outer borders in Light mode** when tonal contrast already defines the edge |
| **3. Explicit Grouping** | `0.5px`–`1px` low-opacity hairline (`rgba(0,0,0,0.08–0.14)` light / `rgba(255,255,255,0.10–0.16)` dark) or subtle contact shadow | Interactive control edges (inputs, secondary buttons), high-density tables & Condensed grids, adjacent same-tone panes, Dark mode elevation, floating menus/dialogs | **Never double-box** (`modal-border` wrapping `section-border` wrapping `card-border`) |

---

## 2. Visual Restraint, Concentric Radii & Optional Glass Isolation

- **Palette Discipline**: Keep 85–90% of UI surfaces neutral (stepped canvas → secondary → elevated) with **one primary accent** (`>= 4.5:1` contrast with white text on solid primary buttons; e.g., `#0071E3` or brand equivalent). Reserve multi-hue semantic colors strictly for calibrated status badges and multi-series data visualizations.
- **Concentric Corner Radii**: Compute nested radii as `R_inner = max(0, R_outer - padding - border)` (decouple when `padding > 24px`; `9999px` pills exempt). Following Fluent 2, set `border-radius: 0` on edges flush against the viewport edge.
- **Optical HiDPI Hairlines**: Drop structural dividers from `1px` to `0.5px` inside `@media (min-resolution: 2dppx)`. On grouped lists with leading icons, indent row dividers (`inset-inline-start: 44–52px`) to align with the text ruler.
- **Optional Liquid Glass (Strictly Opt-In)**: Translucent frosted chrome (`backdrop-filter: saturate(180%) blur(20px)`) is an optional visual polish for floating bars/rails in Mode A or native-feel Mode B apps—**never mandatory** for enterprise dashboards or editorial docs. When opted in:
  1. Cap at `<= 2` floating chrome regions per viewport; zero glass-on-glass; keep all content cards, tables, and form bodies opaque.
  2. Provide opaque fallbacks (`.92`–`.94` alpha) outside `@supports (backdrop-filter: blur(20px))` and solid surfaces under `@media (prefers-reduced-transparency: reduce)`.
  3. Add a `35%` dark scrim over bright photography under clear glass so text stays `>= 4.5:1`.

---

## 3. Alignment Craft: Center Objects, Left-Align Text

Following Fluent 2's alignment rule, never let variable-width icons or avatars push list text into ragged vertical columns:

```css
.nav-row {
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr) auto; /* Fixed leading slot + fluid text + trailing meta */
  align-items: center;
  column-gap: var(--space-12);
  min-height: 44px;
}
.nav-row__icon  { justify-self: center; display: grid; place-items: center; } /* Center object */
.nav-row__label { text-align: start; min-width: 0; }                          /* Left-align text (RTL-safe) */
```

- **Rule**: Center-align icons, avatars, and status dots inside a fixed-width leading slot; align all text to `start` (`left` in LTR, `right` in RTL) so every row snaps to the exact same title ruler.

---

## 4. Bilingual Typography (Japanese & English)

Use system-first stacks so pages render crisply without self-hosting restricted fonts (never self-host Apple SF Pro WOFF2 on public sites):

```css
:root {
  --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro JP", "SF Pro Text",
    "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", "Inter", "Yu Gothic", sans-serif;
  --font-display: -apple-system, BlinkMacSystemFont, "SF Pro JP", "SF Pro Display",
    "Hiragino Sans", "Noto Sans JP", "Inter", sans-serif;
  --font-mono: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
}
```

| Typography Rule | Japanese (`ja`) | English (`en`) |
| --- | --- | --- |
| **Editorial / Docs Body** | `16–17px`, `line-height: 1.7–1.8`, `max-width: 680–760px` (`32–42` chars/line) | `16–17px`, `line-height: 1.55–1.65`, `max-width: 680px` (`40–60` chars/line) |
| **Marketing / UI Body** | `14–17px`, `line-height: 1.45–1.55`, `letter-spacing: normal` | `14–17px`, `line-height: 1.4–1.5`, slight negative tracking on display |
| **Feature Settings** | Keep `font-feature-settings: normal` on body copy; never set global `palt` | `text-wrap: balance` on multi-line display headings |
| **Italics & Emphasis** | Never apply synthetic `font-style: italic`; use weight (`600`) or tonal callouts | Italic permitted for citations/emphasis |
| **Numbers & Tables** | `font-variant-numeric: tabular-nums` on KPIs, prices, timestamps, table columns | Same |
| **Mobile Form Inputs** | `font-size: >= 16px` on `<input>`/`<select>`/`<textarea>` (prevents iOS Safari zoom) | Same |

---

## 5. Touch Targets, Safe Area & Calm Motion

- **Minimum Touch Targets**:
  - **Web & iOS**: `>= 44 × 44 px` (Fluent 2 / Apple HIG)
  - **Android / Cross-Platform Touch-First**: `>= 48 × 48 px` (M3 / Fluent 2)
  - **Desktop Pointer-Fine Exception**: Controls may visually tighten (`32–36px`) only inside `@media (pointer: fine) and (min-width: 840px)`.
  - **Compact Visual Pill Expansion**: When a bar visually needs a `28–32px` pill, expand its interactive hit area to `>= 44px` via a transparent `::after { content: ""; position: absolute; inset: -8px -4px; }`.
- **Safe Area**: Always apply `env(safe-area-inset-top/right/bottom/left)` with `viewport-fit=cover` on fixed headers, bottom bars, sticky toolbars, and mobile drawers.
- **Calm Motion**:
  - High-frequency actions & keyboard navigation: `0ms`.
  - Press/toggle feedback: `100–160ms`; popovers/sheets: `150–300ms`.
  - Animate compositor properties only (`transform` or standalone `scale`/`translate`, `opacity`); **never `transition: all`**.
  - Scope hover effects to `@media (hover: hover) and (pointer: fine)` and disable non-essential motion inside `@media (prefers-reduced-motion: reduce)`.
  - Use visible `:focus-visible` rings (`2px solid var(--accent)`, `outline-offset: 2px`; use `outline-offset: -3px` inside sticky/fixed bars so rings never clip).

---

## 6. Automated Static Check (`scripts/audit_layout.py`)

Run the bundled deterministic validator on HTML and/or CSS files before manual review:

```bash
python3 scripts/audit_layout.py path/to/page.html
python3 scripts/audit_layout.py path/to/styles.css --target android
python3 scripts/audit_layout.py path/to/page.html --json
```

It validates:
- Off-scale & odd pixel spacing literals, plus `2/6/10px` nudges misused in macro layout containers
- Repeated child `margin` proliferation (Stack violation) & uncontrolled negative margins outside `.bleed`
- Percentage internal padding/margin (`%`) and fluid (`%`/`vw`) grid gutters
- Touch targets below `44px` (`48px` with `--target android`) outside `@media (pointer: fine)`
- Multi-column grids or fixed sidebars missing `@media`/`@container` responsive adaptation
- Mobile stacked `flex: 1` input collapse risk & missing `appearance: none`
- Duplicate IDs, missing `<meta name="viewport">`, un-replaced `outline: none`, `transition: all`, missing `prefers-reduced-motion`, global Japanese `palt`, fixed bars missing `env(safe-area-inset-*)`, palette sprawl, and inline JS syntax (`node --check`).

---

## 7. Pre-Delivery Checklist (P0–P3) & Audit Report Format

### P0: Correctness, Ergonomics & Accessibility
- [ ] **Contrast**: Body text `>= 4.5:1`, large text & UI borders/controls `>= 3.0:1` in Light and Dark.
- [ ] **Touch Targets & Mobile (`375px`)**: `>= 44×44px` Web/iOS (`48×48px` Android), `>= 16px` mobile inputs, `env(safe-area-inset-*)`, `0` horizontal overflow, intact stacked form heights.
- [ ] **Keyboard & Focus**: Semantic controls (`<button type>`, `<a>`, `<nav>`, `<label for>`), `aria-label` on icon buttons, visible `:focus-visible` (`outline-offset: -3px` in sticky/fixed bars).
- [ ] **Responsive Adaptation**: Clean across `375 / 768 / 1024 / 1440 / 1920px` + `667×375` landscape phone height guard; zero device-type sniffing.

### P1: Spacing, Primitives & Grouping Craft
- [ ] **Unified Scale**: All spacing maps to `--space-*` (`8px` rhythm + `4px` half-steps; `2/6/10px` optical only); zero token value mutations inside `@media`.
- [ ] **Stack & Bleed**: Children remain margin-free (parents own `gap`); negative space uses `.bleed` + `--space-neg-*` only.
- [ ] **Grouping Restraint**: Implicit → Tonal → Explicit hierarchy respected; zero outer borders on white cards over tinted Light canvas; zero double-boxing; optional Liquid Glass capped at `<= 2` regions with fallbacks.

### P2: Grid Math, Multi-Pane Resilience & 4 States
- [ ] **Grid Discipline**: 12-col default (24-col only in dense Mode B), fixed gutters, `minmax(0, 1fr)` / `min-width: 0` overflow guards, `<= 4` primary horizontal blocks, labeled inputs in Wide (`32px`) mode, grid inside `<main>` only.
- [ ] **4 States (Mode B & Widgets)**: Normal, empty (one clear CTA), loading skeleton, inline error; List-detail Back/Selected rules and Supporting Pane state persistence verified.

### P3: Typography, Alignment & Handoff Hygiene
- [ ] **Bilingual Craft**: `font-feature-settings: normal` on JP body, zero synthetic italics, `tabular-nums`, `text-wrap: balance`, center-aligned icons + left-aligned text, concentric radii, RTL logical properties.
- [ ] **Handoff Spec**: Dynamic vs. fixed regions, even px values, gutter/column counts, and start→end column spans documented.

### Required Audit Report Format

1. Findings ordered by severity: `[P0|P1|P2|P3] path/to/file:line - concrete defect and exact fix`
2. Summary table:

| Area | Before | After | Why |
| --- | --- | --- | --- |
| Example: Card grid | `margin-bottom: 19px; gap: 3%` | Parent `.stack` + fixed `gap: var(--space-24)` | Restores fixed-gutter rhythm and composable margin-free cards |
