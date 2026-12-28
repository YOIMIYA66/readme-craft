#!/usr/bin/env python3
"""Zero-dependency smart README & asset scaffolder for GitHub repositories.

Inspects the target repository (git remote, LICENSE, pyproject.toml,
package.json, Cargo.toml, go.mod, .github/workflows/*.yml), fills any of the 6
bilingual templates (`flagship-visual`, `ai-product-showcase`, `cli-launchpad`,
`expressive-emoji`, `minimal-craft`, or `guide-runbook`), generates dual-surface
Light/Dark vector Squircle icons and timeout-free Tier-1 local SVG badges, and
optionally creates a starter `llms.txt`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import archify_bridge  # noqa: E402
import make_badges  # noqa: E402
import make_icon  # noqa: E402

TEMPLATES = (
    "flagship-visual",
    "ai-product-showcase",
    "cli-launchpad",
    "expressive-emoji",
    "minimal-craft",
    "guide-runbook",
)


def _parse_github_remote(url: str) -> str | None:
    cleaned = url.strip().removesuffix(".git")
    m = re.search(r"github\.com[:/]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)$", cleaned)
    return m.group(1) if m else None


def _detect_license(target: Path) -> str:
    for fname in ("LICENSE", "LICENSE.md", "LICENSE.txt"):
        p = target / fname
        if not p.is_file():
            continue
        head = p.read_text(encoding="utf-8", errors="ignore")[:1500]
        if "MIT License" in head or "Permission is hereby granted, free of charge" in head:
            return "MIT"
        if "Apache License" in head:
            return "Apache-2.0"
        if "GNU AFFERO GENERAL PUBLIC LICENSE" in head.upper():
            return "AGPL-3.0"
        if "GNU GENERAL PUBLIC LICENSE" in head.upper():
            return "GPL-3.0"
        if "Redistribution and use in source and binary forms" in head:
            return "BSD-3-Clause"
    return "MIT"


def _detect_runtime_and_name(target: Path) -> tuple[str | None, str | None, bool]:
    """Return (project_name, runtime_badge_tuple_msg, is_zero_deps)."""
    pyproject = target / "pyproject.toml"
    if pyproject.is_file():
        txt = pyproject.read_text(encoding="utf-8", errors="ignore")
        name_m = re.search(r'^\s*name\s*=\s*["\']([^"\']+)["\']', txt, re.MULTILINE)
        py_m = re.search(r'^\s*requires-python\s*=\s*["\']([^"\']+)["\']', txt, re.MULTILINE)
        deps_m = re.search(r"^\s*dependencies\s*=\s*\[\s*\]", txt, re.MULTILINE)
        ver = (py_m.group(1).replace(">=", "").strip() + "+") if py_m else "3.10+"
        return (name_m.group(1) if name_m else None, f"Python|{ver}", bool(deps_m))

    pkg = target / "package.json"
    if pkg.is_file():
        try:
            data = json.loads(pkg.read_text(encoding="utf-8"))
            name = data.get("name")
            node_eng = (data.get("engines") or {}).get("node", "20+")
            zero_deps = not bool(data.get("dependencies"))
            return (str(name) if name else None, f"Node.js|{str(node_eng).lstrip('>=')}", zero_deps)
        except json.JSONDecodeError:
            pass

    cargo = target / "Cargo.toml"
    if cargo.is_file():
        txt = cargo.read_text(encoding="utf-8", errors="ignore")
        name_m = re.search(r'^\s*name\s*=\s*["\']([^"\']+)["\']', txt, re.MULTILINE)
        return (name_m.group(1) if name_m else None, "Rust|Stable", False)

    gomod = target / "go.mod"
    if gomod.is_file():
        txt = gomod.read_text(encoding="utf-8", errors="ignore")
        mod_m = re.search(r"^module\s+(\S+)", txt, re.MULTILINE)
        go_m = re.search(r"^go\s+([0-9.]+)", txt, re.MULTILINE)
        name = mod_m.group(1).rsplit("/", 1)[-1] if mod_m else None
        return (name, f"Go|{go_m.group(1) + '+' if go_m else '1.22+'}", False)

    return (None, None, False)


def _detect_ci_workflow(target: Path) -> str | None:
    wf_dir = target / ".github" / "workflows"
    if not wf_dir.is_dir():
        return None
    files = sorted(p.name for p in wf_dir.iterdir() if p.is_file() and p.suffix.lower() in (".yml", ".yaml"))
    if "ci.yml" in files:
        return "ci.yml"
    return files[0] if files else None


def detect_repo_metadata(target: Path) -> dict[str, Any]:
    target = target.resolve()
    repo_slug: str | None = None
    try:
        proc = subprocess.run(
            ["git", "-C", str(target), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            repo_slug = _parse_github_remote(proc.stdout.strip())
    except FileNotFoundError:
        pass

    pkg_name, runtime_spec, zero_deps = _detect_runtime_and_name(target)
    project_name = pkg_name or (repo_slug.split("/", 1)[1] if repo_slug else target.name)
    license_id = _detect_license(target)
    ci_workflow = _detect_ci_workflow(target)

    return {
        "repo": repo_slug or f"<owner>/{project_name}",
        "name": project_name,
        "license": license_id,
        "runtime": runtime_spec,
        "zero_deps": zero_deps,
        "ci_workflow": ci_workflow or "ci.yml",
    }


def _apply_placeholders(text: str, meta: dict[str, Any]) -> str:
    out = text.replace("<owner>/<repo>", meta["repo"])
    out = out.replace("<project-name>", meta["name"])
    if meta["ci_workflow"] != "ci.yml":
        out = out.replace("/workflows/ci.yml", f"/workflows/{meta['ci_workflow']}")
    if meta["license"] != "MIT":
        out = out.replace("License: MIT", f"License: {meta['license']}")
        out = out.replace("MIT License", f"{meta['license']} License")
        out = out.replace("license-mit.svg", f"license-{make_badges.slugify(meta['license'])}.svg")
    return out


def scaffold_repo(
    target: Path,
    *,
    template: str = "flagship-visual",
    bilingual: bool = False,
    repo_override: str | None = None,
    name_override: str | None = None,
    icon_preset: str = "flow",
    palette: str = "cyan",
    with_llms_txt: bool = False,
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    if template not in TEMPLATES:
        raise ValueError(f"template must be one of {TEMPLATES}, got {template!r}")
    target = target.resolve()
    meta = detect_repo_metadata(target)
    if repo_override:
        meta["repo"] = repo_override
    if name_override:
        meta["name"] = name_override

    tpl_dir = REPO_ROOT / "templates" / template
    planned_files: list[str] = []
    skipped_files: list[str] = []

    def _write(rel_dest: str, content: str) -> None:
        dest = target / rel_dest
        if dest.exists() and not force:
            skipped_files.append(rel_dest)
            return
        planned_files.append(rel_dest)
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8", newline="\n")

    # 1. Templates (EN + optional ZH)
    en_src = tpl_dir / "README.md"
    _write("README.md", _apply_placeholders(en_src.read_text(encoding="utf-8"), meta))
    if bilingual:
        zh_src = tpl_dir / "README.zh-CN.md"
        if zh_src.is_file():
            _write("README.zh-CN.md", _apply_placeholders(zh_src.read_text(encoding="utf-8"), meta))

    # 2. Dual-surface Vector Squircle icons (Light + Dark + legacy icon.svg fallback)
    icon_light = make_icon.render_icon_svg(
        preset=icon_preset,
        palette=palette,
        surface="light",
        label=f"{meta['name']} logo",
        text=meta["name"][:2].upper(),
    )
    icon_dark = make_icon.render_icon_svg(
        preset=icon_preset,
        palette=palette,
        surface="dark",
        label=f"{meta['name']} logo",
        text=meta["name"][:2].upper(),
    )
    _write("docs/assets/icon-light.svg", icon_light)
    _write("docs/assets/icon-dark.svg", icon_dark)
    _write("docs/assets/icon.svg", icon_dark)

    # 3. Tier-1 self-hosted badges manifest + SVGs
    lic_slug = make_badges.slugify(meta["license"])
    badge_specs: list[dict[str, Any]] = [
        {
            "label": "License",
            "message": meta["license"],
            "color": "#2ea44f",
            "filename": f"license-{lic_slug}.svg",
            "href": "LICENSE",
        },
        {
            "label": "Platform",
            "message": "macOS · Linux · Windows",
            "color": "#1f232b",
            "filename": "platform-cross-platform.svg",
        },
    ]
    if meta["runtime"]:
        r_lbl, r_msg = meta["runtime"].split("|", 1)
        badge_specs.append({"label": r_lbl, "message": r_msg, "color": "#0969da"})
    if meta["zero_deps"] or template in ("flagship-visual", "cli-launchpad"):
        badge_specs.append(
            {
                "label": "Dependencies",
                "message": "Zero",
                "color": "#4f46e5",
                "filename": "dependencies-zero.svg",
            }
        )
    if template == "ai-product-showcase":
        badge_specs.append(
            {
                "label": "Runtime",
                "message": "Local-First",
                "color": "#0e7490",
                "filename": "runtime-local-first.svg",
            }
        )

    manifest_payload = {"badges": badge_specs}
    _write("docs/assets/badges.json", json.dumps(manifest_payload, indent=2, ensure_ascii=False) + "\n")
    for spec in badge_specs:
        fname = spec.get("filename") or f"{make_badges.slugify(spec['label'] + '-' + spec['message'])}.svg"
        svg = make_badges.render_badge_svg(
            label=spec["label"],
            message=spec["message"],
            color=spec["color"],
        )
        _write(f"docs/assets/badges/{fname}", svg)

    # 4. Optional starter llms.txt
    if with_llms_txt:
        llms_content = (
            f"# {meta['name']}\n\n"
            f"> Concise agent-readable index for {meta['repo']}.\n\n"
            "## Entry Points\n"
            "- [README.md](README.md): Overview, quickstart, and architecture.\n"
            "- [LICENSE](LICENSE): Project license.\n"
        )
        _write("llms.txt", llms_content)

    return {
        "dryRun": dry_run,
        "target": target.as_posix(),
        "template": template,
        "archifyPreset": archify_bridge.TEMPLATE_PRESET_MAP.get(template, "classic"),
        "metadata": meta,
        "written": planned_files,
        "skipped": skipped_files,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scaffold a timeout-free GitHub README, vector icon, and self-hosted SVG badges."
    )
    parser.add_argument("--target", type=Path, default=Path("."), help="Target repository root directory.")
    parser.add_argument("--template", choices=TEMPLATES, default="flagship-visual", help="README template style.")
    parser.add_argument("--bilingual", action="store_true", help="Also generate README.zh-CN.md.")
    parser.add_argument("--repo", help="Override detected 'owner/repo' slug.")
    parser.add_argument("--name", help="Override detected project name.")
    parser.add_argument("--icon-preset", choices=make_icon.PRESETS, default="flow", help="Icon geometric preset.")
    parser.add_argument("--palette", choices=tuple(make_icon.PALETTES), default="cyan", help="Icon color palette.")
    parser.add_argument("--with-llms-txt", action="store_true", help="Also generate a starter llms.txt.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files instead of skipping.")
    parser.add_argument("--dry-run", action="store_true", help="Preview detected metadata and planned files without writing.")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report = scaffold_repo(
        args.target,
        template=args.template,
        bilingual=args.bilingual,
        repo_override=args.repo,
        name_override=args.name,
        icon_preset=args.icon_preset,
        palette=args.palette,
        with_llms_txt=args.with_llms_txt,
        force=args.force,
        dry_run=args.dry_run,
    )
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        tag = "[DRY-RUN] " if args.dry_run else ""
        print(f"{tag}Scaffolded {report['metadata']['name']} ({report['metadata']['repo']}) with template '{args.template}':")
        for f in report["written"]:
            print(f"  + {f}")
        for f in report["skipped"]:
            print(f"  ~ {f} (exists; pass --force to overwrite)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
