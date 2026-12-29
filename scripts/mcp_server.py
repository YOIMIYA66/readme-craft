#!/usr/bin/env python3
"""Zero-dependency Python 3.10+ stdio MCP Server for readme-craft (`readme-craft mcp`).

Implements the Model Context Protocol (MCP) over newline-delimited JSON-RPC 2.0
on stdin/stdout using Python standard library only. Never writes diagnostics or
banners to stdout (stderr only).

Exposed tools (8):
  1. scan_repo           - Read-only repository fact extraction
  2. score_readme        - Read-only 0-100 README Health & Conversion scoring (local or owner/repo)
  3. compare_readmes     - Read-only A-vs-B head-to-head README score comparison (local or owner/repo)
  4. lint_readme         - Read-only L1/L2 README integrity, Camo/CSP, freshness & sanitization linter
  5. fix_readme          - Safe mechanical auto-fixer (CRITICAL SAFETY DEFAULT: dry_run=true)
  6. setup_ci            - GitHub Actions workflow & pre-commit scaffold (CRITICAL SAFETY DEFAULT: dry_run=true)
  7. generate_banner     - Dual-theme Cover/Lockup/Install Pill/Sponsor Card SVGs (read-only unless out_stem set)
  8. generate_brand_mark - Frameless Brand Mark / Mono-Geek / App Icon SVGs (read-only unless out_stem set)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable, TextIO

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import archify_bridge  # noqa: E402
import fix_readme  # noqa: E402
import lint_readme  # noqa: E402
import make_banner  # noqa: E402
import make_icon  # noqa: E402
import scan_repo  # noqa: E402
import score_readme  # noqa: E402
import setup_ci  # noqa: E402


def _resolve_version() -> str:
    """Resolve package version from readme_craft or repo pyproject.toml, with standalone fallback."""
    repo_root = Path(__file__).resolve().parent.parent
    for attempt in range(2):
        try:
            import readme_craft  # noqa: PLC0415

            version = getattr(readme_craft, "__version__", None)
            if isinstance(version, str) and version.strip():
                return version.strip()
            break
        except Exception:
            if attempt == 0:
                root_str = str(repo_root)
                if root_str not in sys.path:
                    sys.path.insert(0, root_str)
    try:
        lines = (repo_root / "pyproject.toml").read_text(encoding="utf-8").splitlines()
    except OSError:
        return "1.7.0"
    in_project = False
    for raw in lines:
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            in_project = line == "[project]"
            continue
        if in_project:
            m = re.match(r'^version\s*=\s*["\']([^"\']+)["\']', line)
            if m:
                return m.group(1)
    return "1.7.0"


SERVER_NAME = "readme-craft"
SERVER_VERSION = _resolve_version()
DEFAULT_PROTOCOL_VERSION = "2024-11-05"
SUPPORTED_PROTOCOL_VERSIONS: frozenset[str] = frozenset(
    {
        "2024-11-05",
        "2025-03-26",
        "2025-06-18",
    }
)

# Standard JSON-RPC 2.0 error codes
ERR_PARSE = -32700
ERR_INVALID_REQUEST = -32600
ERR_METHOD_NOT_FOUND = -32601
ERR_INVALID_PARAMS = -32602
ERR_INTERNAL = -32603

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "scan_repo",
        "description": (
            "Extract ground-truth repository metadata, runtime, license, CI workflows, "
            "CLI entrypoints, and verified install channels without guessing."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "default": ".",
                    "description": "Local repository directory path (default: '.').",
                },
                "probe_cli": {
                    "type": "boolean",
                    "default": False,
                    "description": "If true, probe detected CLI entrypoints with --help (default: false).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "score_readme",
        "description": (
            "Score a local repository directory OR remote GitHub 'owner/repo' (0-100 across 6 dimensions) "
            "with ranked top fixes and an optional formatted Markdown scorecard."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "default": ".",
                    "description": "Local repository directory path or remote GitHub 'owner/repo' slug/URL.",
                },
                "ref": {
                    "type": "string",
                    "description": "Optional git branch or tag ref when scoring a remote GitHub repository.",
                },
                "include_markdown": {
                    "type": "boolean",
                    "default": True,
                    "description": "Include a shareable Markdown scorecard in the response (default: true).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "compare_readmes",
        "description": (
            "Compare two local repositories or remote GitHub 'owner/repo' targets head-to-head "
            "across overall score and all 6 dimensions, with an optional Markdown comparison table."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_a": {
                    "type": "string",
                    "default": ".",
                    "description": "Primary local repository path or remote GitHub slug/URL (default: '.').",
                },
                "target_b": {
                    "type": "string",
                    "description": "Second local repository path or remote GitHub slug/URL to compare against target_a.",
                },
                "ref_a": {
                    "type": "string",
                    "description": "Optional git branch or tag ref when target_a is a remote GitHub repository.",
                },
                "ref_b": {
                    "type": "string",
                    "description": "Optional git branch or tag ref when target_b is a remote GitHub repository.",
                },
                "include_markdown": {
                    "type": "boolean",
                    "default": True,
                    "description": "Include a Markdown head-to-head comparison table in the response (default: true).",
                },
            },
            "required": ["target_b"],
            "additionalProperties": False,
        },
    },
    {
        "name": "lint_readme",
        "description": (
            "Run strict L1/L2 README integrity, GitHub Camo/CSP safety, badge timeout, "
            "Archify freshness, bilingual parity, and pre-publish sanitization checks."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "default": ".",
                    "description": "Local repository directory path (default: '.').",
                },
                "strict": {
                    "type": "boolean",
                    "default": True,
                    "description": "Treat warnings as failures (default: true).",
                },
                "allow_static_shields": {
                    "type": "boolean",
                    "default": False,
                    "description": "Disable static img.shields.io timeout warnings (default: false).",
                },
                "no_archify_freshness": {
                    "type": "boolean",
                    "default": False,
                    "description": "Skip Archify spec freshness checks (default: false).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "fix_readme",
        "description": (
            "Safely fix mechanical README defects (shields, motion, sync, llms) and report "
            "Before->After score delta. SAFETY DEFAULT: dry_run defaults to true (zero file writes unless explicitly false)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "default": ".",
                    "description": "Local repository directory path (default: '.').",
                },
                "only": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": list(fix_readme.ALL_FIXERS),
                    },
                    "description": "Optional subset of fixers to run (shields, motion, sync, llms).",
                },
                "with_llms_txt": {
                    "type": "boolean",
                    "default": False,
                    "description": "Also scaffold a truthful starter llms.txt if missing (default: false).",
                },
                "dry_run": {
                    "type": "boolean",
                    "default": True,
                    "description": "Preview planned fixes without mutating any files (SAFETY DEFAULT: true).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "setup_ci",
        "description": (
            "Scaffold a GitHub Actions README audit workflow and/or .pre-commit-config.yaml for a repository. "
            "SAFETY DEFAULT: dry_run defaults to true (zero file writes unless explicitly false)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "default": ".",
                    "description": "Target repository directory path (default: '.').",
                },
                "only": {
                    "type": "string",
                    "enum": ["all", "workflow", "pre-commit"],
                    "default": "all",
                    "description": "Which files to generate (default: all).",
                },
                "mode": {
                    "type": "string",
                    "enum": ["score", "lint", "sync-check"],
                    "default": "score",
                    "description": "Action mode written into the workflow (default: score).",
                },
                "min_score": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100,
                    "default": 80,
                    "description": "Minimum score gate (0-100) used when mode is 'score' (default: 80).",
                },
                "comment_pr": {
                    "type": "boolean",
                    "default": True,
                    "description": "Enable sticky PR comments and pull-requests: write permission (default: true).",
                },
                "action_ref": {
                    "type": "string",
                    "description": "Optional action ref for YOIMIYA66/readme-craft@<ref> (default: v1).",
                },
                "pre_commit_rev": {
                    "type": "string",
                    "description": "Optional hook revision for .pre-commit-config.yaml (default: current version tag).",
                },
                "force": {
                    "type": "boolean",
                    "default": False,
                    "description": "Overwrite existing workflow and pre-commit config files (default: false).",
                },
                "dry_run": {
                    "type": "boolean",
                    "default": True,
                    "description": "Preview planned files without creating directories or writing files (SAFETY DEFAULT: true).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "generate_banner",
        "description": (
            "Generate <10 KB dual-theme Cover Banner, transparent Lockup, animated Install Pill, "
            "or Sponsor Card SVG strings plus a ready-to-paste <picture> Markdown snippet. "
            "Read-only string return by default; writes files only if out_stem is explicitly provided."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "enum": list(make_banner.MODES),
                    "default": "cover",
                    "description": "Banner asset mode (default: cover).",
                },
                "title": {
                    "type": "string",
                    "description": "Primary title or sponsor name.",
                },
                "subtitle": {
                    "type": "string",
                    "default": "",
                    "description": "Optional secondary tagline or sponsor description.",
                },
                "command": {
                    "type": "string",
                    "default": "pip install my-tool",
                    "description": "Terminal command string (used in install-pill mode).",
                },
                "style": {
                    "type": "string",
                    "enum": list(make_banner.COVER_STYLES),
                    "default": "editorial-glass",
                    "description": "Visual style for cover mode (default: editorial-glass).",
                },
                "palette": {
                    "type": "string",
                    "enum": list(make_icon.PALETTES.keys()),
                    "default": "cyan",
                    "description": "Paired Light/Dark color palette (default: cyan).",
                },
                "preset": {
                    "type": "string",
                    "enum": ["none", *make_icon.PRESETS],
                    "default": "readme",
                    "description": "Embedded frameless Brand Mark preset or 'none' (default: readme).",
                },
                "theme": {
                    "type": "string",
                    "enum": ["both", "dark", "light"],
                    "default": "both",
                    "description": "SVG theme output: both, dark, or light (default: both).",
                },
                "lang": {
                    "type": "string",
                    "enum": list(make_banner.LANGS),
                    "default": "en",
                    "description": "Typography language stack & width calibration: en or zh (default: en).",
                },
                "pills": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional highlight pills (up to 3 for cover; first used for sponsor-card).",
                },
                "placeholder": {
                    "type": "boolean",
                    "default": False,
                    "description": "Emit dashed-border sponsor CTA placeholder card (sponsor-card mode).",
                },
                "out_stem": {
                    "type": "string",
                    "description": "Optional relative file path stem (confined inside base_dir; no '..' or absolute paths) to write SVG file(s) to disk. Omit for read-only return.",
                },
                "base_dir": {
                    "type": "string",
                    "default": ".",
                    "description": "Base workspace directory confining out_stem writes (default: '.').",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "generate_brand_mark",
        "description": (
            "Generate frameless Brand Mark, Mono-Geek, or squircle App Icon SVGs plus a "
            "ready-to-paste <picture> Markdown snippet. Read-only string return by default; "
            "writes files only if out_stem is explicitly provided."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {
                    "type": "string",
                    "enum": list(make_icon.PRESETS),
                    "default": "readme",
                    "description": "Geometric vector preset (default: readme).",
                },
                "palette": {
                    "type": "string",
                    "enum": list(make_icon.PALETTES.keys()),
                    "default": "cyan",
                    "description": "Paired Light/Dark color palette (default: cyan).",
                },
                "icon_mode": {
                    "type": "string",
                    "enum": list(make_icon.ICON_MODES),
                    "default": "brand-mark",
                    "description": "Vector craft mode: brand-mark, mono-geek, or app-icon (default: brand-mark).",
                },
                "theme": {
                    "type": "string",
                    "enum": ["both", "dark", "light"],
                    "default": "both",
                    "description": "SVG theme output: both, dark, or light (default: both).",
                },
                "monogram": {
                    "type": "string",
                    "default": "RC",
                    "description": "Optional 1-3 character monogram (used when preset='monogram').",
                },
                "out_stem": {
                    "type": "string",
                    "description": "Optional relative file path stem (confined inside base_dir; no '..' or absolute paths) to write SVG file(s) to disk. Omit for read-only return.",
                },
                "base_dir": {
                    "type": "string",
                    "default": ".",
                    "description": "Base workspace directory confining out_stem writes (default: '.').",
                },
            },
            "additionalProperties": False,
        },
    },
]


def _expect_str(args: dict[str, Any], key: str, default: str | None = None, *, allow_none: bool = False) -> str | None:
    if key not in args or args[key] is None:
        if allow_none or default is not None:
            return default
        raise ValueError(f"Missing required string argument '{key}'.")
    val = args[key]
    if not isinstance(val, str):
        raise ValueError(f"Argument '{key}' must be a string, got {type(val).__name__}.")
    return val


def _expect_bool(args: dict[str, Any], key: str, default: bool) -> bool:
    if key not in args or args[key] is None:
        return default
    val = args[key]
    if not isinstance(val, bool):
        raise ValueError(f"Argument '{key}' must be a boolean, got {type(val).__name__}.")
    return val


def _expect_int(args: dict[str, Any], key: str, default: int) -> int:
    if key not in args or args[key] is None:
        return default
    val = args[key]
    if isinstance(val, bool) or not isinstance(val, int):
        raise ValueError(f"Argument '{key}' must be an integer, got {type(val).__name__}.")
    return val


def _expect_str_list(args: dict[str, Any], key: str) -> list[str] | None:
    if key not in args or args[key] is None:
        return None
    val = args[key]
    if not isinstance(val, list) or not all(isinstance(item, str) for item in val):
        raise ValueError(f"Argument '{key}' must be an array of strings.")
    return list(val)


def _check_unknown_args(args: dict[str, Any], allowed: frozenset[str], tool_name: str) -> None:
    unknown = sorted(set(args.keys()) - allowed)
    if unknown:
        raise ValueError(f"Unknown argument(s) for '{tool_name}': {', '.join(unknown)}.")


def _tool_scan_repo(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(args, frozenset({"path", "probe_cli"}), "scan_repo")
    path_str = _expect_str(args, "path", ".")
    assert path_str is not None
    probe_cli = _expect_bool(args, "probe_cli", False)
    return scan_repo.scan_repository(Path(path_str), probe_cli=probe_cli)


def _tool_score_readme(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(args, frozenset({"target", "ref", "include_markdown"}), "score_readme")
    target = _expect_str(args, "target", ".")
    assert target is not None
    ref = _expect_str(args, "ref", None, allow_none=True)
    include_markdown = _expect_bool(args, "include_markdown", True)
    report = score_readme.score_repository(target, ref=ref)
    result = dict(report)
    if include_markdown:
        result["markdown"] = score_readme.format_markdown_report(report)
    return result


def _tool_compare_readmes(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(
        args,
        frozenset({"target_a", "target_b", "ref_a", "ref_b", "include_markdown"}),
        "compare_readmes",
    )
    target_a = _expect_str(args, "target_a", ".")
    assert target_a is not None
    target_b = _expect_str(args, "target_b")
    assert target_b is not None
    ref_a = _expect_str(args, "ref_a", None, allow_none=True)
    ref_b = _expect_str(args, "ref_b", None, allow_none=True)
    include_markdown = _expect_bool(args, "include_markdown", True)
    report_a = score_readme.score_repository(target_a, ref=ref_a)
    report_b = score_readme.score_repository(target_b, ref=ref_b)
    cmp = score_readme.compare_reports(report_a, report_b)
    result = dict(cmp)
    if include_markdown:
        result["markdown"] = score_readme.format_compare_markdown(cmp)
    return result


def _tool_lint_readme(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(
        args,
        frozenset({"path", "strict", "allow_static_shields", "no_archify_freshness"}),
        "lint_readme",
    )
    path_str = _expect_str(args, "path", ".")
    assert path_str is not None
    strict = _expect_bool(args, "strict", True)
    allow_static_explicit = "allow_static_shields" in args and args["allow_static_shields"] is not None
    allow_static_arg = _expect_bool(args, "allow_static_shields", False)
    no_archify_freshness = _expect_bool(args, "no_archify_freshness", False)

    repo_root = Path(path_str).resolve()
    if not repo_root.is_dir():
        raise FileNotFoundError(f"Repository directory does not exist: {path_str}")

    cfg = lint_readme.load_lint_config(repo_root)
    max_gif_mb = float(cfg.get("max_gif_mb", 3.0))
    max_svg_kb = float(cfg.get("max_svg_kb", 1024.0))
    max_total_media_mb = float(cfg.get("max_total_media_mb", 25.0))
    max_hero_badges = int(cfg.get("max_hero_badges", 8))
    allow_static_shields = allow_static_arg if allow_static_explicit else bool(cfg.get("allow_static_shields", False))
    config_disabled: set[str] = {
        lint_readme._normalize_rule_code(str(c)) for c in (cfg.get("disabled_rules") or []) if str(c).strip()
    }

    readmes = lint_readme.discover_readmes(repo_root)
    if not readmes:
        raise FileNotFoundError(f"No README*.md files found in {path_str}")

    all_findings: list[lint_readme.Finding] = []
    all_svgs: set[Path] = set()
    file_suppressions_by_rel: dict[str, set[str]] = {}

    for rm in readmes:
        rel_name = rm.relative_to(repo_root).as_posix()
        rm_file_sup, _ = lint_readme.parse_inline_suppressions(rm.read_text(encoding="utf-8"))
        if rm_file_sup:
            file_suppressions_by_rel[rel_name] = rm_file_sup
        f_list, svgs, _ = lint_readme.audit_single_readme(
            rm,
            repo_root,
            max_gif_mb=max_gif_mb,
            max_svg_kb=max_svg_kb,
            max_hero_badges=max_hero_badges,
            allow_static_shields=allow_static_shields,
            check_hygiene=True,
        )
        all_findings.extend(f_list)
        all_svgs.update(svgs)

    all_findings.extend(lint_readme.audit_referenced_svgs(all_svgs, repo_root))
    all_findings.extend(lint_readme.audit_bilingual_parity(readmes, repo_root))

    assets_dir = repo_root / "docs" / "assets"
    if assets_dir.is_dir():
        media_exts = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".svg"}
        total_media_bytes = sum(
            p.stat().st_size for p in assets_dir.rglob("*") if p.is_file() and p.suffix.lower() in media_exts
        )
        if total_media_bytes > max_total_media_mb * 1024 * 1024:
            all_findings.append(
                lint_readme.Finding(
                    "warn",
                    "media/total-budget",
                    "docs/assets",
                    f"Total tracked media in docs/assets is {total_media_bytes / (1024 * 1024):.1f} MB "
                    f"(> {max_total_media_mb:.1f} MB budget); compress GIFs or host large videos via GitHub attachments.",
                )
            )

    if not no_archify_freshness and (
        (repo_root / ".archify").is_dir() or (repo_root / "docs" / "archify").is_dir()
    ):
        fresh = archify_bridge.check_spec_freshness(repo_root)
        for item in fresh.get("findings", []):
            all_findings.append(
                lint_readme.Finding(
                    item.get("level", "warn"),
                    item.get("code", "archify/spec-stale"),
                    item.get("spec", ".archify"),
                    item.get("message", "Archify spec drift detected."),
                )
            )

    if config_disabled or file_suppressions_by_rel:
        filtered: list[lint_readme.Finding] = []
        for f in all_findings:
            norm_code = lint_readme._normalize_rule_code(f.code)
            if "all" in config_disabled or "*" in config_disabled or norm_code in config_disabled:
                continue
            per_file = file_suppressions_by_rel.get(f.file, set())
            if "all" in per_file or "*" in per_file or norm_code in per_file:
                continue
            filtered.append(f)
        all_findings = filtered

    errors = [f for f in all_findings if f.level == "error"]
    warns = [f for f in all_findings if f.level == "warn"]
    failed = bool(errors) or (strict and bool(warns))

    return {
        "ok": not failed,
        "strict": strict,
        "filesChecked": [p.relative_to(repo_root).as_posix() for p in readmes],
        "svgsAudited": len(all_svgs),
        "errorCount": len(errors),
        "warnCount": len(warns),
        "findings": [asdict(f) for f in all_findings],
    }


def _tool_fix_readme(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(args, frozenset({"path", "only", "with_llms_txt", "dry_run"}), "fix_readme")
    path_str = _expect_str(args, "path", ".")
    assert path_str is not None
    only_list = _expect_str_list(args, "only")
    with_llms_txt = _expect_bool(args, "with_llms_txt", False)
    # CRITICAL SAFETY DEFAULT: dry_run MUST default to True
    dry_run = _expect_bool(args, "dry_run", True)

    only_set: set[str] | None = None
    if only_list is not None:
        only_set = {item.strip().lower() for item in only_list if item.strip()}
        if not only_set:
            raise ValueError("Argument 'only' cannot be an empty array; omit it or specify valid fixer names.")

    return fix_readme.fix_repository(
        Path(path_str),
        only=only_set,
        with_llms_txt=with_llms_txt,
        dry_run=dry_run,
    )


def _tool_setup_ci(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(
        args,
        frozenset(
            {
                "path",
                "only",
                "mode",
                "min_score",
                "comment_pr",
                "action_ref",
                "pre_commit_rev",
                "force",
                "dry_run",
            }
        ),
        "setup_ci",
    )
    path_str = _expect_str(args, "path", ".")
    assert path_str is not None
    only = _expect_str(args, "only", "all") or "all"
    if only not in ("all", "workflow", "pre-commit"):
        raise ValueError(f"Unsupported 'only' value: {only!r}")
    mode = _expect_str(args, "mode", "score") or "score"
    if mode not in ("score", "lint", "sync-check"):
        raise ValueError(f"Unsupported 'mode' value: {mode!r}")
    min_score = _expect_int(args, "min_score", setup_ci.DEFAULT_MIN_SCORE)
    if not 0 <= min_score <= 100:
        raise ValueError("Argument 'min_score' must be between 0 and 100.")
    comment_pr = _expect_bool(args, "comment_pr", True)
    action_ref = _expect_str(args, "action_ref", None, allow_none=True)
    pre_commit_rev = _expect_str(args, "pre_commit_rev", None, allow_none=True)
    force = _expect_bool(args, "force", False)
    # CRITICAL SAFETY DEFAULT: dry_run MUST default to True
    dry_run = _expect_bool(args, "dry_run", True)

    extra: dict[str, Any] = {}
    if action_ref is not None:
        extra["action_ref"] = action_ref
    if pre_commit_rev is not None:
        extra["pre_commit_rev"] = pre_commit_rev

    return setup_ci.setup_ci(
        Path(path_str),
        only=only,
        mode=mode,
        min_score=min_score,
        comment_pr=comment_pr,
        force=force,
        dry_run=dry_run,
        **extra,
    )


def _svg_width(svg_text: str) -> int | None:
    m = re.search(r'\bwidth="(\d+)"', svg_text)
    return int(m.group(1)) if m else None


def _resolve_safe_out_paths(out_stem: str, base_dir: str, theme: str) -> tuple[list[tuple[str, Path, str]], str]:
    """Resolve and confine out_stem strictly inside base_dir (rejecting absolute paths, drives, NUL, and '..')."""
    if not out_stem or not out_stem.strip():
        raise ValueError("out_stem must be a non-empty relative path.")
    if "\x00" in out_stem:
        raise ValueError("out_stem contains illegal NUL byte.")
    norm = out_stem.strip().replace("\\", "/")
    if norm.startswith("/") or re.match(r"^[A-Za-z]:", norm):
        raise ValueError("out_stem must be a relative path confined inside base_dir (absolute paths are not allowed).")
    raw_parts = [part for part in norm.split("/") if part not in ("", ".")]
    if not raw_parts or any(part == ".." for part in raw_parts):
        raise ValueError("out_stem must not contain '..' traversal segments.")

    root = Path(base_dir).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"base_dir does not exist: {base_dir}")

    rel_norm = "/".join(raw_parts)
    rel_stem = rel_norm[:-4] if rel_norm.lower().endswith(".svg") else rel_norm
    if not rel_stem or rel_stem.endswith("/"):
        raise ValueError("out_stem must include a filename stem.")

    def _confine(rel_posix: str) -> Path:
        dest = (root / rel_posix).resolve()
        try:
            dest.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"out_stem escapes base_dir: {out_stem}") from exc
        return dest

    if theme == "both":
        dark_rel = f"{rel_stem}-dark.svg"
        light_rel = f"{rel_stem}-light.svg"
        return [("dark", _confine(dark_rel), dark_rel), ("light", _confine(light_rel), light_rel)], rel_stem
    single_rel = rel_norm if rel_norm.lower().endswith(".svg") else f"{rel_stem}.svg"
    return [(theme, _confine(single_rel), single_rel)], rel_stem


def _tool_generate_banner(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(
        args,
        frozenset(
            {
                "mode",
                "title",
                "subtitle",
                "command",
                "style",
                "palette",
                "preset",
                "theme",
                "lang",
                "pills",
                "placeholder",
                "out_stem",
                "base_dir",
            }
        ),
        "generate_banner",
    )
    mode = _expect_str(args, "mode", "cover")
    assert mode is not None
    if mode not in make_banner.MODES:
        raise ValueError(f"mode must be one of {make_banner.MODES}, got {mode!r}")

    title_raw = _expect_str(args, "title", None, allow_none=True)
    subtitle = _expect_str(args, "subtitle", "") or ""
    command = _expect_str(args, "command", "pip install my-tool") or "pip install my-tool"
    style = _expect_str(args, "style", "editorial-glass") or "editorial-glass"
    palette = _expect_str(args, "palette", "cyan") or "cyan"
    preset = _expect_str(args, "preset", "readme") or "readme"
    theme = _expect_str(args, "theme", "both") or "both"
    lang = _expect_str(args, "lang", "en") or "en"
    pills = _expect_str_list(args, "pills") or []
    placeholder = _expect_bool(args, "placeholder", False)
    out_stem = _expect_str(args, "out_stem", None, allow_none=True)
    base_dir = _expect_str(args, "base_dir", ".") or "."

    if theme not in ("both", "dark", "light"):
        raise ValueError(f"theme must be 'both', 'dark', or 'light', got {theme!r}")
    if style not in make_banner.COVER_STYLES:
        raise ValueError(f"style must be one of {make_banner.COVER_STYLES}, got {style!r}")
    if palette not in make_icon.PALETTES:
        raise ValueError(f"palette must be one of {tuple(make_icon.PALETTES)}, got {palette!r}")
    if preset != "none" and preset not in make_icon.PRESETS:
        raise ValueError(f"preset must be 'none' or one of {make_icon.PRESETS}, got {preset!r}")
    if lang not in make_banner.LANGS:
        raise ValueError(f"lang must be one of {make_banner.LANGS}, got {lang!r}")

    preset_arg = None if preset == "none" else preset
    eff_title = (
        title_raw
        if title_raw is not None
        else ("" if (mode == "sponsor-card" and placeholder) else "My Project")
    )
    sponsor_pill = pills[0] if pills else ""

    def _render_one(theme_name: str) -> str:
        if mode == "cover":
            return make_banner.render_cover_svg(
                title=eff_title,
                subtitle=subtitle,
                pills=pills,
                style=style,
                theme=theme_name,
                palette=palette,
                preset=preset_arg,
                lang=lang,
            )
        if mode == "lockup":
            return make_banner.render_lockup_banner_svg(
                title=eff_title,
                subtitle=subtitle,
                theme=theme_name,
                palette=palette,
                preset=preset_arg or "readme",
                lang=lang,
            )
        if mode == "install-pill":
            return make_banner.render_install_pill_svg(
                command=command,
                theme=theme_name,
                palette=palette,
            )
        if mode == "sponsor-card":
            return make_banner.render_sponsor_card_svg(
                title=eff_title,
                subtitle=subtitle,
                pill=sponsor_pill,
                theme=theme_name,
                palette=palette,
                preset=preset_arg,
                placeholder=placeholder,
                lang=lang,
            )
        raise ValueError(f"Unsupported mode: {mode!r}")

    if mode == "install-pill":
        alt_text = f"$ {command}"
    elif mode == "sponsor-card" and placeholder and not eff_title:
        alt_text = "您的品牌 Logo" if lang == "zh" else "Your logo here"
    else:
        alt_text = eff_title or "Banner"

    themes_to_render = ("dark", "light") if theme == "both" else (theme,)
    svgs: dict[str, str] = {t: _render_one(t) for t in themes_to_render}
    sizes_bytes: dict[str, int] = {t: len(svg.encode("utf-8")) for t, svg in svgs.items()}

    img_width: int | None = None
    if mode in ("sponsor-card", "install-pill"):
        first_svg = next(iter(svgs.values()))
        img_width = _svg_width(first_svg)

    written_files: list[str] = []
    if out_stem:
        targets, _ = _resolve_safe_out_paths(out_stem, base_dir, theme)
        for t_key, dest_path, rel_posix in targets:
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_text(svgs[t_key], encoding="utf-8", newline="\n")
            written_files.append(rel_posix)
        if theme == "both":
            snippet = make_banner.render_picture_snippet(
                targets[1][2], targets[0][2], alt_text, width=img_width
            )
        else:
            w_attr = f' width="{img_width}"' if img_width else ""
            snippet = f'<img src="{make_banner._esc_attr(targets[0][2])}" alt="{make_banner._esc_attr(alt_text)}"{w_attr} />'
    else:
        default_stem = f"docs/assets/{mode}"
        if theme == "both":
            snippet = make_banner.render_picture_snippet(
                f"{default_stem}-light.svg", f"{default_stem}-dark.svg", alt_text, width=img_width
            )
        else:
            w_attr = f' width="{img_width}"' if img_width else ""
            snippet = f'<img src="{default_stem}-{theme}.svg" alt="{make_banner._esc_attr(alt_text)}"{w_attr} />'

    return {
        "mode": mode,
        "style": style if mode == "cover" else None,
        "palette": palette,
        "preset": preset_arg,
        "theme": theme,
        "lang": lang,
        "written": bool(written_files),
        "written_files": written_files,
        "sizes_bytes": sizes_bytes,
        "snippet": snippet,
        "svgs": svgs,
    }


def _tool_generate_brand_mark(args: dict[str, Any]) -> dict[str, Any]:
    _check_unknown_args(
        args,
        frozenset({"preset", "palette", "icon_mode", "theme", "monogram", "out_stem", "base_dir"}),
        "generate_brand_mark",
    )
    preset = _expect_str(args, "preset", "readme") or "readme"
    palette = _expect_str(args, "palette", "cyan") or "cyan"
    icon_mode = _expect_str(args, "icon_mode", "brand-mark") or "brand-mark"
    theme = _expect_str(args, "theme", "both") or "both"
    monogram = _expect_str(args, "monogram", "RC") or "RC"
    out_stem = _expect_str(args, "out_stem", None, allow_none=True)
    base_dir = _expect_str(args, "base_dir", ".") or "."

    if preset not in make_icon.PRESETS:
        raise ValueError(f"preset must be one of {make_icon.PRESETS}, got {preset!r}")
    if palette not in make_icon.PALETTES:
        raise ValueError(f"palette must be one of {tuple(make_icon.PALETTES)}, got {palette!r}")
    if icon_mode not in make_icon.ICON_MODES:
        raise ValueError(f"icon_mode must be one of {make_icon.ICON_MODES}, got {icon_mode!r}")
    if theme not in ("both", "dark", "light"):
        raise ValueError(f"theme must be 'both', 'dark', or 'light', got {theme!r}")

    label = f"{preset} {icon_mode}"
    themes_to_render = ("dark", "light") if theme == "both" else (theme,)
    svgs: dict[str, str] = {
        t: make_icon.render_icon_svg(
            preset=preset,
            palette=palette,
            surface=t,
            label=label,
            text=monogram,
            icon_mode=icon_mode,
        )
        for t in themes_to_render
    }
    sizes_bytes: dict[str, int] = {t: len(svg.encode("utf-8")) for t, svg in svgs.items()}

    written_files: list[str] = []
    if out_stem:
        targets, _ = _resolve_safe_out_paths(out_stem, base_dir, theme)
        for t_key, dest_path, rel_posix in targets:
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_text(svgs[t_key], encoding="utf-8", newline="\n")
            written_files.append(rel_posix)
        if theme == "both":
            snippet = make_banner.render_picture_snippet(
                targets[1][2], targets[0][2], label, width=64
            )
        else:
            snippet = f'<img src="{make_banner._esc_attr(targets[0][2])}" alt="{make_banner._esc_attr(label)}" width="64" />'
    else:
        default_stem = f"docs/assets/{icon_mode}"
        if theme == "both":
            snippet = make_banner.render_picture_snippet(
                f"{default_stem}-light.svg", f"{default_stem}-dark.svg", label, width=64
            )
        else:
            snippet = f'<img src="{default_stem}-{theme}.svg" alt="{make_banner._esc_attr(label)}" width="64" />'

    return {
        "preset": preset,
        "palette": palette,
        "icon_mode": icon_mode,
        "theme": theme,
        "monogram": monogram,
        "written": bool(written_files),
        "written_files": written_files,
        "sizes_bytes": sizes_bytes,
        "snippet": snippet,
        "svgs": svgs,
    }


TOOL_HANDLERS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "scan_repo": _tool_scan_repo,
    "score_readme": _tool_score_readme,
    "compare_readmes": _tool_compare_readmes,
    "lint_readme": _tool_lint_readme,
    "fix_readme": _tool_fix_readme,
    "setup_ci": _tool_setup_ci,
    "generate_banner": _tool_generate_banner,
    "generate_brand_mark": _tool_generate_brand_mark,
}


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": req_id, "error": err}


class MCPServer:
    """Zero-dependency JSON-RPC 2.0 MCP server exposing readme-craft tools."""

    def __init__(self) -> None:
        self.initialized = False
        self.negotiated_protocol = DEFAULT_PROTOCOL_VERSION

    def list_tools(self) -> list[dict[str, Any]]:
        return list(TOOL_DEFINITIONS)

    def handle_message(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        """Process one parsed JSON-RPC 2.0 message dict; return response dict or None for notifications."""
        if not isinstance(msg, dict):
            return _jsonrpc_error(None, ERR_INVALID_REQUEST, "Invalid Request: message must be a JSON object.")

        has_id = "id" in msg
        req_id = msg.get("id")

        if msg.get("jsonrpc") != "2.0":
            return _jsonrpc_error(req_id if has_id else None, ERR_INVALID_REQUEST, "Invalid Request: jsonrpc must be '2.0'.")

        method = msg.get("method")
        if not isinstance(method, str) or not method:
            return _jsonrpc_error(req_id if has_id else None, ERR_INVALID_REQUEST, "Invalid Request: missing method string.")

        # JSON-RPC 2.0 notifications omit "id" and must never emit a response.
        if not has_id:
            if method == "notifications/initialized":
                self.initialized = True
            return None

        params = msg.get("params")
        if params is None:
            params = {}
        elif not isinstance(params, dict):
            return _jsonrpc_error(req_id, ERR_INVALID_PARAMS, "Invalid params: expected JSON object.")

        if method == "initialize":
            client_ver = params.get("protocolVersion")
            if isinstance(client_ver, str) and client_ver in SUPPORTED_PROTOCOL_VERSIONS:
                self.negotiated_protocol = client_ver
            else:
                self.negotiated_protocol = DEFAULT_PROTOCOL_VERSION
            return _jsonrpc_result(
                req_id,
                {
                    "protocolVersion": self.negotiated_protocol,
                    "capabilities": {"tools": {}},
                    "serverInfo": {
                        "name": SERVER_NAME,
                        "version": SERVER_VERSION,
                    },
                },
            )

        if method == "ping":
            return _jsonrpc_result(req_id, {})

        if method == "tools/list":
            return _jsonrpc_result(req_id, {"tools": self.list_tools()})

        if method == "tools/call":
            tool_name = params.get("name")
            if not isinstance(tool_name, str) or not tool_name:
                return _jsonrpc_error(req_id, ERR_INVALID_PARAMS, "Invalid params: 'name' must be a non-empty string.")
            handler = TOOL_HANDLERS.get(tool_name)
            if handler is None:
                return _jsonrpc_error(req_id, ERR_INVALID_PARAMS, f"Unknown tool: {tool_name}")

            tool_args = params.get("arguments")
            if tool_args is None:
                tool_args = {}
            elif not isinstance(tool_args, dict):
                return _jsonrpc_error(req_id, ERR_INVALID_PARAMS, "Invalid params: 'arguments' must be a JSON object.")

            try:
                payload = handler(tool_args)
                return _jsonrpc_result(
                    req_id,
                    {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(payload, ensure_ascii=False, indent=2),
                            }
                        ],
                        "isError": False,
                    },
                )
            except Exception as exc:  # noqa: BLE001 - isolate tool failures inside MCP tool result
                return _jsonrpc_result(
                    req_id,
                    {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps({"error": str(exc), "tool": tool_name}, ensure_ascii=False, indent=2),
                            }
                        ],
                        "isError": True,
                    },
                )

        return _jsonrpc_error(req_id, ERR_METHOD_NOT_FOUND, f"Method not found: {method}")

    def serve(self, in_stream: TextIO, out_stream: TextIO) -> None:
        """Read newline-delimited JSON-RPC 2.0 messages from in_stream and write responses to out_stream."""
        for raw_line in in_stream:
            line = raw_line.strip()
            if not line:
                continue
            try:
                parsed = json.loads(line)
            except json.JSONDecodeError as exc:
                response: dict[str, Any] | None = _jsonrpc_error(None, ERR_PARSE, f"Parse error: {exc.msg}")
            else:
                if not isinstance(parsed, dict):
                    response = _jsonrpc_error(None, ERR_INVALID_REQUEST, "Invalid Request: JSON-RPC message must be an object.")
                else:
                    response = self.handle_message(parsed)

            if response is not None:
                out_stream.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
                out_stream.flush()


def serve_stdio() -> int:
    """Start the MCP server on UTF-8 stdin/stdout."""
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    server = MCPServer()
    try:
        server.serve(sys.stdin, sys.stdout)
    except KeyboardInterrupt:
        return 0
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Zero-dependency stdio MCP Server for readme-craft (JSON-RPC 2.0)."
    )
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="Print the JSON catalog of exposed MCP tools to stdout and exit 0.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="store_true",
        help="Print MCP server name and version and exit 0.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.version:
        print(f"{SERVER_NAME} {SERVER_VERSION}")
        return 0
    if args.list_tools:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(TOOL_DEFINITIONS, indent=2, ensure_ascii=False))
        return 0
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
