#!/usr/bin/env python3
"""Zero-dependency GitHub README GIF optimizer & Studio Narrative Stage generator.

Two complementary workflows:
  1. Video -> Palette-Optimized GIF (`--input demo.mp4 --out docs/assets/demo.gif`):
     Runs FFmpeg two-pass `palettegen=stats_mode=diff` + `paletteuse=dither=bayer:diff_mode=rectangle`
     with tuned GitHub README presets (`hero`, `feature`, `micro`) and enforces GitHub
     size budgets (3 MB soft target, 10 MB hard limit).
  2. Programmatic Studio Narrative Stage (`--stage-spec templates/demos/studio-hero-stage.json`):
     Inspired by `clawd-on-desk`'s crisp 1040x500 framed dark-grid narrative stage:
     - `--stage-svg <path>`: Zero-dependency 100% GitHub Camo-safe animated SVG
       (CSS keyframes + prefers-reduced-motion fallback, ~12-20 KB).
     - `--stage-html <path>`: Standalone HTML animation stage ready for headless
       Chrome frame capture / FFmpeg GIF recording.
     Supports 3 studio themes: `studio-dark`, `midnight-violet`, `light-editorial`.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

SUPPORTED_FORMATS = ("gif", "webp", "mp4")

PROFILES: dict[str, dict[str, Any]] = {
    "hero": {
        "width": 1040,
        "fps": 15,
        "bayer_scale": 3,
        "max_colors": 192,
        "soft_mb": 3.0,
        "hard_mb": 10.0,
        "desc": "Full-width Hero showcase (1040px, 15fps, <= 3 MB target)",
    },
    "feature": {
        "width": 800,
        "fps": 12,
        "bayer_scale": 3,
        "max_colors": 160,
        "soft_mb": 2.0,
        "hard_mb": 10.0,
        "desc": "Section feature demo (800px, 12fps, <= 2 MB target)",
    },
    "micro": {
        "width": 480,
        "fps": 10,
        "bayer_scale": 4,
        "max_colors": 128,
        "soft_mb": 0.45,
        "hard_mb": 2.0,
        "desc": "Compact matrix-grid / inline micro-GIF (480px, 10fps, <= 450 KB target)",
    },
}

STAGE_THEMES: dict[str, dict[str, str]] = {
    "studio-dark": {
        "outer0": "#090D16",
        "outer1": "#0D1320",
        "grid": "#1E293B",
        "glow": "#38BDF8",
        "glow2": "#818CF8",
        "winBg": "#0F172A",
        "winBar": "#151F32",
        "winBorder": "#24324A",
        "innerBg": "#0B1220",
        "innerBorder": "#1E293B",
        "title": "#F8FAFC",
        "subtitle": "#94A3B8",
        "muted": "#64748B",
        "prompt": "#38BDF8",
        "cmd": "#F1F5F9",
        "ok": "#34D399",
        "line": "#CBD5E1",
        "cardBg": "#111C30",
        "cardBorder": "#334155",
        "pillBg": "#162238",
        "dotLive": "#22C55E",
    },
    "midnight-violet": {
        "outer0": "#0C0918",
        "outer1": "#151029",
        "grid": "#2A1F4D",
        "glow": "#A78BFA",
        "glow2": "#F472B6",
        "winBg": "#140F26",
        "winBar": "#1D1636",
        "winBorder": "#34275E",
        "innerBg": "#0E0A1C",
        "innerBorder": "#281E47",
        "title": "#FAF5FF",
        "subtitle": "#C4B5FD",
        "muted": "#8B7EB8",
        "prompt": "#C084FC",
        "cmd": "#F5F3FF",
        "ok": "#34D399",
        "line": "#DDD6FE",
        "cardBg": "#1B1433",
        "cardBorder": "#433475",
        "pillBg": "#21193F",
        "dotLive": "#34D399",
    },
    "light-editorial": {
        "outer0": "#F8FAFC",
        "outer1": "#EEF2FF",
        "grid": "#DCE4F2",
        "glow": "#0284C7",
        "glow2": "#6366F1",
        "winBg": "#FFFFFF",
        "winBar": "#F1F5F9",
        "winBorder": "#CBD5E1",
        "innerBg": "#F8FAFC",
        "innerBorder": "#E2E8F0",
        "title": "#0F172A",
        "subtitle": "#475569",
        "muted": "#64748B",
        "prompt": "#0284C7",
        "cmd": "#0F172A",
        "ok": "#059669",
        "line": "#334155",
        "cardBg": "#FFFFFF",
        "cardBorder": "#CBD5E1",
        "pillBg": "#E0F2FE",
        "dotLive": "#10B981",
    },
}


def _esc(text: str) -> str:
    return saxutils.escape(str(text), {'"': "&quot;"})


def _truncate(text: str, max_chars: int) -> str:
    s = str(text)
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 1].rstrip() + "…"


def build_ffmpeg_gif_commands(
    input_video: Path,
    output_gif: Path,
    palette_png: Path,
    *,
    profile: str = "hero",
    fps: int | None = None,
    width: int | None = None,
    max_colors: int | None = None,
    start_sec: float | None = None,
    duration_sec: float | None = None,
) -> tuple[list[str], list[str]]:
    """Build two-pass FFmpeg commands (palettegen + paletteuse) for crisp README GIFs."""
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {tuple(PROFILES)}, got {profile!r}")
    cfg = PROFILES[profile]
    eff_fps = fps or cfg["fps"]
    eff_width = width or cfg["width"]
    eff_colors = max_colors or cfg["max_colors"]
    bayer = cfg["bayer_scale"]

    trim_args: list[str] = []
    if start_sec is not None and start_sec > 0:
        trim_args.extend(["-ss", f"{start_sec:g}"])
    if duration_sec is not None and duration_sec > 0:
        trim_args.extend(["-t", f"{duration_sec:g}"])

    base_vf = f"fps={eff_fps},scale={eff_width}:-1:flags=lanczos"
    pass1 = [
        "ffmpeg",
        "-y",
        *trim_args,
        "-i",
        str(input_video),
        "-vf",
        f"{base_vf},palettegen=max_colors={eff_colors}:stats_mode=diff",
        str(palette_png),
    ]
    pass2 = [
        "ffmpeg",
        "-y",
        *trim_args,
        "-i",
        str(input_video),
        "-i",
        str(palette_png),
        "-lavfi",
        f"{base_vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale={bayer}:diff_mode=rectangle",
        "-loop",
        "0",
        str(output_gif),
    ]
    return pass1, pass2


def _build_trim_args(start_sec: float | None, duration_sec: float | None) -> list[str]:
    trim_args: list[str] = []
    if start_sec is not None and start_sec > 0:
        trim_args.extend(["-ss", f"{start_sec:g}"])
    if duration_sec is not None and duration_sec > 0:
        trim_args.extend(["-t", f"{duration_sec:g}"])
    return trim_args


def get_format_budget(profile: str = "hero", fmt: str = "gif") -> tuple[float, float]:
    """Return (soft_mb, hard_mb) budget targets for the given profile and media format."""
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {tuple(PROFILES)}, got {profile!r}")
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"format must be one of {SUPPORTED_FORMATS}, got {fmt!r}")
    cfg = PROFILES[profile]
    if fmt == "webp":
        return round(float(cfg["soft_mb"]) * 0.5, 3), float(cfg["hard_mb"])
    if fmt == "mp4":
        return 10.0, 10.0
    return float(cfg["soft_mb"]), float(cfg["hard_mb"])


def build_ffmpeg_webp_command(
    input_video: Path,
    output_webp: Path,
    *,
    profile: str = "hero",
    fps: int | None = None,
    width: int | None = None,
    start_sec: float | None = None,
    duration_sec: float | None = None,
) -> list[str]:
    """Build FFmpeg libwebp animated WebP command tuned for GitHub READMEs."""
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {tuple(PROFILES)}, got {profile!r}")
    cfg = PROFILES[profile]
    eff_fps = fps or cfg["fps"]
    eff_width = width or cfg["width"]
    trim_args = _build_trim_args(start_sec, duration_sec)
    vf = f"fps={eff_fps},scale={eff_width}:-1:flags=lanczos"
    return [
        "ffmpeg",
        "-y",
        *trim_args,
        "-i",
        str(input_video),
        "-vf",
        vf,
        "-vcodec",
        "libwebp",
        "-lossless",
        "0",
        "-compression_level",
        "4",
        "-q:v",
        "72",
        "-loop",
        "0",
        "-an",
        str(output_webp),
    ]


def build_ffmpeg_mp4_command(
    input_video: Path,
    output_mp4: Path,
    *,
    profile: str = "hero",
    fps: int | None = None,
    width: int | None = None,
    start_sec: float | None = None,
    duration_sec: float | None = None,
) -> list[str]:
    """Build FFmpeg GitHub-native H.264 MP4 command (< 10 MB drag-and-drop video)."""
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {tuple(PROFILES)}, got {profile!r}")
    cfg = PROFILES[profile]
    eff_fps = fps or cfg["fps"]
    eff_width = width or cfg["width"]
    if eff_width % 2 != 0:
        eff_width -= 1
    trim_args = _build_trim_args(start_sec, duration_sec)
    vf = f"fps={eff_fps},scale={eff_width}:-2:flags=lanczos"
    return [
        "ffmpeg",
        "-y",
        *trim_args,
        "-i",
        str(input_video),
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "24",
        "-movflags",
        "+faststart",
        "-an",
        str(output_mp4),
    ]


def audit_media_budget(media_path: Path, *, profile: str = "hero", fmt: str = "gif") -> dict[str, Any]:
    soft_mb, hard_mb = get_format_budget(profile, fmt)
    size_bytes = media_path.stat().st_size
    size_mb = size_bytes / (1024.0 * 1024.0)
    status = "ok"
    if size_mb > hard_mb:
        status = "error"
    elif size_mb > soft_mb:
        status = "warn"
    return {
        "path": media_path.as_posix(),
        "format": fmt,
        "sizeBytes": size_bytes,
        "sizeMB": round(size_mb, 2),
        "softBudgetMB": soft_mb,
        "hardBudgetMB": hard_mb,
        "status": status,
    }


def audit_gif_budget(gif_path: Path, *, profile: str = "hero") -> dict[str, Any]:
    return audit_media_budget(gif_path, profile=profile, fmt="gif")


def convert_video(
    input_video: Path,
    output_path: Path,
    *,
    fmt: str = "gif",
    profile: str = "hero",
    fps: int | None = None,
    width: int | None = None,
    max_colors: int | None = None,
    start_sec: float | None = None,
    duration_sec: float | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Convert input video to gif, animated webp, or GitHub-native H.264 mp4."""
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"format must be one of {SUPPORTED_FORMATS}, got {fmt!r}")
    if fmt == "gif":
        res = convert_video_to_gif(
            input_video,
            output_path,
            profile=profile,
            fps=fps,
            width=width,
            max_colors=max_colors,
            start_sec=start_sec,
            duration_sec=duration_sec,
            dry_run=dry_run,
        )
        soft_mb, hard_mb = get_format_budget(profile, "gif")
        res.setdefault("format", "gif")
        if dry_run:
            res.setdefault("budgetTarget", {"softBudgetMB": soft_mb, "hardBudgetMB": hard_mb})
        return res

    soft_mb, hard_mb = get_format_budget(profile, fmt)
    ffmpeg_bin = shutil.which("ffmpeg")
    cmd = (
        build_ffmpeg_webp_command(
            input_video,
            output_path,
            profile=profile,
            fps=fps,
            width=width,
            start_sec=start_sec,
            duration_sec=duration_sec,
        )
        if fmt == "webp"
        else build_ffmpeg_mp4_command(
            input_video,
            output_path,
            profile=profile,
            fps=fps,
            width=width,
            start_sec=start_sec,
            duration_sec=duration_sec,
        )
    )
    if dry_run:
        return {
            "dryRun": True,
            "format": fmt,
            "ffmpegFound": bool(ffmpeg_bin),
            "profile": profile,
            "commands": [cmd],
            "output": output_path.as_posix(),
            "budgetTarget": {"softBudgetMB": soft_mb, "hardBudgetMB": hard_mb},
        }

    if not input_video.is_file():
        raise FileNotFoundError(f"Input video not found: {input_video}")
    if not ffmpeg_bin:
        raise RuntimeError(
            "ffmpeg not found in PATH. Install ffmpeg (e.g. `winget install Gyan.FFmpeg` / `brew install ffmpeg`), "
            "or use `--stage-svg` / `archify story svg` for zero-dependency Camo-safe animated SVGs."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg {fmt} encode failed (exit {proc.returncode}):\n{proc.stderr.strip()}")

    budget = audit_media_budget(output_path, profile=profile, fmt=fmt)
    return {"ok": budget["status"] != "error", "format": fmt, "profile": profile, "budget": budget}


def convert_video_to_gif(
    input_video: Path,
    output_gif: Path,
    *,
    profile: str = "hero",
    fps: int | None = None,
    width: int | None = None,
    max_colors: int | None = None,
    start_sec: float | None = None,
    duration_sec: float | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    ffmpeg_bin = shutil.which("ffmpeg")
    if dry_run:
        p1, p2 = build_ffmpeg_gif_commands(
            input_video,
            output_gif,
            Path("<tmp>/palette.png"),
            profile=profile,
            fps=fps,
            width=width,
            max_colors=max_colors,
            start_sec=start_sec,
            duration_sec=duration_sec,
        )
        return {
            "dryRun": True,
            "ffmpegFound": bool(ffmpeg_bin),
            "profile": profile,
            "commands": [p1, p2],
            "output": output_gif.as_posix(),
        }

    if not input_video.is_file():
        raise FileNotFoundError(f"Input video not found: {input_video}")
    if not ffmpeg_bin:
        raise RuntimeError(
            "ffmpeg not found in PATH. Install ffmpeg (e.g. `winget install Gyan.FFmpeg` / `brew install ffmpeg`), "
            "or use `--stage-svg` / `archify story svg` for zero-dependency Camo-safe animated SVGs."
        )

    output_gif.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="readme_craft_gif_") as tmp_dir:
        palette_png = Path(tmp_dir) / "palette.png"
        pass1, pass2 = build_ffmpeg_gif_commands(
            input_video,
            output_gif,
            palette_png,
            profile=profile,
            fps=fps,
            width=width,
            max_colors=max_colors,
            start_sec=start_sec,
            duration_sec=duration_sec,
        )
        for idx, cmd in enumerate((pass1, pass2), start=1):
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"FFmpeg pass {idx} failed (exit {proc.returncode}):\n{proc.stderr.strip()}")

    budget = audit_gif_budget(output_gif, profile=profile)
    gifsicle_bin = shutil.which("gifsicle")
    if gifsicle_bin and budget["status"] != "ok":
        fd, tmp_opt_name = tempfile.mkstemp(prefix=".gifopt_", suffix=".gif", dir=str(output_gif.parent))
        os.close(fd)
        tmp_opt = Path(tmp_opt_name)
        try:
            proc = subprocess.run(
                [gifsicle_bin, "-O3", "--lossy=60", str(output_gif), "-o", str(tmp_opt)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if proc.returncode == 0 and tmp_opt.is_file() and tmp_opt.stat().st_size > 0:
                os.replace(tmp_opt, output_gif)
                budget = audit_gif_budget(output_gif, profile=profile)
                budget["gifsicleOptimized"] = True
        finally:
            if tmp_opt.exists():
                tmp_opt.unlink(missing_ok=True)

    return {"ok": budget["status"] != "error", "profile": profile, "budget": budget}


def default_stage_spec() -> dict[str, Any]:
    return {
        "title": "readme-craft",
        "subtitle": "timeout-free GitHub README engineering kit",
        "ecosystem": "works with Archify · Claude Code · Codex · GitHub Actions",
        "theme": "studio-dark",
        "windowTitle": "readme-craft · studio-pipeline",
        "statusIndicator": "zero-dep · MIT",
        "footerLeft": "Python 3.10+ stdlib only · Camo-safe",
        "footerRight": "v1.3 · strict gate",
        "acts": [
            {
                "badge": "init",
                "badgeColor": "#38BDF8",
                "status": "scaffolding repository",
                "command": "$ readme-craft init --template ai-product-showcase --bilingual",
                "lines": [
                    "✓ detected git remote, LICENSE (MIT), .github/workflows/ci.yml",
                    "✓ wrote README.md + README.zh-CN.md + dual-surface icon",
                    "✓ generated 4 local flat-square SVG badges (0 external timeouts)",
                ],
                "calloutTitle": "Scaffolded",
                "calloutValue": "6 assets",
                "calloutSub": "0 external badges",
            },
            {
                "badge": "archify",
                "badgeColor": "#818CF8",
                "status": "exporting dual-theme diagrams",
                "command": "$ readme-craft archify workflow spec.json docs/assets/flow --template flagship-visual --animate-flow",
                "lines": [
                    "✓ mapped flagship-visual -> Archify preset 'signal-flow'",
                    "✓ exported flow-light.svg + flow-dark.svg (Camo audit PASS)",
                    "✓ emitted responsive <picture> markup for Light & Dark GitHub",
                ],
                "calloutTitle": "Dual-Theme SVG",
                "calloutValue": "Light + Dark",
                "calloutSub": "CSP verified",
            },
            {
                "badge": "story",
                "badgeColor": "#F59E0B",
                "status": "rendering motion showcase",
                "command": "$ readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo.svg",
                "lines": [
                    "✓ rendered 1040×500 framed studio stage (4-act narrative loop)",
                    "✓ embedded prefers-reduced-motion static fallback",
                    "✓ output 18 KB vector animation vs 4.8 MB raw screen recording",
                ],
                "calloutTitle": "99% Smaller",
                "calloutValue": "18 KB SVG",
                "calloutSub": "razor-sharp 4K",
            },
            {
                "badge": "ship",
                "badgeColor": "#34D399",
                "status": "all CI gates green",
                "command": "$ readme-craft lint . --strict --format github",
                "lines": [
                    "✓ checked local links, #anchors, <picture> pairs, SVG CSP safety",
                    "✓ checked Archify spec freshness & GIF/media size budgets",
                    "✓ 2 README(s), 15 SVG(s) -> 0 error(s), 0 warning(s)",
                ],
                "calloutTitle": "Ready to Ship",
                "calloutValue": "0 errors",
                "calloutSub": "CI gate passed",
            },
        ],
    }


def render_studio_stage_svg(
    spec: dict[str, Any],
    *,
    theme_override: str | None = None,
    seconds_per_act: float = 3.6,
) -> str:
    """Render a Clawd-inspired 1040x500 framed Studio Narrative Stage as a Camo-safe animated SVG.

    Zero <script>, zero external <image>, zero @import fonts — 100% GitHub CSP compliant.
    """
    theme_name = theme_override or spec.get("theme") or "studio-dark"
    if theme_name not in STAGE_THEMES:
        raise ValueError(f"theme must be one of {tuple(STAGE_THEMES)}, got {theme_name!r}")
    t = STAGE_THEMES[theme_name]

    raw_acts = spec["acts"] if "acts" in spec else default_stage_spec()["acts"]
    if not isinstance(raw_acts, list) or not raw_acts:
        raise ValueError("Stage spec must contain at least one act.")
    acts: list[dict[str, Any]] = list(raw_acts)
    n = len(acts)
    total_dur = max(4.0, round(n * seconds_per_act, 2))

    title = _esc(_truncate(spec.get("title", "Project"), 30))
    subtitle = _esc(_truncate(spec.get("subtitle", "developer tool showcase"), 56))
    ecosystem = _esc(_truncate(spec.get("ecosystem", "GitHub · CLI · CI/CD"), 62))
    win_title = _esc(_truncate(spec.get("windowTitle", "terminal · session"), 44))
    status_ind = _esc(_truncate(spec.get("statusIndicator", "watching"), 24))
    footer_left = _esc(_truncate(spec.get("footerLeft", "zero dependencies · MIT"), 56))
    footer_right = _esc(_truncate(spec.get("footerRight", "ready"), 28))

    # Build CSS keyframes for each act so exactly one act is visible per slice with crisp cross-fade.
    css_rules: list[str] = [
        ".sans { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif; }",
        ".mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }",
        "@keyframes cursorBlink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }",
        "@keyframes livePulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.42; } }",
        ".cursor { animation: cursorBlink 1.05s steps(1, end) infinite; }",
        ".live-dot { animation: livePulse 2.2s ease-in-out infinite; }",
    ]

    if n == 1:
        css_rules.append(".act-0 { opacity: 1; }")
        css_rules.append(".prog-0 { opacity: 1; }")
    else:
        slice_pct = 100.0 / n
        fade = min(2.4, slice_pct * 0.14)
        for idx in range(n):
            start = idx * slice_pct
            end = (idx + 1) * slice_pct
            kf_name = f"act{idx}"
            if idx == 0:
                css_rules.append(
                    f"@keyframes {kf_name} {{"
                    f" 0% {{ opacity: 1; }}"
                    f" {max(0.1, end - fade):.2f}% {{ opacity: 1; }}"
                    f" {min(99.9, end):.2f}% {{ opacity: 0; }}"
                    f" {max(0.1, 100.0 - fade):.2f}% {{ opacity: 0; }}"
                    f" 100% {{ opacity: 1; }} }}"
                )
            else:
                css_rules.append(
                    f"@keyframes {kf_name} {{"
                    f" 0%, {max(0.1, start - fade):.2f}% {{ opacity: 0; }}"
                    f" {start:.2f}%, {max(start + 0.1, end - fade):.2f}% {{ opacity: 1; }}"
                    f" {min(99.9, end):.2f}%, 100% {{ opacity: 0; }} }}"
                )
            css_rules.append(f".act-{idx} {{ opacity: {'1' if idx == 0 else '0'}; animation: {kf_name} {total_dur:g}s linear infinite; }}")

            # Progress bar segment highlight
            css_rules.append(f".prog-{idx} {{ opacity: {'1' if idx == 0 else '0.28'}; animation: {kf_name} {total_dur:g}s linear infinite; }}")

    css_rules.append(
        "@media (prefers-reduced-motion: reduce) {"
        " .cursor, .live-dot { animation: none; }"
        + "".join(
            f" .act-{i} {{ animation: none; opacity: {'1' if i == 0 else '0'}; }}"
            f" .prog-{i} {{ animation: none; opacity: {'1' if i == 0 else '0.28'}; }}"
            for i in range(n)
        )
        + " }"
    )

    # Render act layers (header live pill + terminal content + floating callout card)
    act_blocks: list[str] = []
    prog_blocks: list[str] = []
    seg_total_w = 240.0
    seg_gap = 6.0
    seg_w = (seg_total_w - seg_gap * (n - 1)) / n

    for idx, act in enumerate(acts):
        raw_badge_src = str(act.get("badge", f"step {idx + 1}"))
        raw_status_src = str(act.get("status", "running"))
        raw_badge = _truncate(raw_badge_src, 14)
        raw_status = _truncate(raw_status_src, 28)
        badge = _esc(raw_badge)
        badge_color = _esc(str(act.get("badgeColor") or t["glow"]))
        act_status = _esc(raw_status)
        raw_cmd = _truncate(str(act.get("command", "$ run")), 82)
        cmd = _esc(raw_cmd)
        lines = [str(x) for x in (act.get("lines") or [])][:4]
        callout_title = _esc(_truncate(str(act.get("calloutTitle") or raw_badge_src), 22))
        callout_val = _esc(_truncate(str(act.get("calloutValue", "PASS")), 18))
        callout_sub = _esc(_truncate(str(act.get("calloutSub") or raw_status_src), 24))

        # Progress segment along window bottom-left
        px = 58.0 + idx * (seg_w + seg_gap)
        prog_blocks.append(
            f'  <rect x="{px:.1f}" y="440" width="{seg_w:.1f}" height="3.5" rx="1.75" fill="{badge_color}" class="prog-{idx}"/>'
        )

        # Terminal lines inside window (keep <= 64 chars so text never crowds the right callout card)
        line_nodes: list[str] = []
        y_cursor = 238
        for raw_ln in lines:
            clean_ln = _truncate(raw_ln, 64)
            is_ok = clean_ln.startswith(("✓", "+", "PASS", "OK", "[OK]"))
            fill_col = t["ok"] if is_ok else t["line"]
            line_nodes.append(
                f'      <text x="86" y="{y_cursor}" class="mono" font-size="14" fill="{fill_col}">{_esc(clean_ln)}</text>'
            )
            y_cursor += 30

        # Right-aligned live status header (dot positioned dynamically from text length)
        status_est_w = (len(raw_badge) + len(raw_status) + 3) * 8.2
        dot_x = max(560.0, 1002.0 - status_est_w - 14.0)

        # Cursor X positioned directly after monospace command text
        cursor_x = min(938.0, 86.0 + len(raw_cmd) * 7.85 + 6.0)

        act_blocks.append(
            f"""  <g class="act-{idx}">
    <!-- Top-right live act status indicator (right-aligned for zero spacing drift) -->
    <circle cx="{dot_x:.1f}" cy="48" r="5" fill="{badge_color}"/>
    <text x="1002" y="53" text-anchor="end" class="mono" font-size="14"><tspan font-weight="700" fill="{t['title']}">{badge}</tspan><tspan fill="{t['subtitle']}"> · {act_status}</tspan></text>

    <!-- Terminal prompt & command line -->
    <text x="86" y="198" class="mono" font-size="14.5" font-weight="600" fill="{t['cmd']}">{cmd}</text>
    <rect x="{cursor_x:.1f}" y="185" width="8" height="16" rx="1.5" fill="{badge_color}" class="cursor"/>

    <!-- Command output lines -->
{chr(10).join(line_nodes)}

    <!-- Synchronized floating reaction / telemetry card (lower-right inside window) -->
    <g transform="translate(744 274)">
      <rect x="0" y="0" width="224" height="88" rx="12" fill="{t['cardBg']}" stroke="{badge_color}" stroke-opacity="0.55" stroke-width="1.5"/>
      <rect x="14" y="0.75" width="196" height="2.8" rx="1.4" fill="{badge_color}" fill-opacity="0.88"/>
      <circle cx="18" cy="24" r="4" fill="{badge_color}"/>
      <text x="30" y="28" class="mono" font-size="11.5" font-weight="600" fill="{t['subtitle']}">{callout_title}</text>
      <text x="16" y="56" class="sans" font-size="22" font-weight="800" fill="{t['title']}">{callout_val}</text>
      <text x="16" y="75" class="mono" font-size="11" fill="{t['muted']}">{callout_sub}</text>
    </g>

    <!-- Live chapter pill in lower-right input bar -->
    <rect x="822" y="382" width="146" height="28" rx="14" fill="{t['pillBg']}" stroke="{badge_color}" stroke-opacity="0.65" stroke-width="1.2"/>
    <circle cx="839" cy="396" r="4" fill="{badge_color}"/>
    <text x="850" y="400.5" class="mono" font-size="12" font-weight="600" fill="{t['title']}">{badge} ({idx + 1}/{n})</text>
  </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="500" viewBox="0 0 1040 500" role="img" aria-label="{title} — {subtitle}">
  <title>{title} — {subtitle}</title>
  <defs>
    <linearGradient id="stBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['outer0']}"/>
      <stop offset="100%" stop-color="{t['outer1']}"/>
    </linearGradient>
    <radialGradient id="stGlowA" cx="18%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{t['glow']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['glow']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="stGlowB" cx="86%" cy="92%" r="50%">
      <stop offset="0%" stop-color="{t['glow2']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['glow2']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="stGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['grid']}" stroke-width="0.7" stroke-opacity="0.45"/>
    </pattern>
    <linearGradient id="stBadgeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['glow']}"/>
      <stop offset="100%" stop-color="{t['glow2']}"/>
    </linearGradient>
    <style><![CDATA[
{chr(10).join(css_rules)}
    ]]></style>
  </defs>

  <!-- Studio Canvas Backdrop + subtle engineering grid + dual ambient glow -->
  <rect x="0" y="0" width="1040" height="500" rx="18" fill="url(#stBg)"/>
  <rect x="0" y="0" width="1040" height="500" rx="18" fill="url(#stGrid)"/>
  <rect x="0" y="0" width="1040" height="500" rx="18" fill="url(#stGlowA)"/>
  <rect x="0" y="0" width="1040" height="500" rx="18" fill="url(#stGlowB)"/>
  <rect x="1" y="1" width="1038" height="498" rx="17" fill="none" stroke="{t['winBorder']}" stroke-width="1.5"/>

  <!-- Top Identity Header Bar (Left: Brand + Subtitle | Right: Live Act Pill + Ecosystem) -->
  <g transform="translate(36 28)">
    <rect x="0" y="4" width="44" height="44" rx="12" fill="url(#stBadgeGrad)"/>
    <path d="M13 17 H24 L31 24 V36 H13 Z" fill="{t['outer0']}" fill-opacity="0.9"/>
    <circle cx="29" cy="34" r="6" fill="{t['ok']}"/>
    <text x="58" y="25" class="sans" font-size="22" font-weight="800" fill="{t['title']}" letter-spacing="-0.3">{title}</text>
    <text x="58" y="46" class="mono" font-size="13" fill="{t['subtitle']}">{subtitle}</text>
  </g>
  <text x="1002" y="75" text-anchor="end" class="mono" font-size="12.5" fill="{t['muted']}">{ecosystem}</text>

  <!-- Main macOS Studio Window Frame -->
  <rect x="36" y="102" width="968" height="362" rx="14" fill="{t['winBg']}" stroke="{t['winBorder']}" stroke-width="1.4"/>
  <path d="M50 102 H990 A14 14 0 0 1 1004 116 V142 H36 V116 A14 14 0 0 1 50 102 Z" fill="{t['winBar']}"/>
  <line x1="36" y1="142" x2="1004" y2="142" stroke="{t['winBorder']}" stroke-width="1"/>
  <circle cx="60" cy="122" r="5.5" fill="#FF5F56"/>
  <circle cx="78" cy="122" r="5.5" fill="#FFBD2E"/>
  <circle cx="96" cy="122" r="5.5" fill="#27C93F"/>
  <text x="118" y="126.5" class="mono" font-size="12.5" fill="{t['subtitle']}">— {win_title}</text>
  <circle cx="886" cy="122" r="4" fill="{t['dotLive']}" class="live-dot"/>
  <text x="897" y="126.5" class="mono" font-size="12" fill="{t['subtitle']}">{status_ind}</text>

  <!-- Inner Console Surface -->
  <rect x="58" y="160" width="924" height="206" rx="10" fill="{t['innerBg']}" stroke="{t['innerBorder']}" stroke-width="1"/>

  <!-- Prompt Input / Status Rail -->
  <rect x="58" y="376" width="924" height="40" rx="9" fill="{t['innerBg']}" stroke="{t['innerBorder']}" stroke-width="1"/>
  <text x="74" y="400.5" class="mono" font-size="13" fill="{t['prompt']}">›</text>
  <text x="90" y="400.5" class="mono" font-size="12.5" fill="{t['muted']}">auto-narrative · {n} acts · {total_dur:g}s loop</text>

  <!-- Telemetry Footer Bar -->
  <text x="58" y="454" class="mono" font-size="11.5" fill="{t['muted']}">{footer_left}</text>
  <text x="982" y="454" text-anchor="end" class="mono" font-size="11.5" fill="{t['muted']}">{footer_right}</text>

  <!-- Chapter Progress Track -->
{chr(10).join(prog_blocks)}

  <!-- Animated Narrative Acts -->
{chr(10).join(act_blocks)}
</svg>
"""
    return svg


def render_studio_stage_html(svg_markup: str, *, title: str = "Studio Narrative Stage") -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{_esc(title)}</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0; width: 1040px; height: 500px; overflow: hidden;
      background: transparent; display: flex; align-items: center; justify-content: center;
    }}
    svg {{ display: block; width: 1040px; height: 500px; }}
  </style>
</head>
<body>
{svg_markup}
</body>
</html>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert MP4/WebM/Archify Story videos to palette-optimized GitHub GIFs, "
        "or generate zero-dependency Studio Narrative Stage SVGs/HTML."
    )
    parser.add_argument("--input", type=Path, help="Input video (.mp4/.webm/.mov) to convert via FFmpeg.")
    parser.add_argument("--out", type=Path, help="Output media path (e.g. docs/assets/demo.gif / .webp / .mp4).")
    parser.add_argument(
        "--format",
        choices=SUPPORTED_FORMATS,
        default="gif",
        help="Target output format: gif (default), webp (animated libwebp), or mp4 (GitHub-native H.264).",
    )
    parser.add_argument("--profile", choices=tuple(PROFILES), default="hero", help="Media size & FPS preset.")
    parser.add_argument("--fps", type=int, help="Override preset framerate.")
    parser.add_argument("--width", type=int, help="Override preset output width in pixels.")
    parser.add_argument("--max-colors", type=int, help="Override palette color count (32-256).")
    parser.add_argument("--start", type=float, help="Optional start trim offset in seconds.")
    parser.add_argument("--duration", type=float, help="Optional duration trim in seconds.")

    parser.add_argument("--stage-spec", type=Path, help="JSON spec for Studio Narrative Stage generator.")
    parser.add_argument("--stage-theme", choices=tuple(STAGE_THEMES), help="Override stage color theme.")
    parser.add_argument("--seconds-per-act", type=float, default=3.6, help="Duration per act in seconds (default: 3.6).")
    parser.add_argument("--stage-svg", type=Path, help="Write Camo-safe animated Studio Stage SVG to this path.")
    parser.add_argument("--stage-html", type=Path, help="Write standalone 1040x500 HTML stage for recording/capture.")

    parser.add_argument("--list-profiles", action="store_true", help="List available GIF profiles and stage themes.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned commands/outputs without writing.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.list_profiles:
        payload = {"profiles": PROFILES, "stageThemes": tuple(STAGE_THEMES)}
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print("GIF Profiles:")
            for name, cfg in PROFILES.items():
                print(f"  {name:<10} {cfg['desc']}")
            print("\nStudio Stage Themes:", ", ".join(STAGE_THEMES))
        return 0

    results: dict[str, Any] = {}

    if args.stage_svg or args.stage_html:
        try:
            spec = default_stage_spec()
            if args.stage_spec:
                spec = json.loads(args.stage_spec.read_text(encoding="utf-8"))
            svg_markup = render_studio_stage_svg(
                spec,
                theme_override=args.stage_theme,
                seconds_per_act=args.seconds_per_act,
            )
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        written: list[str] = []
        if args.stage_svg:
            if not args.dry_run:
                args.stage_svg.parent.mkdir(parents=True, exist_ok=True)
                args.stage_svg.write_text(svg_markup, encoding="utf-8", newline="\n")
            written.append(args.stage_svg.as_posix())
        if args.stage_html:
            html_markup = render_studio_stage_html(svg_markup, title=str(spec.get("title", "Studio Stage")))
            if not args.dry_run:
                args.stage_html.parent.mkdir(parents=True, exist_ok=True)
                args.stage_html.write_text(html_markup, encoding="utf-8", newline="\n")
            written.append(args.stage_html.as_posix())
        results["stage"] = {
            "dryRun": args.dry_run,
            "theme": args.stage_theme or spec.get("theme", "studio-dark"),
            "acts": len(spec.get("acts") or []),
            "outputs": written,
        }

    if args.input:
        fmt = args.format
        if args.out:
            out_media = args.out
        elif fmt == "mp4" and args.input.suffix.lower() == ".mp4":
            out_media = args.input.with_name(f"{args.input.stem}-web.mp4")
        else:
            out_media = args.input.with_suffix(f".{fmt}")
        try:
            conv_res = convert_video(
                args.input,
                out_media,
                fmt=fmt,
                profile=args.profile,
                fps=args.fps,
                width=args.width,
                max_colors=args.max_colors,
                start_sec=args.start,
                duration_sec=args.duration,
                dry_run=args.dry_run,
            )
            results[fmt] = conv_res
        except (FileNotFoundError, RuntimeError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

    if not results:
        print(
            "Error: Provide --input <video> --out <demo.gif|demo.webp|demo.mp4> and/or --stage-svg <out.svg> [--stage-spec <spec.json>].",
            file=sys.stderr,
        )
        return 2

    media_key = next((k for k in SUPPORTED_FORMATS if k in results), None)
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        if "stage" in results:
            tag = "[DRY-RUN] " if args.dry_run else ""
            for p in results["stage"]["outputs"]:
                print(f"{tag}Studio stage -> {p}")
        if media_key is not None:
            m = results[media_key]
            if m.get("dryRun"):
                for idx, cmd in enumerate(m["commands"], start=1):
                    label = f"pass {idx}" if media_key == "gif" else media_key
                    print(f"[DRY-RUN {label}] {' '.join(cmd)}")
                bt = m.get("budgetTarget")
                if bt:
                    print(
                        f"[DRY-RUN budget ({media_key}/{m['profile']})] "
                        f"soft <= {bt['softBudgetMB']} MB, hard <= {bt['hardBudgetMB']} MB"
                    )
            else:
                b = m["budget"]
                print(f"{media_key.upper()} ({m['profile']}): {b['path']} ({b['sizeMB']} MB, status={b['status']})")
    if media_key is not None and not results[media_key].get("dryRun") and not results[media_key].get("ok", True):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
