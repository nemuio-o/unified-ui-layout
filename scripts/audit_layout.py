#!/usr/bin/env python3
"""Deterministic static auditor for unified-ui-layout HTML and CSS files.

Validates:
- Unified spacing scale (0, 2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 160 px)
- Even pixel discipline & optical nudge restriction (2/6/10px out of macro layout)
- Immutable spacing tokens (--space-* must not be mutated inside @media/@container)
- Parent gap delegation (Stack) & controlled Bleed negative margins
- Fixed grid gutters (no %/vw gutters) & no % component padding/margin
- Grid minmax(0, 1fr) overflow guard & responsive breakpoints presence
- Touch target floor (44px Web/iOS, 48px Android) outside pointer: fine
- Stacked mobile flex: 1 input collapse, appearance: none, Safe Area, global JP palt
- Optional Liquid Glass budget (<= 2 regions), palette sprawl, a11y & inline JS syntax
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

UNIFIED_SCALE_PX = {0, 2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 160}
OPTICAL_NUDGE_PX = {2, 6, 10}

SPACING_PROPS = {
    "padding",
    "padding-top",
    "padding-right",
    "padding-bottom",
    "padding-left",
    "padding-inline",
    "padding-inline-start",
    "padding-inline-end",
    "padding-block",
    "padding-block-start",
    "padding-block-end",
    "margin",
    "margin-top",
    "margin-right",
    "margin-bottom",
    "margin-left",
    "margin-inline",
    "margin-inline-start",
    "margin-inline-end",
    "margin-block",
    "margin-block-start",
    "margin-block-end",
    "gap",
    "row-gap",
    "column-gap",
    "grid-gap",
}

MARGIN_PROPS = {p for p in SPACING_PROPS if p.startswith("margin")}
GAP_PROPS = {"gap", "row-gap", "column-gap", "grid-gap"}

MACRO_SELECTOR_RE = re.compile(
    r"(^|[\s>+~,])(main|section|article|header|footer|\.(layout-grid|grid|container|section|hero|scaffold|app-main|page|wrapper))\b",
    re.I,
)
BLEED_SELECTOR_RE = re.compile(r"(bleed|data-bleed)", re.I)
INTERACTIVE_SELECTOR_RE = re.compile(
    r"(^|[\s>+~,])(button|a|input|select|summary|\.(btn|button|nav-link|nav-item|tab|icon-btn|chip-btn)|\[role=[\"']?(button|tab|menuitem)[\"']?\])(?=$|[\s.:#\[,+~>])",
    re.I,
)
RESET_SELECTOR_RE = re.compile(r"^\s*(\*|html|body|:root)\s*$", re.I)
GLOBAL_TEXT_SELECTOR_RE = re.compile(r"(^|,)(\s*)(\*|html|body|:root)(\s*)(,|$)", re.I)


@dataclass
class CssDecl:
    prop: str
    value: str
    line: int


@dataclass
class CssRule:
    selector: str
    decls: list[CssDecl]
    at_contexts: tuple[str, ...]
    line: int


def strip_css_comments_preserve_lines(css: str) -> str:
    return re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), css, flags=re.S)


def extract_html_blocks(html: str, tag: str) -> list[tuple[int, str]]:
    pattern = re.compile(rf"<{tag}\b[^>]*>(.*?)</{tag}>", flags=re.I | re.S)
    results: list[tuple[int, str]] = []
    for match in pattern.finditer(html):
        line_no = html.count("\n", 0, match.start()) + 1
        results.append((line_no, match.group(1)))
    return results


def parse_declarations(body: str, start_line: int) -> list[CssDecl]:
    decls: list[CssDecl] = []
    buf: list[str] = []
    paren_depth = 0
    quote: str | None = None
    chunk_start_offset = 0

    for idx, ch in enumerate(body):
        if quote:
            buf.append(ch)
            if ch == quote and (idx == 0 or body[idx - 1] != "\\"):
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch == "(":
            paren_depth += 1
            buf.append(ch)
        elif ch == ")":
            paren_depth = max(0, paren_depth - 1)
            buf.append(ch)
        elif ch == ";" and paren_depth == 0:
            raw = "".join(buf).strip()
            if ":" in raw:
                prop, val = raw.split(":", 1)
                line = start_line + body.count("\n", 0, chunk_start_offset)
                decls.append(CssDecl(prop.strip().lower(), val.strip(), line))
            buf = []
            chunk_start_offset = idx + 1
        else:
            buf.append(ch)

    raw = "".join(buf).strip()
    if ":" in raw:
        prop, val = raw.split(":", 1)
        line = start_line + body.count("\n", 0, chunk_start_offset)
        decls.append(CssDecl(prop.strip().lower(), val.strip(), line))
    return decls


def parse_css_rules(css: str, base_line: int = 1) -> tuple[list[CssRule], list[str]]:
    """Brace-aware lightweight CSS parser returning style rules and at-rule headers."""
    clean = strip_css_comments_preserve_lines(css)
    rules: list[CssRule] = []
    at_headers: list[str] = []

    def walk(src: str, offset_line: int, at_ctx: tuple[str, ...]) -> None:
        i = 0
        n = len(src)
        token_start = 0
        while i < n:
            ch = src[i]
            if ch == ";" and src[token_start:i].strip().startswith("@"):
                at_headers.append(src[token_start:i].strip())
                i += 1
                token_start = i
                continue
            if ch == "{":
                header = " ".join(src[token_start:i].strip().split())
                header_line = offset_line + src.count("\n", 0, token_start)
                # Find matching closing brace
                depth = 1
                j = i + 1
                quote: str | None = None
                while j < n and depth > 0:
                    c = src[j]
                    if quote:
                        if c == quote and src[j - 1] != "\\":
                            quote = None
                    elif c in ("'", '"'):
                        quote = c
                    elif c == "{":
                        depth += 1
                    elif c == "}":
                        depth -= 1
                    j += 1
                inner = src[i + 1 : j - 1]
                inner_line = offset_line + src.count("\n", 0, i + 1)

                if header.startswith("@"):
                    at_headers.append(header)
                    lower_h = header.lower()
                    if any(
                        lower_h.startswith(k)
                        for k in ("@media", "@supports", "@container", "@layer", "@scope")
                    ):
                        walk(inner, inner_line, at_ctx + (header,))
                elif header:
                    decls = parse_declarations(inner, inner_line)
                    if decls:
                        rules.append(CssRule(header, decls, at_ctx, header_line))
                i = j
                token_start = i
                continue
            i += 1

    walk(clean, base_line, ())
    return rules, at_headers


def strip_css_functions(val: str) -> str:
    """Remove var(...), calc(...), clamp(...), env(...), min(...), max(...) for literal px checks."""
    out = val
    for _ in range(4):
        updated = re.sub(r"\b(var|calc|clamp|env|min|max)\([^()]*\)", " ", out, flags=re.I)
        if updated == out:
            break
        out = updated
    return out


def is_pointer_fine_context(at_contexts: tuple[str, ...]) -> bool:
    return any(re.search(r"pointer\s*:\s*fine", ctx, re.I) for ctx in at_contexts)


def is_media_or_container_context(at_contexts: tuple[str, ...]) -> bool:
    return any(ctx.lower().startswith(("@media", "@container")) for ctx in at_contexts)


def audit_file(path: Path, target: str = "web") -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    is_css_file = path.suffix.lower() == ".css"
    touch_floor = 48 if target == "android" else 44

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    info: list[str] = []

    def add_error(code: str, message: str, line: int | None = None) -> None:
        errors.append({"code": code, "message": message, "line": line})

    def add_warn(code: str, message: str, line: int | None = None) -> None:
        warnings.append({"code": code, "message": message, "line": line})

    body_only = ""
    rules: list[CssRule] = []
    at_headers: list[str] = []
    all_css_parts: list[str] = []

    if is_css_file:
        all_css_parts.append(strip_css_comments_preserve_lines(text))
        parsed_rules, parsed_ats = parse_css_rules(text, base_line=1)
        rules.extend(parsed_rules)
        at_headers.extend(parsed_ats)
    else:
        body_only = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.I | re.S)

        # Duplicate IDs
        ids: dict[str, list[int]] = {}
        for m in re.finditer(r'\bid\s*=\s*"([^"]+)"', body_only):
            val = m.group(1)
            line = body_only.count("\n", 0, m.start()) + 1
            ids.setdefault(val, []).append(line)
        for id_val, lines in ids.items():
            if len(lines) > 1:
                add_error("duplicate-id", f'Duplicate id="{id_val}" at lines {lines}.', lines[1])

        # Missing viewport meta on full HTML documents
        if re.search(r"<!doctype\s+html|<html\b", text, re.I) and not re.search(
            r'<meta\b[^>]*name\s*=\s*["\']viewport["\']', text, re.I
        ):
            add_error("missing-viewport-meta", 'Missing `<meta name="viewport" content="width=device-width, initial-scale=1">` in HTML document.', 1)

        # Extract <style> blocks
        for start_line, block in extract_html_blocks(text, "style"):
            all_css_parts.append(strip_css_comments_preserve_lines(block))
            parsed_rules, parsed_ats = parse_css_rules(block, base_line=start_line)
            rules.extend(parsed_rules)
            at_headers.extend(parsed_ats)

        # Inline JS syntax check via node --check
        script_blocks = extract_html_blocks(text, "script")
        node_bin = shutil.which("node")
        if node_bin and script_blocks:
            for idx, (line_no, js_code) in enumerate(script_blocks, start=1):
                if not js_code.strip():
                    continue
                with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=True) as tmp:
                    tmp.write(js_code)
                    tmp.flush()
                    proc = subprocess.run([node_bin, "--check", tmp.name], capture_output=True, text=True)
                    if proc.returncode != 0:
                        stderr = proc.stderr.strip().splitlines()[:3]
                        add_error("js-syntax", f"Inline <script> #{idx} syntax error: {' | '.join(stderr)}", line_no)
        elif not node_bin and script_blocks:
            info.append("Skipped `node --check` (node not found on PATH)")

    all_css = "\n".join(all_css_parts)

    # Track selectors that have ::after hit-area expansion
    after_expanded_bases: set[str] = set()
    for rule in rules:
        if "::after" in rule.selector or ":after" in rule.selector:
            has_inset = any(d.prop in ("inset", "top", "bottom", "left", "right") for d in rule.decls)
            if has_inset:
                base = re.sub(r"::?after\b.*", "", rule.selector).strip()
                after_expanded_bases.add(base)

    # Summary stats & cross-rule trackers
    hexes = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", all_css)}
    info.append(f"CSS rules parsed: {len(rules)} | 6-digit hex colors: {len(hexes)} | Touch floor: {touch_floor}px")

    if len(hexes) > 32:
        add_warn("palette-sprawl", f"CSS uses {len(hexes)} distinct 6-digit hex colors; keep 85-90% neutral + 1 primary accent.")

    has_multi_col_or_sidebar = False
    has_responsive_query = any(
        re.search(r"(min-width|max-width|min-height|max-height|width\s*[<>]=?)", h, re.I)
        for h in at_headers
        if h.lower().startswith(("@media", "@container"))
    )
    gap_rule_count = 0
    child_margin_rules: list[tuple[str, int]] = []
    glass_selectors: set[str] = set()
    has_fixed_edge_bar = False
    has_safe_area = "safe-area-inset" in all_css
    has_motion = bool(re.search(r"\b(transition|animation|@keyframes)\b", all_css, re.I))
    has_focus_visible = ":focus-visible" in all_css
    has_column_flex = False

    for rule in rules:
        sel = rule.selector
        prop_map = {d.prop: d for d in rule.decls}
        is_bleed = bool(BLEED_SELECTOR_RE.search(sel))
        is_macro = bool(MACRO_SELECTOR_RE.search(sel))
        is_pseudo = "::before" in sel or "::after" in sel or ":before" in sel or ":after" in sel
        in_media = is_media_or_container_context(rule.at_contexts)
        in_pointer_fine = is_pointer_fine_context(rule.at_contexts)

        for decl in rule.decls:
            prop, val, line = decl.prop, decl.value, decl.line
            val_lower = val.lower()

            # 1. Immutable token mutation inside @media / @container
            if in_media and re.match(r"^--space-(?:neg-)?\d+$", prop):
                add_error(
                    "token-mutation-in-media",
                    f"Redefining immutable token `{prop}` inside `{rule.at_contexts[-1]}`; step down by swapping to a smaller `--space-*` token instead.",
                    line,
                )

            # 2. Track gap & flex-direction
            if prop in GAP_PROPS:
                gap_rule_count += 1
                # Fluid gutter check (%/vw/vi)
                if re.search(r"(?<!\w)\d+(?:\.\d+)?(?:%|vw|vi)(?!\w)", strip_css_functions(val_lower)):
                    add_error(
                        "fluid-gutter",
                        f"Fluid gutter `{prop}: {val}` on `{sel}`; gutters must stay fixed in px/rem while columns scale.",
                        line,
                    )
            if prop == "flex-direction" and "column" in val_lower:
                has_column_flex = True

            # 3. Spacing checks (off-scale, odd px, optical nudge in macro, % component spacing, uncontrolled negative margin)
            if prop in SPACING_PROPS:
                stripped = strip_css_functions(val)

                # Uncontrolled negative margin outside .bleed
                if prop in MARGIN_PROPS:
                    raw_neg_literals = re.findall(r"(?<![\w-])-\d+(?:\.\d+)?(?:px|rem)\b", stripped)
                    neg_token_ref = re.search(r"var\(\s*--space-neg-\d+", val)
                    if raw_neg_literals and not is_bleed and not is_pseudo:
                        add_error(
                            "uncontrolled-negative-margin",
                            f"Raw negative margin `{prop}: {val}` on `{sel}`; wrap breakouts in a `.bleed` primitive using `--space-neg-*` tokens.",
                            line,
                        )
                    elif neg_token_ref and not is_bleed and not is_pseudo:
                        add_warn(
                            "negative-token-outside-bleed",
                            f"Negative token used in `{prop}: {val}` outside a `.bleed` rule (`{sel}`); prefer dedicated `.bleed` primitive.",
                            line,
                        )

                # Percentage padding/margin on components (allow aspect-ratio padding-bottom hack when height: 0)
                if prop not in GAP_PROPS and re.search(r"\b[1-9]\d*(?:\.\d+)?%", stripped):
                    is_aspect_hack = prop == "padding-bottom" and prop_map.get("height") and prop_map["height"].value.strip() in ("0", "0px")
                    if not is_aspect_hack and not RESET_SELECTOR_RE.match(sel):
                        add_warn(
                            "percent-component-spacing",
                            f"Percentage spacing `{prop}: {val}` on `{sel}`; use immutable px/rem `--space-*` tokens instead of `%`.",
                            line,
                        )

                # Pixel literal scale validation
                for px_match in re.finditer(r"(?<![\w-])(-?\d+(?:\.\d+)?)px\b", stripped):
                    num_f = float(px_match.group(1))
                    abs_f = abs(num_f)
                    if abs_f == 0 or abs_f == 0.5:
                        continue
                    # Allow 1px gap for condensed grids
                    if prop in GAP_PROPS and abs_f == 1:
                        continue
                    # Ignore large layout offsets > 160px (e.g. sidebar offset margins)
                    if abs_f > 160:
                        continue
                    if abs_f != int(abs_f):
                        add_warn(
                            "spacing-off-scale",
                            f"Fractional spacing `{px_match.group(0)}` in `{prop}` on `{sel}`; use unified `--space-*` tokens.",
                            line,
                        )
                        continue
                    abs_i = int(abs_f)
                    if abs_i % 2 == 1:
                        add_warn(
                            "odd-px-spacing",
                            f"Odd pixel spacing `{px_match.group(0)}` in `{prop}` on `{sel}`; prefer even px on the unified `--space-*` scale.",
                            line,
                        )
                    elif abs_i not in UNIFIED_SCALE_PX:
                        add_warn(
                            "spacing-off-scale",
                            f"Off-scale spacing `{px_match.group(0)}` in `{prop}` on `{sel}`; map to unified scale (0, 2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 160 px).",
                            line,
                        )
                    elif abs_i in OPTICAL_NUDGE_PX and is_macro and (prop in GAP_PROPS or prop.startswith("padding")):
                        add_warn(
                            "nudge-in-macro-layout",
                            f"Optical nudge `{px_match.group(0)}` used in macro layout `{prop}` on `{sel}`; reserve 2/6/10px for icon/component micro-alignment.",
                            line,
                        )

                # Optical nudge tokens used in macro layout
                if is_macro and (prop in GAP_PROPS or prop.startswith("padding")):
                    if re.search(r"var\(\s*--space-(2|6|10)\b", val):
                        add_warn(
                            "nudge-in-macro-layout",
                            f"Optical nudge token `{val}` used in macro layout `{prop}` on `{sel}`; reserve 2/6/10px for component micro-alignment.",
                            line,
                        )

            # 4. Grid checks (multi-column detection & minmax(0, 1fr) guard)
            if prop == "grid-template-columns":
                rep_m = re.search(r"repeat\(\s*(\d+)\s*,\s*([^)]+)\)", val_lower)
                if rep_m:
                    col_count = int(rep_m.group(1))
                    track = rep_m.group(2).strip()
                    if col_count >= 3:
                        has_multi_col_or_sidebar = True
                    if col_count >= 2 and track == "1fr":
                        add_warn(
                            "grid-overflow-guard",
                            f"Found `repeat({col_count}, 1fr)` on `{sel}`; use `repeat({col_count}, minmax(0, 1fr))` to prevent horizontal overflow.",
                            line,
                        )
                else:
                    tracks = [t for t in re.split(r"\s+", strip_css_functions(val_lower).strip()) if t]
                    if len(tracks) >= 3:
                        has_multi_col_or_sidebar = True
                    for t in tracks:
                        m_px = re.match(r"^(\d+)px$", t)
                        if m_px and int(m_px.group(1)) >= 200 and len(tracks) >= 2:
                            has_multi_col_or_sidebar = True

            # 5. Fixed sidebar width detection
            if prop == "width" and re.search(r"(sidebar|sider|aside|nav-rail|supporting)", sel, re.I):
                m_px = re.match(r"^(\d+)px$", val_lower)
                if m_px and int(m_px.group(1)) >= 200:
                    has_multi_col_or_sidebar = True

            # 6. Transition: all
            if prop == "transition" and re.search(r"(^|,|\s)all\b", val_lower):
                add_error("transition-all", f"Found `transition: all` on `{sel}`; animate explicit compositor properties (`opacity`, `transform`, `scale`).", line)

            # 7. Outline suppression without :focus-visible
            if prop == "outline" and re.match(r"^(none|0)\b", val_lower) and not has_focus_visible:
                add_error("outline-without-focus-visible", f"Found `outline: {val}` on `{sel}` without any `:focus-visible` replacement rule.", line)

            # 8. Global Japanese palt check
            if prop == "font-feature-settings" and "palt" in val_lower and GLOBAL_TEXT_SELECTOR_RE.search(sel):
                add_warn("global-palt", f'Global `font-feature-settings: "palt"` on `{sel}` degrades Japanese body legibility; keep `normal` on body copy.', line)

            # 9. Optional Liquid Glass budget tracking
            if prop in ("backdrop-filter", "-webkit-backdrop-filter") and "blur(" in val_lower:
                glass_selectors.add(sel)

            # 10. Fixed bar Safe Area tracking
            if prop == "position" and val_lower == "fixed":
                if re.search(r"(nav|bar|header|footer|toolbar|dock|sheet|drawer)", sel, re.I):
                    has_fixed_edge_bar = True

        # 11. Track non-auto positive child margins (Stack delegation check)
        if not RESET_SELECTOR_RE.match(sel) and not is_bleed and not is_pseudo:
            has_child_margin = False
            for d in rule.decls:
                if d.prop in MARGIN_PROPS:
                    v = d.value.lower().strip()
                    if v in ("0", "0px", "auto", "0 auto", "0px auto"):
                        continue
                    if d.prop in ("margin-inline", "margin-left", "margin-right") and v == "auto":
                        continue
                    if re.search(r"[1-9]\d*(?:\.\d+)?(px|rem|em)|var\(\s*--space-[1-9]", v):
                        has_child_margin = True
                        break
            if has_child_margin:
                child_margin_rules.append((sel, rule.line))

        # 12. Touch target minimum check on interactive selectors
        if INTERACTIVE_SELECTOR_RE.search(sel) and not is_pseudo and not in_pointer_fine:
            if not re.search(r"type\s*=\s*[\"']?(checkbox|radio|hidden|range)", sel, re.I):
                if sel not in after_expanded_bases:
                    h_decl = prop_map.get("min-height") or prop_map.get("height")
                    if h_decl:
                        m_h = re.match(r"^(\d+(?:\.\d+)?)px$", h_decl.value.strip().lower())
                        if m_h and 0 < float(m_h.group(1)) < touch_floor:
                            add_error(
                                "touch-target-too-small",
                                f"Interactive control `{sel}` sets `{h_decl.prop}: {h_decl.value}` (< {touch_floor}px target floor for `{target}`). Keep >= {touch_floor}px, scope inside `@media (pointer: fine)`, or expand hit area via `::after`.",
                                h_decl.line,
                            )

    # Aggregate stylesheet-level checks
    if has_multi_col_or_sidebar and not has_responsive_query:
        add_warn(
            "missing-breakpoints",
            "Multi-column grid or fixed sidebar detected without any `@media` or `@container` responsive breakpoint rules.",
        )

    if len(child_margin_rules) >= 4 and len(child_margin_rules) >= max(4, gap_rule_count * 3):
        sample = ", ".join(f"`{s}` (L{ln})" for s, ln in child_margin_rules[:4])
        add_warn(
            "child-margin-abuse",
            f"Found {len(child_margin_rules)} rules using outward child margins ({sample}) vs. {gap_rule_count} `gap` declaration(s); delegate spacing to parent `.stack`/`.inline` `gap`.",
        )

    if len(glass_selectors) > 2:
        add_warn(
            "glass-budget-exceeded",
            f"Found `backdrop-filter: blur(...)` on {len(glass_selectors)} selectors ({', '.join(sorted(glass_selectors)[:4])}); keep optional glass strictly <= 2 floating regions per viewport.",
        )

    if has_motion and "prefers-reduced-motion" not in all_css:
        add_warn("missing-reduced-motion", "CSS defines transitions/animations without `@media (prefers-reduced-motion: reduce)`.")

    if has_fixed_edge_bar and not has_safe_area:
        add_warn("missing-safe-area", "Found fixed bar/drawer without `env(safe-area-inset-*)`; add safe-area insets for mobile notched/gesture screens.")

    if has_column_flex:
        for rule in rules:
            if re.search(r"\binput\b", rule.selector, re.I):
                flex_d = next((d for d in rule.decls if d.prop == "flex"), None)
                if flex_d and re.match(r"^1(\s+1\s+0%?)?$", flex_d.value.strip().lower()):
                    add_warn(
                        "flex-1-column-risk",
                        f"`flex: {flex_d.value}` on `{rule.selector}` inside a stylesheet using `flex-direction: column` can collapse stacked mobile inputs; set `flex: none; min-height: {touch_floor}px;` on Compact.",
                        flex_d.line,
                    )

    if not is_css_file:
        has_text_input = bool(
            re.search(r'<input\b[^>]*type\s*=\s*["\']?(text|email|search|url|tel|password)["\']?', body_only, re.I)
        )
        if has_text_input and not re.search(r"appearance\s*:\s*none", all_css, re.I):
            add_warn("missing-appearance-none", "Found styled text/email/search input without `appearance: none` (`-webkit-appearance: none`).")

    return {
        "file": str(path),
        "target": target,
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "info": info,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic layout, grid, and spacing auditor for unified-ui-layout.")
    parser.add_argument("files", nargs="+", type=Path, help="HTML or CSS file(s) to audit")
    parser.add_argument(
        "--target",
        choices=("web", "android"),
        default="web",
        help="Touch target floor: `web` (44px, default for Web/iOS) or `android` (48px)",
    )
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")
    args = parser.parse_args()

    results = []
    any_error = False
    for f in args.files:
        if not f.exists():
            results.append(
                {
                    "file": str(f),
                    "target": args.target,
                    "ok": False,
                    "errors": [{"code": "missing-file", "message": "File not found", "line": None}],
                    "warnings": [],
                    "info": [],
                }
            )
            any_error = True
            continue
        res = audit_file(f, target=args.target)
        results.append(res)
        if not res["ok"]:
            any_error = True

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for res in results:
            status = "PASS" if res["ok"] else "FAIL"
            print(f"[{status}] {res['file']}")
            for msg in res["info"]:
                print(f"  [INFO]  {msg}")
            for err in res["errors"]:
                loc = f":{err['line']}" if err["line"] else ""
                print(f"  [ERROR] {err['code']}{loc} - {err['message']}")
            for warn in res["warnings"]:
                loc = f":{warn['line']}" if warn["line"] else ""
                print(f"  [WARN]  {warn['code']}{loc} - {warn['message']}")

    return 1 if any_error else 0


if __name__ == "__main__":
    sys.exit(main())
