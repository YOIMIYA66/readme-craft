#!/usr/bin/env python3
"""Zero-dependency vector project icon, Hero lockup, 32px comparison gallery & Social Preview generator.

Produces Camo-safe, pure-vector:
- 128x128 Squircle icons across 8 geometric presets (`flow`, `shield`, `terminal`,
  `spark`, `monogram`, `dotgrid`, `prism`, `orbit`) and 6 curated palettes
- Dual-theme horizontal Hero lockups (`*-light.svg` + `*-dark.svg`)
- Self-contained Light+Dark HTML variant comparison gallery (`--gallery-html`)
  verifying legibility at 128px, 64px, and 32px
- 1280x640 GitHub Social Preview SVG banner (`--social-preview`)

For AI-generated IP mascot or luminous 2.5D app icon PNGs, see upstream
`s1dashu/ip-as-logo-skill`; for design-system-matched full UI icon libraries,
see upstream `sergiobanhos/generate-icons`.
"""

from __future__ import annotations

import argparse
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

PRESETS = ("flow", "shield", "terminal", "spark", "monogram", "dotgrid", "prism", "orbit")


def _glyph_markup(preset: str, p: dict[str, str], text: str = "RC", id_prefix: str = "") -> str:
    acc = f"url(#{id_prefix}accentGrad)"
    if preset == "flow":
        return f"""
  <g fill="none" stroke="{acc}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">
    <path d="M40 44 H74 C82 44 86 48 86 56 V62"/>
    <path d="M40 84 H62 C70 84 74 80 74 72 V64"/>
    <path d="M52 64 H90" stroke="{p['soft']}" stroke-opacity="0.85"/>
  </g>
  <rect x="26" y="34" width="22" height="20" rx="6" fill="{acc}"/>
  <rect x="26" y="74" width="22" height="20" rx="6" fill="#1E293B" stroke="{p['accent0']}" stroke-width="2.8"/>
  <rect x="78" y="54" width="24" height="20" rx="6" fill="{acc}"/>
  <circle cx="37" cy="44" r="3" fill="#0B1120"/>
  <circle cx="90" cy="64" r="3.2" fill="#0B1120"/>
  <circle cx="64" cy="64" r="4" fill="{p['soft']}"/>"""

    if preset == "shield":
        return f"""
  <path d="M64 24 L96 36 V62 C96 82 82 96 64 104 C46 96 32 82 32 62 V36 Z"
        fill="{acc}" fill-opacity="0.16" stroke="{acc}" stroke-width="4" stroke-linejoin="round"/>
  <path d="M64 34 L87 43 V61 C87 76 77 87 64 94 C51 87 41 76 41 61 V43 Z"
        fill="none" stroke="{p['soft']}" stroke-opacity="0.4" stroke-width="1.5"/>
  <path d="M50 64 L60 74 L80 52" fill="none" stroke="{acc}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>"""

    if preset == "terminal":
        return f"""
  <rect x="24" y="30" width="80" height="68" rx="12" fill="#0F172A" stroke="{acc}" stroke-width="3.2"/>
  <circle cx="37" cy="42" r="3" fill="#F87171"/>
  <circle cx="48" cy="42" r="3" fill="#FBBF24"/>
  <circle cx="59" cy="42" r="3" fill="#34D399"/>
  <line x1="25" y1="52" x2="103" y2="52" stroke="{p['rim1']}" stroke-width="2"/>
  <path d="M38 66 L50 75 L38 84" fill="none" stroke="{acc}" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="58" y1="84" x2="84" y2="84" stroke="{p['soft']}" stroke-width="4.8" stroke-linecap="round"/>"""

    if preset == "spark":
        return f"""
  <circle cx="64" cy="64" r="34" fill="none" stroke="{p['soft']}" stroke-opacity="0.25" stroke-width="2" stroke-dasharray="5 5"/>
  <path d="M64 26 C66 49 79 62 102 64 C79 66 66 79 64 102 C62 79 49 66 26 64 C49 62 62 49 64 26 Z"
        fill="{acc}"/>
  <circle cx="90" cy="38" r="4.5" fill="{p['soft']}"/>
  <circle cx="38" cy="90" r="3" fill="{p['soft']}" fill-opacity="0.75"/>"""

    if preset == "monogram":
        raw_label = (text or "RC").strip()[:3].upper()
        font_size = 46 if len(raw_label) <= 2 else 36
        label = saxutils.escape(raw_label)
        return f"""
  <rect x="24" y="24" width="80" height="80" rx="18" fill="none" stroke="{acc}" stroke-width="2.4" stroke-opacity="0.55"/>
  <text x="64" y="79" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"
        font-size="{font_size}" font-weight="800" letter-spacing="1" fill="{acc}">{label}</text>"""

    if preset == "dotgrid":
        # 3x3 weighted geometric matrix with crisp diagonal energy (readable at 32px)
        dots = []
        coords = (38, 64, 90)
        weights = (
            (5.5, 7.5, 10.5),
            (7.5, 11.5, 7.5),
            (10.5, 7.5, 5.5),
        )
        for r_idx, cy in enumerate(coords):
            for c_idx, cx in enumerate(coords):
                rad = weights[r_idx][c_idx]
                fill = acc if rad >= 10 else p["soft"]
                opacity = "1" if rad >= 10 else ("0.78" if rad >= 7 else "0.45")
                dots.append(f'  <circle cx="{cx}" cy="{cy}" r="{rad}" fill="{fill}" fill-opacity="{opacity}"/>')
        return "\n" + "\n".join(dots)

    if preset == "prism":
        return f"""
  <polygon points="64,22 100,44 100,84 64,106 28,84 28,44" fill="{acc}" fill-opacity="0.14" stroke="{acc}" stroke-width="3.6" stroke-linejoin="round"/>
  <polygon points="64,22 100,44 64,64 28,44" fill="{acc}" fill-opacity="0.42"/>
  <polygon points="64,64 100,44 100,84 64,106" fill="{acc}" fill-opacity="0.72"/>
  <line x1="64" y1="64" x2="64" y2="106" stroke="{p['soft']}" stroke-width="2.2"/>"""

    if preset == "orbit":
        return f"""
  <ellipse cx="64" cy="64" rx="40" ry="18" transform="rotate(-32 64 64)" fill="none" stroke="{acc}" stroke-width="3.6"/>
  <ellipse cx="64" cy="64" rx="40" ry="18" transform="rotate(32 64 64)" fill="none" stroke="{p['soft']}" stroke-opacity="0.7" stroke-width="2.6"/>
  <circle cx="64" cy="64" r="11" fill="{acc}"/>
  <circle cx="94" cy="45" r="5" fill="{p['soft']}"/>
  <circle cx="34" cy="83" r="4.5" fill="{p['accent0']}"/>"""

    raise ValueError(f"Unsupported preset: {preset!r}")


def _defs_markup(p: dict[str, str], id_prefix: str = "") -> str:
    return f"""  <defs>
    <linearGradient id="{id_prefix}bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['bg0']}"/>
      <stop offset="55%" stop-color="{p['bg1']}"/>
      <stop offset="100%" stop-color="{p['bg2']}"/>
    </linearGradient>
    <linearGradient id="{id_prefix}rimGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['rim0']}" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="{p['rim1']}" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="{id_prefix}accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent0']}"/>
      <stop offset="100%" stop-color="{p['accent1']}"/>
    </linearGradient>
    <radialGradient id="{id_prefix}glowTop" cx="28%" cy="22%" r="60%">
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>"""


def render_icon_svg(
    *,
    preset: str = "flow",
    palette: str = "cyan",
    label: str = "Project Logo",
    text: str = "RC",
    id_prefix: str = "",
) -> str:
    if preset not in PRESETS:
        raise ValueError(f"preset must be one of {PRESETS}, got {preset!r}")
    if palette not in PALETTES:
        raise ValueError(f"palette must be one of {tuple(PALETTES)}, got {palette!r}")

    p = PALETTES[palette]
    esc_label = saxutils.escape(label, {'"': "&quot;"})
    defs = _defs_markup(p, id_prefix=id_prefix)
    glyph = _glyph_markup(preset, p, text=text, id_prefix=id_prefix)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="{esc_label}">
  <title>{saxutils.escape(label)}</title>
{defs}
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{id_prefix}bgGrad)" stroke="url(#{id_prefix}rimGrad)" stroke-width="2"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{id_prefix}glowTop)"/>{glyph}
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
    defs = _defs_markup(p)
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
{defs}
  <g transform="translate(16, 12) scale(0.65625)">
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#bgGrad)" stroke="url(#rimGrad)" stroke-width="2"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowTop)"/>{glyph}
  </g>
  <text x="128" y="{title_y}" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"
        font-size="34" font-weight="800" letter-spacing="-0.5" fill="{title_fg}">{esc_title}</text>{sub_el}
</svg>
"""


def render_social_preview_svg(
    *,
    title: str,
    subtitle: str,
    pills: list[str] | None = None,
    preset: str = "flow",
    palette: str = "cyan",
    text: str = "RC",
) -> str:
    """Render a 1280x640 GitHub Social Preview banner SVG."""
    p = PALETTES[palette]
    defs = _defs_markup(p, id_prefix="sp_")
    glyph = _glyph_markup(preset, p, text=text, id_prefix="sp_")
    esc_title = saxutils.escape(title)
    esc_sub = saxutils.escape(subtitle)
    tag_list = pills or ["Zero Dependencies", "Dual-Theme SVGs", "Cross-CLI Skill"]

    pill_els: list[str] = []
    px = 96
    for tag in tag_list[:4]:
        w = max(120, len(tag) * 11 + 36)
        pill_els.append(
            f'  <rect x="{px}" y="478" width="{w}" height="42" rx="21" fill="{p["bg0"]}" stroke="{p["rim0"]}" stroke-opacity="0.45" stroke-width="1.5"/>\n'
            f'  <text x="{px + w // 2}" y="505" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="18" font-weight="600" fill="{p["soft"]}">{saxutils.escape(tag)}</text>'
        )
        px += w + 18

    grid_lines = []
    for gx in range(80, 1280, 80):
        grid_lines.append(f'    <line x1="{gx}" y1="0" x2="{gx}" y2="640"/>')
    for gy in range(80, 640, 80):
        grid_lines.append(f'    <line x1="0" y1="{gy}" x2="1280" y2="{gy}"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" role="img" aria-label="{saxutils.escape(title, {chr(34): '&quot;'})} Social Preview">
  <title>{esc_title}</title>
{defs}
  <defs>
    <radialGradient id="sp_bgGlow" cx="78%" cy="28%" r="55%">
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1280" height="640" fill="{p['bg2']}"/>
  <rect width="1280" height="640" fill="url(#sp_bgGlow)"/>
  <g stroke="#ffffff" stroke-opacity="0.04" stroke-width="1">
{chr(10).join(grid_lines)}
  </g>
  <rect x="44" y="44" width="1192" height="552" rx="32" fill="{p['bg1']}" fill-opacity="0.72" stroke="{p['rim0']}" stroke-opacity="0.28" stroke-width="1.5"/>
  <g transform="translate(96, 126) scale(1.18)">
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_bgGrad)" stroke="url(#sp_rimGrad)" stroke-width="2"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_glowTop)"/>{glyph}
  </g>
  <text x="96" y="366" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="76" font-weight="800" letter-spacing="-1.5" fill="#f8fafc">{esc_title}</text>
  <text x="96" y="424" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="27" font-weight="400" fill="#94a3b8">{esc_sub}</text>
{chr(10).join(pill_els)}
</svg>
"""


def render_gallery_html(*, palette: str = "cyan", text: str = "RC", label: str = "Project") -> str:
    """Render a self-contained Light + Dark HTML gallery inspecting all 8 presets at 128px, 64px, and 32px."""
    cards: list[str] = []
    for preset in PRESETS:
        svg_128 = render_icon_svg(preset=preset, palette=palette, label=f"{label} ({preset})", text=text, id_prefix=f"g_{preset}_")
        cards.append(
            f"""      <div class="card">
        <div class="row">
          <div class="sz128">{svg_128}</div>
          <div class="col">
            <div class="sz64">{svg_128}</div>
            <div class="sz32">{svg_128}</div>
          </div>
        </div>
        <div class="meta"><strong>{preset}</strong> · 128 / 64 / 32 px</div>
      </div>"""
        )
    cards_html = "\n".join(cards)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{saxutils.escape(label)} — Icon Preset Gallery ({palette})</title>
<style>
  body {{ margin: 0; font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif; }}
  .band {{ padding: 28px 32px; }}
  .light {{ background: #ffffff; color: #1f2328; }}
  .dark {{ background: #0d1117; color: #f0f6fc; }}
  h2 {{ margin: 0 0 18px; font-size: 18px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; }}
  .card {{ border: 1px solid rgba(127,127,127,.25); border-radius: 14px; padding: 16px; }}
  .row {{ display: flex; align-items: center; gap: 16px; }}
  .col {{ display: flex; flex-direction: column; gap: 10px; align-items: center; }}
  .sz128 svg {{ width: 96px; height: 96px; display: block; }}
  .sz64 svg {{ width: 52px; height: 52px; display: block; }}
  .sz32 svg {{ width: 32px; height: 32px; display: block; }}
  .meta {{ margin-top: 12px; font-size: 13px; opacity: 0.85; }}
</style>
</head>
<body>
  <section class="band light">
    <h2>Light Surface (#ffffff) — Palette: {palette} (check 32px silhouette clarity)</h2>
    <div class="grid">
{cards_html}
    </div>
  </section>
  <section class="band dark">
    <h2>Dark Surface (#0d1117) — Palette: {palette}</h2>
    <div class="grid">
{cards_html}
    </div>
  </section>
</body>
</html>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate 128x128 vector Squircle icons, dual-theme lockups, 32px gallery, and Social Preview SVGs."
    )
    parser.add_argument("--preset", choices=PRESETS, default="flow", help="Geometric icon preset.")
    parser.add_argument("--palette", choices=tuple(PALETTES), default="cyan", help="Color palette.")
    parser.add_argument("--label", default="Project Logo", help="Accessible SVG aria-label/title.")
    parser.add_argument("--text", default="RC", help="1-3 letter monogram (used when --preset monogram).")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/icon.svg"), help="Output icon SVG path.")
    parser.add_argument("--lockup-stem", type=Path, help="Optional stem to emit <stem>-light.svg and <stem>-dark.svg.")
    parser.add_argument("--title", default="", help="Title text for horizontal lockup / social preview.")
    parser.add_argument("--subtitle", default="", help="Subtitle for horizontal lockup / social preview.")
    parser.add_argument("--pills", default="", help="Comma-separated highlight pills for --social-preview.")
    parser.add_argument("--social-preview", type=Path, help="Optional output path for 1280x640 GitHub Social Preview SVG.")
    parser.add_argument("--gallery-html", type=Path, help="Optional HTML file comparing all 8 presets at 128/64/32px in light+dark.")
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

    if args.social_preview:
        title = args.title or args.label
        pills = [x.strip() for x in args.pills.split(",") if x.strip()] or None
        sp_svg = render_social_preview_svg(
            title=title,
            subtitle=args.subtitle or "High-conversion, timeout-free GitHub README kit",
            pills=pills,
            preset=args.preset,
            palette=args.palette,
            text=args.text,
        )
        if not args.dry_run:
            args.social_preview.parent.mkdir(parents=True, exist_ok=True)
            args.social_preview.write_text(sp_svg, encoding="utf-8", newline="\n")
        print(f"Social preview SVG: {args.social_preview.as_posix()}")

    if args.gallery_html:
        html = render_gallery_html(palette=args.palette, text=args.text, label=args.title or args.label)
        if not args.dry_run:
            args.gallery_html.parent.mkdir(parents=True, exist_ok=True)
            args.gallery_html.write_text(html, encoding="utf-8", newline="\n")
        print(f"Preset gallery HTML: {args.gallery_html.as_posix()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
