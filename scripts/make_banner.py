#!/usr/bin/env python3
"""Zero-dependency GitHub README Hero Cover, Transparent Lockup, Install Pill, Sponsor Card & 2x HTML Snapshot engine.

Pure Python 3.10+ stdlib (zero pip dependencies), MIT clean-room, GitHub Camo CSP-safe:
- `--mode cover`        : <10 KB dual-theme Hero Cover Banner SVG (`editorial-glass`, `blueprint-grid`, `minimal-mono`, `signal-wave`).
- `--mode lockup`       : Frameless transparent horizontal wordmark (`fill="none"`, Biome-style).
- `--mode install-pill` : Animated pure-CSS terminal install pill (`462x62`) with mandatory `prefers-reduced-motion: reduce`.
- `--mode sponsor-card` : Uniform `270x94` dual-theme sponsor card SVG (plus `--placeholder` dashed CTA variant).
- `--html-to-png <html` : Editorial 2x Retina PNG snapshot via local headless Chrome/Chromium/Edge.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import make_icon  # noqa: E402

MODES = ("cover", "lockup", "install-pill", "sponsor-card")
COVER_STYLES = ("editorial-glass", "blueprint-grid", "minimal-mono", "signal-wave")
THEMES = ("light", "dark", "both")
LANGS = ("en", "zh")

FONT_STACK_EN = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
FONT_STACK_ZH = "'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
FONT_STACK_MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def _font_family(lang: str) -> str:
    return FONT_STACK_ZH if lang == "zh" else FONT_STACK_EN


def _visual_units(text: str) -> float:
    total = 0.0
    for ch in text:
        code = ord(ch)
        if code > 0x2E7F:
            total += 2.0
        elif ch in "MW@#%&":
            total += 1.25
        elif ch in "ilI1.,!|:;'` ":
            total += 0.58
        else:
            total += 1.0
    return total


def _truncate_units(text: str, max_units: float) -> str:
    if _visual_units(text) <= max_units:
        return text
    out: list[str] = []
    acc = 0.0
    budget = max(1.0, max_units - 1.5)
    for ch in text:
        w = _visual_units(ch)
        if acc + w > budget:
            break
        out.append(ch)
        acc += w
    return "".join(out).rstrip() + "…"


def _wrap_two_lines(text: str, max_units: float) -> list[str]:
    clean = " ".join(text.strip().split())
    if not clean:
        return []
    if _visual_units(clean) <= max_units:
        return [clean]

    # Prefer splitting on spaces for Latin text; fall back to unit slicing for CJK/no-space strings
    if " " in clean:
        words = clean.split(" ")
        line1_parts: list[str] = []
        idx = 0
        while idx < len(words):
            cand = " ".join(line1_parts + [words[idx]])
            if line1_parts and _visual_units(cand) > max_units:
                break
            line1_parts.append(words[idx])
            idx += 1
        line1 = _truncate_units(" ".join(line1_parts), max_units)
        rest = " ".join(words[idx:])
        line2 = _truncate_units(rest, max_units) if rest else ""
        return [line1, line2] if line2 else [line1]

    line1_chars: list[str] = []
    acc = 0.0
    split_at = 0
    for i, ch in enumerate(clean):
        w = _visual_units(ch)
        if acc + w > max_units:
            break
        line1_chars.append(ch)
        acc += w
        split_at = i + 1
    line1 = "".join(line1_chars)
    rest = clean[split_at:]
    line2 = _truncate_units(rest, max_units) if rest else ""
    return [line1, line2] if line2 else [line1]


def _esc(val: str) -> str:
    return saxutils.escape(val)


def _esc_attr(val: str) -> str:
    return saxutils.escape(val, {'"': "&quot;"})


def _cover_palette(palette: str, theme: str, style: str) -> dict[str, str]:
    p = make_icon._palette_tokens(palette, theme)
    is_dark = theme == "dark"
    if style == "minimal-mono":
        return {
            "bg0": "#0D1117" if is_dark else "#FFFFFF",
            "bg1": "#111827" if is_dark else "#F8FAFC",
            "border": "#27272A" if is_dark else "#E2E8F0",
            "title": "#F8FAFC" if is_dark else "#0F172A",
            "sub": "#94A3B8" if is_dark else "#475569",
            "accent0": p["accent0"],
            "accent1": p["accent1"],
            "sec0": p["secondary0"],
            "pillBg": "#161B22" if is_dark else "#F1F5F9",
            "pillBorder": "#30363D" if is_dark else "#CBD5E1",
            "pillText": "#E2E8F0" if is_dark else "#334155",
            "grid": "#FFFFFF" if is_dark else "#0F172A",
            "glass": "#F8FAFC" if is_dark else "#0F172A",
        }
    return {
        "bg0": p["bg0"] if is_dark else "#FFFFFF",
        "bg1": p["bg2"] if is_dark else p["bg1"],
        "border": p["rim0"] if is_dark else p["cardStroke"],
        "title": "#F8FAFC" if is_dark else "#0F172A",
        "sub": "#94A3B8" if is_dark else "#475569",
        "accent0": p["accent0"],
        "accent1": p["accent1"],
        "sec0": p["secondary0"],
        "pillBg": p["card0"] if is_dark else p["bg1"],
        "pillBorder": p["rim0"] if is_dark else p["rim0"],
        "pillText": p["soft"] if is_dark else p["accent1"],
        "grid": "#FFFFFF" if is_dark else "#0F172A",
        "glass": p["accent0"],
    }


def render_cover_svg(
    *,
    title: str,
    subtitle: str = "",
    pills: list[str] | None = None,
    style: str = "editorial-glass",
    theme: str = "dark",
    palette: str = "cyan",
    preset: str | None = None,
    icon_mode: str | None = None,
    width: int = 1200,
    height: int = 300,
    lang: str = "en",
    text: str = "RC",
    id_prefix: str = "",
) -> str:
    """Render a <10 KB pure static Hero Cover Banner SVG in one of 4 clean-room styles."""
    if style not in COVER_STYLES:
        raise ValueError(f"style must be one of {COVER_STYLES}, got {style!r}")
    if theme not in ("light", "dark"):
        raise ValueError(f"theme must be 'light' or 'dark', got {theme!r}")
    if palette not in make_icon.PALETTES:
        raise ValueError(f"palette must be one of {tuple(make_icon.PALETTES)}, got {palette!r}")
    if lang not in LANGS:
        raise ValueError(f"lang must be one of {LANGS}, got {lang!r}")

    use_preset = preset if (preset and preset != "none") else None
    if use_preset and use_preset not in make_icon.PRESETS:
        raise ValueError(f"preset must be one of {make_icon.PRESETS} or 'none', got {preset!r}")

    eff_icon_mode = icon_mode or ("mono-geek" if style == "minimal-mono" else "brand-mark")
    if eff_icon_mode not in ("brand-mark", "mono-geek"):
        raise ValueError(f"icon_mode must be 'brand-mark' or 'mono-geek', got {eff_icon_mode!r}")

    w = max(640, int(width))
    h = max(220, int(height))
    rx = 24
    pfx = id_prefix or f"cv_{theme[0]}_"
    c = _cover_palette(palette, theme, style)
    font = _font_family(lang)
    is_dark = theme == "dark"

    defs_lines = [
        f'    <clipPath id="{pfx}clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>',
        f'    <linearGradient id="{pfx}bg" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'      <stop offset="0%" stop-color="{c["bg0"]}"/>',
        f'      <stop offset="100%" stop-color="{c["bg1"]}"/>',
        "    </linearGradient>",
        f'    <linearGradient id="{pfx}acc" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{c["accent0"]}"/>',
        f'      <stop offset="100%" stop-color="{c["sec0"]}"/>',
        "    </linearGradient>",
    ]

    art_lines: list[str] = []
    if style == "editorial-glass":
        # Open-UI inspired ultra-clean layered diagonal glass planes on the right
        rx0 = int(w * 0.62)
        rx1 = int(w * 0.75)
        rx2 = int(w * 0.87)
        op1 = "0.14" if is_dark else "0.10"
        op2 = "0.22" if is_dark else "0.15"
        op3 = "0.10" if is_dark else "0.08"
        stroke_op = "0.28" if is_dark else "0.22"
        art_lines.extend(
            [
                f'    <polygon points="{rx0},0 {w},0 {w},{h} {rx0 - 96},{h}" fill="url(#{pfx}acc)" fill-opacity="{op1}"/>',
                f'    <polygon points="{rx1},0 {w},0 {w},{h} {rx1 - 80},{h}" fill="{c["accent0"]}" fill-opacity="{op2}"/>',
                f'    <polygon points="{rx2},0 {w},0 {w},{h} {rx2 - 64},{h}" fill="{c["sec0"]}" fill-opacity="{op3}"/>',
                f'    <line x1="{rx0}" y1="0" x2="{rx0 - 96}" y2="{h}" stroke="{c["accent0"]}" stroke-opacity="{stroke_op}" stroke-width="1.5"/>',
                f'    <line x1="{rx1}" y1="0" x2="{rx1 - 80}" y2="{h}" stroke="{c["sec0"]}" stroke-opacity="{stroke_op}" stroke-width="1.2"/>',
                f'    <rect x="{w - 220}" y="{int(h * 0.18)}" width="164" height="104" rx="16" fill="{c["bg0"]}" fill-opacity="0.34" stroke="{c["accent0"]}" stroke-opacity="0.32" stroke-width="1.2"/>',
                f'    <rect x="{w - 196}" y="{int(h * 0.18) + 24}" width="84" height="10" rx="5" fill="{c["accent0"]}" fill-opacity="0.72"/>',
                f'    <rect x="{w - 196}" y="{int(h * 0.18) + 46}" width="116" height="8" rx="4" fill="{c["title"]}" fill-opacity="0.22"/>',
                f'    <rect x="{w - 196}" y="{int(h * 0.18) + 64}" width="92" height="8" rx="4" fill="{c["sec0"]}" fill-opacity="0.45"/>',
            ]
        )
    elif style == "blueprint-grid":
        grid_op = "0.09" if is_dark else "0.07"
        defs_lines.extend(
            [
                f'    <pattern id="{pfx}grid" width="28" height="28" patternUnits="userSpaceOnUse">',
                f'      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{c["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>',
                "    </pattern>",
            ]
        )
        bx = int(w * 0.72)
        art_lines.extend(
            [
                f'    <rect width="{w}" height="{h}" fill="url(#{pfx}grid)"/>',
                f'    <rect x="0" y="0" width="6" height="{h}" fill="url(#{pfx}acc)"/>',
                f'    <g stroke="{c["accent0"]}" stroke-opacity="0.45" stroke-width="1.5">',
                f'      <path d="M{w - 44} 24 H{w - 24} M{w - 34} 14 V34"/>',
                f'      <path d="M{w - 44} {h - 24} H{w - 24} M{w - 34} {h - 34} V{h - 14}"/>',
                "    </g>",
                f'    <polygon points="{bx},{int(h * 0.18)} {w - 72},{int(h * 0.36)} {bx},{int(h * 0.54)} {bx - 76},{int(h * 0.36)}" fill="{c["accent0"]}" fill-opacity="0.16" stroke="{c["accent0"]}" stroke-opacity="0.48" stroke-width="1.5"/>',
                f'    <polygon points="{bx},{int(h * 0.42)} {w - 72},{int(h * 0.60)} {bx},{int(h * 0.78)} {bx - 76},{int(h * 0.60)}" fill="{c["sec0"]}" fill-opacity="0.14" stroke="{c["sec0"]}" stroke-opacity="0.42" stroke-width="1.5"/>',
                f'    <line x1="{bx}" y1="{int(h * 0.10)}" x2="{bx}" y2="{int(h * 0.88)}" stroke="{c["accent0"]}" stroke-opacity="0.30" stroke-dasharray="4 4"/>',
            ]
        )
    elif style == "minimal-mono":
        dot_op = "0.14" if is_dark else "0.12"
        defs_lines.extend(
            [
                f'    <pattern id="{pfx}dots" width="24" height="24" patternUnits="userSpaceOnUse">',
                f'      <circle cx="2" cy="2" r="1.2" fill="{c["grid"]}" fill-opacity="{dot_op}"/>',
                "    </pattern>",
            ]
        )
        art_lines.extend(
            [
                f'    <rect x="{int(w * 0.68)}" y="0" width="{w - int(w * 0.68)}" height="{h}" fill="url(#{pfx}dots)"/>',
                f'    <line x1="{int(w * 0.68)}" y1="28" x2="{int(w * 0.68)}" y2="{h - 28}" stroke="{c["border"]}" stroke-width="1"/>',
                f'    <rect x="64" y="44" width="38" height="4" rx="2" fill="{c["accent0"]}"/>',
            ]
        )
    elif style == "signal-wave":
        wx0 = int(w * 0.48)
        wm = int(w * 0.74)
        art_lines.extend(
            [
                f'    <rect x="0" y="0" width="{w}" height="5" fill="url(#{pfx}acc)"/>',
                f'    <path d="M {wx0} {h + 10} C {wx0 + 120} {int(h * 0.15)}, {wm - 60} {int(h * 0.85)}, {w + 20} {int(h * 0.12)} L {w + 20} {h + 10} Z" fill="url(#{pfx}acc)" fill-opacity="0.14"/>',
                f'    <path d="M {wx0 + 40} {h + 10} C {wx0 + 160} {int(h * 0.34)}, {wm} {int(h * 0.92)}, {w + 20} {int(h * 0.34)}" fill="none" stroke="{c["accent0"]}" stroke-opacity="0.72" stroke-width="3"/>',
                f'    <path d="M {wx0 + 80} {h + 10} C {wx0 + 190} {int(h * 0.50)}, {wm + 30} {int(h * 0.96)}, {w + 20} {int(h * 0.54)}" fill="none" stroke="{c["sec0"]}" stroke-opacity="0.58" stroke-width="2.4"/>',
                f'    <path d="M {wx0} {int(h * 0.88)} C {wx0 + 110} {int(h * 0.22)}, {wm - 70} {int(h * 0.78)}, {w + 20} {int(h * 0.16)}" fill="none" stroke="{c["accent0"]}" stroke-opacity="0.34" stroke-width="1.6"/>',
                f'    <circle cx="{wm + 90}" cy="{int(h * 0.42)}" r="5" fill="{c["accent0"]}"/>',
                f'    <circle cx="{wm + 150}" cy="{int(h * 0.52)}" r="4" fill="{c["sec0"]}"/>',
            ]
        )

    # Optional frameless Brand Mark placement
    left_x = 64
    emblem_el = ""
    if use_preset:
        mark_xml = make_icon.render_brand_mark_group(
            use_preset, palette, surface=theme, icon_mode=eff_icon_mode, text=text
        )
        if style == "minimal-mono":
            # In minimal-mono, showcase the crisp frameless mark inside the right showcase column
            em_size = min(132, int(h * 0.46))
            em_scale = em_size / 128.0
            em_x = int(w * 0.84 - em_size / 2)
            em_y = int((h - em_size) / 2)
            emblem_el = f'  <g transform="translate({em_x}, {em_y}) scale({em_scale:.4f})">\n{mark_xml}\n  </g>'
        else:
            em_size = 76 if h >= 280 else 64
            em_scale = em_size / 128.0
            em_y = int(h * 0.24)
            emblem_el = f'  <g transform="translate({left_x}, {em_y}) scale({em_scale:.4f})">\n{mark_xml}\n  </g>'
            left_x += em_size + 26

    # Responsive typography layout calibrated for both EN and ZH (never clips into right art)
    max_text_px = int(w * 0.65) - left_x
    title_units = max(1.0, _visual_units(title))
    title_font = 52 if h >= 300 else 44
    while title_font > 28 and title_units * (title_font * 0.56) > max_text_px:
        title_font -= 2
    safe_title = _truncate_units(title, max_text_px / max(10.0, title_font * 0.54))

    sub_font = 20 if h >= 280 else 18
    safe_sub = _truncate_units(subtitle.strip(), max_text_px / (sub_font * 0.54)) if subtitle.strip() else ""

    tag_list = [p.strip() for p in (pills or []) if p.strip()][:3]
    has_pills = bool(tag_list)
    has_sub = bool(safe_sub)

    if has_sub and has_pills:
        title_y = int(h * 0.40)
        sub_y = title_y + int(title_font * 0.72) + 8
        pill_y = sub_y + 26
    elif has_sub:
        title_y = int(h * 0.48)
        sub_y = title_y + int(title_font * 0.78) + 8
        pill_y = 0
    elif has_pills:
        title_y = int(h * 0.46)
        sub_y = 0
        pill_y = title_y + 28
    else:
        title_y = int(h * 0.56)
        sub_y = 0
        pill_y = 0

    pill_els: list[str] = []
    if has_pills:
        px = left_x
        pill_h = 30
        pill_font = 13
        pill_stroke_op = "0.55" if is_dark else "0.65"
        for tag in tag_list:
            tw = max(74, int(_visual_units(tag) * 7.8) + 28)
            if px + tw > int(w * 0.68):
                break
            pill_els.append(
                f'  <rect x="{px}" y="{pill_y}" width="{tw}" height="{pill_h}" rx="{pill_h // 2}" '
                f'fill="{c["pillBg"]}" stroke="{c["pillBorder"]}" stroke-opacity="{pill_stroke_op}" stroke-width="1.2"/>\n'
                f'  <text x="{px + tw // 2}" y="{pill_y + 20}" text-anchor="middle" font-family="{font}" '
                f'font-size="{pill_font}" font-weight="600" fill="{c["pillText"]}">{_esc(tag)}</text>'
            )
            px += tw + 10

    border_op = "0.35" if (is_dark and style != "minimal-mono") else "0.95"
    sub_xml = (
        f'\n  <text x="{left_x}" y="{sub_y}" font-family="{font}" font-size="{sub_font}" '
        f'font-weight="400" fill="{c["sub"]}">{_esc(safe_sub)}</text>'
        if has_sub
        else ""
    )
    pills_xml = ("\n" + "\n".join(pill_els)) if pill_els else ""
    emblem_block = f"\n{emblem_el}" if emblem_el else ""

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{_esc_attr(title)}">\n'
        f"  <title>{_esc(title)}</title>\n"
        "  <defs>\n"
        f"{chr(10).join(defs_lines)}\n"
        "  </defs>\n"
        f'  <g clip-path="url(#{pfx}clip)">\n'
        f'    <rect width="{w}" height="{h}" fill="url(#{pfx}bg)"/>\n'
        f"{chr(10).join(art_lines)}\n"
        "  </g>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx - 0.75}" '
        f'fill="none" stroke="{c["border"]}" stroke-opacity="{border_op}" stroke-width="1.5"/>'
        f"{emblem_block}\n"
        f'  <text x="{left_x}" y="{title_y}" font-family="{font}" font-size="{title_font}" '
        f'font-weight="800" letter-spacing="-1.2" fill="{c["title"]}">{_esc(safe_title)}</text>'
        f"{sub_xml}{pills_xml}\n"
        "</svg>\n"
    )


def render_lockup_banner_svg(
    *,
    title: str,
    subtitle: str = "",
    theme: str = "dark",
    palette: str = "cyan",
    preset: str = "readme",
    icon_mode: str = "brand-mark",
    width: int = 1200,
    height: int = 300,
    lang: str = "en",
    text: str = "RC",
) -> str:
    """Render a Biome-style frameless transparent horizontal wordmark (`fill="none"`, zero background box)."""
    if theme not in ("light", "dark"):
        raise ValueError(f"theme must be 'light' or 'dark', got {theme!r}")
    if preset not in make_icon.PRESETS:
        raise ValueError(f"preset must be one of {make_icon.PRESETS}, got {preset!r}")
    if icon_mode not in ("brand-mark", "mono-geek"):
        raise ValueError(f"icon_mode must be 'brand-mark' or 'mono-geek', got {icon_mode!r}")

    w = max(560, int(width))
    h = max(160, int(height))
    font = _font_family(lang)
    title_fg = "#F8FAFC" if theme == "dark" else "#0F172A"
    sub_fg = "#94A3B8" if theme == "dark" else "#475569"

    mark_size = min(148, int(h * 0.56))
    mark_scale = mark_size / 128.0
    gap = int(mark_size * 0.28)

    title_font = min(84, int(h * 0.30))
    title_units = max(1.0, _visual_units(title))
    max_title_w = w - mark_size - gap - 96
    while title_font > 32 and title_units * (title_font * 0.58) > max_title_w:
        title_font -= 2

    sub_font = max(18, min(28, int(title_font * 0.34)))
    est_title_w = title_units * (title_font * 0.56)
    est_sub_w = (_visual_units(subtitle) * (sub_font * 0.54)) if subtitle.strip() else 0.0
    group_w = min(w - 64, int(mark_size + gap + max(est_title_w, est_sub_w)))
    start_x = max(32, (w - group_w) // 2)

    mark_y = int((h - mark_size) / 2)
    text_x = start_x + mark_size + gap
    if subtitle.strip():
        title_y = int(h * 0.49)
        sub_y = title_y + int(sub_font * 1.65)
        safe_sub = _truncate_units(subtitle.strip(), (w - text_x - 32) / (sub_font * 0.54))
        sub_xml = (
            f'\n  <text x="{text_x}" y="{sub_y}" font-family="{font}" '
            f'font-size="{sub_font}" font-weight="500" fill="{sub_fg}">{_esc(safe_sub)}</text>'
        )
    else:
        title_y = int(h * 0.50 + title_font * 0.34)
        sub_xml = ""

    mark_xml = make_icon.render_brand_mark_group(
        preset, palette, surface=theme, icon_mode=icon_mode, text=text
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'fill="none" role="img" aria-label="{_esc_attr(title)}">\n'
        f"  <title>{_esc(title)}</title>\n"
        f'  <g transform="translate({start_x}, {mark_y}) scale({mark_scale:.4f})">\n'
        f"{mark_xml}\n"
        "  </g>\n"
        f'  <text x="{text_x}" y="{title_y}" font-family="{font}" font-size="{title_font}" '
        f'font-weight="800" letter-spacing="-1.6" fill="{title_fg}">{_esc(title)}</text>{sub_xml}\n'
        "</svg>\n"
    )


def render_install_pill_svg(
    *,
    command: str = "pip install readme-craft",
    prompt: str = "$",
    theme: str = "dark",
    palette: str = "cyan",
    width: int | None = None,
    height: int = 62,
    id_prefix: str = "",
) -> str:
    """Render a Game-Anything-style animated pure-CSS terminal install pill (`462x62`) with reduced-motion fallback."""
    if theme not in ("light", "dark"):
        raise ValueError(f"theme must be 'light' or 'dark', got {theme!r}")
    if palette not in make_icon.PALETTES:
        raise ValueError(f"palette must be one of {tuple(make_icon.PALETTES)}, got {palette!r}")

    p = make_icon._palette_tokens(palette, theme)
    is_dark = theme == "dark"
    clean_cmd = command.strip() or "pip install my-tool"
    clean_prompt = prompt.strip() or "$"
    pfx = id_prefix or f"ip_{theme[0]}_"

    char_w = 9.05  # monospace 15px glyph advance
    prompt_x = 84
    prompt_w = int(len(clean_prompt) * char_w) + 12
    cmd_x = prompt_x + prompt_w
    cmd_w = max(48, int(round(len(clean_cmd) * char_w)) + 4)

    min_w = cmd_x + cmd_w + 38
    w = max(462, min_w) if width is None else max(280, int(width))
    h = max(48, int(height))
    cy = h // 2
    text_y = cy + 5
    steps = max(4, len(clean_cmd))

    bg = "#0D1117" if is_dark else "#FFFFFF"
    header_tint = "#161B22" if is_dark else "#F6F8FA"
    border = "#30363D" if is_dark else "#D0D7DE"
    prompt_col = p["accent0"]
    cmd_col = "#E6EDF3" if is_dark else "#1F2328"
    cursor_col = p["secondary0"] if is_dark else p["accent0"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{_esc_attr(clean_prompt + ' ' + clean_cmd)}">
  <title>{_esc(clean_prompt + ' ' + clean_cmd)}</title>
  <style>
    .{pfx}reveal {{
      transform-box: fill-box;
      transform-origin: left center;
      animation: {pfx}type 4.4s steps({steps}, end) infinite;
    }}
    .{pfx}cursor {{
      animation: {pfx}move 4.4s steps({steps}, end) infinite, {pfx}blink 0.9s step-end infinite;
    }}
    @keyframes {pfx}type {{
      0%, 36% {{ transform: scaleX(1); }}
      40%, 44% {{ transform: scaleX(0); }}
      82%, 100% {{ transform: scaleX(1); }}
    }}
    @keyframes {pfx}move {{
      0%, 36% {{ transform: translateX({cmd_w}px); }}
      40%, 44% {{ transform: translateX(0px); }}
      82%, 100% {{ transform: translateX({cmd_w}px); }}
    }}
    @keyframes {pfx}blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .{pfx}reveal {{
        animation: none;
        transform: scaleX(1);
      }}
      .{pfx}cursor {{
        animation: none;
        transform: translateX({cmd_w}px);
        opacity: 0.85;
      }}
    }}
  </style>
  <defs>
    <clipPath id="{pfx}clip">
      <rect class="{pfx}reveal" x="{cmd_x}" y="0" width="{cmd_w}" height="{h}"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.5"/>
  <rect x="2" y="2" width="66" height="{h - 4}" rx="10" fill="{header_tint}"/>
  <line x1="68" y1="10" x2="68" y2="{h - 10}" stroke="{border}" stroke-width="1"/>
  <circle cx="22" cy="{cy}" r="4.5" fill="#FF5F56"/>
  <circle cx="36" cy="{cy}" r="4.5" fill="#FFBD2E"/>
  <circle cx="50" cy="{cy}" r="4.5" fill="#27C93F"/>
  <text x="{prompt_x}" y="{text_y}" font-family="{FONT_STACK_MONO}" font-size="15" font-weight="700" fill="{prompt_col}">{_esc(clean_prompt)}</text>
  <g clip-path="url(#{pfx}clip)">
    <text x="{cmd_x}" y="{text_y}" font-family="{FONT_STACK_MONO}" font-size="15" font-weight="500" fill="{cmd_col}">{_esc(clean_cmd)}</text>
  </g>
  <rect class="{pfx}cursor" x="{cmd_x + 2}" y="{cy - 9}" width="8" height="18" rx="1.5" fill="{cursor_col}"/>
</svg>
"""


def render_sponsor_card_svg(
    *,
    title: str = "",
    subtitle: str = "",
    pill: str = "",
    theme: str = "dark",
    palette: str = "cyan",
    preset: str | None = None,
    monogram: str = "",
    placeholder: bool = False,
    width: int = 270,
    height: int = 94,
    lang: str = "en",
    id_prefix: str = "",
) -> str:
    """Render a uniform 270x94 dual-theme Sponsor Card SVG (Kettu + Alma placeholder style)."""
    if theme not in ("light", "dark"):
        raise ValueError(f"theme must be 'light' or 'dark', got {theme!r}")
    if palette not in make_icon.PALETTES:
        raise ValueError(f"palette must be one of {tuple(make_icon.PALETTES)}, got {palette!r}")

    p = make_icon._palette_tokens(palette, theme)
    is_dark = theme == "dark"
    w = max(220, int(width))
    h = max(80, int(height))
    font = _font_family(lang)

    if placeholder:
        eff_title = title.strip() or ("您的品牌 Logo" if lang == "zh" else "Your logo here")
        eff_sub = subtitle.strip() or ("成为赞助商 →" if lang == "zh" else "Become a sponsor →")
        bg = "#161B22" if is_dark else "#F8FAFC"
        border = "#30363D" if is_dark else "#CBD5E1"
        title_fg = "#E6EDF3" if is_dark else "#0F172A"
        sub_fg = p["accent0"]
        slot_bg = "#0D1117" if is_dark else "#FFFFFF"
        slot_stroke = "#475569" if is_dark else "#94A3B8"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{_esc_attr(eff_title)}">\n'
            f"  <title>{_esc(eff_title)}</title>\n"
            f'  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{bg}" fill-opacity="0.65" '
            f'stroke="{border}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
            f'  <rect x="16" y="{(h - 44) // 2}" width="44" height="44" rx="10" fill="{slot_bg}" '
            f'stroke="{slot_stroke}" stroke-width="1.4" stroke-dasharray="4 3"/>\n'
            f'  <path d="M38 {h // 2 - 7} V{h // 2 + 7} M31 {h // 2} H45" stroke="{slot_stroke}" stroke-width="2.2" stroke-linecap="round"/>\n'
            f'  <text x="74" y="{h // 2 - 4}" font-family="{font}" font-size="14" font-weight="700" fill="{title_fg}">{_esc(_truncate_units(eff_title, 20))}</text>\n'
            f'  <text x="74" y="{h // 2 + 16}" font-family="{font}" font-size="12" font-weight="600" fill="{sub_fg}">{_esc(_truncate_units(eff_sub, 22))}</text>\n'
            "</svg>\n"
        )

    eff_title = title.strip() or "Sponsor"
    eff_sub = subtitle.strip() or "Supporting open-source craft"
    bg = "#161B22" if is_dark else "#FFFFFF"
    border = "#30363D" if is_dark else "#D0D7DE"
    badge_bg = p["bg0"] if is_dark else p["bg1"]
    badge_stroke = p["rim0"]
    title_fg = "#F0F6FC" if is_dark else "#0F172A"
    sub_fg = "#8B949E" if is_dark else "#57606A"
    chev_fg = "#6E7681" if is_dark else "#8C959F"

    badge_y = (h - 44) // 2
    use_preset = preset if (preset and preset != "none") else None
    if use_preset:
        if use_preset not in make_icon.PRESETS:
            raise ValueError(f"preset must be one of {make_icon.PRESETS} or 'none', got {preset!r}")
        mark_xml = make_icon.render_brand_mark_group(
            use_preset, palette, surface=theme, icon_mode="brand-mark", text=(monogram or eff_title[:2]).upper()
        )
        left_badge = (
            f'  <rect x="14" y="{badge_y}" width="44" height="44" rx="10" fill="{badge_bg}" stroke="{badge_stroke}" stroke-opacity="0.45" stroke-width="1"/>\n'
            f'  <g transform="translate(21, {badge_y + 7}) scale(0.2344)">\n{mark_xml}\n  </g>'
        )
    else:
        initials = (monogram.strip() or "".join(part[0] for part in eff_title.split()[:2]) or eff_title[:2])[:2].upper()
        left_badge = (
            f'  <rect x="14" y="{badge_y}" width="44" height="44" rx="10" fill="{badge_bg}" stroke="{badge_stroke}" stroke-opacity="0.55" stroke-width="1"/>\n'
            f'  <text x="36" y="{badge_y + 28}" text-anchor="middle" font-family="{font}" font-size="16" font-weight="800" fill="{p["accent0"]}">{_esc(initials)}</text>'
        )

    pill_clean = pill.strip()
    title_budget = 16 if pill_clean else 22
    safe_title = _truncate_units(eff_title, title_budget)
    title_w_est = int(_visual_units(safe_title) * 8.2)
    pill_xml = ""
    if pill_clean:
        pw = max(36, int(_visual_units(pill_clean) * 6.0) + 14)
        px = min(w - 26 - pw, 70 + title_w_est + 8)
        if px > 70 + 24:
            pill_bg = p["bg0"] if is_dark else p["bg1"]
            pill_fg = p["soft"] if is_dark else p["accent1"]
            pill_xml = (
                f'\n  <rect x="{px}" y="19" width="{pw}" height="18" rx="9" fill="{pill_bg}" stroke="{p["rim0"]}" stroke-opacity="0.5" stroke-width="1"/>\n'
                f'  <text x="{px + pw // 2}" y="31.5" text-anchor="middle" font-family="{font}" font-size="10" font-weight="600" fill="{pill_fg}">{_esc(pill_clean)}</text>'
            )

    sub_lines = _wrap_two_lines(eff_sub, max_units=25)
    sub_els: list[str] = []
    for idx, line in enumerate(sub_lines[:2]):
        sy = 54 + idx * 16
        sub_els.append(
            f'  <text x="70" y="{sy}" font-family="{font}" font-size="11.5" font-weight="400" fill="{sub_fg}">{_esc(line)}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{_esc_attr(eff_title)}">\n'
        f"  <title>{_esc(eff_title)}</title>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" fill="{bg}" stroke="{border}" stroke-width="1.5"/>\n'
        f"{left_badge}\n"
        f'  <text x="70" y="33" font-family="{font}" font-size="14.5" font-weight="700" fill="{title_fg}">{_esc(safe_title)}</text>'
        f"{pill_xml}\n"
        f"{chr(10).join(sub_els)}\n"
        f'  <path d="M{w - 19} {h // 2 - 5} L{w - 14} {h // 2} L{w - 19} {h // 2 + 5}" fill="none" stroke="{chev_fg}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>\n'
        "</svg>\n"
    )


def render_picture_snippet(
    light_path: str,
    dark_path: str,
    alt: str,
    *,
    width: int | None = None,
    href: str | None = None,
) -> str:
    w_attr = f' width="{int(width)}"' if width else ""
    body = (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{_esc_attr(dark_path)}" />\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{_esc_attr(light_path)}" />\n'
        f'  <img src="{_esc_attr(light_path)}" alt="{_esc_attr(alt)}"{w_attr} />\n'
        "</picture>"
    )
    if href:
        return f'<a href="{_esc_attr(href)}">\n{body}\n</a>'
    return body


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate <10 KB dual-theme Hero Cover Banners, frameless Lockup Wordmarks, "
            "animated CSS Install Pills, uniform 270x94 Sponsor Cards, or 2x Retina HTML-to-PNG snapshots."
        )
    )
    parser.add_argument("--mode", choices=MODES, default="cover", help="Banner asset mode (default: cover).")
    parser.add_argument("--style", choices=COVER_STYLES, default="editorial-glass", help="Visual style for --mode cover.")
    parser.add_argument("--theme", choices=THEMES, default="both", help="Output theme: light, dark, or both (default: both).")
    parser.add_argument("--palette", choices=tuple(make_icon.PALETTES), default="cyan", help="Paired Light/Dark color palette.")
    parser.add_argument(
        "--preset",
        choices=("none", *make_icon.PRESETS),
        default="none",
        help="Optional frameless Brand Mark preset from make_icon.py (default: none for cover/sponsor, readme for lockup).",
    )
    parser.add_argument("--icon-mode", choices=("brand-mark", "mono-geek"), help="Override embedded Brand Mark style.")
    parser.add_argument("--title", default=None, help="Primary title / sponsor name.")
    parser.add_argument("--subtitle", default="", help="Secondary tagline / sponsor description.")
    parser.add_argument("--pills", default="", help="Comma-separated pills (max 3 for cover; first used for sponsor-card).")
    parser.add_argument("--pill", default="", help="Single pill badge for --mode sponsor-card.")
    parser.add_argument("--command", default="pip install my-tool", help="Terminal command for --mode install-pill.")
    parser.add_argument("--prompt", default="$", help="Shell prompt symbol for --mode install-pill (default: $).")
    parser.add_argument("--monogram", default="", help="1-2 character fallback badge for --mode sponsor-card or monogram preset.")
    parser.add_argument("--placeholder", action="store_true", help="Emit Alma-style dashed-border sponsor CTA placeholder card.")
    parser.add_argument("--lang", choices=LANGS, default="en", help="Typography language stack & width calibration (en|zh).")
    parser.add_argument("--width", type=int, help="Override SVG/snapshot width in px.")
    parser.add_argument("--height", type=int, help="Override SVG/snapshot height in px.")
    parser.add_argument("--href", help="Optional target URL to wrap printed <picture> snippet in <a href>.")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/banner"), help="Output path (or stem when --theme both).")

    # Editorial 2x HTML-to-PNG snapshot mode
    parser.add_argument("--html-to-png", type=Path, help="Rasterize a local HTML file to a crisp 2x Retina PNG via headless Chrome/Edge.")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor for --html-to-png (default: 2).")

    parser.add_argument("--dry-run", action="store_true", help="Preview outputs without writing files.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON summary.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    # 1. Optional Editorial 2x HTML-to-PNG snapshot mode
    if args.html_to_png:
        out_png = args.out
        if out_png.suffix.lower() != ".png":
            out_png = out_png.with_suffix(".png")
        snap_w = args.width or 1280
        snap_h = args.height or 720
        if args.dry_run:
            report: dict[str, Any] = {
                "dryRun": True,
                "mode": "html-to-png",
                "input": args.html_to_png.as_posix(),
                "output": out_png.as_posix(),
                "width": snap_w,
                "height": snap_h,
                "scale": args.scale,
            }
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                print(f"[DRY-RUN] HTML -> PNG: {args.html_to_png.as_posix()} -> {out_png.as_posix()} ({snap_w}x{snap_h} @{args.scale}x)")
            return 0

        res = make_icon.rasterize_html_to_png(
            args.html_to_png, out_png, width=snap_w, height=snap_h, scale=args.scale
        )
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        elif res.get("ok"):
            print(
                f"Snapshot PNG: {out_png.as_posix()} ({res['width']}x{res['height']}, "
                f"{res['sizeKB']} KB via {res['tool']})"
            )
        else:
            print(f"Error: {res.get('error')}", file=sys.stderr)
            if res.get("hint"):
                print(f"Hint: {res['hint']}", file=sys.stderr)
        return 0 if res.get("ok") else 1

    # 2. Vector SVG Banner Modes
    pills_list = [x.strip() for x in args.pills.split(",") if x.strip()]
    sponsor_pill = args.pill.strip() or (pills_list[0] if pills_list else "")
    preset_arg = None if args.preset == "none" else args.preset
    eff_title = (
        args.title
        if args.title is not None
        else ("" if (args.mode == "sponsor-card" and args.placeholder) else "My Project")
    )

    def _render_one(theme_name: str) -> str:
        if args.mode == "cover":
            return render_cover_svg(
                title=eff_title,
                subtitle=args.subtitle,
                pills=pills_list,
                style=args.style,
                theme=theme_name,
                palette=args.palette,
                preset=preset_arg,
                icon_mode=args.icon_mode,
                width=args.width or 1200,
                height=args.height or 300,
                lang=args.lang,
                text=args.monogram or "RC",
            )
        if args.mode == "lockup":
            return render_lockup_banner_svg(
                title=eff_title,
                subtitle=args.subtitle,
                theme=theme_name,
                palette=args.palette,
                preset=preset_arg or "readme",
                icon_mode=args.icon_mode or "brand-mark",
                width=args.width or 1200,
                height=args.height or 300,
                lang=args.lang,
                text=args.monogram or "RC",
            )
        if args.mode == "install-pill":
            return render_install_pill_svg(
                command=args.command,
                prompt=args.prompt,
                theme=theme_name,
                palette=args.palette,
                width=args.width,
                height=args.height or 62,
            )
        if args.mode == "sponsor-card":
            return render_sponsor_card_svg(
                title=eff_title,
                subtitle=args.subtitle,
                pill=sponsor_pill,
                theme=theme_name,
                palette=args.palette,
                preset=preset_arg,
                monogram=args.monogram,
                placeholder=args.placeholder,
                width=args.width or 270,
                height=args.height or 94,
                lang=args.lang,
            )
        raise ValueError(f"Unsupported mode: {args.mode!r}")

    if args.mode == "install-pill":
        alt_text = f"{args.prompt} {args.command}"
    elif args.mode == "sponsor-card" and args.placeholder and not eff_title:
        alt_text = "您的品牌 Logo" if args.lang == "zh" else "Your logo here"
    else:
        alt_text = eff_title or "Sponsor"

    def _svg_width(svg_text: str) -> int | None:
        m = re.search(r'\bwidth="(\d+)"', svg_text)
        return int(m.group(1)) if m else None

    img_width: int | None = None
    written: list[dict[str, Any]] = []
    if args.theme == "both":
        stem = args.out.as_posix().removesuffix(".svg")
        light_p = Path(f"{stem}-light.svg")
        dark_p = Path(f"{stem}-dark.svg")
        light_svg = _render_one("light")
        dark_svg = _render_one("dark")
        if args.mode in ("sponsor-card", "install-pill"):
            img_width = _svg_width(light_svg)
        if not args.dry_run:
            light_p.parent.mkdir(parents=True, exist_ok=True)
            light_p.write_text(light_svg, encoding="utf-8", newline="\n")
            dark_p.write_text(dark_svg, encoding="utf-8", newline="\n")
        written.append({"theme": "light", "path": light_p.as_posix(), "bytes": len(light_svg.encode("utf-8"))})
        written.append({"theme": "dark", "path": dark_p.as_posix(), "bytes": len(dark_svg.encode("utf-8"))})
        snippet = render_picture_snippet(
            light_p.as_posix(), dark_p.as_posix(), alt_text, width=img_width, href=args.href
        )
    else:
        out_svg = args.out if args.out.suffix.lower() == ".svg" else Path(f"{args.out.as_posix()}.svg")
        svg_text = _render_one(args.theme)
        if args.mode in ("sponsor-card", "install-pill"):
            img_width = _svg_width(svg_text)
        if not args.dry_run:
            out_svg.parent.mkdir(parents=True, exist_ok=True)
            out_svg.write_text(svg_text, encoding="utf-8", newline="\n")
        written.append({"theme": args.theme, "path": out_svg.as_posix(), "bytes": len(svg_text.encode("utf-8"))})
        w_attr = f' width="{img_width}"' if img_width else ""
        img_tag = f'<img src="{_esc_attr(out_svg.as_posix())}" alt="{_esc_attr(alt_text)}"{w_attr} />'
        snippet = f'<a href="{_esc_attr(args.href)}">{img_tag}</a>' if args.href else img_tag

    if args.json:
        print(
            json.dumps(
                {
                    "dryRun": args.dry_run,
                    "mode": args.mode,
                    "style": args.style if args.mode == "cover" else None,
                    "theme": args.theme,
                    "palette": args.palette,
                    "files": written,
                    "snippet": snippet,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(snippet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
