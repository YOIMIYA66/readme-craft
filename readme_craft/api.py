"""Typed, zero-dependency public Python API for readme-craft.

Internal scripts are located via the packaged ``_scripts`` directory (or the
in-repo ``scripts`` directory) and loaded lazily on first use, so importing
``readme_craft`` stays instant and side-effect free.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

_SCRIPT_CACHE: dict[str, Any] = {}


def _find_scripts_dir() -> Path:
    here = Path(__file__).resolve().parent
    for cand in (here / "_scripts", here.parent / "scripts", here / "scripts"):
        if cand.is_dir() and (cand / "lint_readme.py").is_file():
            return cand
    raise FileNotFoundError("Could not locate readme-craft 'scripts/' directory.")


def _load_script(script_name: str) -> Any:
    cached = _SCRIPT_CACHE.get(script_name)
    if cached is not None:
        return cached
    scripts_dir = _find_scripts_dir()
    script_path = scripts_dir / script_name
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    mod_name = f"_readme_craft_api_{script_path.stem}"
    mod = sys.modules.get(mod_name)
    if mod is None:
        spec = importlib.util.spec_from_file_location(mod_name, script_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load script: {script_path}")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[mod_name] = mod
        spec.loader.exec_module(mod)
    _SCRIPT_CACHE[script_name] = mod
    return mod


def score(target: str | Path = ".", *, ref: str | None = None) -> dict[str, Any]:
    """Score a local repository directory or remote GitHub repo (0-100 across 6 dimensions)."""
    score_readme = _load_script("score_readme.py")
    return score_readme.score_repository(target, ref=ref)


def compare(
    target_a: str | Path,
    target_b: str | Path,
    *,
    ref_a: str | None = None,
    ref_b: str | None = None,
) -> dict[str, Any]:
    """Compare two README targets head-to-head across overall score and all 6 dimensions."""
    score_readme = _load_script("score_readme.py")
    report_a = score_readme.score_repository(target_a, ref=ref_a)
    report_b = score_readme.score_repository(target_b, ref=ref_b)
    cmp = score_readme.compare_reports(report_a, report_b)
    result = dict(cmp)
    result["markdown"] = score_readme.format_compare_markdown(cmp)
    return result


def lint(
    repo_root: str | Path = ".",
    *,
    strict: bool = True,
    allow_static_shields: bool = False,
    no_archify_freshness: bool = False,
) -> dict[str, Any]:
    """Run the read-only README integrity, Camo/CSP, freshness, and parity linter."""
    lint_readme = _load_script("lint_readme.py")
    return lint_readme.lint_repository(
        Path(repo_root),
        strict=strict,
        allow_static_shields=allow_static_shields or None,
        no_archify_freshness=no_archify_freshness,
    )


def fix(
    repo_root: str | Path = ".",
    *,
    only: set[str] | list[str] | None = None,
    with_llms_txt: bool = False,
    dry_run: bool = True,
    no_score: bool = False,
) -> dict[str, Any]:
    """Run mechanical README fixers (SAFETY DEFAULT: dry_run=True makes zero disk mutations)."""
    fix_readme = _load_script("fix_readme.py")
    only_set: set[str] | None = None
    if only is not None:
        only_set = {str(item).strip().lower() for item in only if str(item).strip()}
        if not only_set:
            raise ValueError("Argument 'only' cannot be empty; omit it or specify valid fixer names.")
    return fix_readme.fix_repository(
        Path(repo_root),
        only=only_set,
        with_llms_txt=with_llms_txt,
        dry_run=dry_run,
        no_score=no_score,
    )


def scan(target: str | Path = ".", *, probe_cli: bool = False) -> dict[str, Any]:
    """Extract ground-truth repository metadata, CLI entrypoints, and install channels (read-only)."""
    scan_repo = _load_script("scan_repo.py")
    return scan_repo.scan_repository(Path(target), probe_cli=probe_cli)


def setup_ci(
    target: str | Path = ".",
    *,
    only: str = "all",
    mode: str = "score",
    min_score: int = 80,
    comment_pr: bool = True,
    action_ref: str = "v1",
    pre_commit_rev: str | None = None,
    force: bool = False,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Scaffold GitHub Actions workflow and/or pre-commit config (SAFETY DEFAULT: dry_run=True)."""
    setup_ci_mod = _load_script("setup_ci.py")
    kwargs: dict[str, Any] = {
        "only": only,
        "mode": mode,
        "min_score": min_score,
        "comment_pr": comment_pr,
        "action_ref": action_ref,
        "force": force,
        "dry_run": dry_run,
    }
    if pre_commit_rev is not None:
        kwargs["pre_commit_rev"] = pre_commit_rev
    return setup_ci_mod.setup_ci(Path(target), **kwargs)
