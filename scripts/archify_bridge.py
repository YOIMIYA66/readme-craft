#!/usr/bin/env python3
"""Archify -> GitHub README bridge (v1.3.0).

Supports both direct diagram export (backward-compatible positional syntax)
and rich Archify v3.4+ subcommands:
  - Diagram export: `archify_bridge.py <type> <spec.json> <out_stem> [--template ...] [--preset ...] [--animate-flow]`
  - Story walkthroughs: `archify_bridge.py story <choreography.json> <out_stem> [--mode svg|video|stage|gif]`
  - Brand marks lookup: `archify_bridge.py brands [query] [--capture <url>]`
  - Repo-evidenced draft: `archify_bridge.py draft <type> --repo-root <repo> --brief "<text>"`
  - Spec freshness audit: `archify_bridge.py check-freshness [repo_root]`
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import make_gif  # noqa: E402

ARCHIFY_TYPES = (
    "architecture",
    "workflow",
    "sequence",
    "dataflow",
    "lifecycle",
    "erd",
    "tree",
    "class",
    "timeline",
    "waterfall",
)

ARCHIFY_PRESETS = (
    "classic",
    "signal-flow",
    "blueprint",
    "editorial",
    "sketch",
    "pastel",
    "playbook",
    "notebook",
)

TEMPLATE_PRESET_MAP: dict[str, str] = {
    "flagship-visual": "signal-flow",
    "ai-product-showcase": "classic",
    "cli-launchpad": "blueprint",
    "expressive-emoji": "sketch",
    "minimal-craft": "editorial",
    "portal-minimal": "editorial",
    "guide-runbook": "playbook",
}

SUBCOMMANDS = frozenset({"story", "brands", "draft", "check-freshness"})

EXTERNAL_IMAGE_RE = re.compile(r'<(?:image|use)\b[^>]*\b(?:xlink:)?href\s*=\s*["\']https?://', re.IGNORECASE)
EXTERNAL_IMPORT_RE = re.compile(r'@import\s+url\(\s*["\']?https?://', re.IGNORECASE)
SCRIPT_TAG_RE = re.compile(r"<script\b", re.IGNORECASE)
EVENT_HANDLER_RE = re.compile(r"""\bon[a-z]+\s*=\s*["']""", re.IGNORECASE)
FOREIGN_OBJECT_RE = re.compile(r"<foreignObject\b", re.IGNORECASE)
LOCAL_PATH_LEAK_RE = re.compile(
    r"(?:[A-Za-z]:\\(?:Users|Documents and Settings)\\|/(?:Users|home)/[A-Za-z0-9._-]+/)",
    re.IGNORECASE,
)


def _run_subprocess(cmd: list[str]) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError:
        print(f"Error: Required executable not found in PATH: {cmd[0]}", file=sys.stderr)
        return None


def resolve_preset(*, preset: str | None = None, template: str | None = None) -> str | None:
    """Resolve an explicit Archify visual preset or infer one from a readme-craft template."""
    if preset:
        return preset
    if template:
        return TEMPLATE_PRESET_MAP.get(template)
    return None


def discover_archify_launcher(explicit: Path | None = None) -> Path | None:
    candidates: list[Path] = []
    if explicit:
        candidates.append(explicit)
    env_bin = os.environ.get("ARCHIFY_BIN")
    if env_bin:
        candidates.append(Path(env_bin))
    home = Path.home()
    candidates.extend(
        [
            home / ".gemini" / "config" / "skills" / "archify" / "bin" / "archify.mjs",
            home / ".agents" / "skills" / "archify" / "bin" / "archify.mjs",
            home / ".claude" / "skills" / "archify" / "bin" / "archify.mjs",
            home / ".codex" / "skills" / "archify" / "bin" / "archify.mjs",
        ]
    )
    for cand in candidates:
        if cand.is_file():
            return cand.resolve()
    return None


def audit_svg_camo_safety(svg_path: Path, *, max_kb: int = 500) -> list[dict[str, str]]:
    """Audit a single SVG for GitHub Camo/CSP blockers and local path leaks."""
    findings: list[dict[str, str]] = []
    raw_bytes = svg_path.read_bytes()
    size_kb = len(raw_bytes) / 1024.0
    if size_kb > max_kb:
        findings.append(
            {
                "level": "warn",
                "code": "svg/size",
                "message": f"{svg_path.name} is {size_kb:.1f} KB (recommended <= {max_kb} KB).",
            }
        )
    text = raw_bytes.decode("utf-8", errors="ignore")
    if SCRIPT_TAG_RE.search(text):
        findings.append(
            {
                "level": "error",
                "code": "svg/script",
                "message": f"{svg_path.name} contains <script>, which GitHub Camo strips/rejects.",
            }
        )
    if EVENT_HANDLER_RE.search(text):
        findings.append(
            {
                "level": "error",
                "code": "svg/event-handler",
                "message": f"{svg_path.name} contains inline on*= event handler, stripped by GitHub sanitizer.",
            }
        )
    if FOREIGN_OBJECT_RE.search(text):
        findings.append(
            {
                "level": "warn",
                "code": "svg/foreign-object",
                "message": f"{svg_path.name} contains <foreignObject>, which renders inconsistently on GitHub Camo.",
            }
        )
    if EXTERNAL_IMAGE_RE.search(text):
        findings.append(
            {
                "level": "error",
                "code": "svg/external-image",
                "message": f"{svg_path.name} references external http(s) <image>/<use>, blocked by GitHub CSP.",
            }
        )
    if EXTERNAL_IMPORT_RE.search(text):
        findings.append(
            {
                "level": "warn",
                "code": "svg/external-font",
                "message": f"{svg_path.name} uses external @import font URL, blocked inside <img> SVGs.",
            }
        )
    if LOCAL_PATH_LEAK_RE.search(text):
        findings.append(
            {
                "level": "error",
                "code": "svg/local-path-leak",
                "message": f"{svg_path.name} contains a local user directory path.",
            }
        )
    return findings


def render_picture_snippet(
    *,
    light_path: str,
    dark_path: str,
    alt: str,
    width: str = "100%",
    mobile_light_path: str | None = None,
    mobile_dark_path: str | None = None,
    caption: str | None = None,
) -> str:
    esc_alt = saxutils.escape(alt, {'"': "&quot;"})
    lines = ['<p align="center">', "  <picture>"]
    if mobile_dark_path:
        lines.append(
            f'    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{mobile_dark_path.replace(chr(92), "/")}" />'
        )
    if mobile_light_path:
        lines.append(
            f'    <source media="(max-width: 600px)" srcset="{mobile_light_path.replace(chr(92), "/")}" />'
        )
    lines.append(f'    <source media="(prefers-color-scheme: dark)" srcset="{dark_path.replace(chr(92), "/")}" />')
    lines.append(f'    <source media="(prefers-color-scheme: light)" srcset="{light_path.replace(chr(92), "/")}" />')
    lines.append(f'    <img src="{light_path.replace(chr(92), "/")}" alt="{esc_alt}" width="{width}" />')
    lines.extend(["  </picture>", "</p>"])
    if caption:
        lines.append(f'<p align="center"><sub>{saxutils.escape(caption)}</sub></p>')
    return "\n".join(lines)


def build_export_command(
    launcher: Path,
    *,
    diagram_type: str,
    spec_path: Path,
    out_stem: Path,
    theme: str = "both",
    animate_flow: bool = False,
    quality: str = "showcase",
    preset: str | None = None,
    repo_root: Path | None = None,
) -> list[str]:
    cmd = [
        "node",
        str(launcher),
        "export-svg",
        diagram_type,
        str(spec_path),
        str(out_stem),
        "--theme",
        theme,
        "--quality",
        quality,
        "--json",
    ]
    if animate_flow:
        cmd.append("--animate-flow")
    if preset:
        cmd.extend(["--preset", preset])
    if repo_root:
        cmd.extend(["--repo-root", str(repo_root)])
    return cmd


def build_story_command(
    launcher: Path,
    *,
    mode: str,
    choreography: Path,
    out_path: Path,
    theme: str = "both",
    preset: str | None = None,
    still: bool = False,
    fps: int = 60,
    video_format: str = "mp4",
    repo_root: Path | None = None,
) -> list[str]:
    if mode not in ("svg", "video", "stage"):
        raise ValueError(f"Unsupported story mode: {mode!r}")
    cmd = ["node", str(launcher), "story", mode, str(choreography), str(out_path)]
    if mode == "svg":
        cmd.extend(["--theme", theme])
        if still:
            cmd.append("--still")
    elif mode == "video":
        v_theme = "dark" if theme == "both" else theme
        cmd.extend(["--format", video_format, "--fps", str(fps), "--theme", v_theme])
    elif mode == "stage":
        s_theme = "dark" if theme == "both" else theme
        cmd.extend(["--theme", s_theme])
    if preset:
        cmd.extend(["--preset", preset])
    if repo_root:
        cmd.extend(["--repo-root", str(repo_root)])
    cmd.append("--json")
    return cmd


DEFAULT_ARCHIFY_DIRS: tuple[str, ...] = (".archify", "docs/archify")


def check_spec_freshness(
    repo_root: Path,
    *,
    archify_dir: str | tuple[str, ...] | list[str] | None = None,
    assets_dir: str = "docs/assets",
) -> dict[str, Any]:
    """Check whether Archify JSON specs in .archify/ and docs/archify/ have up-to-date exported SVGs."""
    repo_root = repo_root.resolve()
    if archify_dir is None:
        rel_dirs = list(DEFAULT_ARCHIFY_DIRS)
    elif isinstance(archify_dir, str):
        rel_dirs = [archify_dir]
    else:
        rel_dirs = list(archify_dir)

    spec_dirs = [repo_root / d for d in rel_dirs if (repo_root / d).is_dir()]
    out_dir = repo_root / assets_dir
    findings: list[dict[str, str]] = []
    checked = 0

    if not spec_dirs:
        return {"ok": True, "checkedSpecs": 0, "findings": []}

    seen_specs: set[Path] = set()
    for spec_dir in spec_dirs:
        for spec in sorted(spec_dir.glob("*.json")):
            if spec.name.startswith(".") or spec.name.endswith(".receipt.json"):
                continue
            resolved_spec = spec.resolve()
            if resolved_spec in seen_specs:
                continue
            seen_specs.add(resolved_spec)
            checked += 1
            stem = spec.stem
            candidate_stems = [stem]
            if stem.endswith("-en") and len(stem) > 3:
                candidate_stems.append(stem[:-3])

            matched_mode: str | None = None
            matched_pair: tuple[Path, Path] | None = None
            matched_single: Path | None = None
            for cand_stem in candidate_stems:
                light_svg = out_dir / f"{cand_stem}-light.svg"
                dark_svg = out_dir / f"{cand_stem}-dark.svg"
                single_svg = out_dir / f"{cand_stem}.svg"
                if light_svg.is_file() or dark_svg.is_file():
                    matched_mode = "pair"
                    matched_pair = (light_svg, dark_svg)
                    break
                if single_svg.is_file():
                    matched_mode = "single"
                    matched_single = single_svg
                    break

            spec_rel = spec.relative_to(repo_root).as_posix()
            if matched_mode == "pair" and matched_pair is not None:
                for expected in matched_pair:
                    if not expected.is_file():
                        findings.append(
                            {
                                "level": "warn",
                                "code": "archify/missing-pair",
                                "spec": spec_rel,
                                "message": f"Spec '{spec.name}' is missing paired export '{expected.relative_to(repo_root).as_posix()}'.",
                            }
                        )
                    elif spec.stat().st_mtime > expected.stat().st_mtime + 2.0:
                        findings.append(
                            {
                                "level": "warn",
                                "code": "archify/spec-stale",
                                "spec": spec_rel,
                                "message": (
                                    f"Archify spec '{spec_rel}' is newer than "
                                    f"'{expected.relative_to(repo_root).as_posix()}'; re-export to prevent diagram drift."
                                ),
                            }
                        )
            elif matched_mode == "single" and matched_single is not None:
                if spec.stat().st_mtime > matched_single.stat().st_mtime + 2.0:
                    findings.append(
                        {
                            "level": "warn",
                            "code": "archify/spec-stale",
                            "spec": spec_rel,
                            "message": f"Archify spec '{spec.name}' is newer than '{matched_single.name}'.",
                        }
                    )
            else:
                findings.append(
                    {
                        "level": "warn",
                        "code": "archify/unexported-spec",
                        "spec": spec_rel,
                        "message": f"Archify spec '{spec_rel}' has no exported SVG in '{assets_dir}/'.",
                    }
                )

    return {"ok": len(findings) == 0, "checkedSpecs": checked, "findings": findings}


def _run_story_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="archify_bridge.py story",
        description="Export Archify multi-view Story choreography to dual-theme SVG, 1080p60 MP4/WebM, interactive Stage HTML, or palette-optimized GIF.",
    )
    parser.add_argument("choreography", type=Path, help="Path to story-choreography JSON spec.")
    parser.add_argument("out_stem", type=Path, help="Output stem or target path.")
    parser.add_argument("--mode", choices=("svg", "video", "stage", "gif"), default="svg", help="Story deliverable mode.")
    parser.add_argument("--theme", choices=("both", "light", "dark"), default="both", help="Theme export mode.")
    parser.add_argument("--template", choices=tuple(TEMPLATE_PRESET_MAP), help="Auto-map Archify preset from README template.")
    parser.add_argument("--preset", choices=ARCHIFY_PRESETS, help="Explicit Archify visual preset.")
    parser.add_argument("--still", action="store_true", help="Also emit static .still.svg keyframes (svg mode).")
    parser.add_argument("--fps", type=int, choices=(30, 60), default=60, help="Video FPS for video/gif mode.")
    parser.add_argument("--video-format", choices=("mp4", "webm"), default="mp4", help="Video container format.")
    parser.add_argument("--gif-profile", choices=tuple(make_gif.PROFILES), default="hero", help="GIF compression profile (gif mode).")
    parser.add_argument("--alt", default="Animated architecture walkthrough", help="Accessible alt text.")
    parser.add_argument("--caption", help="Optional centered caption.")
    parser.add_argument("--repo-root", type=Path, help="Optional repo root for code-cited story steps.")
    parser.add_argument("--archify-bin", type=Path, help="Explicit path to archify.mjs launcher.")
    parser.add_argument("--dry-run", action="store_true", help="Show planned commands without running.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    launcher = discover_archify_launcher(args.archify_bin)
    eff_preset = resolve_preset(preset=args.preset, template=args.template)
    stem_posix = args.out_stem.as_posix()
    for ext in (".svg", ".gif", ".mp4", ".webm", ".html"):
        if stem_posix.lower().endswith(ext):
            stem_posix = stem_posix[: -len(ext)]
            break

    esc_alt = saxutils.escape(args.alt, {'"': "&quot;"})
    caption_line = f'\n<p align="center"><sub>{saxutils.escape(args.caption)}</sub></p>' if args.caption else ""
    if args.mode == "svg":
        light_rel = f"{stem_posix}-light.svg"
        dark_rel = f"{stem_posix}-dark.svg"
        single_rel = f"{stem_posix}.svg"
        snippet = (
            render_picture_snippet(light_path=light_rel, dark_path=dark_rel, alt=args.alt, caption=args.caption)
            if args.theme == "both"
            else f'<p align="center">\n  <img src="{single_rel}" alt="{esc_alt}" width="100%" />\n</p>{caption_line}'
        )
    elif args.mode == "gif":
        gif_rel = f"{stem_posix}.gif"
        snippet = f'<p align="center">\n  <img src="{gif_rel}" alt="{esc_alt}" width="100%" />\n</p>{caption_line}'
    elif args.mode == "video":
        vid_rel = f"{stem_posix}.{args.video_format}"
        snippet = f"<!-- Drag-and-drop {vid_rel} into GitHub's README editor for native <video> streaming -->"
    else:
        snippet = f"<!-- Host {stem_posix}.html on GitHub Pages and link from README -->"

    if args.dry_run:
        fake_launcher = launcher or Path("<archify-skill>/bin/archify.mjs")
        if args.mode == "gif":
            v_cmd = build_story_command(
                fake_launcher,
                mode="video",
                choreography=args.choreography,
                out_path=Path(f"<tmp>/{Path(stem_posix).name}.mp4"),
                theme=args.theme,
                preset=eff_preset,
                fps=args.fps,
                video_format="mp4",
                repo_root=args.repo_root,
            )
            g1, g2 = make_gif.build_ffmpeg_gif_commands(
                Path(f"<tmp>/{Path(stem_posix).name}.mp4"),
                Path(f"{stem_posix}.gif"),
                Path("<tmp>/palette.png"),
                profile=args.gif_profile,
            )
            planned_cmds = [v_cmd, g1, g2]
        else:
            out_target = (
                Path(f"{stem_posix}.{args.video_format}")
                if args.mode == "video"
                else (Path(f"{stem_posix}.html") if args.mode == "stage" else args.out_stem)
            )
            planned_cmds = [
                build_story_command(
                    fake_launcher,
                    mode=args.mode,
                    choreography=args.choreography,
                    out_path=out_target,
                    theme=args.theme,
                    preset=eff_preset,
                    still=args.still,
                    fps=args.fps,
                    video_format=args.video_format,
                    repo_root=args.repo_root,
                )
            ]
        payload = {
            "dryRun": True,
            "mode": args.mode,
            "preset": eff_preset,
            "launcher": str(launcher) if launcher else None,
            "commands": planned_cmds,
            "snippet": snippet,
        }
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            for idx, c in enumerate(planned_cmds, start=1):
                print(f"[DRY-RUN step {idx}] {' '.join(c)}")
            print("\n" + snippet)
        return 0

    if not launcher:
        print("Error: Could not find archify launcher (bin/archify.mjs).", file=sys.stderr)
        return 1

    args.out_stem.parent.mkdir(parents=True, exist_ok=True)
    if args.mode == "gif":
        out_gif = Path(f"{stem_posix}.gif")
        with tempfile.TemporaryDirectory(prefix="archify_story_gif_") as tmp_dir:
            tmp_mp4 = Path(tmp_dir) / f"{Path(stem_posix).name}.mp4"
            v_cmd = build_story_command(
                launcher,
                mode="video",
                choreography=args.choreography,
                out_path=tmp_mp4,
                theme=args.theme,
                preset=eff_preset,
                fps=args.fps,
                video_format="mp4",
                repo_root=args.repo_root,
            )
            proc = _run_subprocess(v_cmd)
            if proc is None:
                return 1
            if proc.returncode != 0:
                print(proc.stderr or proc.stdout, file=sys.stderr)
                return proc.returncode
            try:
                gif_res = make_gif.convert_video_to_gif(tmp_mp4, out_gif, profile=args.gif_profile)
            except (FileNotFoundError, RuntimeError, ValueError) as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 1
        result = {"ok": gif_res["ok"], "mode": "gif", "preset": eff_preset, "gif": gif_res, "snippet": snippet}
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"Exported Story GIF: {out_gif.as_posix()} ({gif_res['budget']['sizeMB']} MB)")
            print("\n" + snippet)
        return 0 if gif_res["ok"] else 1

    out_target = (
        Path(f"{stem_posix}.{args.video_format}")
        if args.mode == "video"
        else (Path(f"{stem_posix}.html") if args.mode == "stage" else args.out_stem)
    )
    cmd = build_story_command(
        launcher,
        mode=args.mode,
        choreography=args.choreography,
        out_path=out_target,
        theme=args.theme,
        preset=eff_preset,
        still=args.still,
        fps=args.fps,
        video_format=args.video_format,
        repo_root=args.repo_root,
    )
    proc = _run_subprocess(cmd)
    if proc is None:
        return 1
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        return proc.returncode

    findings: list[dict[str, str]] = []
    if args.mode == "svg":
        for cand in (Path(f"{stem_posix}-light.svg"), Path(f"{stem_posix}-dark.svg"), Path(f"{stem_posix}.svg")):
            if cand.is_file():
                findings.extend(audit_svg_camo_safety(cand))
    has_err = any(f["level"] == "error" for f in findings)
    result = {"ok": not has_err, "mode": args.mode, "preset": eff_preset, "findings": findings, "snippet": snippet}
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for f in findings:
            print(f"[{f['level'].upper()}] {f['code']}: {f['message']}", file=sys.stderr)
        print(snippet)
    return 1 if has_err else 0


def _run_brands_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="archify_bridge.py brands",
        description="Search Archify's 107 built-in offline vector brand marks or capture a pinned site icon.",
    )
    parser.add_argument("query", nargs="?", help="Optional brand name, alias, domain, or category.")
    parser.add_argument("--capture", help="Capture and SHA-256-pin an unlisted brand icon from its official URL.")
    parser.add_argument("--archify-bin", type=Path, help="Explicit path to archify.mjs launcher.")
    parser.add_argument("--dry-run", action="store_true", help="Print command without executing.")
    parser.add_argument("--json", action="store_true", help="Pass --json to Archify.")
    args = parser.parse_args(argv)

    launcher = discover_archify_launcher(args.archify_bin)
    cmd = ["node", str(launcher or Path("<archify-skill>/bin/archify.mjs")), "brands"]
    if args.capture:
        cmd.extend(["capture", args.capture])
    elif args.query:
        cmd.append(args.query)
    if args.json:
        cmd.append("--json")

    if args.dry_run:
        if args.json:
            print(json.dumps({"dryRun": True, "command": cmd}, indent=2))
        else:
            print("Planned command:", " ".join(cmd))
        return 0
    if not launcher:
        print("Error: Could not find archify launcher (bin/archify.mjs).", file=sys.stderr)
        return 1
    proc = _run_subprocess(cmd)
    if proc is None:
        return 1
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.stderr:
        print(proc.stderr.rstrip(), file=sys.stderr)
    return proc.returncode


def _run_draft_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="archify_bridge.py draft",
        description="Draft a source-evidenced Archify diagram directly from committed repository code.",
    )
    parser.add_argument("type", choices=ARCHIFY_TYPES, help="Archify diagram type (architecture, workflow, tree, timeline, ...).")
    parser.add_argument("--repo-root", type=Path, required=True, help="Target git repository checkout.")
    parser.add_argument("--brief", required=True, help="Brief text or file describing what the README diagram should explain.")
    parser.add_argument("--scope", help="Optional subdirectory scope.")
    parser.add_argument("--terms", help="Optional comma-separated search terms.")
    parser.add_argument("--out-dir", type=Path, help="Optional evidence session output directory.")
    parser.add_argument("--archify-bin", type=Path, help="Explicit path to archify.mjs launcher.")
    parser.add_argument("--dry-run", action="store_true", help="Print command without executing.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    launcher = discover_archify_launcher(args.archify_bin)
    cmd = [
        "node",
        str(launcher or Path("<archify-skill>/bin/archify.mjs")),
        "draft",
        args.type,
        "--repo-root",
        str(args.repo_root),
        "--brief",
        args.brief,
    ]
    if args.scope:
        cmd.extend(["--scope", args.scope])
    if args.terms:
        cmd.extend(["--terms", args.terms])
    if args.out_dir:
        cmd.extend(["--out-dir", str(args.out_dir)])
    if args.json:
        cmd.append("--json")

    if args.dry_run:
        if args.json:
            print(json.dumps({"dryRun": True, "command": cmd}, indent=2, ensure_ascii=False))
        else:
            print("Planned command:", " ".join(cmd))
        return 0
    if not launcher:
        print("Error: Could not find archify launcher (bin/archify.mjs).", file=sys.stderr)
        return 1
    proc = _run_subprocess(cmd)
    if proc is None:
        return 1
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.stderr:
        print(proc.stderr.rstrip(), file=sys.stderr)
    return proc.returncode


def _run_freshness_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="archify_bridge.py check-freshness",
        description="Verify that Archify JSON specs in .archify/ and docs/archify/ are not newer than exported SVGs in docs/assets/.",
    )
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path("."), help="Repository root directory.")
    parser.add_argument(
        "--archify-dir",
        default=None,
        help="Optional single relative directory containing Archify JSON specs (default: scans both .archify/ and docs/archify/).",
    )
    parser.add_argument("--assets-dir", default="docs/assets", help="Relative directory containing exported SVGs.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any warning.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    args = parser.parse_args(argv)

    report = check_spec_freshness(args.repo_root, archify_dir=args.archify_dir, assets_dir=args.assets_dir)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"archify freshness: checked {report['checkedSpecs']} spec(s) -> {len(report['findings'])} finding(s).")
        for f in report["findings"]:
            print(f"[{f['level'].upper()}] {f['code']}: {f['message']}")
    return 1 if (args.strict and not report["ok"]) else 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Export Archify dual-theme SVGs for GitHub READMEs and emit Camo-verified <picture> markup.\n"
            "Subcommands also available: `story`, `brands`, `draft`, `check-freshness`."
        )
    )
    parser.add_argument("type", choices=ARCHIFY_TYPES, help="Archify diagram type.")
    parser.add_argument("spec", type=Path, help="Path to Archify candidate JSON spec.")
    parser.add_argument("out_stem", type=Path, help="Output stem (e.g. docs/assets/workflow -> workflow-light.svg + workflow-dark.svg).")
    parser.add_argument("--theme", choices=("both", "light", "dark"), default="both", help="Theme export mode.")
    parser.add_argument("--animate-flow", action="store_true", help="Enable lightweight Camo-safe CSS flow animation.")
    parser.add_argument("--quality", choices=("showcase", "standard"), default="showcase", help="Archify quality gate.")
    parser.add_argument("--template", choices=tuple(TEMPLATE_PRESET_MAP), help="Auto-map visual preset from a readme-craft template.")
    parser.add_argument("--preset", choices=ARCHIFY_PRESETS, help="Optional Archify visual preset (overrides --template).")
    parser.add_argument("--repo-root", type=Path, help="Optional repo root for source-evidenced diagrams.")
    parser.add_argument("--alt", default="System architecture diagram", help="Accessible alt text for <picture>.")
    parser.add_argument("--caption", help="Optional centered caption below the diagram.")
    parser.add_argument("--mobile-stem", type=Path, help="Optional mobile portrait SVG stem for 4-way responsive <picture>.")
    parser.add_argument("--archify-bin", type=Path, help="Explicit path to archify.mjs launcher.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned command and <picture> snippet without running.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] in SUBCOMMANDS:
        sub, rest = raw[0], raw[1:]
        if sub == "story":
            return _run_story_cli(rest)
        if sub == "brands":
            return _run_brands_cli(rest)
        if sub == "draft":
            return _run_draft_cli(rest)
        if sub == "check-freshness":
            return _run_freshness_cli(rest)

    args = parse_args(raw)
    launcher = discover_archify_launcher(args.archify_bin)
    eff_preset = resolve_preset(preset=args.preset, template=args.template)
    stem_posix = args.out_stem.as_posix().removesuffix(".svg")
    light_rel = f"{stem_posix}-light.svg"
    dark_rel = f"{stem_posix}-dark.svg"
    mob_light = f"{args.mobile_stem.as_posix().removesuffix('.svg')}-light.svg" if args.mobile_stem else None
    mob_dark = f"{args.mobile_stem.as_posix().removesuffix('.svg')}-dark.svg" if args.mobile_stem else None

    if args.theme == "both":
        snippet = render_picture_snippet(
            light_path=light_rel,
            dark_path=dark_rel,
            alt=args.alt,
            mobile_light_path=mob_light,
            mobile_dark_path=mob_dark,
            caption=args.caption,
        )
    else:
        single_rel = f"{stem_posix}.svg"
        esc_alt = saxutils.escape(args.alt, {'"': "&quot;"})
        snippet = f'<p align="center">\n  <img src="{single_rel}" alt="{esc_alt}" width="100%" />\n</p>'
        if args.caption:
            snippet += f"\n<p align=\"center\"><sub>{saxutils.escape(args.caption)}</sub></p>"

    if args.dry_run:
        planned = build_export_command(
            launcher or Path("<archify-skill>/bin/archify.mjs"),
            diagram_type=args.type,
            spec_path=args.spec,
            out_stem=args.out_stem,
            theme=args.theme,
            animate_flow=args.animate_flow,
            quality=args.quality,
            preset=eff_preset,
            repo_root=args.repo_root,
        )
        payload = {
            "dryRun": True,
            "launcher": str(launcher) if launcher else None,
            "preset": eff_preset,
            "command": planned,
            "snippet": snippet,
        }
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print("Planned command:", " ".join(planned))
            print("\n" + snippet)
        return 0

    if not launcher:
        print(
            "Error: Could not find archify launcher (bin/archify.mjs). "
            "Install the archify skill or pass --archify-bin / set ARCHIFY_BIN.",
            file=sys.stderr,
        )
        return 1

    args.out_stem.parent.mkdir(parents=True, exist_ok=True)
    cmd = build_export_command(
        launcher,
        diagram_type=args.type,
        spec_path=args.spec,
        out_stem=args.out_stem,
        theme=args.theme,
        animate_flow=args.animate_flow,
        quality=args.quality,
        preset=eff_preset,
        repo_root=args.repo_root,
    )
    proc = _run_subprocess(cmd)
    if proc is None:
        return 1
    if proc.returncode != 0:
        if proc.stdout:
            print(proc.stdout, file=sys.stderr)
        if proc.stderr:
            print(proc.stderr, file=sys.stderr)
        return proc.returncode

    receipt: dict[str, Any] = {}
    if proc.stdout.strip():
        try:
            receipt = json.loads(proc.stdout)
        except json.JSONDecodeError:
            receipt = {"rawStdout": proc.stdout}

    exported_paths: list[Path] = []
    for entry in receipt.get("outputs", []):
        if isinstance(entry, dict) and entry.get("path"):
            exported_paths.append(Path(entry["path"]))
    if not exported_paths:
        candidates = (Path(light_rel), Path(dark_rel), Path(f"{stem_posix}.svg"))
        for p in candidates:
            if p.is_file():
                exported_paths.append(p)

    findings: list[dict[str, str]] = []
    for p in exported_paths:
        if p.is_file():
            findings.extend(audit_svg_camo_safety(p))

    has_error = any(f["level"] == "error" for f in findings)
    result = {
        "ok": not has_error,
        "preset": eff_preset,
        "outputs": [p.as_posix() for p in exported_paths],
        "findings": findings,
        "snippet": snippet,
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for p in exported_paths:
            print(f"Exported: {p.as_posix()}")
        for f in findings:
            print(f"[{f['level'].upper()}] {f['code']}: {f['message']}", file=sys.stderr)
        print("\n" + snippet)
    return 1 if has_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
