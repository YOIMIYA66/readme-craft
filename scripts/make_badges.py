#!/usr/bin/env python3
"""Zero-dependency offline SVG badge generator & shields.io migration tool.

Generates crisp, Camo-safe flat-square (default), flat, or pill SVG badges with:
- Accurate mixed ASCII / CJK / Emoji width estimation (no text clipping)
- 20 clean-room built-in 24x24 geometric dev icons (`--icon terminal|shield|...`)
  plus local SVG icon embedding via base64 data URI (100% GitHub CSP-safe)
- Auto-contrast text color (WCAG relative luminance)
- Single CLI mode, JSON manifest batch mode, and `--migrate README.md` mode
  to convert static `img.shields.io/badge/...` URLs into local timeout-free SVGs
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import urllib.parse
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

COLOR_PRESETS: dict[str, str] = {
    "blue": "#0969da",
    "brightgreen": "#2ea44f",
    "green": "#2ea44f",
    "yellowgreen": "#65a30d",
    "emerald": "#10b981",
    "teal": "#0d9488",
    "cyan": "#0e7490",
    "sky": "#0284c7",
    "indigo": "#4f46e5",
    "violet": "#7c3aed",
    "purple": "#7c3aed",
    "amber": "#d97706",
    "orange": "#ea580c",
    "yellow": "#eab308",
    "red": "#dc2626",
    "rose": "#e11d48",
    "pink": "#db2777",
    "slate": "#475569",
    "gray": "#555555",
    "grey": "#555555",
    "lightgrey": "#64748b",
    "lightgray": "#64748b",
    "dark": "#1f232b",
    "black": "#181717",
    "informational": "#0969da",
    "success": "#2ea44f",
    "important": "#ea580c",
    "critical": "#dc2626",
    "inactive": "#64748b",
}

DEFAULT_LABEL_COLOR = "#555555"
VALID_STYLES = ("flat-square", "flat", "pill")

# 20 original, clean-room 24x24 geometric SVG icon fragments (MIT, zero external deps).
BUILTIN_ICONS: dict[str, str] = {
    "terminal": '<polyline points="4 17 10 11 4 5" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="19" x2="20" y2="19" stroke="COLOR" stroke-width="2.4" stroke-linecap="round"/>',
    "shield": '<path d="M12 2L4 5v6c0 5.2 3.4 9.9 8 11 4.6-1.1 8-5.8 8-11V5l-8-3z" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linejoin="round"/><polyline points="9 12 11 14 15.5 9.5" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    "code": '<polyline points="8 6 2 12 8 18" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><polyline points="16 6 22 12 16 18" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><line x1="14" y1="4" x2="10" y2="20" stroke="COLOR" stroke-width="2.1" stroke-linecap="round"/>',
    "branch": '<circle cx="6" cy="6" r="2.6" fill="none" stroke="COLOR" stroke-width="2.2"/><circle cx="18" cy="8" r="2.6" fill="none" stroke="COLOR" stroke-width="2.2"/><circle cx="6" cy="18" r="2.6" fill="none" stroke="COLOR" stroke-width="2.2"/><path d="M6 8.6V15.4M18 10.6c0 4-3 5.4-9.4 5.4" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round"/>',
    "package": '<path d="M12 2.5L20 7v10l-8 4.5L4 17V7l8-4.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><path d="M4 7l8 4.5L20 7M12 11.5v10" fill="none" stroke="COLOR" stroke-width="2"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2" fill="none" stroke="COLOR" stroke-width="2.2"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round"/>',
    "check": '<circle cx="12" cy="12" r="9" fill="none" stroke="COLOR" stroke-width="2.2"/><polyline points="8 12.2 10.8 15 16.5 9.2" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
    "bolt": '<polygon points="13 2 4.5 13.5 11.5 13.5 10.5 22 19.5 10.5 12.5 10.5 13 2" fill="COLOR"/>',
    "layers": '<polygon points="12 3 21 8 12 13 3 8 12 3" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><polyline points="3 12.5 12 17.5 21 12.5" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/><polyline points="3 17 12 22 21 17" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
    "book": '<path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v18H6.5A2.5 2.5 0 0 0 4 22V4.5z" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linejoin="round"/><line x1="8" y1="7" x2="16" y2="7" stroke="COLOR" stroke-width="2" stroke-linecap="round"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2" fill="none" stroke="COLOR" stroke-width="2.2"/><rect x="10" y="10" width="4" height="4" fill="COLOR"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" stroke="COLOR" stroke-width="2" stroke-linecap="round"/>',
    "globe": '<circle cx="12" cy="12" r="9" fill="none" stroke="COLOR" stroke-width="2.1"/><ellipse cx="12" cy="12" rx="4.2" ry="9" fill="none" stroke="COLOR" stroke-width="1.9"/><line x1="3.2" y1="12" x2="20.8" y2="12" stroke="COLOR" stroke-width="1.9"/>',
    "sparkles": '<path d="M12 2.5c.8 4.8 3.2 7.2 8 8-4.8.8-7.2 3.2-8 8-.8-4.8-3.2-7.2-8-8 4.8-.8 7.2-3.2 8-8z" fill="COLOR"/><circle cx="19" cy="5" r="1.6" fill="COLOR"/>',
    "star": '<polygon points="12 2.5 14.9 8.6 21.5 9.5 16.7 14.1 17.9 20.8 12 17.6 6.1 20.8 7.3 14.1 2.5 9.5 9.1 8.6 12 2.5" fill="COLOR"/>',
    "wrench": '<path d="M14.7 6.3a4.5 4.5 0 0 0-5.8 5.8L3.6 17.4a2 2 0 1 0 2.8 2.8l5.3-5.3a4.5 4.5 0 0 0 5.8-5.8l-2.5 2.5-2.8-2.8 2.5-2.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/>',
    "rocket": '<path d="M12 2.5c3.8 2 6 6.2 6 10.5l-3 3H9l-3-3C6 8.7 8.2 4.5 12 2.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><circle cx="12" cy="10" r="1.8" fill="COLOR"/><path d="M9 19l3 2.5 3-2.5" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linecap="round"/>',
    "database": '<ellipse cx="12" cy="5.5" rx="7.5" ry="3" fill="none" stroke="COLOR" stroke-width="2.1"/><path d="M4.5 5.5v13c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-13" fill="none" stroke="COLOR" stroke-width="2.1"/><path d="M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3" fill="none" stroke="COLOR" stroke-width="1.9"/>',
    "file": '<path d="M6 2.5h8l5 5V21.5H6V2.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><polyline points="14 2.5 14 7.5 19 7.5" fill="none" stroke="COLOR" stroke-width="2"/>',
    "eye": '<path d="M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12z" fill="none" stroke="COLOR" stroke-width="2.1"/><circle cx="12" cy="12" r="2.8" fill="COLOR"/>',
    "flow": '<rect x="2.5" y="4" width="6.5" height="5.5" rx="1.5" fill="COLOR"/><rect x="15" y="14.5" width="6.5" height="5.5" rx="1.5" fill="COLOR"/><path d="M9 6.8h4a2 2 0 0 1 2 2v5.7" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round"/>',
}

STATIC_SHIELDS_URL_RE = re.compile(
    r"https?://img\.shields\.io/(?:badge|static/v1)(?:[^\s\"'<>()]|\([^\s\"'<>()]*\))+",
    re.IGNORECASE,
)

# Approximate Verdana 11px character widths in px (calibrated against Shields.io metrics).
NARROW_CHARS = set("ilIj1.,;:'|!()[]` ")
MEDIUM_NARROW_CHARS = set("frtJ\"-/\\")
WIDE_CHARS = set("mwMW@%&#")
UPPER_CHARS = set("ABCDEFGHKLNOPQRSTUVXYZ")


def normalize_color(raw: str | None, fallback: str = "#0969da") -> str:
    if not raw:
        return fallback
    key = raw.strip().lower()
    if key in COLOR_PRESETS:
        return COLOR_PRESETS[key]
    hex_val = key.lstrip("#")
    if re.fullmatch(r"[0-9a-f]{3}|[0-9a-f]{6}", hex_val):
        if len(hex_val) == 3:
            hex_val = "".join(c * 2 for c in hex_val)
        return f"#{hex_val}"
    raise ValueError(f"Unsupported color value: {raw!r}")


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def _linear(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * _linear(r) + 0.7152 * _linear(g) + 0.0722 * _linear(b)


def contrast_text_color(bg_hex: str) -> str:
    return "#1f2328" if _relative_luminance(bg_hex) > 0.45 else "#ffffff"


def estimate_text_width(text: str) -> int:
    """Estimate rendered width (px) at Verdana 11px, handling ASCII, CJK, and Emoji."""
    if not text:
        return 0
    total = 0.0
    for ch in text:
        code = ord(ch)
        if code >= 0x1F300:
            total += 12.0
        elif (
            0x2E80 <= code <= 0x9FFF
            or 0xAC00 <= code <= 0xD7AF
            or 0xF900 <= code <= 0xFAFF
            or 0xFF00 <= code <= 0xFFEF
        ):
            total += 11.2
        elif ch in NARROW_CHARS:
            total += 3.8
        elif ch in MEDIUM_NARROW_CHARS:
            total += 4.8
        elif ch in WIDE_CHARS:
            total += 9.4
        elif ch in UPPER_CHARS:
            total += 7.4
        elif ch.isdigit():
            total += 6.6
        else:
            total += 6.2
    return max(10, int(round(total + 2.0)))


def render_builtin_icon_data_uri(name: str, color: str = "#ffffff") -> str:
    key = name.strip().lower().removeprefix("builtin:")
    if key not in BUILTIN_ICONS:
        raise ValueError(f"Unknown built-in icon {name!r}. Available: {', '.join(sorted(BUILTIN_ICONS))}")
    tint = normalize_color(color, "#ffffff")
    body = BUILTIN_ICONS[key].replace("COLOR", tint)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{body}</svg>'
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def load_icon_data_uri(icon_spec: str | Path, icon_color: str | None = None, *, base_dir: Path | None = None) -> str:
    spec_str = str(icon_spec).strip()
    key = spec_str.lower().removeprefix("builtin:")
    if spec_str.lower().startswith("builtin:") or (key in BUILTIN_ICONS and not Path(spec_str).suffix):
        return render_builtin_icon_data_uri(key, icon_color or "#ffffff")

    icon_path = Path(spec_str)
    if not icon_path.is_absolute() and base_dir is not None:
        icon_path = (base_dir / icon_path).resolve()
    raw = icon_path.read_text(encoding="utf-8").strip()
    if "<svg" not in raw.lower():
        raise ValueError(f"Icon file is not valid SVG: {icon_path}")
    if icon_color:
        color = normalize_color(icon_color)
        if re.search(r'<svg\b[^>]*\bfill=', raw, flags=re.IGNORECASE):
            raw = re.sub(
                r'(<svg\b[^>]*\bfill=)(["\'])[^"\']*\2',
                rf'\1"{color}"',
                raw,
                count=1,
                flags=re.IGNORECASE,
            )
        else:
            raw = re.sub(r"<svg\b", f'<svg fill="{color}"', raw, count=1, flags=re.IGNORECASE)
    encoded = base64.b64encode(raw.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "badge"


def _unescape_shields_part(raw: str) -> str:
    # Shields.io rules: `--` -> `-`, `__` -> `_`, single `_` -> ` `
    s = urllib.parse.unquote(raw)
    s = s.replace("--", "\x00HYPHEN\x00").replace("__", "\x00UNDER\x00")
    s = s.replace("_", " ")
    return s.replace("\x00HYPHEN\x00", "-").replace("\x00UNDER\x00", "_")


def parse_static_shields_url(url: str) -> dict[str, str] | None:
    """Parse a static `img.shields.io/badge/...` or `/static/v1?...` URL into badge fields."""
    clean_url = url.replace("&amp;", "&")
    parsed = urllib.parse.urlsplit(clean_url)
    if (parsed.hostname or "").lower() != "img.shields.io":
        return None
    qs = urllib.parse.parse_qs(parsed.query)

    def _q(name: str, default: str = "") -> str:
        vals = qs.get(name)
        return vals[0].strip() if vals else default

    path = parsed.path
    label = ""
    message = ""
    color = "#0969da"

    if path.startswith("/static/v1"):
        label = _q("label")
        message = _q("message")
        color = _q("color") or "blue"
    elif path.startswith("/badge/"):
        body = path[len("/badge/") :].removesuffix(".svg")
        # Split on single `-` (ignoring `--` escaped hyphens)
        tokens = re.split(r"(?<!-)-(?!-)", body)
        if len(tokens) >= 3:
            label = _unescape_shields_part("-".join(tokens[:-2]))
            message = _unescape_shields_part(tokens[-2])
            color = urllib.parse.unquote(tokens[-1])
        elif len(tokens) == 2:
            message = _unescape_shields_part(tokens[0])
            color = urllib.parse.unquote(tokens[1])
        else:
            return None
        if _q("label"):
            label = _q("label")
        if _q("color"):
            color = _q("color")
    else:
        return None

    if not message.strip():
        return None

    raw_style = _q("style", "flat-square").lower()
    style = raw_style if raw_style in VALID_STYLES else "flat-square"
    label_color = _q("labelColor", DEFAULT_LABEL_COLOR)
    try:
        norm_color = normalize_color(color)
    except ValueError:
        norm_color = "#0969da"
    try:
        norm_label_color = normalize_color(label_color, DEFAULT_LABEL_COLOR)
    except ValueError:
        norm_label_color = DEFAULT_LABEL_COLOR

    return {
        "label": label,
        "message": message,
        "color": norm_color,
        "label_color": norm_label_color,
        "style": style,
    }


def _replace_non_code_spans(line: str, replacer) -> str:
    """Apply `replacer(segment)` only to non-inline-code, non-HTML-comment segments of a single line."""
    # Split out inline code spans (`...`) and inline HTML comments (<!-- ... -->)
    token_re = re.compile(r"(`+[^`]*`+|<!--.*?-->)")
    parts = token_re.split(line)
    out: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            out.append(part)
        else:
            out.append(replacer(part))
    return "".join(out)


def migrate_readme_badges(
    readme_path: Path,
    *,
    out_dir: Path,
    rel_prefix: str = "docs/assets/badges",
    default_style: str = "flat-square",
    dry_run: bool = False,
) -> list[dict[str, Any]]:
    """Replace static `img.shields.io` badge URLs in `readme_path` with self-hosted SVGs.

    Skips fenced code blocks, inline code spans, HTML comments, `readme-craft:allow-shields`
    lines, and `<!-- readme-craft-disable ... -->` suppressed scopes.
    """
    original = readme_path.read_text(encoding="utf-8")
    prefix = rel_prefix.replace("\\", "/").rstrip("/")
    migrated: list[dict[str, Any]] = []
    seen_urls: dict[str, str] = {}
    used_filenames: set[str] = set()

    # Track fenced code blocks, multiline HTML comments, and inline suppressions
    fence_re = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
    disable_next_re = re.compile(r"<!--\s*readme-craft-disable-next-line\b([^>]*)-->", re.IGNORECASE)
    disable_re = re.compile(r"<!--\s*readme-craft-disable\b(?!-next-line)([^>]*)-->", re.IGNORECASE)
    enable_re = re.compile(r"<!--\s*readme-craft-enable\b([^>]*)-->", re.IGNORECASE)

    def _suppresses_shields(raw_codes: str) -> bool:
        tokens = [t.strip().lower() for t in re.split(r"[\s,]+", raw_codes.strip()) if t.strip()]
        if not tokens:
            return True
        return any(t in ("*", "all", "badge/static-shields", "static-shields") for t in tokens)

    in_fence = False
    fence_char = ""
    fence_len = 0
    in_html_comment = False
    file_disabled = False
    disable_next = False

    def _convert_match(match: re.Match[str]) -> str:
        raw_url = match.group(0)
        if raw_url in seen_urls:
            return seen_urls[raw_url]
        spec = parse_static_shields_url(raw_url)
        if not spec:
            return raw_url

        base_slug = slugify(f"{spec['label']}-{spec['message']}" if spec["label"] else spec["message"])[:64]
        filename = f"{base_slug}.svg"
        counter = 2
        while filename in used_filenames:
            filename = f"{base_slug}-{counter}.svg"
            counter += 1
        used_filenames.add(filename)

        svg = render_badge_svg(
            label=spec["label"],
            message=spec["message"],
            color=spec["color"],
            label_color=spec["label_color"],
            style=default_style or spec["style"],
        )
        dest = out_dir / filename
        if not dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            dest.write_text(svg, encoding="utf-8", newline="\n")

        rel_target = f"{prefix}/{filename}" if prefix else filename
        seen_urls[raw_url] = rel_target
        migrated.append(
            {
                "from": raw_url,
                "to": rel_target,
                "path": dest.as_posix(),
                "label": spec["label"],
                "message": spec["message"],
            }
        )
        return rel_target

    out_lines: list[str] = []
    for raw_line in original.splitlines(keepends=True):
        line_body = raw_line.rstrip("\r\n")
        eol = raw_line[len(line_body) :]

        fm = fence_re.match(line_body)
        if fm:
            marker, info = fm.group(1), fm.group(2).strip()
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not info:
                in_fence = False
                fence_char = ""
                fence_len = 0
            out_lines.append(raw_line)
            continue

        if in_fence:
            out_lines.append(raw_line)
            continue

        # Handle multiline HTML comment state
        if in_html_comment:
            if "-->" in line_body:
                in_html_comment = False
            out_lines.append(raw_line)
            continue

        # Check suppression directives (outside inline code)
        no_inline = re.sub(r"`+[^`]*`+", "", line_body)
        if disable_next_re.search(no_inline):
            if any(_suppresses_shields(m.group(1)) for m in disable_next_re.finditer(no_inline)):
                disable_next = True
            out_lines.append(raw_line)
            continue
        if disable_re.search(no_inline):
            if any(_suppresses_shields(m.group(1)) for m in disable_re.finditer(no_inline)):
                file_disabled = True
            out_lines.append(raw_line)
            continue
        if enable_re.search(no_inline):
            if any(_suppresses_shields(m.group(1)) for m in enable_re.finditer(no_inline)):
                file_disabled = False
            out_lines.append(raw_line)
            continue

        line_suppressed = file_disabled or disable_next or ("readme-craft:allow-shields" in no_inline)
        disable_next = False

        if "<!--" in no_inline and "-->" not in no_inline.split("<!--", 1)[1]:
            in_html_comment = True
            out_lines.append(raw_line)
            continue

        if line_suppressed or "img.shields.io/" not in line_body.lower():
            out_lines.append(raw_line)
            continue

        new_body = _replace_non_code_spans(line_body, lambda seg: STATIC_SHIELDS_URL_RE.sub(_convert_match, seg))
        out_lines.append(new_body + eol)

    updated = "".join(out_lines)
    if migrated and not dry_run and updated != original:
        readme_path.write_text(updated, encoding="utf-8", newline="\n")
    return migrated


def render_badge_svg(
    *,
    label: str = "",
    message: str,
    color: str = "#0969da",
    label_color: str = DEFAULT_LABEL_COLOR,
    style: str = "flat-square",
    icon_data_uri: str | None = None,
) -> str:
    if style not in VALID_STYLES:
        raise ValueError(f"style must be one of {VALID_STYLES}, got {style!r}")
    if not message.strip():
        raise ValueError("Badge message must not be empty")

    msg_hex = normalize_color(color)
    lbl_hex = normalize_color(label_color, DEFAULT_LABEL_COLOR)
    msg_fg = contrast_text_color(msg_hex)
    lbl_fg = contrast_text_color(lbl_hex)

    height = 20
    radius = {"flat-square": 0, "flat": 3, "pill": 10}[style]
    pad = 6
    icon_w = 14
    icon_gap = 4

    has_label = bool(label.strip())
    has_icon = bool(icon_data_uri)

    lbl_text_w = estimate_text_width(label) if has_label else 0
    msg_text_w = estimate_text_width(message)

    if has_label:
        left_w = pad + (icon_w + icon_gap if has_icon else 0) + lbl_text_w + pad
        right_w = pad + msg_text_w + pad
    else:
        left_w = 0
        right_w = pad + (icon_w + icon_gap if has_icon else 0) + msg_text_w + pad

    total_w = left_w + right_w
    aria = f"{label}: {message}" if has_label else message
    esc_aria = saxutils.escape(aria, {'"': "&quot;"})
    esc_title = saxutils.escape(aria)
    esc_label = saxutils.escape(label)
    esc_msg = saxutils.escape(message)

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{height}" '
        f'viewBox="0 0 {total_w} {height}" role="img" aria-label="{esc_aria}">',
        f"<title>{esc_title}</title>",
    ]

    if radius > 0:
        parts.append(
            f'<clipPath id="r"><rect width="{total_w}" height="{height}" rx="{radius}" fill="#fff"/></clipPath>'
        )
        parts.append('<g clip-path="url(#r)">')
    else:
        parts.append('<g shape-rendering="crispEdges">')

    if has_label:
        parts.append(f'<rect width="{left_w}" height="{height}" fill="{lbl_hex}"/>')
        parts.append(f'<rect x="{left_w}" width="{right_w}" height="{height}" fill="{msg_hex}"/>')
    else:
        parts.append(f'<rect width="{total_w}" height="{height}" fill="{msg_hex}"/>')

    if style == "flat":
        parts.append(
            '<linearGradient id="s" x2="0" y2="100%">'
            '<stop offset="0" stop-color="#bbb" stop-opacity=".1"/>'
            '<stop offset="1" stop-opacity=".1"/>'
            "</linearGradient>"
        )
        parts.append(f'<rect width="{total_w}" height="{height}" fill="url(#s)"/>')

    parts.append("</g>")

    parts.append(
        '<g text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" '
        'text-rendering="geometricPrecision" font-size="110">'
    )

    if has_icon and icon_data_uri:
        parts.append(f'<image x="{pad}" y="3" width="{icon_w}" height="{icon_w}" href="{icon_data_uri}"/>')

    if has_label:
        lbl_x = (pad + (icon_w + icon_gap if has_icon else 0) + lbl_text_w / 2.0) * 10
        msg_x = (left_w + right_w / 2.0) * 10
        parts.append(
            f'<text x="{int(round(lbl_x))}" y="140" fill="{lbl_fg}" '
            f'textLength="{lbl_text_w * 10}" transform="scale(.1)">{esc_label}</text>'
        )
        parts.append(
            f'<text x="{int(round(msg_x))}" y="140" fill="{msg_fg}" '
            f'textLength="{msg_text_w * 10}" transform="scale(.1)">{esc_msg}</text>'
        )
    else:
        msg_x = (pad + (icon_w + icon_gap if has_icon else 0) + msg_text_w / 2.0) * 10
        parts.append(
            f'<text x="{int(round(msg_x))}" y="140" fill="{msg_fg}" '
            f'textLength="{msg_text_w * 10}" transform="scale(.1)">{esc_msg}</text>'
        )

    parts.append("</g></svg>\n")
    return "".join(parts)


def format_snippet(
    rel_path: str,
    *,
    alt: str,
    href: str | None = None,
    fmt: str = "markdown",
) -> str:
    posix_path = rel_path.replace("\\", "/")
    if fmt == "html":
        img = f'<img src="{posix_path}" alt="{saxutils.escape(alt, {chr(34): "&quot;"})}" height="20" />'
        if href:
            esc_href = saxutils.escape(href, {'"': "&quot;"})
            return f'<a href="{esc_href}">{img}</a>'
        return img
    img_md = f"![{alt}]({posix_path})"
    return f"[{img_md}]({href})" if href else img_md


def build_from_manifest(
    manifest_path: Path,
    out_dir: Path,
    *,
    default_style: str = "flat-square",
    dry_run: bool = False,
) -> list[dict[str, Any]]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = data.get("badges", data) if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError("Manifest must be a JSON array or an object with a 'badges' array")

    manifest_dir = manifest_path.parent
    results: list[dict[str, Any]] = []
    if not dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    for entry in items:
        label = str(entry.get("label", ""))
        message = str(entry["message"])
        color = str(entry.get("color", "#0969da"))
        label_color = str(entry.get("label_color", DEFAULT_LABEL_COLOR))
        style = str(entry.get("style", default_style))
        filename = str(entry.get("filename") or f"{slugify(f'{label}-{message}' if label else message)}.svg")
        if not filename.endswith(".svg"):
            filename += ".svg"

        icon_uri = None
        if entry.get("icon"):
            icon_uri = load_icon_data_uri(str(entry["icon"]), entry.get("icon_color"), base_dir=manifest_dir)

        svg = render_badge_svg(
            label=label,
            message=message,
            color=color,
            label_color=label_color,
            style=style,
            icon_data_uri=icon_uri,
        )
        dest = out_dir / filename
        if not dry_run:
            dest.write_text(svg, encoding="utf-8", newline="\n")

        alt = str(entry.get("alt") or (f"{label}: {message}" if label else message))
        results.append(
            {
                "path": dest.as_posix(),
                "filename": filename,
                "alt": alt,
                "href": entry.get("href"),
                "bytes": len(svg.encode("utf-8")),
            }
        )
    return results


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate crisp, offline, Camo-safe SVG badges or migrate static shields.io badges."
    )
    parser.add_argument("--manifest", type=Path, help="JSON manifest describing a batch of badges.")
    parser.add_argument("--migrate", type=Path, help="Migrate static img.shields.io/badge/... URLs in a README to local SVGs.")
    parser.add_argument("--list-icons", action="store_true", help="List built-in offline geometric icon names and exit.")
    parser.add_argument("--out-dir", type=Path, default=Path("docs/assets/badges"), help="Output directory for manifest/migrate mode.")
    parser.add_argument("--label", default="", help="Left-side label text (omit for single-pill badge).")
    parser.add_argument("--message", help="Right-side message text (required in single-badge mode).")
    parser.add_argument("--color", default="blue", help="Message background color (hex or preset name).")
    parser.add_argument("--label-color", default=DEFAULT_LABEL_COLOR, help="Label background color.")
    parser.add_argument("--style", choices=VALID_STYLES, default="flat-square", help="Badge corner/gradient style.")
    parser.add_argument("--icon", help="Built-in icon name (e.g. terminal, shield) or path to a local SVG file.")
    parser.add_argument("--icon-color", help="Optional fill/stroke tint for the embedded SVG icon.")
    parser.add_argument("--href", help="Optional link URL for emitted Markdown/HTML snippet.")
    parser.add_argument("--out", type=Path, help="Output SVG file path (single-badge mode).")
    parser.add_argument("--rel-prefix", default="docs/assets/badges", help="Relative path prefix for emitted snippets/migration.")
    parser.add_argument("--emit", choices=("none", "markdown", "html"), default="markdown", help="Snippet format to print.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and print output without writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.list_icons:
        print(", ".join(sorted(BUILTIN_ICONS)))
        return 0

    if args.migrate:
        migrated = migrate_readme_badges(
            args.migrate,
            out_dir=args.out_dir,
            rel_prefix=args.rel_prefix,
            default_style=args.style,
            dry_run=args.dry_run,
        )
        prefix = "[DRY-RUN] " if args.dry_run else ""
        print(f"{prefix}Migrated {len(migrated)} static shields.io badge(s) in {args.migrate.as_posix()}:")
        for item in migrated:
            print(f"  {item['from']} -> {item['to']}")
        return 0

    if args.manifest:
        results = build_from_manifest(
            args.manifest,
            args.out_dir,
            default_style=args.style,
            dry_run=args.dry_run,
        )
        prefix = args.rel_prefix.replace("\\", "/").rstrip("/")
        for item in results:
            rel = f"{prefix}/{item['filename']}" if prefix else item["filename"]
            if args.emit != "none":
                print(format_snippet(rel, alt=item["alt"], href=item["href"], fmt=args.emit))
        return 0

    if not args.message:
        print("Error: --message is required unless --manifest, --migrate, or --list-icons is provided.", file=sys.stderr)
        return 2

    icon_uri = load_icon_data_uri(args.icon, args.icon_color) if args.icon else None
    svg = render_badge_svg(
        label=args.label,
        message=args.message,
        color=args.color,
        label_color=args.label_color,
        style=args.style,
        icon_data_uri=icon_uri,
    )
    out_path = args.out or (args.out_dir / f"{slugify(f'{args.label}-{args.message}' if args.label else args.message)}.svg")
    if not args.dry_run:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(svg, encoding="utf-8", newline="\n")

    if args.emit != "none":
        alt = f"{args.label}: {args.message}" if args.label else args.message
        print(format_snippet(out_path.as_posix(), alt=alt, href=args.href, fmt=args.emit))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
