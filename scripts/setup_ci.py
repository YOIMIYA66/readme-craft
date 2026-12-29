#!/usr/bin/env python3
"""Zero-dependency scaffold for readme-craft GitHub Actions & pre-commit CI.

Generates a ready-to-run `.github/workflows/readme-audit.yml` and/or
`.pre-commit-config.yaml` inside any target repository without clobbering
existing user configuration unless `--force` is passed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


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


ACTION_REPO = "YOIMIYA66/readme-craft"
WORKFLOW_RELPATH = ".github/workflows/readme-audit.yml"
PRECOMMIT_RELPATH = ".pre-commit-config.yaml"
REF_RE = re.compile(r"^[A-Za-z0-9._/-]{1,64}$")
WATCH_PATHS = (
    "README*.md",
    "docs/assets/**",
    "llms.txt",
    ".archify/**",
    "docs/archify/**",
)
DEFAULT_ACTION_REF = "v1"
DEFAULT_PRE_COMMIT_REV = f"v{_resolve_version()}"
DEFAULT_MIN_SCORE = 80


def is_safe_ref(ref: str) -> bool:
    return isinstance(ref, str) and bool(REF_RE.fullmatch(ref)) and ".." not in ref


def render_workflow(
    *,
    mode: str = "score",
    min_score: int = DEFAULT_MIN_SCORE,
    comment_pr: bool = True,
    action_ref: str = DEFAULT_ACTION_REF,
) -> str:
    if mode not in ("score", "lint", "sync-check"):
        raise ValueError(f"Unsupported mode: {mode!r}")
    if not 0 <= int(min_score) <= 100:
        raise ValueError("min_score must be between 0 and 100")
    if not is_safe_ref(action_ref):
        raise ValueError(f"Unsafe --action-ref value: {action_ref!r}")

    path_lines = "\n".join(f'      - "{pattern}"' for pattern in WATCH_PATHS)
    permissions = "  contents: read\n"
    if comment_pr:
        permissions += "  pull-requests: write\n"

    inputs = [
        '          path: "."',
        f'          mode: "{mode}"',
    ]
    if mode == "score":
        inputs.append(f'          min-score: "{int(min_score)}"')
    inputs.append('          strict: "true"')
    inputs.append('          format: "github"')
    if comment_pr:
        inputs.append('          comment-pr: "true"')
    inputs_block = "\n".join(inputs)

    return (
        "name: README Audit\n"
        "\n"
        "on:\n"
        "  push:\n"
        "    paths:\n"
        f"{path_lines}\n"
        "  pull_request:\n"
        "    paths:\n"
        f"{path_lines}\n"
        "  workflow_dispatch:\n"
        "\n"
        "permissions:\n"
        f"{permissions}"
        "\n"
        "jobs:\n"
        "  readme-audit:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - name: Checkout repository\n"
        "        uses: actions/checkout@v4\n"
        "\n"
        "      - name: Run readme-craft\n"
        f"        uses: {ACTION_REPO}@{action_ref}\n"
        "        with:\n"
        f"{inputs_block}\n"
    )


def render_pre_commit_config(*, rev: str = DEFAULT_PRE_COMMIT_REV) -> str:
    if not is_safe_ref(rev):
        raise ValueError(f"Unsafe --pre-commit-rev value: {rev!r}")
    return (
        "# readme-craft pre-commit configuration\n"
        f"# Docs: https://github.com/{ACTION_REPO}\n"
        "repos:\n"
        f"  - repo: https://github.com/{ACTION_REPO}\n"
        f"    rev: {rev}\n"
        "    hooks:\n"
        "      - id: readme-craft-lint\n"
        "      - id: readme-craft-sync-check\n"
        "      # Optional score gate (enforces a minimum README score):\n"
        "      # - id: readme-craft-score\n"
    )


def setup_ci(
    target: str | Path = ".",
    *,
    only: str = "all",
    mode: str = "score",
    min_score: int = DEFAULT_MIN_SCORE,
    comment_pr: bool = True,
    action_ref: str = DEFAULT_ACTION_REF,
    pre_commit_rev: str = DEFAULT_PRE_COMMIT_REV,
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    if only not in ("all", "workflow", "pre-commit"):
        raise ValueError(f"Unsupported --only value: {only!r}")
    if mode not in ("score", "lint", "sync-check"):
        raise ValueError(f"Unsupported --mode value: {mode!r}")
    try:
        min_score_int = int(min_score)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid --min-score value: {min_score!r}") from exc
    if not 0 <= min_score_int <= 100:
        raise ValueError("--min-score must be between 0 and 100")
    if not is_safe_ref(action_ref):
        raise ValueError(
            "--action-ref must match ^[A-Za-z0-9._/-]{1,64}$ and contain no '..'"
        )
    if not is_safe_ref(pre_commit_rev):
        raise ValueError(
            "--pre-commit-rev must match ^[A-Za-z0-9._/-]{1,64}$ and contain no '..'"
        )

    target_path = Path(target)
    if target_path.exists() and not target_path.is_dir():
        raise NotADirectoryError(f"Target is not a directory: {target_path}")

    planned: list[tuple[str, str]] = []
    if only in ("all", "workflow"):
        planned.append(
            (
                WORKFLOW_RELPATH,
                render_workflow(
                    mode=mode,
                    min_score=min_score_int,
                    comment_pr=comment_pr,
                    action_ref=action_ref,
                ),
            )
        )
    if only in ("all", "pre-commit"):
        planned.append((PRECOMMIT_RELPATH, render_pre_commit_config(rev=pre_commit_rev)))

    if not dry_run and not target_path.exists():
        target_path.mkdir(parents=True, exist_ok=True)

    created: list[str] = []
    updated: list[str] = []
    skipped: list[str] = []
    files: list[dict[str, Any]] = []

    for relpath, content in planned:
        dest = target_path / relpath
        exists = dest.exists()
        if exists and not force:
            status = "skipped_exists"
            skipped.append(relpath)
        elif exists:
            if dry_run:
                status = "would_update"
            else:
                dest.write_text(content, encoding="utf-8")
                status = "updated"
            updated.append(relpath)
        else:
            if dry_run:
                status = "would_create"
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
                status = "created"
            created.append(relpath)
        files.append(
            {
                "path": relpath,
                "status": status,
                "bytes": len(content.encode("utf-8")),
            }
        )

    return {
        "target": str(target_path),
        "dry_run": bool(dry_run),
        "created": created,
        "updated": updated,
        "skipped": skipped,
        "files": files,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="readme-craft setup-ci",
        description="Generate a GitHub Actions workflow and/or .pre-commit-config.yaml for readme-craft.",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="Target repository directory (default: current directory).",
    )
    parser.add_argument(
        "--only",
        choices=("all", "workflow", "pre-commit"),
        default="all",
        help="Which files to generate (default: all).",
    )
    parser.add_argument(
        "--mode",
        choices=("score", "lint", "sync-check"),
        default="score",
        help="Action mode written into .github/workflows/readme-audit.yml (default: score).",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=DEFAULT_MIN_SCORE,
        help="Minimum score gate (0-100) used when --mode score (default: 80).",
    )
    parser.add_argument(
        "--no-pr-comment",
        action="store_true",
        help="Disable sticky PR comments and omit pull-requests: write permission.",
    )
    parser.add_argument(
        "--action-ref",
        default=DEFAULT_ACTION_REF,
        help="Action ref for YOIMIYA66/readme-craft@<ref> (default: v1).",
    )
    parser.add_argument(
        "--pre-commit-rev",
        default=DEFAULT_PRE_COMMIT_REV,
        help=f"Hook revision for .pre-commit-config.yaml (default: {DEFAULT_PRE_COMMIT_REV}).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing workflow and pre-commit config files.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned files without creating directories or writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit a compact structured JSON summary to stdout.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    try:
        summary = setup_ci(
            args.target,
            only=args.only,
            mode=args.mode,
            min_score=args.min_score,
            comment_pr=not args.no_pr_comment,
            action_ref=args.action_ref,
            pre_commit_rev=args.pre_commit_rev,
            force=args.force,
            dry_run=args.dry_run,
        )
    except (ValueError, NotADirectoryError) as exc:
        print(f"readme-craft setup-ci: error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))
    else:
        header = "readme-craft setup-ci"
        if summary["dry_run"]:
            header += " (dry-run)"
        print(f"{header} · target={summary['target']}")
        for entry in summary["files"]:
            print(f"  {entry['status']:<14} {entry['path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
