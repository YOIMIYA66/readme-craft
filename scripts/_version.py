"""Single source of truth for resolving the readme-craft package version."""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import tomllib  # type: ignore[import-not-found]
except ImportError:  # Python 3.10 fallback
    tomllib = None  # type: ignore[assignment]

_VERSION_LINE_RE = re.compile(r'^version\s*=\s*["\']([^"\']+)["\']')


def _from_readme_craft() -> str | None:
    repo_root = Path(__file__).resolve().parent.parent
    for attempt in range(2):
        try:
            import readme_craft  # noqa: PLC0415
        except Exception:
            if attempt == 0 and str(repo_root) not in sys.path:
                sys.path.insert(0, str(repo_root))
            continue
        version = getattr(readme_craft, "__version__", None)
        if isinstance(version, str) and version.strip():
            return version.strip()
        return None
    return None


def _from_pyproject() -> str | None:
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    try:
        raw_text = pyproject.read_text(encoding="utf-8")
    except OSError:
        return None
    if tomllib is not None:
        try:
            parsed = tomllib.loads(raw_text)
        except ValueError:
            parsed = {}
        project = parsed.get("project") if isinstance(parsed, dict) else None
        if isinstance(project, dict):
            version = project.get("version")
            if isinstance(version, str) and version.strip():
                return version.strip()
    in_project = False
    for raw in raw_text.splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            in_project = line == "[project]"
            continue
        if in_project:
            match = _VERSION_LINE_RE.match(line)
            if match:
                return match.group(1)
    return None


def resolve_version(default: str = "1.9.0") -> str:
    """Resolve package version from readme_craft, pyproject.toml, or the given fallback."""
    return _from_readme_craft() or _from_pyproject() or default


__all__ = ["resolve_version"]
