---
name: unified-ui-layout
description: Designs, builds, and audits production UI layouts, responsive grids, multi-pane scaffolds, and spacing systems for websites, admin dashboards, native-feel web apps, and editorial docs in Japanese and English. Synthesizes Apple HIG restraint, Material Design 3 adaptive scaffolds, Fluent 2 responsive techniques, Carbon immutable spacing and Stack delegation, Atlassian 3-range spacing and Bleed, and Ant Design 24-column fixed-gutter adaptation into one conflict-free rule set. Use when structuring page geometry, defining spacing tokens, fixing cluttered cards or broken mobile forms, aligning Japanese or English typography, or auditing layout quality—even when the user simply asks to clean up messy spacing or make a screen feel intentional. Skip for loud promotional flyers, game HUDs, or backend-only tasks.
license: MIT
compatibility: Framework-agnostic HTML/CSS, React, Vue, Svelte, and Tailwind CSS; optional Python 3.10+ for scripts/audit_layout.py.
metadata:
  author: nemuio-o
  version: "1.0.0"
  sources: "Apple HIG, Material Design 3, Microsoft Fluent 2, IBM Carbon, Atlassian Design, Ant Design"
---
# unified-ui-layout

Build websites, dashboards, native-feel web apps, and editorial docs with one unified, conflict-free layout, grid, and spacing architecture across Japanese and English interfaces.

## 1. Choose Surface Mode & Load References

Classify the target screen before coding and load only the references needed (single-level `references/` only):

| Mode | Use For | Defaults (Adaptation / Grid / Rhythm) | Load First |
| --- | --- | --- | --- |
| **Mode A: Web Showcase** (`Persuade`) | Product pages, landing pages, portfolios, marketing microsites | Top-Bottom / **12-col** / Large–Macro (`24–96px`), 1 accent | `references/grid-and-adaptation.md`, `references/spacing-and-primitives.md` |
| **Mode B: App & Dashboard** (`Operate`) | Admin consoles, SaaS workspaces, native-feel web apps, AI chat, settings | Left-Right / **12-col** default (**24-col** opt-in) / Small–Medium (`4–24px`), 1–3 panes | `references/responsive-scaffold.md`, `references/grid-and-adaptation.md` |
| **Mode C: Editorial & Docs** (`Read`) | Blogs, newsrooms, developer docs, knowledge bases | Top-Bottom / **12-col** (`680–864px` measure) / `1.7–1.8` JP leading | `references/spacing-and-primitives.md`, `references/grid-and-adaptation.md` |

Load additional references only when the task requires them:
- `references/spacing-and-primitives.md` — unified `--space-*` tokens, 3 usage ranges, `Stack`/`Inline`/`Bleed`, breakpoint step-down, optical adjustments.
- `references/responsive-scaffold.md` — M3 Scaffold (`Window → Bars → Rails → Panes + Drag handles → Rulers`), 5 breakpoints + height guard, Fluent's 5 responsive transforms, canonical multi-pane rules, density scale.
- `references/grid-and-adaptation.md` — 12 vs. 24-column switch, fixed gutters, Wide/Narrow/Condensed gutter modes, Left-Right vs. Top-Bottom shells, 4 handoff principles.
- `references/audit-and-craft.md` — grouping escalation ladder, perception principles, JP/EN typography, touch targets (`44px`/`48px`), optional glass rules, P0–P3 audit checklist.

## 2. Pre-Code Plan (Brief, Before Writing Code)

Write a 5-line structural contract before writing HTML/CSS/JS:

1. **Mode, Shell & Regions**: Mode A/B/C, Left-Right vs. Top-Bottom adaptation, naming every **fixed** vs. **fluid** region across Compact (`<600px`), Medium (`600–839px`), Expanded (`840–1199px`), Large (`1200–1599px`), and Extra-large (`1600px+`).
2. **Grid & Handoff**: `12` columns default (`24` columns only for dense/asymmetric Mode B), fixed gutter (`12 / 16 / 24 / 32px`), even px values, explicit start→end column spans (`grid-column: 1 / 17`).
3. **Spacing & Primitives**: Immutable `--space-*` scale (`8px` rhythm + `4px` half-steps; `2/6/10px` optical only), parent `gap` via `Stack`/`Inline` (margin-free children), `.bleed` for controlled negative space, token step-down at narrower breakpoints.
4. **Grouping & Visual Restraint**: Default Implicit (proximity + whitespace) → Tonal surface stepping → Explicit hairlines/shadows only for interactive, high-density, dark-elevation, or floating boundaries; neutral surfaces + single primary accent.
5. **Typography & Ergonomics**: JP/EN system stack (`font-feature-settings: normal` on JP, no synthetic italic), `tabular-nums`, center-aligned icons + left-aligned text, `>= 44×44px` Web/iOS (`>= 48×48px` Android) touch targets, `env(safe-area-inset-*)`.

## 3. Unified Single Source of Truth (Conflict Resolution)

- **One Spacing Scale (`8px` Rhythm + `4px` Half-Steps, `2/6/10px` Optical Only)**: Use immutable `rem`-backed tokens (`--space-0` through `--space-160`). Map intent to 3 ranges—Small (`0–8px`: dense UI, icon–text), Medium (`12–24px`: cards, buttons, sibling gaps), Large/Macro (`32–160px`: margins, sections, hero bands). Never redefine token values inside `@media`; step down 1–2 tokens instead.
- **Parent `gap` Delegation (`Stack` / `Inline`) & Controlled `Bleed`**: Keep child components free of outward `margin`; parents own spacing via `gap`. When a child must break container padding (full-bleed media, hairline dividers, optical edge alignment), wrap it in `.bleed` with bounded negative tokens (`--space-neg-2` to `--space-neg-32`) instead of ad-hoc negative margins.
- **12-Column Default, 24-Column Dense Opt-In, Always Fixed Gutter**: Default to 12 columns for Mode A, Mode C, and standard Mode B. Opt into 24 columns ONLY in Mode B when complex ratios (`1:5`, `7:17`, 3-pane dashboards) demand finer splits. Keep gutters fixed (`12/16/24/32px`) while columns scale (`minmax(0, 1fr)`), cap primary horizontal blocks at `<= 4` per row, and apply grids ONLY inside `<main>` (never in nav bars or tiny control groups).
- **Grouping Escalation Ladder (Implicit → Tonal → Explicit)**: Start with proximity, similarity, rhythm, and whitespace. Escalate to tonal surface stepping (`#FFFFFF` on `#F5F5F7` light; `#1C1C1E`/`#242426` on `#000000`/`#121214` dark—omit outer borders in light mode). Add `0.5px`–`1px` hairlines or elevation ONLY for interactive boundaries, dense tables/condensed grids, dark elevation, or floating layers.
- **Adaptive Scaffold & 5 Responsive Transforms**: Allocate `Window → Bars → Rails → 1–3 Panes (+ Drag handles) → Rulers` strictly by window/container width (plus `max-height: 479px` single-pane guard for landscape phones), never device sniffing. Across breakpoints, deliberately apply **Reposition**, **Resize**, **Reflow**, **Show/Hide**, and **Re-architect**.
- **Optical Precision & Optional Apple Glass Isolation**: Measure spacing from bounding boxes, center-align icons/objects while left-aligning text, and apply intentional optical nudges (`2/6/10px`) when heavy visuals feel misaligned. Keep Apple Liquid Glass (`backdrop-filter`) strictly **opt-in** for floating chrome (`<= 2` regions, opaque fallback + `prefers-reduced-transparency`); never force it onto enterprise dashboards or docs.

## 4. Common Pitfalls: Do This Instead

| Avoid | Do Instead | Why |
| --- | --- | --- |
| Outward `margin-bottom` on reusable cards, headings, or buttons | Margin-free children inside parent `.stack` / `.inline` using `gap: var(--space-*)` | Prevents margin-collapse bugs and makes components composable anywhere |
| Mutating `--space-32: 16px` inside mobile `@media` queries | Keep token values immutable; swap `--space-32` → `--space-16` at Compact | Preserves predictable token semantics across nested components and handoff |
| Fluid `%` / `vw` gutters or `%` component padding | Fixed px/rem gutters (`16px` / `24px`) with fluid `minmax(0, 1fr)` columns | Stops gutters from ballooning on wide monitors or collapsing on mobile |
| Arbitrary odd px spacing (`13px`, `15px`, `25px`) or `2/6/10px` section gaps | Even px on the unified scale; restrict `2/6/10px` to icon/micro optical nudges | Maintains vertical/horizontal rhythm and crisp 2x rendering |
| Scattered ad-hoc negative margins (`margin: -17px -21px`) | `.bleed` primitive using `--space-neg-*` matching the parent's padding token | Keeps full-bleed breakouts reversible and immune to horizontal overflow |
| Double-boxed borders (`modal` > `section` > `card` borders) | Implicit spacing first → tonal contrast → `0.5px`–`1px` hairline only where needed | Cuts visual clutter and preserves immediate scannability |
| `flex: 1` on inputs when mobile switches to `flex-direction: column` | `flex: none; width: 100%; min-height: 44px; appearance: none;` (`48px` Android) | Prevents `flex-basis: 0%` vertical collapse and strips iOS default chrome |

### Quick Good vs. Bad Example (Card Stack + Bleed + Fixed-Gutter Grid)

```css
/* Bad: child margins, odd off-scale px, fluid % gutter, no mobile breakpoint */
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3%; }
.card { padding: 15px; border: 1px solid #ccc; margin-bottom: 19px; }
.card img { margin: -15px -15px 13px; width: calc(100% + 30px); }

/* Good: fixed gutter, immutable tokens, parent gap, controlled Bleed, adaptive columns */
.grid { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: var(--space-16); }
.card {
  grid-column: span 12; display: flex; flex-direction: column; gap: var(--space-12);
  padding: var(--space-16); background: var(--surface-elevated); border-radius: 12px;
}
.card__media { margin-inline: var(--space-neg-16); margin-block-start: var(--space-neg-16); } /* Bleed */
@media (min-width: 840px) {
  .grid { gap: var(--space-24); }
  .card { grid-column: span 4; padding: var(--space-24); }
  .card__media { margin-inline: var(--space-neg-24); margin-block-start: var(--space-neg-24); }
}
```

## 5. Gotchas (From Real Failure Modes)

- **Grid/Flex horizontal blowout**: Always set `min-width: 0` on fluid `flex: 1` panes and `minmax(0, 1fr)` on CSS Grid columns so long URLs, code blocks, or tables never force horizontal page scroll.
- **Sticky bar focus-ring clipping**: Apply `outline-offset: -3px` on focusable items inside sticky/fixed top bars or bottom nav bars so `:focus-visible` outlines never clip at the viewport edge.
- **Global Japanese `palt` & synthetic italics**: Never apply `font-feature-settings: "palt"` globally on `body` (destroys JP rhythm in long copy) or `font-style: italic` on Japanese text.
- **Auto-switching density or non-equivalent nav swaps**: Never auto-enable compact density on resize (density is opt-in), and never swap functionally non-equivalent controls (e.g., Button → Chip/Menu) across breakpoints.
- **Labeled form inputs in Narrow/Condensed grids**: Always place labeled inputs and dropdowns in Wide (`32px`) gutter mode (or full-row Stack) so labels and inline errors never collide across columns.
- **Unmounting resizable panes on close**: Hide/collapse supporting panes cleanly instead of unmounting them, so user drag-handle widths persist across toggles.

## 6. Verification Loop (Run → Fix → Repeat)

1. Run the bundled deterministic layout validator on every created or edited HTML/CSS file:
   ```bash
   python3 scripts/audit_layout.py path/to/file.html
   ```
   Pass `--target android` for `48px` touch targets or `--json` for structured output. Fix all `[ERROR]` findings and resolve or justify every `[WARN]`.
2. Inspect across **5 viewport widths + height guard** (`375px` with `0` horizontal overflow, `768px`, `1024px`, `1440px`, `1920px`, plus `667×375` landscape phone), **Light/Dark modes**, **RTL** (if localized), and **a11y** (`prefers-reduced-motion`, keyboard tab order, `:focus-visible`, `aria-label`).
3. For Mode B apps or interactive widgets, verify all **4 states**: normal, empty (one clear CTA), loading skeleton, and inline error.
4. When auditing existing code, report findings as `[P0|P1|P2|P3] path/to/file:line - issue & fix` followed by an `Area | Before | After | Why` summary table (`references/audit-and-craft.md`).
