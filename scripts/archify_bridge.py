#!/usr/bin/env python3
"""Archify -> GitHub README bridge.

Locates the local `archify` skill launcher, exports Camo-safe dual-theme SVGs
(`--theme both [--animate-flow]`), audits the output for GitHub CSP/sanitization
safety, and emits a ready-to-paste `<picture>` block (2-way desktop or 4-way
desktop + mobile responsive).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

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

EXTERNAL_IMAGE_RE = re.compile(r'<(?:image|use)\b[^>]*\b(?:xlink:)?href\s*=\s*["\']https?://', re.IGNORECASE)
EXTERNAL_IMPORT_RE = re.compile(r'@import\s+url\(\s*["\']?https?://', re.IGNORECASE)
SCRIPT_TAG_RE = re.compile(r"<script\b", re.IGNORECASE)
LOCAL_PATH_LEAK_RE = re.compile(
    r"(?:[A-Za-z]:\\(?:Users|Documents and Settings)\\|/(?:Users|home)/[A-Za-z0-9._-]+/)",
    re.IGNORECASE,
)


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


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export Archify dual-theme SVGs for GitHub READMEs and emit Camo-verified <picture> markup."
    )
    parser.add_argument("type", choices=ARCHIFY_TYPES, help="Archify diagram type.")
    parser.add_argument("spec", type=Path, help="Path to Archify candidate JSON spec.")
    parser.add_argument("out_stem", type=Path, help="Output stem (e.g. docs/assets/workflow -> workflow-light.svg + workflow-dark.svg).")
    parser.add_argument("--theme", choices=("both", "light", "dark"), default="both", help="Theme export mode.")
    parser.add_argument("--animate-flow", action="store_true", help="Enable lightweight Camo-safe CSS flow animation.")
    parser.add_argument("--quality", choices=("showcase", "standard"), default="showcase", help="Archify quality gate.")
    parser.add_argument("--preset", help="Optional Archify visual preset.")
    parser.add_argument("--repo-root", type=Path, help="Optional repo root for source-evidenced diagrams.")
    parser.add_argument("--alt", default="System architecture diagram", help="Accessible alt text for <picture>.")
    parser.add_argument("--caption", help="Optional centered caption below the diagram.")
    parser.add_argument("--mobile-stem", type=Path, help="Optional mobile portrait SVG stem for 4-way responsive <picture>.")
    parser.add_argument("--archify-bin", type=Path, help="Explicit path to archify.mjs launcher.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned command and <picture> snippet without running.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    launcher = discover_archify_launcher(args.archify_bin)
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
        single_rel = light_rel if args.theme == "light" else dark_rel
        esc_alt = saxutils.escape(args.alt, {'"': "&quot;"})
        snippet = f'<p align="center">\n  <img src="{single_rel}" alt="{esc_alt}" width="100%" />\n</p>'
        if args.caption:
            snippet += f"\n<p align=\"center\"><sub>{saxutils.escape(args.caption)}</sub></p>"

    if args.dry_run:
        planned = (
            build_export_command(
                launcher,
                diagram_type=args.type,
                spec_path=args.spec,
                out_stem=args.out_stem,
                theme=args.theme,
                animate_flow=args.animate_flow,
                quality=args.quality,
                preset=args.preset,
                repo_root=args.repo_root,
            )
            if launcher
            else ["node", "<archify-skill>/bin/archify.mjs", "export-svg", args.type, str(args.spec), str(args.out_stem)]
        )
        payload = {"dryRun": True, "launcher": str(launcher) if launcher else None, "command": planned, "snippet": snippet}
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
        preset=args.preset,
        repo_root=args.repo_root,
    )
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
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
