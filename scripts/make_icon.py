#!/usr/bin/env python3
"""Zero-dependency vector project icon & dual-theme Hero lockup SVG generator.

Produces Camo-safe, pure-vector 128x128 Squircle icons (5 geometric presets,
6 curated palettes) and optional dual-theme horizontal Hero lockups
(`*-light.svg` + `*-dark.svg`) ready for GitHub `<picture>` embedding.
"""

from __future__ import annotations

import argparse
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path

PALETTES: dict[str, dict[str, str]] = {
    "cyan": {
        "bg0": "#131C31",
        "bg1": "#0B1120",
        "bg2": "#060913",
        "rim0": "#38BDF8",
        "rim1": "#1E293B",
        "accent0": "#22D3EE",
        "accent1": "#0284C7",
        "soft": "#7DD3FC",
        "glow": "#22D3EE",
    },
    "blue": {
        "bg0": "#172036",
        "bg1": "#0D1322",
        "bg2": "#070A12",
        "rim0": "#60A5FA",
        "rim1": "#1E293B",
        "accent0": "#60A5FA",
        "accent1": "#2563EB",
        "soft": "#93C5FD",
        "glow": "#3B82F6",
    },
    "emerald": {
        "bg0": "#102420",
        "bg1": "#0A1715",
        "bg2": "#060D0C",
        "rim0": "#34D399",
        "rim1": "#1A332D",
        "accent0": "#34D399",
        "accent1": "#059669",
        "soft": "#6EE7B7",
        "glow": "#10B981",
    },
    "violet": {
        "bg0": "#1D1633",
        "bg1": "#110D20",
        "bg2": "#080612",
        "rim0": "#A78BFA",
        "rim1": "#2D224C",
        "accent0": "#C084FC",
        "accent1": "#7C3AED",
        "soft": "#DDD6FE",
        "glow": "#8B5CF6",
    },
    "amber": {
        "bg0": "#261B12",
        "bg1": "#17100B",
        "bg2": "#0D0805",
        "rim0": "#FBBF24",
        "rim1": "#3F2B1A",
        "accent0": "#FCD34D",
        "accent1": "#D97706",
        "soft": "#FDE68A",
        "glow": "#F59E0B",
    },
    "rose": {
        "bg0": "#291420",
        "bg1": "#180C13",
        "bg2": "#0D060A",
        "rim0": "#FB7185",
        "rim1": "#421D2E",
        "accent0": "#FB7185",
        "accent1": "#E11D48",
        "soft": "#FDA4AF",
        "glow": "#F43F5E",
    },
}

PRESETS = ("flow", "shield", "terminal", "spark", "monogram")


def _glyph_markup(preset: str, p: dict[str, str], text: str = "RC") -> str:
    if preset == "flow":
        return f"""
  <g fill="none" stroke="url(#accentGrad)" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">
    <path d="M40 44 H74 C82 44 86 48 86 56 V62"/>
    <path d="M40 84 H62 C70 84 74 80 74 72 V64"/>
    <path d="M52 64 H90" stroke="{p['soft']}" stroke-opacity="0.85"/>
  </g>
  <rect x="26" y="34" width="22" height="20" rx="6" fill="url(#accentGrad)"/>
  <rect x="26" y="74" width="22" height="20" rx="6" fill="#1E293B" stroke="{p['accent0']}" stroke-width="2.8"/>
  <rect x="78" y="54" width="24" height="20" rx="6" fill="url(#accentGrad)"/>
  <circle cx="37" cy="44" r="3" fill="#0B1120"/>
  <circle cx="90" cy="64" r="3.2" fill="#0B1120"/>
  <circle cx="64" cy="64" r="4" fill="{p['soft']}"/>"""

    if preset == "shield":
        return f"""
  <path d="M64 24 L96 36 V62 C96 82 82 96 64 104 C46 96 32 82 32 62 V36 Z"
        fill="url(#accentGrad)" fill-opacity="0.16" stroke="url(#accentGrad)" stroke-width="4" stroke-linejoin="round"/>
  <path d="M64 34 L87 43 V61 C87 76 77 87 64 94 C51 87 41 76 41 61 V43 Z"
        fill="none" stroke="{p['soft']}" stroke-opacity="0.4" stroke-width="1.5"/>
  <path d="M50 64 L60 74 L80 52" fill="none" stroke="url(#accentGrad)" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>"""

    if preset == "terminal":
        return f"""
  <rect x="24" y="30" width="80" height="68" rx="12" fill="#0F172A" stroke="url(#accentGrad)" stroke-width="3.2"/>
  <circle cx="37" cy="42" r="3" fill="#F87171"/>
  <circle cx="48" cy="42" r="3" fill="#FBBF24"/>
  <circle cx="59" cy="42" r="3" fill="#34D399"/>
  <line x1="25" y1="52" x2="103" y2="52" stroke="{p['rim1']}" stroke-width="2"/>
  <path d="M38 66 L50 75 L38 84" fill="none" stroke="url(#accentGrad)" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="58" y1="84" x2="84" y2="84" stroke="{p['soft']}" stroke-width="4.8" stroke-linecap="round"/>"""

    if preset == "spark":
        return f"""
  <circle cx="64" cy="64" r="34" fill="none" stroke="{p['soft']}" stroke-opacity="0.25" stroke-width="2" stroke-dasharray="5 5"/>
  <path d="M64 26 C66 49 79 62 102 64 C79 66 66 79 64 102 C62 79 49 66 26 64 C49 62 62 49 64 26 Z"
        fill="url(#accentGrad)"/>
  <circle cx="90" cy="38" r="4.5" fill="{p['soft']}"/>
  <circle cx="38" cy="90" r="3" fill="{p['soft']}" fill-opacity="0.75"/>"""

    if preset == "monogram":
        raw_label = (text or "RC").strip()[:3].upper()
        font_size = 46 if len(raw_label) <= 2 else 36
        label = saxutils.escape(raw_label)
        return f"""
  <rect x="24" y="24" width="80" height="80" rx="18" fill="none" stroke="url(#accentGrad)" stroke-width="2.4" stroke-opacity="0.55"/>
  <text x="64" y="79" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"
        font-size="{font_size}" font-weight="800" letter-spacing="1" fill="url(#accentGrad)">{label}</text>"""

    raise ValueError(f"Unsupported preset: {preset!r}")


def render_icon_svg(
    *,
    preset: str = "flow",
    palette: str = "cyan",
    label: str = "Project Logo",
    text: str = "RC",
) -> str:
    if preset not in PRESETS:
        raise ValueError(f"preset must be one of {PRESETS}, got {preset!r}")
    if palette not in PALETTES:
        raise ValueError(f"palette must be one of {tuple(PALETTES)}, got {palette!r}")

    p = PALETTES[palette]
    esc_label = saxutils.escape(label, {'"': "&quot;"})
    glyph = _glyph_markup(preset, p, text=text)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="{esc_label}">
  <title>{saxutils.escape(label)}</title>
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['bg0']}"/>
      <stop offset="55%" stop-color="{p['bg1']}"/>
      <stop offset="100%" stop-color="{p['bg2']}"/>
    </linearGradient>
    <linearGradient id="rimGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['rim0']}" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="{p['rim1']}" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent0']}"/>
      <stop offset="100%" stop-color="{p['accent1']}"/>
    </linearGradient>
    <radialGradient id="glowTop" cx="28%" cy="22%" r="60%">
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#bgGrad)" stroke="url(#rimGrad)" stroke-width="2"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowTop)"/>{glyph}
</svg>
"""


def render_lockup_svg(
    *,
    title: str,
    subtitle: str = "",
    preset: str = "flow",
    palette: str = "cyan",
    theme: str = "light",
    text: str = "RC",
) -> str:
    if theme not in ("light", "dark"):
        raise ValueError("theme must be 'light' or 'dark'")
    p = PALETTES[palette]
    title_fg = "#0f172a" if theme == "light" else "#f8fafc"
    sub_fg = "#475569" if theme == "light" else "#94a3b8"
    glyph = _glyph_markup(preset, p, text=text)

    def _visual_units(s: str) -> int:
        return sum(2 if ord(ch) > 0x2E7F else 1 for ch in s)

    width = max(460, 148 + max(_visual_units(title) * 20, _visual_units(subtitle) * 9) + 32)
    height = 108
    esc_title = saxutils.escape(title)
    esc_sub = saxutils.escape(subtitle)
    title_y = 52 if subtitle else 66

    sub_el = (
        f'\n  <text x="128" y="79" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" '
        f'font-size="15" font-weight="500" fill="{sub_fg}">{esc_sub}</text>'
        if subtitle
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{saxutils.escape(title, {chr(34): '&quot;'})}">
  <title>{esc_title}</title>
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['bg0']}"/>
      <stop offset="55%" stop-color="{p['bg1']}"/>
      <stop offset="100%" stop-color="{p['bg2']}"/>
    </linearGradient>
    <linearGradient id="rimGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['rim0']}" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="{p['rim1']}" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent0']}"/>
      <stop offset="100%" stop-color="{p['accent1']}"/>
    </linearGradient>
    <radialGradient id="glowTop" cx="28%" cy="22%" r="60%">
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g transform="translate(16, 12) scale(0.65625)">
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#bgGrad)" stroke="url(#rimGrad)" stroke-width="2"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowTop)"/>{glyph}
  </g>
  <text x="128" y="{title_y}" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"
        font-size="34" font-weight="800" letter-spacing="-0.5" fill="{title_fg}">{esc_title}</text>{sub_el}
</svg>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate crisp 128x128 vector Squircle icons and dual-theme Hero lockups."
    )
    parser.add_argument("--preset", choices=PRESETS, default="flow", help="Geometric icon preset.")
    parser.add_argument("--palette", choices=tuple(PALETTES), default="cyan", help="Color palette.")
    parser.add_argument("--label", default="Project Logo", help="Accessible SVG aria-label/title.")
    parser.add_argument("--text", default="RC", help="1-3 letter monogram (used when --preset monogram).")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/icon.svg"), help="Output icon SVG path.")
    parser.add_argument("--lockup-stem", type=Path, help="Optional stem to also emit <stem>-light.svg and <stem>-dark.svg.")
    parser.add_argument("--title", default="", help="Title text for horizontal lockup.")
    parser.add_argument("--subtitle", default="", help="Optional subtitle for horizontal lockup.")
    parser.add_argument("--dry-run", action="store_true", help="Render without writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    icon_svg = render_icon_svg(
        preset=args.preset,
        palette=args.palette,
        label=args.label,
        text=args.text,
    )
    if not args.dry_run:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(icon_svg, encoding="utf-8", newline="\n")
    esc_label = saxutils.escape(args.label, {'"': "&quot;"})
    print(f'<img src="{args.out.as_posix()}" alt="{esc_label}" width="80" height="80" />')

    if args.lockup_stem:
        title = args.title or args.label
        esc_title = saxutils.escape(title, {'"': "&quot;"})
        stem = args.lockup_stem.as_posix().removesuffix(".svg")
        light_path = Path(f"{stem}-light.svg")
        dark_path = Path(f"{stem}-dark.svg")
        light_svg = render_lockup_svg(
            title=title, subtitle=args.subtitle, preset=args.preset, palette=args.palette, theme="light", text=args.text
        )
        dark_svg = render_lockup_svg(
            title=title, subtitle=args.subtitle, preset=args.preset, palette=args.palette, theme="dark", text=args.text
        )
        if not args.dry_run:
            light_path.parent.mkdir(parents=True, exist_ok=True)
            light_path.write_text(light_svg, encoding="utf-8", newline="\n")
            dark_path.write_text(dark_svg, encoding="utf-8", newline="\n")
        print(
            "<picture>\n"
            f'  <source media="(prefers-color-scheme: dark)" srcset="{dark_path.as_posix()}" />\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="{light_path.as_posix()}" />\n'
            f'  <img src="{light_path.as_posix()}" alt="{esc_title}" width="420" />\n'
            "</picture>"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
