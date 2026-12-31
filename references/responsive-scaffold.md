# Responsive Scaffold, Breakpoints & Multi-Pane Architecture

Use this reference for **Mode B (App & Dashboard)** and any multi-region adaptive shell requiring bars, navigation rails, multi-pane layouts, drag handles, rulers, or responsive structural transforms.

## Contents

1. [Layout Scaffold Hierarchy (M3)](#1-layout-scaffold-hierarchy-m3)
2. [Unified 5-Tier Breakpoints & Compact Height Guard](#2-unified-5-tier-breakpoints--compact-height-guard)
3. [Fluent 2's 5 Responsive Layout Techniques](#3-fluent-2s-5-responsive-layout-techniques)
4. [Canonical Multi-Pane Patterns & Shrink Priority](#4-canonical-multi-pane-patterns--shrink-priority)
5. [Opt-In Density Scale (`0` to `-3`)](#5-opt-in-density-scale-0-to--3)
6. [Production Adaptive Scaffold CSS](#6-production-adaptive-scaffold-css)

---

## 1. Layout Scaffold Hierarchy (M3)

Allocate viewport space sequentially from outer frame inward so structural chrome never steals unpredictable space from content:

```text
Window (viewport / foldable segments / safe-area insets)
 └── Bars (top app bar, bottom navigation bar — top/bottom perimeter)
      └── Rails (leading navigation rail / sidebar, trailing toolbar, FABs)
           └── 1–3 Panes (primary, detail, supporting) + Pane Spacers (24px) + Drag Handles
                └── Rulers (programmatic alignment lines across bars, titles, and panes)
```

- **Window**: The active container viewport. Account for `env(safe-area-inset-*)` on notched/gesture screens and foldable display hinges (`@media (horizontal-viewport-segments: 2)`) so dialogs, drag handles, and text never straddle a fold seam.
- **Bars**: High-level framing spanning one or more panes (`48–64px` top bar; `56–64px` + safe-area bottom nav bar on Compact). Reveal a `0.5px`/`1px` bottom hairline only after content scrolls underneath.
- **Rails**: Perimeter controls surrounding panes—collapsed navigation rail (`64–80px`) on Medium/Expanded, expanded navigation sidebar (`200–260px`) on Large+, or modal drawer on Compact.
- **Panes**: Distinct content containers—**Fixed** (sidebar / supporting inspector), **Flexible** (primary work area, `flex: 1; min-width: 0`), or **Floating** (transient sheets/drawers). Separate side-by-side panes with a `24px` (`--space-24`) spacer on tonal canvases or a `0.5px`/`1px` hairline in high-density shells.
- **Drag Handles**: Interactive resize controls (`4×48px` visual pill inside a `24px` or `44px` hit track, `role="separator"`, `aria-orientation="vertical"`, keyboard Arrow support) placed between panes to resize flexible panes or collapse/expand fixed panes.
- **Rulers**: Named CSS alignment variables (`--ruler-margin-start`, `--ruler-content-start`, `--ruler-title-start`) ensuring page titles, section headers, and list labels snap to one consistent vertical axis across bars and panes.

---

## 2. Unified 5-Tier Breakpoints & Compact Height Guard

Always adapt to **window/container size**, never physical device type (`isMobile`/`isTablet` breaks on foldables, split-screen tablets, and resized desktop windows).

| Tier | Width Range | Test Viewport | Panes | Primary Navigation | Outer Margin | Default Gutter |
| --- | --- | --- | --- | --- | --- | --- |
| **Compact** | `< 600px` | `375px` | `1` | Bottom navigation bar (or menu drawer) | `16px` (`--space-16`) | `12px` (`--space-12`) |
| **Medium** | `600–839px` | `768px` | `1` (or `2` if height `>= 480px`) | Collapsed navigation rail (`64–80px`) | `24px` (`--space-24`) | `16px` (`--space-16`) |
| **Expanded** | `840–1199px` | `1024px` | `2` | Navigation rail (collapsed or expanded) | `24px` (`--space-24`) | `16–24px` |
| **Large** | `1200–1599px` | `1440px` | `2` (+ optional supporting pane) | Expanded sidebar (`200–260px`) | `32px` (`--space-32`) | `24px` (`--space-24`) |
| **Extra-large** | `>= 1600px` | `1920px` | `2–3` (max 3 panes) | Expanded sidebar (`240–260px`) | `32px+` (or capped canvas) | `24–32px` |

### Height Guard (Landscape Phone Protection)

| Height Tier | Height Range | Layout Rule |
| --- | --- | --- |
| **Compact Height** | `< 480px` | Force **1-pane** layout and slim top bar even if width is Medium (`600–839px`, e.g., landscape phone); suppress multi-row sticky headers. |
| **Medium Height** | `480–899px` | Standard responsive behavior (portrait phone, landscape tablet, laptop). |
| **Expanded Height** | `>= 900px` | Full multi-pane desktop / portrait tablet vertical rhythm. |

- **Narrow Embedded Pane Guard**: Any embedded pane or sidebar that shrinks below `320px` must use CSS Container Queries (`@container (max-width: 320px)`) to wrap toolbars, message bars, and action rows cleanly without horizontal overflow.

---

## 3. Fluent 2's 5 Responsive Layout Techniques

When crossing a breakpoint, apply deliberate structural transforms rather than blindly shrinking everything proportionally:

| Technique | What Changes | Concrete Pattern |
| --- | --- | --- |
| **1. Reposition** | Move regions to match reading order & reachability | Bottom nav bar (Compact) → Leading rail (Medium+); stacked form actions → inline trailing actions; stacked hero copy + media → side-by-side split |
| **2. Resize** | Step margins, paddings, and fluid widths | Step `--layout-margin` from `16px` → `24px` → `32px`; scale fluid columns (`minmax(0, 1fr)`) while keeping gutters fixed |
| **3. Reflow** | Change column count or line wrapping | 1-col feed → 2-col → 3/4-col grid; toolbar buttons wrap to 2nd row inside narrow `<320px` panes; filter chips wrap via `.inline` |
| **4. Show/Hide** | Adapt secondary metadata visibility | Hide low-priority table columns or breadcrumb middle segments on Compact (expose via detail view or overflow menu)—never hide core task actions |
| **5. Re-architect** | Fork or collapse pane topology (window-aware progressive disclosure) | Collapse 2-pane List-detail into 1-pane drill-down on Compact; move `360px` Supporting Pane into a Bottom Sheet below `840px`; promote 2-pane to 3-pane workspace at `>=1600px` |

- **Equivalent Component Swap Rule (M3)**: Only swap functionally equivalent controls across breakpoints (Bottom Nav Bar ↔ Navigation Rail ↔ Expanded Sidebar; Side Supporting Pane ↔ Modal Bottom Sheet). Never swap a primary Button into a Chip or Overflow Menu item.

---

## 4. Canonical Multi-Pane Patterns & Shrink Priority

### Pattern Matrix

| Pattern | Compact (`<600px`) | Medium (`600–839px`) | Expanded / Large / XL (`>=840px`) | Behavioral Invariants |
| --- | --- | --- | --- | --- |
| **List-detail** | 1 pane (List *or* Detail) | 1 pane recommended (2 only if height `>=480px`) | 2 panes side-by-side (List `280–360px` + Detail `1fr`) | Show **Back** button ONLY in 1-pane Detail; show **Selected** highlight ONLY in 2-pane List; preserve scroll/selection on resize; show an explicit empty placeholder if no item is selected in 2-pane mode |
| **Feed** | 1-col full-width cards | 2-col grid | 3–4 col grid, wider cards / capped measure on XL | Auto-reflow on resize/rotation; cap at `<= 4` cards per row |
| **Supporting Pane** | Below primary or Bottom Sheet | Below primary or Bottom Sheet | Fixed **`360px`** (`320–400px`) leading/trailing side pane | For contextual secondary info (outline, inspector, AI helper); use List-detail for parent–child hierarchies; **collapse/hide without unmounting** so user drag-handle width persists |

### Shrink Priority Order (Atlassian)

When desktop window width narrows before hitting a breakpoint, absorb width reduction in this exact priority order:
1. **Main content pane** shrinks first (down to its `320px` floor)
2. **Supporting / Inspector pane** shrinks or collapses to an overlay sheet
3. **Secondary / Chat side panel** collapses to an overlay drawer
4. **Leading SideNav** collapses to an `80px` rail, then overlays as a drawer below `840px`

### RTL Mirroring Rule

Write all scaffold positioning, padding, borders, and alignment with CSS logical properties (`padding-inline`, `margin-inline`, `border-inline-end`, `inset-inline-start`, `text-align: start`) so List-detail, Rails, Supporting Panes, and Rulers mirror automatically under `dir="rtl"`.

---

## 5. Opt-In Density Scale (`0` to `-3`)

Enterprise users sometimes request higher information density, while default views must prioritize legibility and ergonomics:

| Density Step | Vertical Padding / Row Height Delta | Font Size | Touch Target Rule |
| --- | --- | --- | --- |
| `0` (Default) | `0px` (standard `44–48px` rows/controls) | Unchanged | `>= 44×44px` Web/iOS (`48×48px` Android) |
| `-1` (Comfortable Compact) | `-4px` | Unchanged | Keep interactive hit box `>= 44px` on touch |
| `-2` (Compact) | `-8px` | Unchanged | Desktop `@media (pointer: fine)` preferred (`32–36px` visual height) |
| `-3` (Dense Data Table) | `-12px` | Unchanged | Pointer-fine desktop tables/matrices only |

- **Never auto-switch density on viewport resize or orientation change**: Density is strictly an explicit user preference (`[data-density="-1"]`).
- **Density Reset Safety**: The control that resets density back to `0` must **always** maintain a full `44×44px` (`48×48px` Android) hit target regardless of the current density setting.

---

## 6. Production Adaptive Scaffold CSS

```css
.app-scaffold {
  --rail-width: 0px;
  --pane-supporting-width: 0px;
  --ruler-margin-start: var(--space-16);
  display: grid;
  min-height: 100dvh;
  grid-template-columns: minmax(0, 1fr);
  grid-template-rows: auto minmax(0, 1fr) auto;
  grid-template-areas:
    "topbar"
    "main"
    "bottombar";
}

.app-topbar    { grid-area: topbar; position: sticky; top: 0; z-index: 30; padding-top: env(safe-area-inset-top); }
.app-rail      { grid-area: rail; display: none; }
.app-main      { grid-area: main; min-width: 0; container-type: inline-size; padding-inline: var(--ruler-margin-start); }
.app-supporting{ grid-area: supporting; display: none; min-width: 0; }
.app-bottombar { grid-area: bottombar; position: sticky; bottom: 0; z-index: 30; padding-bottom: env(safe-area-inset-bottom); }

/* Medium (600–839px): Reposition bottom bar -> collapsed rail */
@media (min-width: 600px) and (min-height: 480px) {
  .app-scaffold {
    --rail-width: 72px;
    --ruler-margin-start: var(--space-24);
    grid-template-columns: var(--rail-width) minmax(0, 1fr);
    grid-template-rows: auto minmax(0, 1fr);
    grid-template-areas:
      "rail topbar"
      "rail main";
  }
  .app-rail { display: flex; flex-direction: column; }
  .app-bottombar { display: none; }
}

/* Large (1200px+): Expanded sidebar + optional 360px supporting pane */
@media (min-width: 1200px) {
  .app-scaffold {
    --rail-width: 240px;
    --pane-supporting-width: 360px;
    --ruler-margin-start: var(--space-32);
    grid-template-columns: var(--rail-width) minmax(320px, 1fr) var(--pane-supporting-width);
    grid-template-areas:
      "rail topbar topbar"
      "rail main supporting";
  }
  .app-supporting { display: block; border-inline-start: 1px solid var(--border-hairline); }
}
```
