#!/usr/bin/env python3
"""Zero-dependency vector & AI-hybrid project icon, Hero lockup, 32px gallery & Social Preview generator.

Three complementary creation modes (zero third-party pip dependencies required):
1. Pure Vector SVG (`--backend svg`, default):
   - 9 geometric presets (`readme`, `flow`, `shield`, `terminal`, `spark`,
     `monogram`, `dotgrid`, `prism`, `orbit`) across 6 Light+Dark paired palettes.
2. Direct AI Image Generation (`--backend gpt-image` | `--backend nano-banana`):
   - **GPT Image** (`POST /v1/images/generations`, default `gpt-image-1`, override
     via `--model` / `OPENAI_IMAGE_MODEL`, key from `OPENAI_API_KEY`, custom `--base-url`).
   - **Nano Banana 3** (`POST /v1beta/models/gemini-nano-banana-3:generateContent`,
     override via `--model` / `NANOBANANA_MODEL`, key from `GEMINI_API_KEY` / `GOOGLE_API_KEY`).
   - Art-directed 32x32-legible prompt composer (`--ai-style ip-mascot|luminous-2.5d|minimal-emblem|clay-pixel`,
     `--emit-prompt` for zero-API-key handoff to AI agents like Antigravity `image-generator`).
3. Hybrid AI Artwork + Vector SVG Fusion (`--from-image <png|webp|jpg>` or auto-composed after AI generation):
   - Embeds AI-generated artwork as Camo-safe base64 `data:` URI inside Light+Dark
     Squircle `<clipPath>` frames (`framed`, `full-bleed`, `badge-overlay`), plus
     crisp vector typography Horizontal Lockups (`--lockup-stem`) and 1280x640
     Social Previews (`--social-preview`).
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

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
SURFACES = ("dark", "light", "both", "mono")
ICON_MODES = ("brand-mark", "mono-geek", "app-icon")
BACKENDS = ("svg", "gpt-image", "nano-banana")
AI_STYLES = ("ip-mascot", "luminous-2.5d", "minimal-emblem", "clay-pixel")
COMPOSE_MODES = ("framed", "full-bleed", "badge-overlay")

DEFAULT_GPT_IMAGE_BASE_URL = "https://api.openai.com/v1"
DEFAULT_GPT_IMAGE_MODEL = "gpt-image-1"
DEFAULT_NANO_BANANA_BASE_URL = "https://generativelanguage.googleapis.com"
DEFAULT_NANO_BANANA_MODEL = "gemini-nano-banana-3"

PALETTE_COLOR_HINTS: dict[str, str] = {
    "cyan": "luminous cyan (#22D3EE), deep ocean blue (#0284C7), and emerald mint accent (#34D399)",
    "blue": "electric sky blue (#38BDF8), cobalt indigo (#2563EB), and crisp ice highlights",
    "emerald": "fresh emerald (#10B981), jade teal (#14B8A6), and clean mineral highlights",
    "violet": "radiant violet (#A78BFA), royal purple (#7C3AED), and soft magenta rim light",
    "amber": "warm amber gold (#F59E0B), burnt orange (#EA580C), and soft sunlit specular edge",
    "rose": "vivid coral rose (#FB7185), crimson ruby (#E11D48), and warm blush rim glow",
}

AI_STYLE_PROMPTS: dict[str, str] = {
    "ip-mascot": (
        "Friendly, iconic developer-tool character mascot with bold rounded geometry, "
        "expressive silhouette, 2-3 cohesive brand colors, subtle tactile depth, "
        "instantly readable at 32x32 pixels."
    ),
    "luminous-2.5d": (
        "Contemporary 2.5D studio app icon object with sculpted translucent glass and satin metal materials, "
        "clean directional rim lighting, crisp geometric silhouette, Apple/Linear product iconography craft, "
        "instantly readable at 32x32 pixels."
    ),
    "minimal-emblem": (
        "Swiss-precision minimal emblem mark with refined geometric balance, subtle studio bevel depth, "
        "generous negative space, high-contrast silhouette readable at 32x32 pixels."
    ),
    "clay-pixel": (
        "Charming tactile matte-clay and crisp pixel-craft emblem object with playful silhouette, "
        "soft studio top-left key light, clean uncluttered shapes readable at 32x32 pixels."
    ),
}


def _palette_tokens(palette: str, surface: str) -> dict[str, str]:
    if palette not in PALETTES:
        raise ValueError(f"palette must be one of {tuple(PALETTES)}, got {palette!r}")
    if surface == "mono":
        return {
            "bg0": "#1E293B",
            "bg1": "#0F172A",
            "bg2": "#020617",
            "card0": "#1E293B",
            "card1": "#0F172A",
            "cardStroke": "#94A3B8",
            "rim0": "#94A3B8",
            "rim1": "#334155",
            "accent0": "currentColor",
            "accent1": "currentColor",
            "secondary0": "currentColor",
            "secondary1": "currentColor",
            "soft": "#CBD5E1",
            "ink": "#F8FAFC",
            "muted": "#64748B",
            "glow": "#94A3B8",
            "glow2": "#64748B",
            "shadow": "#000000",
            "shadowOpacity": "0.28",
            "checkInk": "#0F172A",
        }
    if surface not in ("dark", "light"):
        raise ValueError(f"surface must be 'dark', 'light', or 'mono', got {surface!r}")
    return PALETTES[palette][surface]


def _visual_units(s: str) -> int:
    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in s)


def _brand_mark_planes(palette: str, surface: str, icon_mode: str) -> tuple[str, str, str, str, str]:
    """Return (plane_a, plane_b, plane_c, op_b, op_c) for flat frameless brand marks."""
    if surface == "mono":
        return ("currentColor", "currentColor", "currentColor", "0.58", "0.38")
    p = _palette_tokens(palette, surface)
    if icon_mode == "mono-geek":
        if surface == "light":
            return ("#0F172A", "#475569", p["accent0"], "1", "1")
        return ("#F8FAFC", "#94A3B8", p["accent0"], "1", "1")
    return (p["accent0"], p["accent1"], p["secondary0"], "1", "1")


def render_brand_mark_group(
    preset: str,
    palette: str = "cyan",
    *,
    surface: str = "dark",
    icon_mode: str = "brand-mark",
    text: str = "RC",
) -> str:
    """Render frameless, flat 2-4 primitive geometric brand-mark SVG group on a 128x128 grid.

    Designed to pass the 16x16px silhouette rule: bold >= 10-unit geometry, zero background box,
    zero neon glow, zero `<filter>` drop-shadows, and crisp two-tone solid brand planes.
    """
    if preset not in PRESETS:
        raise ValueError(f"preset must be one of {PRESETS}, got {preset!r}")
    if icon_mode not in ("brand-mark", "mono-geek"):
        raise ValueError(f"icon_mode for brand mark must be 'brand-mark' or 'mono-geek', got {icon_mode!r}")
    if surface not in ("dark", "light", "mono"):
        raise ValueError(f"surface must be 'dark', 'light', or 'mono', got {surface!r}")

    a, b, c, op_b, op_c = _brand_mark_planes(palette, surface, icon_mode)
    b_attr = f' fill="{b}"' + (f' fill-opacity="{op_b}"' if op_b != "1" else "")
    c_attr = f' fill="{c}"' + (f' fill-opacity="{op_c}"' if op_c != "1" else "")

    if preset == "readme":
        # 2 crisp primitives: architectural folded page with bold 12-unit typographic cutouts + detached dog-ear corner
        return (
            "  <g>\n"
            f'    <path d="M20 14 H74 V48 H108 V114 H20 V14 Z M38 66 V78 H84 V66 Z M38 88 V100 H68 V88 Z" fill-rule="evenodd" fill="{a}"/>\n'
            f'    <polygon points="84,14 108,38 84,38"{c_attr}/>\n'
            "  </g>"
        )

    if preset == "flow":
        # 3 crisp primitives: dual converging 22-unit flow chevrons + core source block
        return (
            "  <g>\n"
            f'    <polygon points="16,20 68,20 112,60 72,60 54,42 16,42" fill="{a}"/>\n'
            f'    <polygon points="16,108 68,108 112,68 72,68 54,86 16,86"{b_attr}/>\n'
            f'    <rect x="16" y="53" width="28" height="22" rx="6"{c_attr}/>\n'
            "  </g>"
        )

    if preset == "shield":
        # 3 crisp primitives: split faceted security crest with bold 12-unit diagonal slash
        return (
            "  <g>\n"
            f'    <path d="M60 12 L18 28 V62 C18 90 38 108 60 117 Z" fill="{a}"/>\n'
            f'    <path d="M68 12 L110 28 V42 L68 78 Z"{c_attr}/>\n'
            f'    <path d="M110 54 V62 C110 90 90 108 68 117 V90 Z"{b_attr}/>\n'
            "  </g>"
        )

    if preset == "terminal":
        # 2 crisp primitives: bold frameless CLI chevron + heavy underscore bar
        return (
            "  <g>\n"
            f'    <polygon points="14,22 38,22 74,64 38,106 14,106 48,64" fill="{a}"/>\n'
            f'    <rect x="66" y="86" width="48" height="20" rx="4"{c_attr}/>\n'
            "  </g>"
        )

    if preset == "spark":
        # 3 crisp primitives: sculptural 4-point star with faceted lower-right plane + bold corner diamond
        return (
            "  <g>\n"
            f'    <path d="M62 12 C65 44 84 61 114 64 C84 67 65 84 62 116 C59 84 40 67 10 64 C40 61 59 44 62 12 Z" fill="{a}"/>\n'
            f'    <path d="M62 64 H114 C84 67 65 84 62 116 Z"{b_attr}/>\n'
            f'    <polygon points="102,14 114,26 102,38 90,26"{c_attr}/>\n'
            "  </g>"
        )

    if preset == "monogram":
        # 2 crisp primitives: frameless heavy geometric lettermark + architectural baseline bar
        raw_label = (text or "RC").strip()[:3].upper()
        font_size = 76 if len(raw_label) <= 2 else 56
        y_pos = 84 if len(raw_label) <= 2 else 80
        esc_lbl = saxutils.escape(raw_label)
        return (
            "  <g>\n"
            f'    <text x="64" y="{y_pos}" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" '
            f'font-size="{font_size}" font-weight="900" letter-spacing="-2" fill="{a}">{esc_lbl}</text>\n'
            f'    <rect x="20" y="100" width="88" height="14" rx="4"{c_attr}/>\n'
            "  </g>"
        )

    if preset == "dotgrid":
        # 4 crisp primitives: Swiss 2x2 geometric matrix (44-unit tiles with 12-unit gutters)
        return (
            "  <g>\n"
            f'    <rect x="14" y="14" width="44" height="44" rx="12" fill="{a}"/>\n'
            f'    <circle cx="92" cy="36" r="22"{c_attr}/>\n'
            f'    <circle cx="36" cy="92" r="22"{b_attr}/>\n'
            f'    <rect x="70" y="70" width="44" height="44" rx="12" fill="{a}"/>\n'
            "  </g>"
        )

    if preset == "prism":
        # 3 crisp primitives: isometric 3-plane prism with clean 8-unit architectural seams
        return (
            "  <g>\n"
            f'    <polygon points="64,12 110,38 64,62 18,38" fill="{a}"/>\n'
            f'    <polygon points="16,46 60,70 60,116 16,90"{b_attr}/>\n'
            f'    <polygon points="112,46 68,70 68,116 112,90"{c_attr}/>\n'
            "  </g>"
        )

    if preset == "orbit":
        # 3 crisp primitives: bold core sphere + 12-unit tilted orbital ring + 22-unit satellite orb
        b_stroke_op = f' stroke-opacity="{op_b}"' if op_b != "1" else ""
        return (
            "  <g>\n"
            f'    <ellipse cx="64" cy="64" rx="50" ry="22" transform="rotate(-30 64 64)" fill="none" stroke="{b}"{b_stroke_op} stroke-width="12"/>\n'
            f'    <circle cx="64" cy="64" r="21" fill="{a}"/>\n'
            f'    <circle cx="104" cy="36" r="11"{c_attr}/>\n'
            "  </g>"
        )

    raise ValueError(f"Unsupported preset: {preset!r}")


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


def build_ai_icon_prompt(
    *,
    subject: str,
    ai_style: str = "luminous-2.5d",
    palette: str = "cyan",
    background: str = "transparent",
    custom_prompt: str = "",
) -> str:
    """Compose a 32x32-legible, art-directed icon prompt for GPT Image or Nano Banana 3."""
    if custom_prompt.strip():
        return custom_prompt.strip()
    if ai_style not in AI_STYLE_PROMPTS:
        raise ValueError(f"ai_style must be one of {AI_STYLES}, got {ai_style!r}")
    color_hint = PALETTE_COLOR_HINTS.get(palette, PALETTE_COLOR_HINTS["cyan"])
    bg_instruction = (
        "Isolated subject centered with 14% safe padding on a clean transparent background (alpha channel, no outer frame or rounded border)."
        if background == "transparent"
        else "Full-bleed square icon composition with clean studio gradient backdrop, sharp square outer corners (no pre-baked rounded corners or drop-shadow borders)."
    )
    return (
        f"Design a flagship open-source project icon featuring: {subject.strip()}. "
        f"Style: {AI_STYLE_PROMPTS[ai_style]} "
        f"Color palette: {color_hint}. "
        f"{bg_instruction} "
        "Strict rules: zero text, zero letters, zero watermarks, zero busy micro-details; prioritize an unmistakable silhouette at 32x32px."
    )


def build_gpt_image_request(
    prompt: str,
    *,
    model: str | None = None,
    base_url: str | None = None,
    size: str = "1024x1024",
    quality: str = "high",
    background: str = "transparent",
) -> tuple[str, dict[str, Any]]:
    """Build OpenAI Images API endpoint URL and JSON payload for GPT Image."""
    eff_base = (base_url or os.environ.get("OPENAI_BASE_URL") or DEFAULT_GPT_IMAGE_BASE_URL).rstrip("/")
    eff_model = model or os.environ.get("OPENAI_IMAGE_MODEL") or DEFAULT_GPT_IMAGE_MODEL
    url = f"{eff_base}/images/generations"
    payload: dict[str, Any] = {
        "model": eff_model,
        "prompt": prompt,
        "n": 1,
        "size": size,
        "quality": quality,
        "output_format": "png",
    }
    if background in ("transparent", "opaque", "auto"):
        payload["background"] = background
    return url, payload


def build_nano_banana_request(
    prompt: str,
    *,
    model: str | None = None,
    base_url: str | None = None,
    aspect_ratio: str = "1:1",
    image_size: str = "1K",
    background: str = "transparent",
) -> tuple[str, dict[str, Any]]:
    """Build Google Gemini API endpoint URL and JSON payload for Nano Banana 3.

    Note: Per Nano Banana 3 API contract, sampling parameters (temperature, topP,
    topK, seed) are strictly omitted to avoid 400 INVALID_ARGUMENT responses.
    """
    eff_base = (base_url or os.environ.get("GEMINI_BASE_URL") or DEFAULT_NANO_BANANA_BASE_URL).rstrip("/")
    eff_model = model or os.environ.get("NANOBANANA_MODEL") or DEFAULT_NANO_BANANA_MODEL
    url = f"{eff_base}/v1beta/models/{eff_model}:generateContent"
    image_cfg: dict[str, Any] = {
        "aspectRatio": aspect_ratio,
        "imageSize": image_size,
    }
    if background in ("transparent", "opaque", "auto") and "nano-banana-3" in eff_model:
        image_cfg["background"] = background
    payload: dict[str, Any] = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": image_cfg,
        },
    }
    return url, payload


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], *, timeout: float = 120.0) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"AI image API returned HTTP {exc.code}: {err_body}") from None
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise RuntimeError(f"AI image API network error: {exc}") from None


def generate_icon_gpt_image(
    prompt: str,
    *,
    model: str | None = None,
    base_url: str | None = None,
    size: str = "1024x1024",
    quality: str = "high",
    background: str = "transparent",
) -> tuple[bytes, str]:
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Export OPENAI_API_KEY, or use `--emit-prompt` + `--from-image <png>` "
            "to generate with an AI agent and composite into SVG offline."
        )
    url, payload = build_gpt_image_request(
        prompt, model=model, base_url=base_url, size=size, quality=quality, background=background
    )
    data = _http_post_json(url, payload, headers={"Authorization": f"Bearer {api_key}"})
    items = data.get("data") or []
    if not items or not isinstance(items[0], dict):
        raise RuntimeError("GPT Image API response did not contain any image items.")
    first = items[0]
    if first.get("b64_json"):
        raw = base64.b64decode(first["b64_json"])
        return raw, _detect_image_mime(raw)
    if first.get("url") and str(first["url"]).startswith("https://"):
        with urllib.request.urlopen(str(first["url"]), timeout=60.0) as resp:
            raw = resp.read(15 * 1024 * 1024)
            return raw, _detect_image_mime(raw)
    raise RuntimeError("GPT Image API response contained neither b64_json nor an https image URL.")


def generate_icon_nano_banana(
    prompt: str,
    *,
    model: str | None = None,
    base_url: str | None = None,
    aspect_ratio: str = "1:1",
    image_size: str = "1K",
    background: str = "transparent",
) -> tuple[bytes, str]:
    api_key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY (or GOOGLE_API_KEY) is not set. Export GEMINI_API_KEY, or use `--emit-prompt` + "
            "`--from-image <png>` to generate with Nano Banana / Antigravity image-generator and composite into SVG."
        )
    url, payload = build_nano_banana_request(
        prompt,
        model=model,
        base_url=base_url,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        background=background,
    )
    data = _http_post_json(url, payload, headers={"x-goog-api-key": api_key})
    for cand in data.get("candidates") or []:
        parts = ((cand or {}).get("content") or {}).get("parts") or []
        for part in parts:
            inline = part.get("inlineData") or part.get("inline_data")
            if isinstance(inline, dict) and inline.get("data"):
                raw = base64.b64decode(inline["data"])
                mime = str(inline.get("mimeType") or inline.get("mime_type") or _detect_image_mime(raw))
                return raw, mime
    raise RuntimeError("Nano Banana API response did not contain an inlineData image part.")


def _detect_image_mime(raw: bytes) -> str:
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        return "image/webp"
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    raise ValueError("Unsupported image format: expected PNG, WebP, or JPEG bytes.")


def encode_raster_data_uri(
    image_bytes: bytes,
    *,
    mime_type: str | None = None,
    embed_max_px: int = 256,
) -> tuple[str, dict[str, Any]]:
    """Encode raster image bytes into a Camo-safe base64 data URI, downscaling via optional Pillow when available."""
    mime = mime_type or _detect_image_mime(image_bytes)
    working = image_bytes
    resized = False
    if embed_max_px > 0:
        try:
            from PIL import Image  # type: ignore[import-not-found]

            with Image.open(io.BytesIO(image_bytes)) as im:
                if max(im.size) > embed_max_px:
                    im = im.convert("RGBA") if mime != "image/jpeg" else im.convert("RGB")
                    im.thumbnail((embed_max_px, embed_max_px), Image.Resampling.LANCZOS)
                    buf = io.BytesIO()
                    if mime == "image/jpeg":
                        im.save(buf, format="JPEG", quality=88, optimize=True)
                    else:
                        im.save(buf, format="PNG", optimize=True)
                        mime = "image/png"
                    working = buf.getvalue()
                    resized = True
        except ImportError:
            pass

    size_kb = round(len(working) / 1024.0, 1)
    b64 = base64.b64encode(working).decode("ascii")
    meta = {
        "mime": mime,
        "bytes": len(working),
        "sizeKB": size_kb,
        "resized": resized,
        "warning": (
            f"Embedded raster is {size_kb} KB (> 350 KB); resize source PNG to 256x256 (or install Pillow) to keep SVGs lean."
            if size_kb > 350.0
            else None
        ),
    }
    return f"data:{mime};base64,{b64}", meta


def _composed_art_markup(
    image_data_uri: str,
    p: dict[str, str],
    *,
    compose_mode: str = "framed",
    id_prefix: str = "",
) -> tuple[str, str]:
    """Return (extra_defs_xml, artwork_group_xml) fusing a base64 raster icon with crisp vector SVG framing."""
    if compose_mode not in COMPOSE_MODES:
        raise ValueError(f"compose_mode must be one of {COMPOSE_MODES}, got {compose_mode!r}")

    if compose_mode == "full-bleed":
        extra_defs = f'    <clipPath id="{id_prefix}artClip"><rect x="4" y="4" width="120" height="120" rx="28"/></clipPath>'
        art = (
            f'\n  <image href="{image_data_uri}" x="4" y="4" width="120" height="120" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{id_prefix}artClip)"/>'
        )
        return extra_defs, art

    extra_defs = f'    <clipPath id="{id_prefix}artClip"><rect x="14" y="14" width="100" height="100" rx="22"/></clipPath>'
    art_lines = [
        f'  <g filter="url(#{id_prefix}elev)">',
        f'    <image href="{image_data_uri}" x="14" y="14" width="100" height="100" '
        f'preserveAspectRatio="xMidYMid meet" clip-path="url(#{id_prefix}artClip)"/>',
        "  </g>",
    ]
    if compose_mode == "badge-overlay":
        sec = f"url(#{id_prefix}secGrad)"
        art_lines.extend(
            [
                f'  <g filter="url(#{id_prefix}elev)">',
                f'    <circle cx="96" cy="96" r="18" fill="{p["bg1"]}"/>',
                f'    <circle cx="96" cy="96" r="15" fill="{sec}"/>',
                f'    <path d="M89.5 96.2 L94 100.8 L103 91.5" fill="none" stroke="{p["checkInk"]}" '
                'stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
                "  </g>",
            ]
        )
    return extra_defs, "\n" + "\n".join(art_lines)


def render_icon_svg(
    *,
    preset: str = "readme",
    palette: str = "cyan",
    surface: str = "dark",
    label: str = "Project Logo",
    text: str = "RC",
    id_prefix: str = "",
    image_data_uri: str | None = None,
    compose_mode: str = "framed",
    icon_mode: str = "app-icon",
) -> str:
    if icon_mode not in ICON_MODES:
        raise ValueError(f"icon_mode must be one of {ICON_MODES}, got {icon_mode!r}")
    if not image_data_uri and preset not in PRESETS:
        raise ValueError(f"preset must be one of {PRESETS}, got {preset!r}")

    esc_label = saxutils.escape(label, {'"': "&quot;"})

    # Frameless Brand Mark / Mono-Geek mode: zero background box, zero squircle, zero glow, zero <filter>
    if not image_data_uri and icon_mode in ("brand-mark", "mono-geek"):
        mark_group = render_brand_mark_group(
            preset,
            palette,
            surface=surface,
            icon_mode=icon_mode,
            text=text,
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" '
            f'fill="none" role="img" aria-label="{esc_label}">\n'
            f"  <title>{saxutils.escape(label)}</title>\n"
            f"{mark_group}\n"
            "</svg>\n"
        )

    p = _palette_tokens(palette, surface)
    resolved_prefix = id_prefix or f"{surface[0]}_"
    defs = _defs_markup(p, surface=surface, id_prefix=resolved_prefix)
    inner_hi = "#FFFFFF" if surface == "light" else "#E2E8F0"
    inner_hi_op = "0.75" if surface == "light" else "0.10"

    if image_data_uri:
        extra_defs, art_xml = _composed_art_markup(
            image_data_uri, p, compose_mode=compose_mode, id_prefix=resolved_prefix
        )
        defs = defs.replace("  </defs>", f"{extra_defs}\n  </defs>")
        if compose_mode == "full-bleed":
            return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="{esc_label}">
  <title>{saxutils.escape(label)}</title>
{defs}
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}bgGrad)"/>{art_xml}
  <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#{resolved_prefix}rimGrad)" stroke-width="2"/>
  <rect x="6.5" y="6.5" width="115" height="115" rx="25.5" fill="none" stroke="{inner_hi}" stroke-opacity="{inner_hi_op}" stroke-width="1"/>
</svg>
"""
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="{esc_label}">
  <title>{saxutils.escape(label)}</title>
{defs}
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}bgGrad)"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}glowTop)"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#{resolved_prefix}glowBot)"/>
  <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#{resolved_prefix}rimGrad)" stroke-width="1.8"/>
  <rect x="6.5" y="6.5" width="115" height="115" rx="25.5" fill="none" stroke="{inner_hi}" stroke-opacity="{inner_hi_op}" stroke-width="1"/>{art_xml}
</svg>
"""

    glyph = _glyph_markup(preset, p, surface=surface, text=text, id_prefix=resolved_prefix)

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
    image_data_uri: str | None = None,
    compose_mode: str = "framed",
    icon_mode: str = "app-icon",
) -> str:
    if theme not in ("light", "dark"):
        raise ValueError("theme must be 'light' or 'dark'")
    if icon_mode not in ICON_MODES:
        raise ValueError(f"icon_mode must be one of {ICON_MODES}, got {icon_mode!r}")

    title_fg = "#0f172a" if theme == "light" else "#f8fafc"
    sub_fg = "#475569" if theme == "light" else "#94a3b8"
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

    if not image_data_uri and icon_mode in ("brand-mark", "mono-geek"):
        mark_group = render_brand_mark_group(
            preset,
            palette,
            surface=theme,
            icon_mode=icon_mode,
            text=text,
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'fill="none" role="img" aria-label="{saxutils.escape(title, {chr(34): "&quot;"})}">\n'
            f"  <title>{esc_title}</title>\n"
            '  <g transform="translate(18, 14) scale(0.625)">\n'
            f"{mark_group}\n"
            "  </g>\n"
            f'  <text x="128" y="{title_y}" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" '
            f'font-size="34" font-weight="800" letter-spacing="-0.5" fill="{title_fg}">{esc_title}</text>{sub_el}\n'
            "</svg>\n"
        )

    p = _palette_tokens(palette, theme)
    defs = _defs_markup(p, surface=theme)
    if image_data_uri:
        extra_defs, inner_mark = _composed_art_markup(image_data_uri, p, compose_mode=compose_mode)
        defs = defs.replace("  </defs>", f"{extra_defs}\n  </defs>")
    else:
        inner_mark = _glyph_markup(preset, p, surface=theme, text=text)

    tile_body = (
        f'    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#bgGrad)"/>{inner_mark}\n'
        '    <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#rimGrad)" stroke-width="2"/>'
        if (image_data_uri and compose_mode == "full-bleed")
        else (
            '    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#bgGrad)"/>\n'
            '    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowTop)"/>\n'
            '    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#glowBot)"/>\n'
            f'    <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#rimGrad)" stroke-width="1.8"/>{inner_mark}'
        )
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" fill="none" role="img" aria-label="{saxutils.escape(title, {chr(34): '&quot;'})}">
  <title>{esc_title}</title>
{defs}
  <g transform="translate(16, 12) scale(0.65625)">
{tile_body}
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
    image_data_uri: str | None = None,
    compose_mode: str = "framed",
    icon_mode: str = "app-icon",
) -> str:
    """Render a 1280x640 GitHub Social Preview banner SVG with 64px safe margin."""
    if icon_mode not in ICON_MODES:
        raise ValueError(f"icon_mode must be one of {ICON_MODES}, got {icon_mode!r}")
    eff_surface = "dark" if surface == "mono" else surface
    p = _palette_tokens(palette, eff_surface)
    defs = _defs_markup(p, surface=eff_surface, id_prefix="sp_")
    if image_data_uri:
        extra_defs, inner_mark = _composed_art_markup(image_data_uri, p, compose_mode=compose_mode, id_prefix="sp_")
        defs = defs.replace("  </defs>", f"{extra_defs}\n  </defs>")
    elif icon_mode in ("brand-mark", "mono-geek"):
        inner_mark = render_brand_mark_group(preset, palette, surface=eff_surface, icon_mode=icon_mode, text=text)
    else:
        inner_mark = _glyph_markup(preset, p, surface=eff_surface, text=text, id_prefix="sp_")
    esc_title = saxutils.escape(title)
    esc_sub = saxutils.escape(subtitle)
    tag_list = pills or ["Zero Dependencies", "Dual-Theme SVGs", "Cross-CLI Skill"]

    is_light = eff_surface == "light"
    canvas_bg = "#F8FAFC" if is_light else p["bg2"]
    frame_bg = "#FFFFFF" if is_light else p["bg1"]
    grid_stroke = "#0F172A" if is_light else "#FFFFFF"
    grid_op = "0.045" if is_light else "0.04"
    title_col = "#0F172A" if is_light else "#F8FAFC"
    sub_col = "#475569" if is_light else "#94A3B8"
    pill_bg = "#EFF6FF" if is_light else p["bg0"]
    pill_fg = p["accent1"] if is_light else p["soft"]

    pill_els: list[str] = []
    px = 112
    for tag in tag_list[:4]:
        w = max(120, _visual_units(tag) * 11 + 38)
        if px + w > 1184:
            break
        pill_els.append(
            f'  <rect x="{px}" y="476" width="{w}" height="42" rx="21" fill="{pill_bg}" stroke="{p["rim0"]}" stroke-opacity="0.55" stroke-width="1.5"/>\n'
            f'  <text x="{px + w // 2}" y="503" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="18" font-weight="600" fill="{pill_fg}">{saxutils.escape(tag)}</text>'
        )
        px += w + 16

    grid_lines = []
    for gx in range(80, 1280, 80):
        grid_lines.append(f'    <line x1="{gx}" y1="0" x2="{gx}" y2="640"/>')
    for gy in range(80, 640, 80):
        grid_lines.append(f'    <line x1="0" y1="{gy}" x2="1280" y2="{gy}"/>')

    if not image_data_uri and icon_mode in ("brand-mark", "mono-geek"):
        sp_emblem = f'  <g transform="translate(112, 114) scale(1.18)">\n{inner_mark}\n  </g>'
    else:
        sp_tile = (
            f'    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_bgGrad)"/>{inner_mark}\n'
            '    <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#sp_rimGrad)" stroke-width="2"/>'
            if (image_data_uri and compose_mode == "full-bleed")
            else (
                '    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_bgGrad)"/>\n'
                '    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_glowTop)"/>\n'
                '    <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#sp_glowBot)"/>\n'
                f'    <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#sp_rimGrad)" stroke-width="1.8"/>{inner_mark}'
            )
        )
        sp_emblem = f'  <g transform="translate(112, 114) scale(1.16)">\n{sp_tile}\n  </g>'

    title_size = 72 if _visual_units(title) <= 18 else (58 if _visual_units(title) <= 26 else 48)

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
  <rect x="64" y="64" width="1152" height="512" rx="28" fill="{frame_bg}" fill-opacity="0.86" stroke="{p['rim0']}" stroke-opacity="0.32" stroke-width="1.5"/>
{sp_emblem}
  <text x="112" y="362" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="{title_size}" font-weight="800" letter-spacing="-1.5" fill="{title_col}">{esc_title}</text>
  <text x="112" y="420" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="26" font-weight="400" fill="{sub_col}">{esc_sub}</text>
{chr(10).join(pill_els)}
</svg>
"""


def _read_png_dimensions(png_path: Path) -> tuple[int | None, int | None]:
    try:
        header = png_path.read_bytes()[:24]
        if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:16] == b"IHDR":
            w, h = struct.unpack(">II", header[16:24])
            return int(w), int(h)
    except OSError:
        pass
    return None, None


def _find_chromium_binary() -> tuple[str, str] | None:
    """Locate an installed Chromium, Google Chrome, or Microsoft Edge binary."""
    for name in ("chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge"):
        found = shutil.which(name)
        if found:
            return name, found
    local_app = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        ("chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        ("chrome", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        ("msedge", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        ("msedge", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        ("chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        ("chromium", "/Applications/Chromium.app/Contents/MacOS/Chromium"),
        ("msedge", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
    ]
    if local_app:
        candidates.extend(
            [
                ("chrome", str(Path(local_app) / "Google" / "Chrome" / "Application" / "chrome.exe")),
                ("msedge", str(Path(local_app) / "Microsoft" / "Edge" / "Application" / "msedge.exe")),
            ]
        )
    for name, path_str in candidates:
        if Path(path_str).is_file():
            return name, path_str
    return None


def rasterize_html_to_png(
    html_path: Path | str,
    png_path: Path | str,
    *,
    width: int = 1280,
    height: int = 640,
    scale: int = 2,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Rasterize a local HTML document to a crisp PNG via headless Chrome/Chromium/Edge (zero pip deps)."""
    src = Path(html_path).resolve()
    dst = Path(png_path).resolve()
    if not src.is_file():
        return {
            "ok": False,
            "tool": None,
            "input": src.as_posix(),
            "output": dst.as_posix(),
            "error": f"Input HTML file not found: {src}",
            "hint": None,
        }

    browser = _find_chromium_binary()
    if browser is None:
        return {
            "ok": False,
            "tool": None,
            "input": src.as_posix(),
            "output": dst.as_posix(),
            "error": "No headless Chromium/Chrome/Edge browser found on this machine.",
            "hint": "Install Google Chrome, Chromium, or Microsoft Edge to enable zero-dep HTML-to-PNG rasterization.",
        }

    tool_name, binary = browser
    dst.parent.mkdir(parents=True, exist_ok=True)
    eff_scale = max(1, int(scale))
    cmd = [
        binary,
        "--headless",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        f"--force-device-scale-factor={eff_scale}",
        f"--window-size={int(width)},{int(height)}",
        f"--screenshot={str(dst)}",
        src.as_uri(),
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "ok": False,
            "tool": tool_name,
            "input": src.as_posix(),
            "output": dst.as_posix(),
            "error": f"Headless {tool_name} failed: {exc}",
            "hint": None,
        }

    if proc.returncode != 0 or not dst.is_file() or dst.stat().st_size == 0:
        err_msg = (proc.stderr or proc.stdout or f"exit code {proc.returncode}").strip()[:400]
        return {
            "ok": False,
            "tool": tool_name,
            "input": src.as_posix(),
            "output": dst.as_posix(),
            "error": f"Headless {tool_name} failed to produce PNG: {err_msg}",
            "hint": None,
        }

    size_bytes = dst.stat().st_size
    pw, ph = _read_png_dimensions(dst)
    return {
        "ok": True,
        "tool": tool_name,
        "input": src.as_posix(),
        "output": dst.as_posix(),
        "width": pw or (int(width) * eff_scale),
        "height": ph or (int(height) * eff_scale),
        "scale": eff_scale,
        "bytes": size_bytes,
        "sizeKB": round(size_bytes / 1024.0, 1),
        "under1MB": size_bytes < 1_048_576,
        "error": None,
        "hint": None,
    }


def rasterize_svg_to_png(
    svg_path: Path | str,
    png_path: Path | str,
    width: int = 1280,
    height: int = 640,
    scale: int = 2,
    *,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Rasterize an SVG to PNG via stdlib subprocess cascade: rsvg-convert -> resvg -> inkscape -> headless Chrome/Edge."""
    src = Path(svg_path).resolve()
    dst = Path(png_path).resolve()
    if not src.is_file():
        return {
            "ok": False,
            "tool": None,
            "input": src.as_posix(),
            "output": dst.as_posix(),
            "error": f"Input SVG file not found: {src}",
            "hint": None,
        }

    dst.parent.mkdir(parents=True, exist_ok=True)
    eff_scale = max(1, int(scale))
    out_w = int(width) * eff_scale
    out_h = int(height) * eff_scale
    errors: list[str] = []

    vector_tools: list[tuple[str, list[str]]] = []
    if shutil.which("rsvg-convert"):
        vector_tools.append(
            ("rsvg-convert", ["rsvg-convert", "-w", str(out_w), "-h", str(out_h), "-o", str(dst), str(src)])
        )
    if shutil.which("resvg"):
        vector_tools.append(
            ("resvg", ["resvg", "--width", str(out_w), "--height", str(out_h), str(src), str(dst)])
        )
    if shutil.which("inkscape"):
        vector_tools.append(
            (
                "inkscape",
                [
                    "inkscape",
                    str(src),
                    "--export-type=png",
                    f"--export-filename={str(dst)}",
                    f"--export-width={out_w}",
                    f"--export-height={out_h}",
                ],
            )
        )

    for tool_name, cmd in vector_tools:
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )
            if proc.returncode == 0 and dst.is_file() and dst.stat().st_size > 0:
                size_bytes = dst.stat().st_size
                pw, ph = _read_png_dimensions(dst)
                return {
                    "ok": True,
                    "tool": tool_name,
                    "input": src.as_posix(),
                    "output": dst.as_posix(),
                    "width": pw or out_w,
                    "height": ph or out_h,
                    "scale": eff_scale,
                    "bytes": size_bytes,
                    "sizeKB": round(size_bytes / 1024.0, 1),
                    "under1MB": size_bytes < 1_048_576,
                    "error": None,
                    "hint": None,
                }
            errors.append(f"{tool_name}: {(proc.stderr or proc.stdout or f'exit {proc.returncode}').strip()[:160]}")
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"{tool_name}: {exc}")

    # Fallback: headless Chromium / Chrome / Edge via self-contained base64 SVG wrapper HTML
    browser = _find_chromium_binary()
    if browser is not None:
        svg_b64 = base64.b64encode(src.read_bytes()).decode("ascii")
        wrapper_html = (
            "<!DOCTYPE html><html><head><meta charset=\"utf-8\"><style>"
            f"*{{box-sizing:border-box;margin:0;padding:0}}"
            f"html,body{{width:{int(width)}px;height:{int(height)}px;overflow:hidden;background:transparent}}"
            f"img{{display:block;width:{int(width)}px;height:{int(height)}px}}"
            "</style></head><body>"
            f'<img src="data:image/svg+xml;base64,{svg_b64}" width="{int(width)}" height="{int(height)}" alt="" />'
            "</body></html>"
        )
        tmp_html: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".html", encoding="utf-8", delete=False
            ) as fh:
                fh.write(wrapper_html)
                tmp_html = Path(fh.name)
            res = rasterize_html_to_png(tmp_html, dst, width=int(width), height=int(height), scale=eff_scale, timeout=timeout)
            if res.get("ok"):
                res["input"] = src.as_posix()
                return res
            if res.get("error"):
                errors.append(str(res["error"]))
        finally:
            if tmp_html and tmp_html.exists():
                try:
                    tmp_html.unlink()
                except OSError:
                    pass

    return {
        "ok": False,
        "tool": None,
        "input": src.as_posix(),
        "output": dst.as_posix(),
        "width": None,
        "height": None,
        "scale": eff_scale,
        "bytes": 0,
        "sizeKB": 0.0,
        "under1MB": False,
        "error": "; ".join(errors) if errors else "No local SVG rasterizer found (tried rsvg-convert, resvg, inkscape, chrome/chromium/msedge).",
        "hint": (
            "Install one of: rsvg-convert (`brew install librsvg` / `apt install librsvg2-bin`), "
            "resvg (`cargo install resvg`), Inkscape, or Google Chrome / Microsoft Edge."
        ),
    }


def export_brand_kit(
    kit_dir: Path | str,
    *,
    preset: str = "readme",
    palette: str = "cyan",
    title: str = "Project",
    subtitle: str = "",
    pills: list[str] | None = None,
    text: str = "RC",
    icon_mode: str = "brand-mark",
    image_data_uri: str | None = None,
    compose_mode: str = "framed",
    rasterize_png: bool = False,
    png_scale: int = 1,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Export a cohesive 4-asset Brand Kit (brand marks, app icons, frameless lockups, and social preview)."""
    out_dir = Path(kit_dir)
    mark_mode = "mono-geek" if icon_mode == "mono-geek" else "brand-mark"

    assets: dict[str, str] = {
        "brand-mark-light.svg": render_icon_svg(
            preset=preset, palette=palette, surface="light", label=f"{title} mark", text=text, icon_mode=mark_mode
        ),
        "brand-mark-dark.svg": render_icon_svg(
            preset=preset, palette=palette, surface="dark", label=f"{title} mark", text=text, icon_mode=mark_mode
        ),
        "brand-mark-mono.svg": render_icon_svg(
            preset=preset, palette=palette, surface="mono", label=f"{title} mark", text=text, icon_mode=mark_mode
        ),
        "app-icon-light.svg": render_icon_svg(
            preset=preset,
            palette=palette,
            surface="light",
            label=f"{title} app icon",
            text=text,
            icon_mode="app-icon",
            image_data_uri=image_data_uri,
            compose_mode=compose_mode,
        ),
        "app-icon-dark.svg": render_icon_svg(
            preset=preset,
            palette=palette,
            surface="dark",
            label=f"{title} app icon",
            text=text,
            icon_mode="app-icon",
            image_data_uri=image_data_uri,
            compose_mode=compose_mode,
        ),
        "lockup-light.svg": render_lockup_svg(
            title=title,
            subtitle=subtitle,
            preset=preset,
            palette=palette,
            theme="light",
            text=text,
            icon_mode=mark_mode,
        ),
        "lockup-dark.svg": render_lockup_svg(
            title=title,
            subtitle=subtitle,
            preset=preset,
            palette=palette,
            theme="dark",
            text=text,
            icon_mode=mark_mode,
        ),
        "social-preview.svg": render_social_preview_svg(
            title=title,
            subtitle=subtitle,
            pills=pills,
            preset=preset,
            palette=palette,
            surface="dark",
            text=text,
            icon_mode=mark_mode if not image_data_uri else "app-icon",
            image_data_uri=image_data_uri,
            compose_mode=compose_mode,
        ),
    }

    written: list[str] = []
    if not dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)
    for fname, content in assets.items():
        dest = out_dir / fname
        if not dry_run:
            dest.write_text(content, encoding="utf-8", newline="\n")
        written.append(dest.as_posix())

    png_result: dict[str, Any] | None = None
    if rasterize_png:
        sp_svg_path = out_dir / "social-preview.svg"
        sp_png_path = out_dir / "social-preview.png"
        if dry_run:
            png_result = {
                "ok": True,
                "dryRun": True,
                "input": sp_svg_path.as_posix(),
                "output": sp_png_path.as_posix(),
                "width": 1280 * max(1, int(png_scale)),
                "height": 640 * max(1, int(png_scale)),
                "scale": max(1, int(png_scale)),
            }
            written.append(sp_png_path.as_posix())
        else:
            png_result = rasterize_svg_to_png(sp_svg_path, sp_png_path, width=1280, height=640, scale=png_scale)
            if png_result.get("ok"):
                written.append(sp_png_path.as_posix())

    return {
        "dryRun": dry_run,
        "kitDir": out_dir.as_posix(),
        "preset": preset,
        "palette": palette,
        "markMode": mark_mode,
        "files": written,
        "socialPreviewPng": png_result,
    }


def render_gallery_html(
    *,
    palette: str = "cyan",
    text: str = "RC",
    label: str = "Project",
    image_data_uri: str | None = None,
    icon_mode: str = "app-icon",
) -> str:
    """Render a Light + Dark QA HTML gallery inspecting 128px / 32px / 16px legibility and 16px pure B&W silhouettes."""
    if icon_mode not in ICON_MODES:
        raise ValueError(f"icon_mode must be one of {ICON_MODES}, got {icon_mode!r}")

    def _card_html(svg: str, name: str, surface: str) -> str:
        sil_class = "sil-light" if surface == "light" else "sil-dark"
        return (
            '      <div class="card">\n'
            '        <div class="row">\n'
            f'          <div class="sz128" title="128px">{svg}</div>\n'
            '          <div class="col">\n'
            '            <div class="mini-pair">\n'
            f'              <div class="sz32" title="32px">{svg}</div>\n'
            f'              <div class="sz16" title="16px">{svg}</div>\n'
            "            </div>\n"
            '            <div class="sil-row" title="Pure B&W Silhouette QA (32px / 16px)">\n'
            '              <span class="sil-tag">Silhouette</span>\n'
            f'              <div class="sz32 {sil_class}">{svg}</div>\n'
            f'              <div class="sz16 {sil_class}">{svg}</div>\n'
            "            </div>\n"
            "          </div>\n"
            "        </div>\n"
            f'        <div class="meta"><strong>{saxutils.escape(name)}</strong> · {surface} · 128px / 32px / 16px + B&amp;W silhouette</div>\n'
            "      </div>"
        )

    def _section_cards(surface: str) -> str:
        cards: list[str] = []
        if image_data_uri:
            for mode in COMPOSE_MODES:
                svg = render_icon_svg(
                    palette=palette,
                    surface=surface,
                    label=f"{label} ({mode} {surface})",
                    id_prefix=f"g_{surface}_{mode.replace('-', '_')}_",
                    image_data_uri=image_data_uri,
                    compose_mode=mode,
                )
                cards.append(_card_html(svg, f"AI + SVG ({mode})", surface))
        else:
            for preset in PRESETS:
                svg = render_icon_svg(
                    preset=preset,
                    palette=palette,
                    surface=surface,
                    label=f"{label} ({preset} {surface})",
                    text=text,
                    id_prefix=f"g_{surface}_{preset}_",
                    icon_mode=icon_mode,
                )
                cards.append(_card_html(svg, preset, surface))
        return "\n".join(cards)

    mode_heading = (
        "AI + SVG Fusion Modes"
        if image_data_uri
        else f"Vector Presets ({icon_mode})"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{saxutils.escape(label)} — Brand &amp; Icon QA Gallery ({palette})</title>
<style>
  body {{ margin: 0; font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif; }}
  .band {{ padding: 28px 32px; }}
  .light {{ background: #ffffff; color: #1f2328; }}
  .dark {{ background: #0d1117; color: #f0f6fc; }}
  h2 {{ margin: 0 0 18px; font-size: 18px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }}
  .card {{ border: 1px solid rgba(127,127,127,.22); border-radius: 14px; padding: 16px; }}
  .row {{ display: flex; align-items: center; gap: 18px; }}
  .col {{ display: flex; flex-direction: column; gap: 12px; align-items: flex-start; }}
  .mini-pair {{ display: flex; align-items: center; gap: 14px; }}
  .sil-row {{ display: flex; align-items: center; gap: 10px; padding: 6px 8px; border-radius: 8px; border: 1px dashed rgba(127,127,127,.32); }}
  .sil-tag {{ font-size: 11px; opacity: 0.72; text-transform: uppercase; letter-spacing: 0.04em; }}
  .sz128 svg {{ width: 128px; height: 128px; display: block; }}
  .sz32 svg {{ width: 32px; height: 32px; display: block; }}
  .sz16 svg {{ width: 16px; height: 16px; display: block; }}
  .sil-light svg {{ filter: brightness(0); }}
  .sil-dark svg {{ filter: brightness(0) invert(1); }}
  .meta {{ margin-top: 12px; font-size: 12px; opacity: 0.85; }}
</style>
</head>
<body>
  <section class="band light">
    <h2>GitHub Light (#ffffff) — {mode_heading} (Palette: {palette}, verify 128px / 32px / 16px &amp; pure black silhouette)</h2>
    <div class="grid">
{_section_cards("light")}
    </div>
  </section>
  <section class="band dark">
    <h2>GitHub Dark (#0d1117) — {mode_heading} (Palette: {palette}, verify 128px / 32px / 16px &amp; pure white silhouette)</h2>
    <div class="grid">
{_section_cards("dark")}
    </div>
  </section>
</body>
</html>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate frameless Brand Marks, 128x128 Light/Dark App Icons, 4-Asset Brand Kits, "
            "OpenAI GPT Image / Nano Banana 3 hybrid icons, 16px silhouette QA galleries, and Social Previews."
        )
    )
    parser.add_argument("--backend", choices=BACKENDS, default="svg", help="Generation backend: svg (default), gpt-image, or nano-banana.")
    parser.add_argument("--icon-mode", choices=ICON_MODES, default="app-icon", help="Vector craft mode: brand-mark (frameless), mono-geek (monochrome frameless), or app-icon (squircle tile).")
    parser.add_argument("--preset", choices=PRESETS, default="readme", help="Geometric vector preset (when --backend svg).")
    parser.add_argument("--palette", choices=tuple(PALETTES), default="cyan", help="Paired Light/Dark color palette.")
    parser.add_argument("--surface", choices=SURFACES, default="dark", help="Icon surface: dark, light, both (<picture> pair), or mono (currentColor).")
    parser.add_argument("--label", default="Project Logo", help="Accessible SVG aria-label/title.")
    parser.add_argument("--text", default="RC", help="1-3 letter monogram (used when --preset monogram).")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/icon.svg"), help="Output icon SVG path (or stem when --surface both).")
    parser.add_argument("--kit-dir", type=Path, help="Export full 4-asset Brand Kit (brand-mark, app-icon, frameless lockup, social-preview) into <dir>.")
    parser.add_argument("--lockup-stem", type=Path, help="Optional stem to emit <stem>-light.svg and <stem>-dark.svg.")
    parser.add_argument("--title", default="", help="Title text for horizontal lockup / social preview / brand kit.")
    parser.add_argument("--subtitle", default="", help="Subtitle for horizontal lockup / social preview / brand kit.")
    parser.add_argument("--pills", default="", help="Comma-separated highlight pills for --social-preview / --kit-dir.")
    parser.add_argument("--social-preview", type=Path, help="Optional output path for 1280x640 GitHub Social Preview (.svg or .png).")
    parser.add_argument("--social-preview-png", type=Path, help="Explicit output path to rasterize 1280x640 GitHub Social Preview PNG.")
    parser.add_argument("--rasterize-png", action="store_true", help="Also rasterize social-preview.svg to PNG (in --kit-dir or beside --social-preview).")
    parser.add_argument("--png-scale", type=int, default=1, help="Device scale factor for PNG rasterization (default: 1 -> 1280x640; use 2 for 2x Retina).")
    parser.add_argument("--gallery-html", type=Path, help="Optional HTML file comparing variants in Light + Dark at 128/32/16px + B&W silhouette QA.")

    # AI generation & AI + SVG hybrid fusion flags
    parser.add_argument("--subject", default="", help="Subject/concept for AI icon generation (e.g. 'origami fox reading a blueprint').")
    parser.add_argument("--prompt", default="", help="Explicit raw prompt overriding the built-in art-directed prompt composer.")
    parser.add_argument("--ai-style", choices=AI_STYLES, default="luminous-2.5d", help="Art direction style for AI icon prompt.")
    parser.add_argument("--model", help="Override AI model ID (defaults: gpt-image-1 | gemini-nano-banana-3).")
    parser.add_argument("--base-url", help="Override API base URL (for OpenAI/Gemini compatible relays).")
    parser.add_argument("--ai-size", default="1024x1024", help="GPT Image output size (default: 1024x1024) or Nano Banana imageSize (1K/2K).")
    parser.add_argument("--ai-quality", choices=("low", "medium", "high", "auto"), default="high", help="GPT Image quality tier.")
    parser.add_argument("--ai-background", choices=("transparent", "opaque", "auto"), default="transparent", help="AI background transparency.")
    parser.add_argument("--raw-out", type=Path, help="Save raw AI-generated raster image (e.g. docs/assets/icon-art.png).")
    parser.add_argument("--from-image", type=Path, help="Fuse an existing AI-generated PNG/WebP/JPEG into Light/Dark SVG frames, lockups & Social Preview.")
    parser.add_argument("--compose-mode", choices=COMPOSE_MODES, default="framed", help="AI + SVG composition style: framed, full-bleed, or badge-overlay.")
    parser.add_argument("--embed-max-px", type=int, default=256, help="Max edge px when embedding raster in SVG (auto-downscales if Pillow installed; 0 disables).")
    parser.add_argument("--emit-prompt", action="store_true", help="Print the art-directed AI icon prompt and exit without calling any API.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output (for --emit-prompt, --kit-dir, or --dry-run requests).")
    parser.add_argument("--dry-run", action="store_true", help="Preview planned API request / SVG outputs without network calls or writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    esc_label = saxutils.escape(args.label, {'"': "&quot;"})

    # 1. Prompt-only handoff mode (zero API key, ideal for AI coding agents with native image tools)
    if args.emit_prompt:
        subject = args.subject or args.title or args.label
        prompt = build_ai_icon_prompt(
            subject=subject,
            ai_style=args.ai_style,
            palette=args.palette,
            background=args.ai_background,
            custom_prompt=args.prompt,
        )
        if args.json:
            print(
                json.dumps(
                    {
                        "aiStyle": args.ai_style,
                        "palette": args.palette,
                        "background": args.ai_background,
                        "prompt": prompt,
                        "nextStep": (
                            f"python scripts/make_icon.py --from-image <generated.png> --surface {args.surface} "
                            f"--palette {args.palette} --compose-mode {args.compose_mode} --label \"{args.label}\" --out {args.out.as_posix()}"
                        ),
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
        else:
            print(prompt)
        return 0

    # 2. Optional AI raster generation (GPT Image or Nano Banana 3) or local --from-image fusion
    image_data_uri: str | None = None
    embed_meta: dict[str, Any] | None = None

    if args.from_image:
        if not args.from_image.is_file():
            print(f"Error: Source image not found: {args.from_image}", file=sys.stderr)
            return 1
        try:
            raw_bytes = args.from_image.read_bytes()
            image_data_uri, embed_meta = encode_raster_data_uri(raw_bytes, embed_max_px=args.embed_max_px)
        except (OSError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
    elif args.backend in ("gpt-image", "nano-banana"):
        subject = args.subject or args.title or args.label
        prompt = build_ai_icon_prompt(
            subject=subject,
            ai_style=args.ai_style,
            palette=args.palette,
            background=args.ai_background,
            custom_prompt=args.prompt,
        )
        if args.dry_run:
            if args.backend == "gpt-image":
                url, req_payload = build_gpt_image_request(
                    prompt,
                    model=args.model,
                    base_url=args.base_url,
                    size=args.ai_size,
                    quality=args.ai_quality,
                    background=args.ai_background,
                )
                auth_env = "OPENAI_API_KEY"
            else:
                nb_size = args.ai_size if args.ai_size in ("1K", "2K", "4K") else "1K"
                url, req_payload = build_nano_banana_request(
                    prompt,
                    model=args.model,
                    base_url=args.base_url,
                    image_size=nb_size,
                    background=args.ai_background,
                )
                auth_env = "GEMINI_API_KEY"
            dry_info = {
                "dryRun": True,
                "backend": args.backend,
                "endpoint": url,
                "authEnvVar": auth_env,
                "composeMode": args.compose_mode,
                "surface": args.surface,
                "requestPayload": req_payload,
            }
            if args.json:
                print(json.dumps(dry_info, indent=2, ensure_ascii=False))
            else:
                print(f"[DRY-RUN] {args.backend} -> POST {url} (auth: ${auth_env})")
                print(f"Prompt: {prompt}")
            return 0

        try:
            if args.backend == "gpt-image":
                raw_bytes, mime = generate_icon_gpt_image(
                    prompt,
                    model=args.model,
                    base_url=args.base_url,
                    size=args.ai_size,
                    quality=args.ai_quality,
                    background=args.ai_background,
                )
            else:
                nb_size = args.ai_size if args.ai_size in ("1K", "2K", "4K") else "1K"
                raw_bytes, mime = generate_icon_nano_banana(
                    prompt,
                    model=args.model,
                    base_url=args.base_url,
                    image_size=nb_size,
                    background=args.ai_background,
                )
            if args.raw_out:
                args.raw_out.parent.mkdir(parents=True, exist_ok=True)
                args.raw_out.write_bytes(raw_bytes)
                print(f"Saved raw AI artwork: {args.raw_out.as_posix()} ({round(len(raw_bytes) / 1024.0, 1)} KB)", file=sys.stderr)
            image_data_uri, embed_meta = encode_raster_data_uri(raw_bytes, mime_type=mime, embed_max_px=args.embed_max_px)
        except (RuntimeError, ValueError, OSError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

    if embed_meta and embed_meta.get("warning"):
        print(f"[WARN] {embed_meta['warning']}", file=sys.stderr)

    # 2b. Full 4-Asset Brand Kit export mode (--kit-dir)
    if args.kit_dir:
        pills = [x.strip() for x in args.pills.split(",") if x.strip()] or None
        kit_report = export_brand_kit(
            args.kit_dir,
            preset=args.preset,
            palette=args.palette,
            title=args.title or args.label,
            subtitle=args.subtitle,
            pills=pills,
            text=args.text,
            icon_mode=args.icon_mode,
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            rasterize_png=args.rasterize_png,
            png_scale=args.png_scale,
            dry_run=args.dry_run,
        )
        if args.gallery_html:
            gal_html = render_gallery_html(
                palette=args.palette,
                text=args.text,
                label=args.title or args.label,
                image_data_uri=image_data_uri,
                icon_mode=kit_report["markMode"],
            )
            if not args.dry_run:
                args.gallery_html.parent.mkdir(parents=True, exist_ok=True)
                args.gallery_html.write_text(gal_html, encoding="utf-8", newline="\n")
            kit_report["galleryHtml"] = args.gallery_html.as_posix()

        png_res = kit_report.get("socialPreviewPng")
        if png_res and not png_res.get("ok"):
            print(f"[WARN] PNG rasterization failed: {png_res.get('error')}", file=sys.stderr)
            if png_res.get("hint"):
                print(f"[HINT] {png_res['hint']}", file=sys.stderr)

        if args.json:
            print(json.dumps(kit_report, indent=2, ensure_ascii=False))
        else:
            tag = "[DRY-RUN] " if args.dry_run else ""
            print(f"{tag}Exported 4-asset Brand Kit to {kit_report['kitDir']}:")
            for f in kit_report["files"]:
                print(f"  + {f}")
            if png_res and png_res.get("ok") and not args.dry_run:
                print(f"  (rasterized via {png_res['tool']}: {png_res['width']}x{png_res['height']}, {png_res['sizeKB']} KB)")
        return 0

    # 3. Emit Icon SVG(s) — pure vector OR AI+SVG fused composite
    if args.surface == "both":
        stem = args.out.as_posix().removesuffix(".svg")
        light_p = Path(f"{stem}-light.svg")
        dark_p = Path(f"{stem}-dark.svg")
        light_svg = render_icon_svg(
            preset=args.preset,
            palette=args.palette,
            surface="light",
            label=args.label,
            text=args.text,
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            icon_mode=args.icon_mode,
        )
        dark_svg = render_icon_svg(
            preset=args.preset,
            palette=args.palette,
            surface="dark",
            label=args.label,
            text=args.text,
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            icon_mode=args.icon_mode,
        )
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
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            icon_mode=args.icon_mode,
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
            title=title,
            subtitle=args.subtitle,
            preset=args.preset,
            palette=args.palette,
            theme="light",
            text=args.text,
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            icon_mode=args.icon_mode,
        )
        dark_svg = render_lockup_svg(
            title=title,
            subtitle=args.subtitle,
            preset=args.preset,
            palette=args.palette,
            theme="dark",
            text=args.text,
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            icon_mode=args.icon_mode,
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

    if args.social_preview or args.social_preview_png:
        title = args.title or args.label
        pills = [x.strip() for x in args.pills.split(",") if x.strip()] or None
        sp_surface = "light" if args.surface == "light" else "dark"
        sp_svg = render_social_preview_svg(
            title=title,
            subtitle=args.subtitle,
            pills=pills,
            preset=args.preset,
            palette=args.palette,
            surface=sp_surface,
            text=args.text,
            image_data_uri=image_data_uri,
            compose_mode=args.compose_mode,
            icon_mode=args.icon_mode,
        )

        sp_target = args.social_preview
        png_target = args.social_preview_png
        svg_write_path: Path | None = None

        if sp_target and sp_target.suffix.lower() == ".png":
            png_target = png_target or sp_target
            svg_write_path = sp_target.with_suffix(".svg")
        elif sp_target:
            svg_write_path = sp_target
            if args.rasterize_png and not png_target:
                png_target = sp_target.with_suffix(".png")

        if svg_write_path is not None:
            if not args.dry_run:
                svg_write_path.parent.mkdir(parents=True, exist_ok=True)
                svg_write_path.write_text(sp_svg, encoding="utf-8", newline="\n")
            print(f"Social preview SVG: {svg_write_path.as_posix()}")

        if png_target is not None:
            if args.dry_run:
                print(f"[DRY-RUN] Social preview PNG: {png_target.as_posix()} (scale={args.png_scale})")
            else:
                tmp_sp_svg: Path | None = None
                try:
                    if svg_write_path is None:
                        with tempfile.NamedTemporaryFile(
                            mode="w", suffix=".svg", encoding="utf-8", delete=False
                        ) as fh:
                            fh.write(sp_svg)
                            tmp_sp_svg = Path(fh.name)
                        src_svg_for_png = tmp_sp_svg
                    else:
                        src_svg_for_png = svg_write_path
                    res = rasterize_svg_to_png(src_svg_for_png, png_target, width=1280, height=640, scale=args.png_scale)
                    if res.get("ok"):
                        print(
                            f"Social preview PNG: {png_target.as_posix()} "
                            f"({res['width']}x{res['height']}, {res['sizeKB']} KB via {res['tool']})"
                        )
                    else:
                        print(f"[WARN] Social preview PNG rasterization failed: {res.get('error')}", file=sys.stderr)
                        if res.get("hint"):
                            print(f"[HINT] {res['hint']}", file=sys.stderr)
                        return 1
                finally:
                    if tmp_sp_svg and tmp_sp_svg.exists():
                        try:
                            tmp_sp_svg.unlink()
                        except OSError:
                            pass

    if args.gallery_html:
        html = render_gallery_html(
            palette=args.palette,
            text=args.text,
            label=args.title or args.label,
            image_data_uri=image_data_uri,
            icon_mode=args.icon_mode,
        )
        if not args.dry_run:
            args.gallery_html.parent.mkdir(parents=True, exist_ok=True)
            args.gallery_html.write_text(html, encoding="utf-8", newline="\n")
        print(f"Preset gallery HTML: {args.gallery_html.as_posix()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
