"""Unified CLI entry point (`readme-craft <subcommand> ...`) delegating to standalone scripts."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from . import __version__

SUBCOMMANDS: dict[str, tuple[str, str]] = {
    "scan": ("scan_repo.py", "Extract ground-truth repository metadata, CLI entrypoints, and install channels"),
    "init": ("init_readme.py", "Scaffold a README, dual-surface icons, and self-hosted badges for a repository"),
    "badges": ("make_badges.py", "Generate offline SVG badges or migrate static shields.io links"),
    "icon": ("make_icon.py", "Generate Light/Dark vector, GPT Image, Nano Banana 3, or AI+SVG fused icons & Social Previews"),
    "banner": ("make_banner.py", "Generate dual-theme Hero Cover Banners, transparent Lockups, Install Pills & Sponsor Cards"),
    "gif": ("make_gif.py", "Convert MP4/WebM to palette-optimized GIFs/WebP/MP4 or render Studio Narrative Stage SVGs"),
    "contributors": ("make_contributors.py", "Build self-hosted Maintainers & Contributors avatar wall SVGs"),
    "star-history": ("make_star_history.py", "Generate self-hosted hand-drawn dual-theme Star History SVGs"),
    "archify": ("archify_bridge.py", "Export Archify SVGs/Stories/GIFs, query 107 brands, draft from code, check freshness"),
    "sync": ("sync_readme.py", "Refresh marker-delimited README sections (TOC, badges, install, walls) in place"),
    "score": ("score_readme.py", "Score or compare local/GitHub READMEs (0-100 across 6 dimensions) & export Score Card SVGs"),
    "fix": ("fix_readme.py", "Safely auto-fix mechanical README issues (shields migration, motion guards, markers, llms.txt)"),
    "lint": ("lint_readme.py", "Run strict README integrity, Camo safety, badge, freshness, and media checks"),
    "doctor": ("doctor.py", "Check optional local toolchains (git, gh, ffmpeg, archify, Chromium/PNG) & API key presence"),
    "mcp": ("mcp_server.py", "Start the zero-dependency stdio JSON-RPC 2.0 MCP server (8 tools) for AI coding clients"),
    "setup-ci": ("setup_ci.py", "Generate ready-to-run GitHub Actions workflow & .pre-commit-config.yaml"),
}


def _find_scripts_dir() -> Path:
    here = Path(__file__).resolve().parent
    for cand in (here / "_scripts", here.parent / "scripts", here / "scripts"):
        if cand.is_dir() and (cand / "lint_readme.py").is_file():
            return cand
    raise FileNotFoundError("Could not locate readme-craft 'scripts/' directory.")


def _load_script_main(script_name: str):
    scripts_dir = _find_scripts_dir()
    script_path = scripts_dir / script_name
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    mod_name = f"_readme_craft_{script_path.stem}"
    spec = importlib.util.spec_from_file_location(mod_name, script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load script: {script_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod.main


def _print_help() -> None:
    print(f"readme-craft {__version__} — Zero-dependency GitHub README engineering CLI\n")
    print("Usage: readme-craft <command> [args...]\n")
    print("Commands:")
    for cmd, (_, desc) in SUBCOMMANDS.items():
        print(f"  {cmd:<14} {desc}")
    print("\nRun `readme-craft <command> --help` for command-specific options.")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        _print_help()
        return 0
    if args[0] in ("-V", "--version"):
        print(f"readme-craft {__version__}")
        return 0

    cmd, rest = args[0], args[1:]
    if cmd not in SUBCOMMANDS:
        print(f"Error: Unknown command {cmd!r}. Run `readme-craft --help`.", file=sys.stderr)
        return 2

    script_name, _ = SUBCOMMANDS[cmd]
    entry = _load_script_main(script_name)
    return int(entry(rest))


if __name__ == "__main__":
    raise SystemExit(main())
