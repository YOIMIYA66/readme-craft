#!/usr/bin/env python3
"""Zero-dependency vector project icon, Hero lockup, 32px gallery & Social Preview generator.

Absorbs paired Light/Dark seed-token contrast architecture (inspired by UI theme
systems) and studio iconography craft (directional specular rims, subtle
elevation shadows, 32px silhouette clarity):
- 128x128 (or 512-precision scaled) Squircle icons across 9 presets:
  `readme` (editorial doc + craft seal), `flow`, `shield`, `terminal`, `spark`,
  `monogram`, `dotgrid`, `prism`, `orbit`
- 6 curated palettes (`cyan`, `blue`, `emerald`, `violet`, `amber`, `rose`), each
  with paired `dark` AND `light` surfaces (`--surface dark|light|both`)
- Dual-theme horizontal Hero lockups (`--lockup-stem`), Light+Dark 128/64/32px
  HTML gallery (`--gallery-html`), and 1280x640 Social Preview (`--social-preview`)

For AI-generated IP mascot or luminous 2.5D app icon PNGs, see upstream
`s1dashu/ip-as-logo-skill`; for design-system-matched full UI icon libraries,
see upstream `sergiobanhos/generate-icons`.
"""

from __future__ import annotations

import argparse
import xml.sax.saxutils as saxutils
from pathlib import Path

# Paired Dark & Light seed tokens (background, card, rim, accent, glow, foreground)
# calibrated for WCAG contrast on GitHub Dark (#0d1117) and GitHub Light (#ffffff).
PALETTES: dict[str, dict[str, dict[str, str]]] = {
    "cyan": {
        "dark": {
            "bg0": "#152036",
            "bg1": "#0C1322",
            "bg2": "#070B14",
            "card0": "#1E2D47",
            "card1": "#131D31",
            "cardStroke": "#38BDF8",
            "rim0": "#38BDF8",
            "rim1": "#1E293B",
            "accent0": "#22D3EE",
            "accent1": "#0284C7",
            "secondary0": "#34D399",
            "secondary1": "#0EA5E9",
            "soft": "#BAE6FD",
            "ink": "#F8FAFC",
            "muted": "#64748B",
            "glow": "#22D3EE",
            "glow2": "#6366F1",
            "shadow": "#000000",
            "shadowOpacity": "0.38",
            "checkInk": "#07131E",
        },
        "light": {
            "bg0": "#FFFFFF",
            "bg1": "#F1F7FC",
            "bg2": "#E4EFF8",
            "card0": "#FFFFFF",
            "card1": "#F8FBFF",
            "cardStroke": "#CBD5E1",
            "rim0": "#7DD3FC",
            "rim1": "#CBD5E1",
            "accent0": "#0284C7",
            "accent1": "#0369A1",
            "secondary0": "#059669",
            "secondary1": "#0284C7",
            "soft": "#0369A1",
            "ink": "#0F172A",
            "muted": "#94A3B8",
            "glow": "#38BDF8",
            "glow2": "#818CF8",
            "shadow": "#0F172A",
            "shadowOpacity": "0.12",
            "checkInk": "#FFFFFF",
        },
    },
    "blue": {
        "dark": {
            "bg0": "#17223B",
            "bg1": "#0D1426",
            "bg2": "#070B15",
            "card0": "#202F4F",
            "card1": "#141E36",
            "cardStroke": "#60A5FA",
            "rim0": "#60A5FA",
            "rim1": "#1E293B",
            "accent0": "#60A5FA",
            "accent1": "#2563EB",
            "secondary0": "#38BDF8",
            "secondary1": "#4F46E5",
            "soft": "#BFDBFE",
            "ink": "#F8FAFC",
            "muted": "#64748B",
            "glow": "#3B82F6",
            "glow2": "#818CF8",
            "shadow": "#000000",
            "shadowOpacity": "0.38",
            "checkInk": "#081226",
        },
        "light": {
            "bg0": "#FFFFFF",
            "bg1": "#F1F5FD",
            "bg2": "#E5ECFA",
            "card0": "#FFFFFF",
            "card1": "#F8FAFF",
            "cardStroke": "#CBD5E1",
            "rim0": "#93C5FD",
            "rim1": "#CBD5E1",
            "accent0": "#2563EB",
            "accent1": "#1D4ED8",
            "secondary0": "#0EA5E9",
            "secondary1": "#4F46E5",
            "soft": "#1D4ED8",
            "ink": "#0F172A",
            "muted": "#94A3B8",
            "glow": "#60A5FA",
            "glow2": "#818CF8",
            "shadow": "#0F172A",
            "shadowOpacity": "0.12",
            "checkInk": "#FFFFFF",
        },
    },
    "emerald": {
        "dark": {
            "bg0": "#102823",
            "bg1": "#0A1916",
            "bg2": "#060F0D",
            "card0": "#163830",
            "card1": "#0F2621",
            "cardStroke": "#34D399",
            "rim0": "#34D399",
            "rim1": "#1A332D",
            "accent0": "#34D399",
            "accent1": "#059669",
            "secondary0": "#22D3EE",
            "secondary1": "#10B981",
            "soft": "#A7F3D0",
            "ink": "#F8FAFC",
            "muted": "#64748B",
            "glow": "#10B981",
            "glow2": "#06B6D4",
            "shadow": "#000000",
            "shadowOpacity": "0.38",
            "checkInk": "#051912",
        },
        "light": {
            "bg0": "#FFFFFF",
            "bg1": "#EFFBF5",
            "bg2": "#E1F5EC",
            "card0": "#FFFFFF",
            "card1": "#F7FDF9",
            "cardStroke": "#BBF7D0",
            "rim0": "#6EE7B7",
            "rim1": "#CBD5E1",
            "accent0": "#059669",
            "accent1": "#047857",
            "secondary0": "#0891B2",
            "secondary1": "#059669",
            "soft": "#047857",
            "ink": "#0F172A",
            "muted": "#94A3B8",
            "glow": "#34D399",
            "glow2": "#22D3EE",
            "shadow": "#064E3B",
            "shadowOpacity": "0.11",
            "checkInk": "#FFFFFF",
        },
    },
    "violet": {
        "dark": {
            "bg0": "#1F1838",
            "bg1": "#120E24",
            "bg2": "#090714",
            "card0": "#2B214D",
            "card1": "#1B1433",
            "cardStroke": "#A78BFA",
            "rim0": "#A78BFA",
            "rim1": "#2D224C",
            "accent0": "#C084FC",
            "accent1": "#7C3AED",
            "secondary0": "#38BDF8",
            "secondary1": "#8B5CF6",
            "soft": "#DDD6FE",
            "ink": "#F8FAFC",
            "muted": "#64748B",
            "glow": "#8B5CF6",
            "glow2": "#38BDF8",
            "shadow": "#000000",
            "shadowOpacity": "0.38",
            "checkInk": "#140A2B",
        },
        "light": {
            "bg0": "#FFFFFF",
            "bg1": "#F5F2FF",
            "bg2": "#ECE6FE",
            "card0": "#FFFFFF",
            "card1": "#FAF8FF",
            "cardStroke": "#DDD6FE",
            "rim0": "#C4B5FD",
            "rim1": "#CBD5E1",
            "accent0": "#7C3AED",
            "accent1": "#6D28D9",
            "secondary0": "#2563EB",
            "secondary1": "#7C3AED",
            "soft": "#6D28D9",
            "ink": "#0F172A",
            "muted": "#94A3B8",
            "glow": "#A78BFA",
            "glow2": "#60A5FA",
            "shadow": "#2E1065",
            "shadowOpacity": "0.11",
            "checkInk": "#FFFFFF",
        },
    },
    "amber": {
        "dark": {
            "bg0": "#291D13",
            "bg1": "#18110B",
            "bg2": "#0E0905",
            "card0": "#3A291A",
            "card1": "#241910",
            "cardStroke": "#FBBF24",
            "rim0": "#FBBF24",
            "rim1": "#3F2B1A",
            "accent0": "#FCD34D",
            "accent1": "#D97706",
            "secondary0": "#FB923C",
            "secondary1": "#F59E0B",
            "soft": "#FDE68A",
            "ink": "#FFFBEB",
            "muted": "#78716C",
            "glow": "#F59E0B",
            "glow2": "#EA580C",
            "shadow": "#000000",
            "shadowOpacity": "0.38",
            "checkInk": "#1C1004",
        },
        "light": {
            "bg0": "#FFFFFF",
            "bg1": "#FFFBEB",
            "bg2": "#FEF3C7",
            "card0": "#FFFFFF",
            "card1": "#FFFDF5",
            "cardStroke": "#FDE68A",
            "rim0": "#FCD34D",
            "rim1": "#E2E8F0",
            "accent0": "#D97706",
            "accent1": "#B45309",
            "secondary0": "#EA580C",
            "secondary1": "#D97706",
            "soft": "#B45309",
            "ink": "#1C1917",
            "muted": "#A8A29E",
            "glow": "#FBBF24",
            "glow2": "#FB923C",
            "shadow": "#451A03",
            "shadowOpacity": "0.11",
            "checkInk": "#FFFFFF",
        },
    },
    "rose": {
        "dark": {
            "bg0": "#2B1522",
            "bg1": "#190C14",
            "bg2": "#0E060B",
            "card0": "#3D1D30",
            "card1": "#26121E",
            "cardStroke": "#FB7185",
            "rim0": "#FB7185",
            "rim1": "#421D2E",
            "accent0": "#FB7185",
            "accent1": "#E11D48",
            "secondary0": "#F472B6",
            "secondary1": "#E11D48",
            "soft": "#FECDD3",
            "ink": "#FFF1F2",
            "muted": "#64748B",
            "glow": "#F43F5E",
            "glow2": "#EC4899",
            "shadow": "#000000",
            "shadowOpacity": "0.38",
            "checkInk": "#1F0711",
        },
        "light": {
            "bg0": "#FFFFFF",
            "bg1": "#FFF1F4",
            "bg2": "#FFE4E9",
            "card0": "#FFFFFF",
            "card1": "#FFF8FA",
            "cardStroke": "#FECDD3",
            "rim0": "#FDA4AF",
            "rim1": "#CBD5E1",
            "accent0": "#E11D48",
            "accent1": "#BE123C",
            "secondary0": "#DB2777",
            "secondary1": "#E11D48",
            "soft": "#BE123C",
            "ink": "#0F172A",
            "muted": "#94A3B8",
            "glow": "#FB7185",
            "glow2": "#F472B6",
            "shadow": "#4C0519",
            "shadowOpacity": "0.11",
            "checkInk": "#FFFFFF",
        },
    },
}

PRESETS = ("readme", "flow", "shield", "terminal", "spark", "monogram", "dotgrid", "prism", "orbit")
SURFACES = ("dark", "light", "both")


def _palette_tokens(palette: str, surface: str) -> dict[str, str]:
    if palette not in PALETTES:
        raise ValueError(f"palette must be one of {tuple(PALETTES)}, got {palette!r}")
    if surface not in ("dark", "light"):
        raise ValueError(f"surface must be 'dark' or 'light', got {surface!r}")
    return PALETTES[palette][surface]


def _glyph_markup(preset: str, p: dict[str, str], *, surface: str = "dark", text: str = "RC", id_prefix: str = "") -> str:
    acc = f"url(#{id_prefix}accentGrad)"
    sec = f"url(#{id_prefix}secGrad)"
    card = f"url(#{id_prefix}cardGrad)"
    flt = f' filter="url(#{id_prefix}elev)"'

    if preset == "readme":
        # Sculpted editorial README document sheet (folded dog-ear, crisp visual hero block,
        # typographic lines) anchored by a luminous precision craft-verification seal.
        line_fill = p["ink"]
        line_op = "0.26" if surface == "light" else "0.34"
        card_stroke_op = "0.9" if surface == "light" else "0.48"
        fold_fill = "#BFDBFE" if surface == "light" else "#2B446E"
        hero_fill_op = "0.14" if surface == "light" else "0.20"
        return f"""
  <g{flt}>
    <!-- Main editorial document sheet with folded top-right dog-ear -->
    <path d="M27 19 H71 L91 39 V99 C91 104 87 108 82 108 H36 C31 108 27 104 27 99 Z"
          fill="{card}" stroke="{p['cardStroke']}" stroke-opacity="{card_stroke_op}" stroke-width="2" stroke-linejoin="round"/>
    <!-- Folded corner triangle -->
    <path d="M71 19 V33 C71 36.3 73.7 39 77 39 H91 Z" fill="{fold_fill}"/>
    <path d="M71 19 L91 39" stroke="{p['cardStroke']}" stroke-opacity="{card_stroke_op}" stroke-width="1.5"/>

    <!-- Editorial H1 accent bar -->
    <rect x="37" y="30" width="25" height="6.2" rx="3.1" fill="{acc}"/>
    <!-- Visual Hero / Diagram preview panel (clean asymmetric editorial layout, zero face pareidolia) -->
    <rect x="37" y="42" width="44" height="24" rx="6" fill="{acc}" fill-opacity="{hero_fill_op}" stroke="{acc}" stroke-opacity="0.52" stroke-width="1.4"/>
    <rect x="43" y="48" width="14" height="12" rx="3" fill="{acc}" fill-opacity="0.9"/>
    <rect x="61" y="48.5" width="14" height="4.2" rx="2.1" fill="{sec}" fill-opacity="0.92"/>
    <rect x="61" y="55.2" width="10" height="4.2" rx="2.1" fill="{acc}" fill-opacity="0.55"/>

    <!-- Crisp typographic body bars -->
    <rect x="37" y="74" width="38" height="4.8" rx="2.4" fill="{line_fill}" fill-opacity="{line_op}"/>
    <rect x="37" y="84" width="27" height="4.8" rx="2.4" fill="{line_fill}" fill-opacity="{line_op}"/>
    <rect x="37" y="94" width="19" height="4.8" rx="2.4" fill="{line_fill}" fill-opacity="{line_op}"/>

    <!-- Luminous craft & lint verification seal (lower-right anchor, unmistakable at 32px) -->
    <circle cx="88" cy="88" r="21.5" fill="{p['bg1']}"/>
    <circle cx="88" cy="88" r="18" fill="{sec}"/>
    <path d="M80 88.5 L85.5 94 L97 82" fill="none" stroke="{p['checkInk']}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""

    if preset == "flow":
        node_bg = p["card0"]
        return f"""
  <g{flt}>
    <g fill="none" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round">
      <path d="M43 91 H52 A8 8 0 0 0 60 83 V72 A8 8 0 0 1 68 64 H83" stroke="{acc}" stroke-opacity="0.72"/>
      <path d="M43 37 H52 A8 8 0 0 1 60 45 V56 A8 8 0 0 0 68 64 H83" stroke="{acc}"/>
      <path d="M68 64 H83" stroke="{sec}"/>
    </g>
    <circle cx="68" cy="64" r="4.2" fill="{node_bg}" stroke="{sec}" stroke-width="2.6"/>
    <rect x="22" y="26" width="22" height="22" rx="6.5" fill="{acc}"/>
    <rect x="22" y="80" width="22" height="22" rx="6.5" fill="{node_bg}" stroke="{p['accent0']}" stroke-width="3"/>
    <rect x="82" y="52" width="24" height="24" rx="7" fill="{sec}"/>
    <circle cx="33" cy="37" r="3.2" fill="{p['checkInk']}"/>
    <circle cx="33" cy="91" r="3.2" fill="{p['accent0']}"/>
    <path d="M91.5 59 L97 64 L91.5 69" fill="none" stroke="{p['checkInk']}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""

    if preset == "shield":
        fill_op = "0.14" if surface == "light" else "0.18"
        return f"""
  <g{flt}>
    <path d="M64 22 L97 34 V62 C97 83 82 97 64 106 C46 97 31 83 31 62 V34 Z"
          fill="{acc}" fill-opacity="{fill_op}" stroke="{acc}" stroke-width="4.2" stroke-linejoin="round"/>
    <path d="M64 33 L87 42 V61 C87 76 77 87 64 94 C51 87 41 76 41 61 V42 Z"
          fill="none" stroke="{p['soft']}" stroke-opacity="0.45" stroke-width="1.6"/>
    <path d="M50 64 L60 74 L80 52" fill="none" stroke="{sec}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""

    if preset == "terminal":
        term_bg = "#0F172A" if surface == "dark" else "#1E293B"
        return f"""
  <g{flt}>
    <rect x="22" y="28" width="84" height="72" rx="13" fill="{term_bg}" stroke="{acc}" stroke-width="3"/>
    <circle cx="36" cy="41" r="3.2" fill="#F87171"/>
    <circle cx="47" cy="41" r="3.2" fill="#FBBF24"/>
    <circle cx="58" cy="41" r="3.2" fill="#34D399"/>
    <line x1="23" y1="52" x2="105" y2="52" stroke="#334155" stroke-width="1.8"/>
    <path d="M36 67 L49 76 L36 85" fill="none" stroke="{acc}" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="57" y1="85" x2="86" y2="85" stroke="{sec}" stroke-width="4.8" stroke-linecap="round"/>
  </g>"""

    if preset == "spark":
        return f"""
  <g{flt}>
    <circle cx="64" cy="64" r="36" fill="none" stroke="{p['soft']}" stroke-opacity="0.3" stroke-width="2" stroke-dasharray="5 5"/>
    <path d="M64 24 C66 48 80 62 104 64 C80 66 66 80 64 104 C62 80 48 66 24 64 C48 62 62 48 64 24 Z"
          fill="{acc}"/>
    <circle cx="91" cy="37" r="4.8" fill="{sec}"/>
    <circle cx="37" cy="91" r="3.2" fill="{p['soft']}" fill-opacity="0.8"/>
  </g>"""

    if preset == "monogram":
        raw_label = (text or "RC").strip()[:3].upper()
        font_size = 46 if len(raw_label) <= 2 else 36
        label = saxutils.escape(raw_label)
        return f"""
  <g{flt}>
    <rect x="22" y="22" width="84" height="84" rx="20" fill="{card}" stroke="{acc}" stroke-width="2.6" stroke-opacity="0.7"/>
    <text x="64" y="79" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"
          font-size="{font_size}" font-weight="800" letter-spacing="1" fill="{acc}">{label}</text>
  </g>"""

    if preset == "dotgrid":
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
                fill = acc if rad >= 10 else sec
                opacity = "1" if rad >= 10 else ("0.72" if rad >= 7 else "0.42")
                dots.append(f'    <circle cx="{cx}" cy="{cy}" r="{rad}" fill="{fill}" fill-opacity="{opacity}"/>')
        return f'\n  <g{flt}>\n' + "\n".join(dots) + "\n  </g>"

    if preset == "prism":
        return f"""
  <g{flt}>
    <polygon points="64,20 102,42 102,86 64,108 26,86 26,42" fill="{acc}" fill-opacity="0.14" stroke="{acc}" stroke-width="3.6" stroke-linejoin="round"/>
    <polygon points="64,20 102,42 64,64 26,42" fill="{acc}" fill-opacity="0.4"/>
    <polygon points="64,64 102,42 102,86 64,108" fill="{sec}" fill-opacity="0.78"/>
    <line x1="64" y1="64" x2="64" y2="108" stroke="{p['soft']}" stroke-width="2.2"/>
  </g>"""

    if preset == "orbit":
        return f"""
  <g{flt}>
    <ellipse cx="64" cy="64" rx="40" ry="18" transform="rotate(-32 64 64)" fill="none" stroke="{acc}" stroke-width="3.8"/>
    <ellipse cx="64" cy="64" rx="40" ry="18" transform="rotate(32 64 64)" fill="none" stroke="{sec}" stroke-opacity="0.8" stroke-width="2.8"/>
    <circle cx="64" cy="64" r="11" fill="{acc}"/>
    <circle cx="97.9" cy="42.8" r="5" fill="{sec}"/>
    <circle cx="30.1" cy="85.2" r="4.5" fill="{p['accent0']}"/>
  </g>"""

    raise ValueError(f"Unsupported preset: {preset!r}")


def _defs_markup(p: dict[str, str], *, surface: str = "dark", id_prefix: str = "") -> str:
    glow1_op = "0.18" if surface == "dark" else "0.14"
    glow2_op = "0.14" if surface == "dark" else "0.10"
    rim_op0 = "0.55" if surface == "dark" else "0.75"
    rim_op1 = "0.85" if surface == "dark" else "0.9"
    return f"""  <defs>
    <linearGradient id="{id_prefix}bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['bg0']}"/>
      <stop offset="55%" stop-color="{p['bg1']}"/>
      <stop offset="100%" stop-color="{p['bg2']}"/>
    </linearGradient>
    <linearGradient id="{id_prefix}cardGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['card0']}"/>
      <stop offset="100%" stop-color="{p['card1']}"/>
    </linearGradient>
    <linearGradient id="{id_prefix}rimGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['rim0']}" stop-opacity="{rim_op0}"/>
      <stop offset="100%" stop-color="{p['rim1']}" stop-opacity="{rim_op1}"/>
    </linearGradient>
    <linearGradient id="{id_prefix}accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['accent0']}"/>
      <stop offset="100%" stop-color="{p['accent1']}"/>
    </linearGradient>
    <linearGradient id="{id_prefix}secGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['secondary0']}"/>
      <stop offset="100%" stop-color="{p['secondary1']}"/>
    </linearGradient>
    <radialGradient id="{id_prefix}glowTop" cx="24%" cy="18%" r="58%">
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="{glow1_op}"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{id_prefix}glowBot" cx="82%" cy="84%" r="54%">
      <stop offset="0%" stop-color="{p['glow2']}" stop-opacity="{glow2_op}"/>
      <stop offset="100%" stop-color="{p['glow2']}" stop-opacity="0"/>
    </radialGradient>
    <filter id="{id_prefix}elev" x="-16%" y="-16%" width="132%" height="136%">
      <feDropShadow dx="0" dy="2.5" stdDeviation="3" flood-color="{p['shadow']}" flood-opacity="{p['shadowOpacity']}"/>
    </filter>
  </defs>"""


def render_icon_svg(
    *,
    preset: str = "readme",
    palette: str = "cyan",
    surface: str = "dark",
    label: str = "Project Logo",
    text: str = "RC",
    id_prefix: str = "",
) -> str:
    if preset not in PRESETS:
        raise ValueError(f"preset must be one of {PRESETS}, got {preset!r}")
    p = _palette_tokens(palette, surface)
    resolved_prefix = id_prefix or f"{surface[0]}_"
    esc_label = saxutils.escape(label, {'"': "&quot;"})
    defs = _defs_markup(p, surface=surface, id_prefix=resolved_prefix)
    glyph = _glyph_markup(preset, p, surface=surface, text=text, id_prefix=resolved_prefix)
    inner_hi = "#FFFFFF" if surface == "light" else "#E2E8F0"
    inner_hi_op = "0.75" if surface == "light" else "0.10"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="{esc_label}">
  <title>{saxutils.escape(label)}</title>
{defs}
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}bgGrad)"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}glowTop)"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}glowBot)"/>
  <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#{resolved_prefix}rimGrad)" stroke-width="1.8"/>
  <rect x="6.5" y="6.5" width="115" height="115" rx="25.5" fill="none" stroke="{inner_hi}" stroke-opacity="{inner_hi_op}" stroke-width="1"/>{glyph}
</svg>
"""


def render_lockup_svg(
    *,
    title: str,
    subtitle: str = "",
    preset: str = "readme",
    palette: str = "cyan",
    theme: str = "light",
    text: str = "RC",
) -> str:
    if theme not in ("light", "dark"):
        raise ValueError("theme must be 'light' or 'dark'")
    p = _palette_tokens(palette, theme)
    title_fg = "#0f172a" if theme == "light" else "#f8fafc"
    sub_fg = "#475569" if theme == "light" else "#94a3b8"
    defs = _defs_markup(p, surface=theme)
    glyph = _glyph_markup(preset, p, surface=theme, text=text)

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
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#bgGrad)"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowTop)"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowBot)"/>
    <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#rimGrad)" stroke-width="1.8"/>{glyph}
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
    preset: str = "readme",
    palette: str = "cyan",
    surface: str = "dark",
    text: str = "RC",
) -> str:
    """Render a 1280x640 GitHub Social Preview banner SVG (supports dark or light surface)."""
    p = _palette_tokens(palette, surface)
    defs = _defs_markup(p, surface=surface, id_prefix="sp_")
    glyph = _glyph_markup(preset, p, surface=surface, text=text, id_prefix="sp_")
    esc_title = saxutils.escape(title)
    esc_sub = saxutils.escape(subtitle)
    tag_list = pills or ["Zero Dependencies", "Dual-Theme SVGs", "Cross-CLI Skill"]

    is_light = surface == "light"
    canvas_bg = "#F8FAFC" if is_light else p["bg2"]
    frame_bg = "#FFFFFF" if is_light else p["bg1"]
    grid_stroke = "#0F172A" if is_light else "#FFFFFF"
    grid_op = "0.045" if is_light else "0.04"
    title_col = "#0F172A" if is_light else "#F8FAFC"
    sub_col = "#475569" if is_light else "#94A3B8"
    pill_bg = "#EFF6FF" if is_light else p["bg0"]
    pill_fg = p["accent1"] if is_light else p["soft"]

    pill_els: list[str] = []
    px = 96
    for tag in tag_list[:4]:
        w = max(120, len(tag) * 11 + 36)
        pill_els.append(
            f'  <rect x="{px}" y="478" width="{w}" height="42" rx="21" fill="{pill_bg}" stroke="{p["rim0"]}" stroke-opacity="0.55" stroke-width="1.5"/>\n'
            f'  <text x="{px + w // 2}" y="505" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="18" font-weight="600" fill="{pill_fg}">{saxutils.escape(tag)}</text>'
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
      <stop offset="0%" stop-color="{p['glow']}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{p['glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1280" height="640" fill="{canvas_bg}"/>
  <rect width="1280" height="640" fill="url(#sp_bgGlow)"/>
  <g stroke="{grid_stroke}" stroke-opacity="{grid_op}" stroke-width="1">
{chr(10).join(grid_lines)}
  </g>
  <rect x="44" y="44" width="1192" height="552" rx="32" fill="{frame_bg}" fill-opacity="0.82" stroke="{p['rim0']}" stroke-opacity="0.32" stroke-width="1.5"/>
  <g transform="translate(96, 122) scale(1.22)">
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_bgGrad)"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_glowTop)"/>
    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_glowBot)"/>
    <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#sp_rimGrad)" stroke-width="1.8"/>{glyph}
  </g>
  <text x="96" y="366" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="76" font-weight="800" letter-spacing="-1.5" fill="{title_col}">{esc_title}</text>
  <text x="96" y="424" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="27" font-weight="400" fill="{sub_col}">{esc_sub}</text>
{chr(10).join(pill_els)}
</svg>
"""


def render_gallery_html(*, palette: str = "cyan", text: str = "RC", label: str = "Project") -> str:
    """Render a self-contained Light + Dark HTML gallery inspecting all 9 presets (both light & dark icons) at 128/64/32px."""
    def _section_cards(surface: str) -> str:
        cards: list[str] = []
        for preset in PRESETS:
            svg = render_icon_svg(
                preset=preset,
                palette=palette,
                surface=surface,
                label=f"{label} ({preset} {surface})",
                text=text,
                id_prefix=f"g_{surface}_{preset}_",
            )
            cards.append(
                f"""      <div class="card">
        <div class="row">
          <div class="sz128">{svg}</div>
          <div class="col">
            <div class="sz64">{svg}</div>
            <div class="sz32">{svg}</div>
          </div>
        </div>
        <div class="meta"><strong>{preset}</strong> · {surface} · 128 / 64 / 32 px</div>
      </div>"""
            )
        return "\n".join(cards)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{saxutils.escape(label)} — Dual-Surface Icon Gallery ({palette})</title>
<style>
  body {{ margin: 0; font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif; }}
  .band {{ padding: 28px 32px; }}
  .light {{ background: #ffffff; color: #1f2328; }}
  .dark {{ background: #0d1117; color: #f0f6fc; }}
  h2 {{ margin: 0 0 18px; font-size: 18px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; }}
  .card {{ border: 1px solid rgba(127,127,127,.22); border-radius: 14px; padding: 16px; }}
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
    <h2>GitHub Light (#ffffff) — Light-Surface Icons (Palette: {palette}, check 32px legibility)</h2>
    <div class="grid">
{_section_cards("light")}
    </div>
  </section>
  <section class="band dark">
    <h2>GitHub Dark (#0d1117) — Dark-Surface Icons (Palette: {palette})</h2>
    <div class="grid">
{_section_cards("dark")}
    </div>
  </section>
</body>
</html>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate 128x128 Light/Dark vector Squircle icons, Hero lockups, 32px gallery, and Social Preview SVGs."
    )
    parser.add_argument("--preset", choices=PRESETS, default="readme", help="Geometric icon preset (default: readme).")
    parser.add_argument("--palette", choices=tuple(PALETTES), default="cyan", help="Color palette.")
    parser.add_argument("--surface", choices=SURFACES, default="dark", help="Icon surface background: dark, light, or both (<picture> pair).")
    parser.add_argument("--label", default="Project Logo", help="Accessible SVG aria-label/title.")
    parser.add_argument("--text", default="RC", help="1-3 letter monogram (used when --preset monogram).")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/icon.svg"), help="Output icon SVG path (or stem when --surface both).")
    parser.add_argument("--lockup-stem", type=Path, help="Optional stem to emit <stem>-light.svg and <stem>-dark.svg.")
    parser.add_argument("--title", default="", help="Title text for horizontal lockup / social preview.")
    parser.add_argument("--subtitle", default="", help="Subtitle for horizontal lockup / social preview.")
    parser.add_argument("--pills", default="", help="Comma-separated highlight pills for --social-preview.")
    parser.add_argument("--social-preview", type=Path, help="Optional output path for 1280x640 GitHub Social Preview SVG.")
    parser.add_argument("--gallery-html", type=Path, help="Optional HTML file comparing all 9 presets in Light + Dark at 128/64/32px.")
    parser.add_argument("--dry-run", action="store_true", help="Render without writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    esc_label = saxutils.escape(args.label, {'"': "&quot;"})

    if args.surface == "both":
        stem = args.out.as_posix().removesuffix(".svg")
        light_p = Path(f"{stem}-light.svg")
        dark_p = Path(f"{stem}-dark.svg")
        light_svg = render_icon_svg(preset=args.preset, palette=args.palette, surface="light", label=args.label, text=args.text)
        dark_svg = render_icon_svg(preset=args.preset, palette=args.palette, surface="dark", label=args.label, text=args.text)
        if not args.dry_run:
            light_p.parent.mkdir(parents=True, exist_ok=True)
            light_p.write_text(light_svg, encoding="utf-8", newline="\n")
            dark_p.write_text(dark_svg, encoding="utf-8", newline="\n")
        print(
            "<picture>\n"
            f'  <source media="(prefers-color-scheme: dark)" srcset="{dark_p.as_posix()}" />\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="{light_p.as_posix()}" />\n'
            f'  <img src="{light_p.as_posix()}" alt="{esc_label}" width="80" height="80" />\n'
            "</picture>"
        )
    else:
        icon_svg = render_icon_svg(
            preset=args.preset,
            palette=args.palette,
            surface=args.surface,
            label=args.label,
            text=args.text,
        )
        if not args.dry_run:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(icon_svg, encoding="utf-8", newline="\n")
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
        sp_surface = "light" if args.surface == "light" else "dark"
        sp_svg = render_social_preview_svg(
            title=title,
            subtitle=args.subtitle or "High-conversion, timeout-free GitHub README kit",
            pills=pills,
            preset=args.preset,
            palette=args.palette,
            surface=sp_surface,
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
