#!/usr/bin/env python3
"""Zero-dependency offline SVG badge generator for timeout-free GitHub READMEs.

Generates crisp, Camo-safe flat-square (default), flat, or pill SVG badges with:
- Accurate mixed ASCII / CJK / Emoji width estimation (no text clipping)
- Optional local SVG icon embedding via base64 data URI (100% GitHub CSP-safe)
- Auto-contrast text color (WCAG relative luminance)
- Single CLI mode or JSON manifest batch mode
- Ready-to-paste Markdown / HTML snippet output
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

COLOR_PRESETS: dict[str, str] = {
    "blue": "#0969da",
    "brightgreen": "#2ea44f",
    "green": "#2ea44f",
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
    "slate": "#475569",
    "gray": "#555555",
    "grey": "#555555",
    "lightgrey": "#64748b",
    "dark": "#1f232b",
    "black": "#181717",
}

DEFAULT_LABEL_COLOR = "#555555"
VALID_STYLES = ("flat-square", "flat", "pill")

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
        if code >= 0x1F300:  # Emoji / pictographs
            total += 12.0
        elif (
            0x2E80 <= code <= 0x9FFF
            or 0xAC00 <= code <= 0xD7AF
            or 0xF900 <= code <= 0xFAFF
            or 0xFF00 <= code <= 0xFFEF
        ):  # CJK / fullwidth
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
    # Add slight safety margin so textLength never squashes glyphs on Linux/macOS/Windows.
    return max(10, int(round(total + 2.0)))


def load_icon_data_uri(icon_path: Path, icon_color: str | None = None) -> str:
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
            icon_p = (manifest_dir / str(entry["icon"])).resolve()
            icon_uri = load_icon_data_uri(icon_p, entry.get("icon_color"))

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
        description="Generate crisp, offline, Camo-safe SVG badges for GitHub READMEs."
    )
    parser.add_argument("--manifest", type=Path, help="JSON manifest describing a batch of badges.")
    parser.add_argument("--out-dir", type=Path, default=Path("docs/assets/badges"), help="Output directory for manifest mode.")
    parser.add_argument("--label", default="", help="Left-side label text (omit for single-pill badge).")
    parser.add_argument("--message", help="Right-side message text (required in single-badge mode).")
    parser.add_argument("--color", default="blue", help="Message background color (hex or preset name).")
    parser.add_argument("--label-color", default=DEFAULT_LABEL_COLOR, help="Label background color.")
    parser.add_argument("--style", choices=VALID_STYLES, default="flat-square", help="Badge corner/gradient style.")
    parser.add_argument("--icon", type=Path, help="Optional local SVG icon to embed as a base64 data URI.")
    parser.add_argument("--icon-color", help="Optional fill tint for the embedded SVG icon.")
    parser.add_argument("--href", help="Optional link URL for emitted Markdown/HTML snippet.")
    parser.add_argument("--out", type=Path, help="Output SVG file path (single-badge mode).")
    parser.add_argument("--rel-prefix", default="docs/assets/badges", help="Relative path prefix for emitted snippets.")
    parser.add_argument("--emit", choices=("none", "markdown", "html"), default="markdown", help="Snippet format to print.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and print output without writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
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
        print("Error: --message is required unless --manifest is provided.", file=sys.stderr)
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
