#!/usr/bin/env python3
"""Zero-dependency smart README & asset scaffolder for GitHub repositories.

Inspects the target repository via `scan_repo.scan_repository()` (git remote,
LICENSE, pyproject.toml, package.json, Cargo.toml, go.mod,
.github/workflows/*.yml), fills any of the 7 bilingual templates
(`flagship-visual`, `ai-product-showcase`, `cli-launchpad`, `expressive-emoji`,
`minimal-craft`, `guide-runbook`, or `portal-minimal`), generates dual-surface
Light/Dark vector Squircle icons and timeout-free Tier-1 local SVG badges, and
optionally creates a starter `llms.txt`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import archify_bridge  # noqa: E402
import make_badges  # noqa: E402
import make_icon  # noqa: E402
import scan_repo  # noqa: E402

TEMPLATES = (
    "flagship-visual",
    "ai-product-showcase",
    "cli-launchpad",
    "expressive-emoji",
    "minimal-craft",
    "guide-runbook",
    "portal-minimal",
)


def _find_templates_dir() -> Path:
    for cand in (SCRIPT_DIR.parent / "_templates", SCRIPT_DIR.parent / "templates"):
        if cand.is_dir() and (cand / "flagship-visual" / "README.md").is_file():
            return cand
    raise FileNotFoundError("Could not locate readme-craft 'templates/' directory.")


def detect_repo_metadata(target: Path) -> dict[str, Any]:
    target = target.resolve()
    if not target.exists():
        project_name = target.name or "my-project"
        return {
            "repo": f"<owner>/{project_name}",
            "name": project_name,
            "license": "MIT",
            "runtime": None,
            "zero_deps": False,
            "ci_workflow": "ci.yml",
            "description": "",
            "version": None,
            "distributions": [],
        }
    facts = scan_repo.scan_repository(target)
    project_name = facts["name"] or target.name
    return {
        "repo": facts["repo"] or f"<owner>/{project_name}",
        "name": project_name,
        "license": facts["license"] or "MIT",
        "runtime": facts["runtime"],
        "zero_deps": facts["zero_deps"],
        "ci_workflow": facts["ci_workflow"] or "ci.yml",
        "description": facts["description"],
        "version": facts["version"],
        "distributions": facts["distributions"],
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
    if not meta.get("zero_deps"):
        out = "\n".join(
            ln for ln in out.splitlines() if "docs/assets/badges/dependencies-zero.svg" not in ln
        )
        if text.endswith("\n") and not out.endswith("\n"):
            out += "\n"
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
    icon_mode: str = "brand-mark",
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

    tpl_dir = _find_templates_dir() / template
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

    # 2. Dual-theme Brand Mark icons (Light + Dark + legacy icon.svg fallback)
    icon_light = make_icon.render_icon_svg(
        preset=icon_preset,
        palette=palette,
        surface="light",
        label=f"{meta['name']} logo",
        text=meta["name"][:2].upper(),
        icon_mode=icon_mode,
    )
    icon_dark = make_icon.render_icon_svg(
        preset=icon_preset,
        palette=palette,
        surface="dark",
        label=f"{meta['name']} logo",
        text=meta["name"][:2].upper(),
        icon_mode=icon_mode,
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
    if meta["zero_deps"]:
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
        "archifyPreset": archify_bridge.TEMPLATE_PRESET_MAP.get(
            template, "editorial" if template == "portal-minimal" else "classic"
        ),
        "metadata": meta,
        "written": planned_files,
        "skipped": skipped_files,
    }


def run_interactive_wizard(
    target: Path,
    args: argparse.Namespace,
    *,
    input_fn: Callable[[str], str] = input,
) -> dict[str, Any]:
    """Prompt the user interactively with defaults pre-filled from `scan_repo`."""
    meta = detect_repo_metadata(target)
    default_name = args.name or meta["name"]
    default_repo = args.repo or meta["repo"]

    def _ask(prompt: str, default: str) -> str:
        raw = input_fn(f"{prompt} [{default}]: ").strip()
        return raw if raw else default

    def _ask_choice(prompt: str, choices: tuple[str, ...], default: str) -> str:
        joined = ", ".join(choices)
        while True:
            raw = input_fn(f"{prompt} ({joined}) [{default}]: ").strip()
            val = raw if raw else default
            if val in choices:
                return val
            print(f"  Invalid choice {val!r}. Choose one of: {joined}")

    def _ask_bool(prompt: str, default: bool) -> bool:
        hint = "Y/n" if default else "y/N"
        raw = input_fn(f"{prompt} [{hint}]: ").strip().lower()
        if not raw:
            return default
        return raw in ("y", "yes", "1", "true")

    print(f"Interactive README wizard for {target.resolve().name}")
    name = _ask("Project name", default_name)
    repo = _ask("GitHub owner/repo", default_repo)
    template = _ask_choice("Template", TEMPLATES, args.template)
    bilingual = _ask_bool("Also generate README.zh-CN.md?", args.bilingual)
    icon_preset = _ask_choice("Icon preset", tuple(make_icon.PRESETS), args.icon_preset)
    palette = _ask_choice("Color palette", tuple(make_icon.PALETTES), args.palette)
    with_llms_txt = _ask_bool("Generate starter llms.txt?", args.with_llms_txt)
    return {
        "name": name,
        "repo": repo,
        "template": template,
        "bilingual": bilingual,
        "icon_preset": icon_preset,
        "palette": palette,
        "with_llms_txt": with_llms_txt,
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
    parser.add_argument("--icon-mode", choices=make_icon.ICON_MODES, default="brand-mark", help="Icon framing mode (brand-mark default for READMEs).")
    parser.add_argument("--palette", choices=tuple(make_icon.PALETTES), default="cyan", help="Icon color palette.")
    parser.add_argument("--with-llms-txt", action="store_true", help="Also generate a starter llms.txt.")
    parser.add_argument("--interactive", action="store_true", help="Launch guided interactive prompt pre-filled from repo scan.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files instead of skipping.")
    parser.add_argument("--dry-run", action="store_true", help="Preview detected metadata and planned files without writing.")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    template = args.template
    bilingual = args.bilingual
    repo_override = args.repo
    name_override = args.name
    icon_preset = args.icon_preset
    palette = args.palette
    with_llms_txt = args.with_llms_txt

    if args.interactive:
        picked = run_interactive_wizard(args.target, args)
        template = picked["template"]
        bilingual = picked["bilingual"]
        repo_override = picked["repo"]
        name_override = picked["name"]
        icon_preset = picked["icon_preset"]
        palette = picked["palette"]
        with_llms_txt = picked["with_llms_txt"]

    report = scaffold_repo(
        args.target,
        template=template,
        bilingual=bilingual,
        repo_override=repo_override,
        name_override=name_override,
        icon_preset=icon_preset,
        palette=palette,
        icon_mode=args.icon_mode,
        with_llms_txt=with_llms_txt,
        force=args.force,
        dry_run=args.dry_run,
    )
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        tag = "[DRY-RUN] " if args.dry_run else ""
        print(f"{tag}Scaffolded {report['metadata']['name']} ({report['metadata']['repo']}) with template '{template}':")
        for f in report["written"]:
            print(f"  + {f}")
        for f in report["skipped"]:
            print(f"  ~ {f} (exists; pass --force to overwrite)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
