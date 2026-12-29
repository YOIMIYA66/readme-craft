#!/usr/bin/env python3
"""Zero-dependency repository fact extractor for readme-craft.

Inspects a repository using Python 3.10+ stdlib only (`tomllib` on Python 3.11+
with a lightweight TOML fallback on Python 3.10) and emits strictly
repo-evidenced facts without fabricating metadata, badges, or install channels.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

try:
    import tomllib  # type: ignore[import-not-found]
except ModuleNotFoundError:  # Python 3.10
    tomllib = None  # type: ignore[assignment]

SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".tox",
        "dist",
        "build",
        "target",
        "out",
        "vendor",
        ".next",
        ".nuxt",
        ".svelte-kit",
        ".turbo",
        ".idea",
        ".vscode",
        "coverage",
    }
)

EXT_LANGUAGE_MAP: dict[str, str] = {
    ".py": "Python",
    ".pyi": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".rs": "Rust",
    ".go": "Go",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".cs": "C#",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".c": "C",
    ".h": "C",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".scala": "Scala",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".ps1": "PowerShell",
    ".lua": "Lua",
    ".zig": "Zig",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".dart": "Dart",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sql": "SQL",
}

RELEASE_WORKFLOW_MARKERS = (
    "softprops/action-gh-release",
    "gh release create",
    "goreleaser",
    "ncipollo/release-action",
    "actions/create-release",
    "taiki-e/upload-rust-binary-action",
)

SAFE_CMD_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
MAX_LANG_SCAN_FILES = 5000


def _strip_toml_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            return line[:idx]
    return line


def _parse_toml_scalar(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        inner = val[1:-1]
        if val.startswith('"'):
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        return inner
    if val == "true":
        return True
    if val == "false":
        return False
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        items: list[Any] = []
        buf: list[str] = []
        in_s = False
        in_d = False
        esc = False
        for ch in inner:
            if esc:
                buf.append(ch)
                esc = False
                continue
            if ch == "\\" and in_d:
                buf.append(ch)
                esc = True
                continue
            if ch == "'" and not in_d:
                in_s = not in_s
                buf.append(ch)
            elif ch == '"' and not in_s:
                in_d = not in_d
                buf.append(ch)
            elif ch == "," and not in_s and not in_d:
                token = "".join(buf).strip()
                if token:
                    items.append(_parse_toml_scalar(token))
                buf = []
            else:
                buf.append(ch)
        tail = "".join(buf).strip()
        if tail:
            items.append(_parse_toml_scalar(tail))
        return items
    if val.startswith("{") and val.endswith("}"):
        inner = val[1:-1].strip()
        tbl: dict[str, Any] = {}
        if not inner:
            return tbl
        for part in inner.split(","):
            if "=" not in part:
                continue
            k, v = part.split("=", 1)
            tbl[k.strip().strip('"').strip("'")] = _parse_toml_scalar(v)
        return tbl
    return val


def _parse_toml_fallback(text: str) -> dict[str, Any]:
    """Minimal pure-Python 3.10 TOML subset parser for pyproject.toml & Cargo.toml."""
    root: dict[str, Any] = {}
    current: dict[str, Any] = root
    lines = text.splitlines()
    idx = 0
    total = len(lines)

    while idx < total:
        raw_line = _strip_toml_comment(lines[idx]).strip()
        idx += 1
        if not raw_line:
            continue

        arr_m = re.fullmatch(r"\[\[([^\]]+)\]\]", raw_line)
        if arr_m:
            keys = [k.strip().strip('"').strip("'") for k in arr_m.group(1).split(".") if k.strip()]
            target_dict = root
            for k in keys[:-1]:
                nxt = target_dict.setdefault(k, {})
                if not isinstance(nxt, dict):
                    nxt = {}
                    target_dict[k] = nxt
                target_dict = nxt
            arr = target_dict.setdefault(keys[-1], [])
            if not isinstance(arr, list):
                arr = []
                target_dict[keys[-1]] = arr
            item: dict[str, Any] = {}
            arr.append(item)
            current = item
            continue

        sec_m = re.fullmatch(r"\[([^\]]+)\]", raw_line)
        if sec_m:
            keys = [k.strip().strip('"').strip("'") for k in sec_m.group(1).split(".") if k.strip()]
            target_dict = root
            for k in keys:
                nxt = target_dict.setdefault(k, {})
                if not isinstance(nxt, dict):
                    nxt = {}
                    target_dict[k] = nxt
                target_dict = nxt
            current = target_dict
            continue

        if "=" in raw_line:
            key_raw, val_raw = raw_line.split("=", 1)
            key = key_raw.strip().strip('"').strip("'")
            val_str = val_raw.strip()
            # Accumulate multi-line [...] arrays (tracking bracket depth outside quotes)
            if val_str.startswith("["):
                def _bracket_balance(s: str) -> int:
                    bal = 0
                    in_s = False
                    in_d = False
                    esc = False
                    for ch in s:
                        if esc:
                            esc = False
                            continue
                        if ch == "\\" and in_d:
                            esc = True
                            continue
                        if ch == '"' and not in_s:
                            in_d = not in_d
                        elif ch == "'" and not in_d:
                            in_s = not in_s
                        elif not in_s and not in_d:
                            if ch == "[":
                                bal += 1
                            elif ch == "]":
                                bal -= 1
                    return bal

                balance = _bracket_balance(val_str)
                if balance > 0:
                    parts = [val_str]
                    while idx < total and balance > 0:
                        nxt_line = _strip_toml_comment(lines[idx]).strip()
                        idx += 1
                        if nxt_line:
                            parts.append(nxt_line)
                            balance += _bracket_balance(nxt_line)
                    val_str = " ".join(parts)
            current[key] = _parse_toml_scalar(val_str)

    return root


def parse_toml(text: str) -> dict[str, Any]:
    if tomllib is not None:
        try:
            data = tomllib.loads(text)
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return _parse_toml_fallback(text)


def parse_github_remote(url: str) -> str | None:
    cleaned = url.strip().removesuffix(".git").rstrip("/")
    m = re.search(r"github\.com[:/]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)$", cleaned, re.IGNORECASE)
    return m.group(1) if m else None


def detect_git_remote(target: Path) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(target), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return parse_github_remote(proc.stdout.strip())
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass
    return None


def detect_license_from_files(target: Path) -> str | None:
    for fname in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md", "COPYING.txt"):
        p = target / fname
        if not p.is_file():
            continue
        head = p.read_text(encoding="utf-8", errors="ignore")[:2500]
        upper = head.upper()
        if "MIT LICENSE" in upper or "PERMISSION IS HEREBY GRANTED, FREE OF CHARGE" in upper:
            return "MIT"
        if "APACHE LICENSE" in upper:
            return "Apache-2.0"
        if "GNU AFFERO GENERAL PUBLIC LICENSE" in upper:
            return "AGPL-3.0"
        if "GNU LESSER GENERAL PUBLIC LICENSE" in upper:
            return "LGPL-3.0"
        if "GNU GENERAL PUBLIC LICENSE" in upper:
            if "VERSION 2" in upper and "VERSION 3" not in upper:
                return "GPL-2.0"
            return "GPL-3.0"
        if "MOZILLA PUBLIC LICENSE" in upper:
            return "MPL-2.0"
        if "REDISTRIBUTION AND USE IN SOURCE AND BINARY FORMS" in upper:
            if "NEITHER THE NAME" in upper:
                return "BSD-3-Clause"
            return "BSD-2-Clause"
        if "ISC LICENSE" in upper or "PERMISSION TO USE, COPY, MODIFY, AND/OR DISTRIBUTE THIS SOFTWARE FOR ANY PURPOSE WITH OR WITHOUT FEE" in upper:
            return "ISC"
        if "THIS IS FREE AND UNENCUMBERED SOFTWARE RELEASED INTO THE PUBLIC DOMAIN" in upper:
            return "Unlicense"
    return None


def _normalize_min_version(raw: str, default: str) -> str:
    m = re.search(r"(\d+(?:\.\d+){0,2})", raw)
    if not m:
        return default
    ver = m.group(1)
    return ver if ver.endswith("+") else f"{ver}+"


def _extract_license_value(val: Any) -> str | None:
    if isinstance(val, str) and val.strip():
        return val.strip()
    if isinstance(val, dict):
        for k in ("text", "type", "name"):
            v = val.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
    return None


def _scan_workflows(target: Path) -> tuple[str | None, list[str], bool, bool]:
    """Return (primary_ci_workflow, all_workflows, has_release_workflow, ghcr_in_workflows)."""
    wf_dir = target / ".github" / "workflows"
    if not wf_dir.is_dir():
        return None, [], False, False
    files = sorted(p for p in wf_dir.iterdir() if p.is_file() and p.suffix.lower() in (".yml", ".yaml"))
    names = [p.name for p in files]
    primary: str | None = None
    if "ci.yml" in names:
        primary = "ci.yml"
    elif "ci.yaml" in names:
        primary = "ci.yaml"
    elif names:
        primary = names[0]

    has_release = False
    ghcr = False
    for p in files:
        if "release" in p.stem.lower():
            has_release = True
        try:
            body = p.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            continue
        if any(marker in body for marker in RELEASE_WORKFLOW_MARKERS):
            has_release = True
        if "ghcr.io/" in body:
            ghcr = True
    return primary, names, has_release, ghcr


def _parse_makefile_targets(target: Path) -> list[str]:
    for fname in ("Makefile", "makefile", "GNUmakefile"):
        p = target / fname
        if not p.is_file():
            continue
        targets: list[str] = []
        seen: set[str] = set()
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"^([A-Za-z0-9_.-]+)\s*:(?![=])", line)
            if not m:
                continue
            name = m.group(1)
            if name.startswith(".") or name in seen:
                continue
            seen.add(name)
            targets.append(name)
        return targets
    return []


def _parse_justfile_targets(target: Path) -> list[str]:
    for fname in ("justfile", "Justfile", ".justfile"):
        p = target / fname
        if not p.is_file():
            continue
        targets: list[str] = []
        seen: set[str] = set()
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith((" ", "\t", "#", "set ", "export ", "alias ", "import ", "mod ")):
                continue
            m = re.match(r"^@?([A-Za-z][A-Za-z0-9_-]*)(?:\s+[^:=]*)?:", line)
            if not m:
                continue
            name = m.group(1)
            if name not in seen:
                seen.add(name)
                targets.append(name)
        return targets
    return []


def _scan_docker(target: Path, *, ghcr_in_workflows: bool) -> dict[str, bool]:
    dockerfiles = [p for p in target.iterdir() if p.is_file() and (p.name == "Dockerfile" or p.name.startswith("Dockerfile."))]
    if (target / "docker" / "Dockerfile").is_file():
        dockerfiles.append(target / "docker" / "Dockerfile")
    compose_files = [
        target / name
        for name in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml")
        if (target / name).is_file()
    ]
    ghcr = ghcr_in_workflows
    if not ghcr:
        for p in (*dockerfiles, *compose_files):
            try:
                if "ghcr.io/" in p.read_text(encoding="utf-8", errors="ignore").lower():
                    ghcr = True
                    break
            except OSError:
                continue
    return {
        "has_dockerfile": bool(dockerfiles),
        "has_compose": bool(compose_files),
        "ghcr_detected": ghcr,
    }


def _scan_homebrew(target: Path, repo_slug: str | None) -> dict[str, Any] | None:
    formula_dir = target / "Formula"
    if formula_dir.is_dir():
        formulas = sorted(p.stem for p in formula_dir.glob("*.rb") if p.is_file())
        if formulas:
            formula = formulas[0]
            cmd = f"brew install {repo_slug.split('/', 1)[0]}/tap/{formula}" if repo_slug else f"brew install {formula}"
            return {
                "channel": "homebrew",
                "label": "Homebrew",
                "commands": [cmd],
                "evidence": f"Formula/{formula}.rb",
            }
    for fname in (".goreleaser.yml", ".goreleaser.yaml", "goreleaser.yml", "goreleaser.yaml"):
        p = target / fname
        if not p.is_file():
            continue
        body = p.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"^\s*(?:brews|homebrew_casks)\s*:", body, re.MULTILINE):
            name_m = re.search(r"^\s*name\s*:\s*([A-Za-z0-9._-]+)", body, re.MULTILINE)
            formula = name_m.group(1) if name_m else target.name
            cmd = f"brew install {repo_slug.split('/', 1)[0]}/tap/{formula}" if repo_slug else f"brew install {formula}"
            return {
                "channel": "homebrew",
                "label": "Homebrew",
                "commands": [cmd],
                "evidence": f"{fname} (brews)",
            }
    return None


def _detect_languages(target: Path) -> list[str]:
    counts: Counter[str] = Counter()
    scanned = 0
    for root_str, dirnames, filenames in os.walk(target):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".git"))
        for fname in filenames:
            scanned += 1
            if scanned > MAX_LANG_SCAN_FILES:
                break
            ext = Path(fname).suffix.lower()
            lang = EXT_LANGUAGE_MAP.get(ext)
            if lang:
                counts[lang] += 1
        if scanned > MAX_LANG_SCAN_FILES:
            break
    return [lang for lang, _ in counts.most_common(8)]


def _find_archify_specs(target: Path) -> list[str]:
    specs: list[str] = []
    for rel_dir in (".archify", "docs/archify"):
        d = target / rel_dir
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.json")):
            if not p.is_file() or p.name.startswith(".") or p.name.endswith(".receipt.json"):
                continue
            specs.append(p.relative_to(target).as_posix())
    return specs


def _probe_cli_entrypoints(bin_scripts: dict[str, str], *, max_chars: int = 2000) -> dict[str, dict[str, Any]]:
    probes: dict[str, dict[str, Any]] = {}
    for cmd_name in sorted(bin_scripts):
        if not SAFE_CMD_RE.fullmatch(cmd_name):
            continue
        resolved = shutil.which(cmd_name)
        if not resolved:
            continue
        try:
            proc = subprocess.run(
                [resolved, "--help"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
                check=False,
            )
            combined = (proc.stdout or proc.stderr or "").strip()
            truncated = len(combined) > max_chars
            if truncated:
                combined = combined[:max_chars].rstrip() + "\n... (truncated)"
            probes[cmd_name] = {
                "returncode": proc.returncode,
                "truncated": truncated,
                "help": combined,
            }
        except (subprocess.TimeoutExpired, OSError) as exc:
            probes[cmd_name] = {
                "returncode": None,
                "truncated": False,
                "error": str(exc),
            }
    return probes


def scan_repository(target: Path, *, probe_cli: bool = False) -> dict[str, Any]:
    """Scan `target` and return strictly repo-evidenced metadata & distribution facts."""
    target = target.resolve()
    if not target.is_dir():
        raise FileNotFoundError(f"Target directory does not exist: {target}")

    repo_slug = detect_git_remote(target)
    license_id = detect_license_from_files(target)
    ci_workflow, workflows, has_release_workflow, ghcr_in_workflows = _scan_workflows(target)
    docker_info = _scan_docker(target, ghcr_in_workflows=ghcr_in_workflows)

    pkg_name: str | None = None
    description: str | None = None
    version: str | None = None
    runtime: str | None = None
    zero_deps = False
    bin_scripts: dict[str, str] = {}
    npm_scripts: dict[str, str] = {}
    distributions: list[dict[str, Any]] = []

    # 1. pyproject.toml
    pyproject_path = target / "pyproject.toml"
    if pyproject_path.is_file():
        py_data = parse_toml(pyproject_path.read_text(encoding="utf-8", errors="ignore"))
        project = py_data.get("project") if isinstance(py_data.get("project"), dict) else {}
        poetry = (
            py_data.get("tool", {}).get("poetry")
            if isinstance(py_data.get("tool"), dict) and isinstance(py_data.get("tool", {}).get("poetry"), dict)
            else {}
        )
        p_name = project.get("name") or poetry.get("name")
        if isinstance(p_name, str) and p_name.strip():
            pkg_name = p_name.strip()
        p_desc = project.get("description") or poetry.get("description")
        if isinstance(p_desc, str) and p_desc.strip():
            description = p_desc.strip()
        p_ver = project.get("version") or poetry.get("version")
        if isinstance(p_ver, str) and p_ver.strip():
            version = p_ver.strip()
        if not license_id:
            license_id = _extract_license_value(project.get("license") or poetry.get("license"))

        req_py = project.get("requires-python")
        if isinstance(req_py, str) and req_py.strip():
            runtime = f"Python|{_normalize_min_version(req_py, '3.10+')}"
        else:
            runtime = "Python|3.10+"

        # Strictly True ONLY when dependencies is explicitly declared empty []
        if "dependencies" in project and isinstance(project["dependencies"], list) and len(project["dependencies"]) == 0:
            zero_deps = True
        elif isinstance(poetry.get("dependencies"), dict):
            non_py = [k for k in poetry["dependencies"] if str(k).lower() != "python"]
            if len(non_py) == 0 and len(poetry["dependencies"]) > 0:
                zero_deps = True

        scripts_tbl = project.get("scripts") if isinstance(project.get("scripts"), dict) else {}
        for k, v in scripts_tbl.items():
            bin_scripts[str(k)] = str(v)
        poetry_scripts = poetry.get("scripts") if isinstance(poetry.get("scripts"), dict) else {}
        for k, v in poetry_scripts.items():
            bin_scripts.setdefault(str(k), str(v))

        classifiers = project.get("classifiers") if isinstance(project.get("classifiers"), list) else []
        is_private = any("private :: do not upload" in str(c).lower() for c in classifiers)
        has_build_sys = isinstance(py_data.get("build-system"), dict) and bool(py_data.get("build-system"))
        if has_build_sys and not is_private and pkg_name:
            distributions.append(
                {
                    "channel": "pypi",
                    "label": "PyPI",
                    "commands": [f"pip install {pkg_name}", f"uv tool install {pkg_name}"],
                    "evidence": "pyproject.toml ([build-system])",
                }
            )

    # 2. package.json
    pkg_json_path = target / "package.json"
    if pkg_json_path.is_file():
        try:
            js_data = json.loads(pkg_json_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            js_data = {}
        if isinstance(js_data, dict):
            js_name = js_data.get("name")
            if isinstance(js_name, str) and js_name.strip():
                pkg_name = pkg_name or js_name.strip()
            js_desc = js_data.get("description")
            if isinstance(js_desc, str) and js_desc.strip() and not description:
                description = js_desc.strip()
            js_ver = js_data.get("version")
            if isinstance(js_ver, str) and js_ver.strip() and not version:
                version = js_ver.strip()
            if not license_id:
                license_id = _extract_license_value(js_data.get("license"))
            if runtime is None:
                node_eng = (js_data.get("engines") or {}).get("node") if isinstance(js_data.get("engines"), dict) else None
                ver_str = _normalize_min_version(str(node_eng), "20+") if node_eng else "20+"
                runtime = f"Node.js|{ver_str}"
                deps = js_data.get("dependencies")
                zero_deps = ("dependencies" in js_data and isinstance(deps, dict) and len(deps) == 0)

            raw_bin = js_data.get("bin")
            if isinstance(raw_bin, str) and isinstance(js_name, str) and js_name.strip():
                bin_scripts.setdefault(js_name.strip().rsplit("/", 1)[-1], raw_bin)
            elif isinstance(raw_bin, dict):
                for k, v in raw_bin.items():
                    bin_scripts.setdefault(str(k), str(v))
            raw_scripts = js_data.get("scripts")
            if isinstance(raw_scripts, dict):
                for k, v in raw_scripts.items():
                    npm_scripts[str(k)] = str(v)

            if isinstance(js_name, str) and js_name.strip() and js_data.get("private") is not True:
                distributions.append(
                    {
                        "channel": "npm",
                        "label": "npm",
                        "commands": [f"npm install {js_name.strip()}", f"npx {js_name.strip()}"],
                        "evidence": "package.json (public package)",
                    }
                )

    # 3. Cargo.toml
    cargo_path = target / "Cargo.toml"
    if cargo_path.is_file():
        cargo_data = parse_toml(cargo_path.read_text(encoding="utf-8", errors="ignore"))
        crate_pkg = cargo_data.get("package") if isinstance(cargo_data.get("package"), dict) else {}
        c_name = crate_pkg.get("name")
        if isinstance(c_name, str) and c_name.strip():
            pkg_name = pkg_name or c_name.strip()
        c_desc = crate_pkg.get("description")
        if isinstance(c_desc, str) and c_desc.strip() and not description:
            description = c_desc.strip()
        c_ver = crate_pkg.get("version")
        if isinstance(c_ver, str) and c_ver.strip() and not version:
            version = c_ver.strip()
        if not license_id:
            license_id = _extract_license_value(crate_pkg.get("license"))
        if runtime is None:
            msrv = crate_pkg.get("rust-version")
            runtime = f"Rust|{_normalize_min_version(str(msrv), 'Stable')}" if isinstance(msrv, str) and msrv.strip() else "Rust|Stable"
            cargo_deps = cargo_data.get("dependencies")
            is_virtual_workspace = "workspace" in cargo_data and not crate_pkg
            zero_deps = (
                not is_virtual_workspace
                and "dependencies" in cargo_data
                and isinstance(cargo_deps, dict)
                and len(cargo_deps) == 0
            )

        bins = cargo_data.get("bin")
        if isinstance(bins, list):
            for entry in bins:
                if isinstance(entry, dict) and entry.get("name"):
                    bin_scripts.setdefault(str(entry["name"]), str(entry.get("path", "src/main.rs")))
        elif isinstance(c_name, str) and c_name.strip() and (target / "src" / "main.rs").is_file():
            bin_scripts.setdefault(c_name.strip(), "src/main.rs")

        publish_val = crate_pkg.get("publish", True)
        can_publish = publish_val is not False and publish_val != []
        if isinstance(c_name, str) and c_name.strip() and can_publish:
            distributions.append(
                {
                    "channel": "crates.io",
                    "label": "crates.io",
                    "commands": [f"cargo install {c_name.strip()}"],
                    "evidence": "Cargo.toml ([package])",
                }
            )

    # 4. go.mod
    gomod_path = target / "go.mod"
    if gomod_path.is_file():
        gomod_txt = gomod_path.read_text(encoding="utf-8", errors="ignore")
        mod_m = re.search(r"^\s*module\s+(\S+)", gomod_txt, re.MULTILINE)
        go_m = re.search(r"^\s*go\s+([0-9.]+)", gomod_txt, re.MULTILINE)
        mod_path = mod_m.group(1).strip() if mod_m else None
        if mod_path and not pkg_name:
            pkg_name = mod_path.rsplit("/", 1)[-1]
        if runtime is None:
            runtime = f"Go|{go_m.group(1) + '+' if go_m else '1.22+'}"
            has_require = bool(re.search(r"^\s*require\b", gomod_txt, re.MULTILINE))
            zero_deps = not has_require

        has_go_entry = (target / "main.go").is_file() or (target / "cmd").is_dir()
        if mod_path and has_go_entry:
            distributions.append(
                {
                    "channel": "go",
                    "label": "Go",
                    "commands": [f"go install {mod_path}@latest"],
                    "evidence": "go.mod + main.go/cmd/",
                }
            )

    # 5. Homebrew, Docker Compose, GitHub Releases
    hb = _scan_homebrew(target, repo_slug)
    if hb:
        distributions.append(hb)

    if docker_info["has_compose"]:
        distributions.append(
            {
                "channel": "docker",
                "label": "Docker Compose",
                "commands": ["docker compose up -d"],
                "evidence": "compose file",
            }
        )

    if has_release_workflow and repo_slug:
        distributions.append(
            {
                "channel": "github-releases",
                "label": "GitHub Releases",
                "commands": [f"# Download prebuilt assets from https://github.com/{repo_slug}/releases"],
                "url": f"https://github.com/{repo_slug}/releases",
                "evidence": "GitHub release workflow",
            }
        )

    final_name = pkg_name or (repo_slug.split("/", 1)[1] if repo_slug else target.name)
    make_targets = _parse_makefile_targets(target)
    just_targets = _parse_justfile_targets(target)
    existing_readmes = [p.name for p in sorted(target.glob("README*.md")) if p.is_file()]
    archify_specs = _find_archify_specs(target)

    result: dict[str, Any] = {
        "repo": repo_slug,
        "name": final_name,
        "description": description,
        "version": version,
        "license": license_id,
        "runtime": runtime,
        "zero_deps": zero_deps,
        "ci_workflow": ci_workflow,
        "workflows": workflows,
        "cli_entrypoints": {
            "bin": bin_scripts,
            "npm_scripts": npm_scripts,
            "make_targets": make_targets,
            "just_targets": just_targets,
        },
        "docker": docker_info,
        "distributions": distributions,
        "languages_detected": _detect_languages(target),
        "existing_readmes": existing_readmes,
        "has_skill_md": (target / "SKILL.md").is_file(),
        "has_archify_specs": archify_specs,
    }
    if probe_cli:
        result["cli_help_probes"] = _probe_cli_entrypoints(bin_scripts)
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract strictly repo-evidenced metadata, runtimes, CLI entrypoints, and install channels."
    )
    parser.add_argument("target", nargs="?", type=Path, default=Path("."), help="Target repository directory.")
    parser.add_argument("--out", type=Path, help="Optional path to write JSON facts (e.g. facts.json).")
    parser.add_argument("--json", action="store_true", help="Print JSON output to stdout.")
    parser.add_argument(
        "--probe-cli",
        action="store_true",
        help="Safely run `<console-script> --help` (5s timeout) for installed local CLI entrypoints.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        facts = scan_repository(args.target, probe_cli=args.probe_cli)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    payload = json.dumps(facts, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8", newline="\n")

    if args.json:
        print(payload, end="")
    else:
        print(f"Repository scan: {facts['name']} ({facts['repo'] or 'no git origin'})")
        print(f"  Version:     {facts['version'] or '(not declared)'}")
        print(f"  License:     {facts['license'] or '(not detected)'}")
        print(f"  Runtime:     {facts['runtime'] or '(not detected)'}")
        print(f"  Zero-Deps:   {facts['zero_deps']}")
        print(f"  CI Workflow: {facts['ci_workflow'] or '(none)'} (total: {len(facts['workflows'])})")
        print(f"  Languages:   {', '.join(facts['languages_detected']) or '(none)'}")
        print(f"  READMEs:     {', '.join(facts['existing_readmes']) or '(none)'}")
        print(f"  SKILL.md:    {facts['has_skill_md']}")
        print(f"  Archify:     {len(facts['has_archify_specs'])} spec(s)")
        dists = [d["channel"] for d in facts["distributions"]]
        print(f"  Channels:    {', '.join(dists) or '(none detected)'}")
        if args.out:
            print(f"  Saved JSON:  {args.out.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
