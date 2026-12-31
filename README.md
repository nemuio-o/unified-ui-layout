# unified-ui-layout

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Open%20Spec-2ea44f.svg)](https://agentskills.io/specification)

Framework-agnostic Agent Skill (`SKILL.md` + modular `references/` + deterministic `scripts/audit_layout.py` + `evals/trigger_queries.json`) that synthesizes layout, responsive scaffold, grid, spacing, and visual craft best practices from **6 major design systems** into **one conflict-free Single Source of Truth** for websites, admin dashboards, native-feel web apps, and bilingual (Japanese/English) editorial docs.

## Installation

```bash
npx skills add nemuio-o/unified-ui-layout
```

Or copy this directory into your agent's skills folder:

- **Claude Code**: `.claude/skills/unified-ui-layout/`
- **OpenCode**: `.opencode/skills/unified-ui-layout/`
- **Gemini CLI / Cross-agent**: `.agents/skills/unified-ui-layout/`

## What It Unifies (Single Source of Truth)

Rather than listing six competing guidelines side-by-side, `unified-ui-layout` resolves every major cross-system conflict explicitly:

| Design Axis | Unified Rule | Synthesized From |
| --- | --- | --- |
| **Spacing Scale** | One immutable `--space-0`–`--space-160` scale (`8px` rhythm + `4px` half-steps; `2/6/10px` optical nudges only), organized into 3 usage ranges (`Small` / `Medium` / `Large–Macro`) with breakpoint token step-down | IBM Carbon, Atlassian Design, Microsoft Fluent 2 |
| **Layout Primitives** | Margin-free children inside parent `.stack`/`.inline` (`gap` delegation); controlled negative space exclusively via `.bleed` + `--space-neg-*` | IBM Carbon, Atlassian Design |
| **Grid & Adaptation** | `12` columns default (`24` columns opt-in for dense Mode B dashboards only), fixed gutters (`12/16/24/32px`) + fluid columns, Left-Right vs. Top-Bottom adaptation, 4 handoff principles | Ant Design, IBM Carbon, Atlassian Design |
| **Adaptive Scaffold** | `Window → Bars → Rails → 1–3 Panes (+ Drag handles) → Rulers` across 5 width tiers + landscape height guard, transformed via `Reposition`, `Resize`, `Reflow`, `Show/Hide`, `Re-architect` | Material Design 3, Microsoft Fluent 2 |
| **Visual Craft & Audit** | Grouping Escalation Ladder (`Implicit → Tonal → Explicit`), center-aligned objects + left-aligned text, JP/EN typography, `44px`/`48px` touch targets, Safe Area, opt-in-only Liquid Glass, P0–P3 verification loop | Apple HIG, Material Design 3, Microsoft Fluent 2 |

## Repository Structure

- [`SKILL.md`](SKILL.md): Concise 3-mode router (Mode A Web Showcase, Mode B App & Dashboard, Mode C Editorial & Docs), 5-line Pre-Code Plan, conflict-resolution SSOT, `Avoid → Do Instead → Why` table, Good/Bad CSS example, gotchas, and verification loop (`v1.0.0`)
- [`references/spacing-and-primitives.md`](references/spacing-and-primitives.md): Unified `--space-*` token table (`0–160px`), 3 usage ranges & 4 granularities, `Stack`/`Inline` parent `gap` delegation, immutable breakpoint step-down, `Bleed` primitive, optical adjustments, and cross-system token appendix
- [`references/responsive-scaffold.md`](references/responsive-scaffold.md): M3 Layout Scaffold (`Bars`, `Rails`, `Panes`, `Drag handles`, `Rulers`), 5 width breakpoints + Compact height guard, Fluent 2's 5 responsive techniques, canonical multi-pane patterns, shrink priority, RTL mirroring, and opt-in density scale (`0` to `-3`)
- [`references/grid-and-adaptation.md`](references/grid-and-adaptation.md): 12 vs. 24-column decision matrix, fixed gutters, Wide/Narrow/Condensed gutter modes, Left-Right vs. Top-Bottom shells, max-width caps, Ant Design's 4 engineering handoff principles, and production CSS Grid templates
- [`references/audit-and-craft.md`](references/audit-and-craft.md): Grouping Escalation Ladder, M3's 4 perception principles, visual restraint & opt-in Liquid Glass guardrails, object-center / text-left alignment, Japanese & English typography, `44px`/`48px` touch targets, Safe Area, calm motion, and P0–P3 audit checklist
- [`scripts/audit_layout.py`](scripts/audit_layout.py): Deterministic Python 3 static auditor for standalone `.html` and `.css` files (off-scale/odd spacing, token mutation in `@media`, child margin abuse, uncontrolled negative margins, fluid `%`/`vw` gutters, `<44px`/`<48px` touch targets, missing breakpoints, `minmax(0, 1fr)` guard, `flex: 1` mobile collapse, Safe Area, global JP `palt`, a11y, and inline `node --check`)
- [`evals/trigger_queries.json`](evals/trigger_queries.json): Bilingual (`ja`/`en`) `should_trigger` / `should_not_trigger` evaluation queries split into `train` and `validation`
- [`LICENSE`](LICENSE): MIT License

## Usage: Deterministic Static Auditor

```bash
# Default Web/iOS touch target floor (44px)
python3 scripts/audit_layout.py path/to/page.html

# Android / Material-aligned touch target floor (48px) on a CSS stylesheet
python3 scripts/audit_layout.py path/to/styles.css --target android

# Machine-readable JSON report
python3 scripts/audit_layout.py path/to/page.html --json
```

## Primary Sources

- [Apple Human Interface Guidelines](https://developer.apple.com/jp/design/human-interface-guidelines/getting-started) (via [`nemuio-o/apple-hig-layout`](https://github.com/nemuio-o/apple-hig-layout))
- [Material Design 3 — Parts of Layout](https://m3.material.io/foundations/layout/layout-overview/parts-of-layout) & [Spacing](https://m3.material.io/foundations/layout/grids-spacing/spacing)
- [Microsoft Fluent 2 — Layout](https://fluent2.microsoft.design/layout)
- [IBM Carbon — Spacing Overview](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview)
- [Atlassian Design System — Spacing](https://atlassian.design/foundations/spacing)
- [Ant Design — Layout Specification](https://ant.design/docs/spec/layout)

---

## 日本語の概要

`apple-hig-layout` の運用設計（3モードルーター、Pre-Code Plan、Progressive Disclosure、決定論的検証ループ）をベースに、**Apple HIG・Material Design 3・Microsoft Fluent 2・IBM Carbon・Atlassian Design・Ant Design** の6大デザインシステムからレイアウト・グリッド・スペーシングの強みを抽出し、衝突を解消した**単一の統合ルール（Single Source of Truth）**としてまとめた汎用レイアウト Agent Skill です。

- **余白の統合**: 8px リズム＋4px ハーフステップ（アイコン光学補正のみ `2 / 6 / 10px` 許可）の不変 CSS トークン（`0–160px`）、親の `gap` 委譲（`Stack` / `Inline`）、負の余白を統制する `Bleed` プリミティブ、ブレークポイントでのトークン段差ジャンプを一体化。
- **骨格とグリッドの統合**: M3 Scaffold（`Bars` / `Rails` / `Panes` / `Drag handles` / `Rulers`）＋ Fluent 2 のレスポンシブ 5 技法 ＋ Ant Design の 12/24 カラム切替・固定ガター・左右/上下型アダプテーション・実装受け渡し 4 原則を統合。
- **美意識と静的監査**: 近接・余白・面トーン差を優先するグルーピング原則、日本語・英語タイポグラフィ、`44×44px`（Web/iOS）・`48×48px`（Android）タッチターゲット、および `scripts/audit_layout.py` による HTML/CSS 決定論的チェックを同梱（Apple 固有の Liquid Glass は任意オプションとして隔離）。
