#!/usr/bin/env python3
"""Zero-dependency marker-based README sync tool (`readme-craft sync`).

Updates deterministic marker blocks in-place across `README*.md`:
  <!-- readme-craft:<section>:start -->
  ...
  <!-- readme-craft:<section>:end -->

Supported sections:
  - `toc`          Deterministic Markdown Table of Contents (supports `depth=3`)
  - `badges`       Inline `<a><img></a>` badge strip from `docs/assets/badges.json`
  - `install`      Truthful install fenced code block from `scan_repo.scan_repository()`
  - `contributors` `<picture>` or `<img>` embed for `docs/assets/contributors*.svg`
  - `star-history` Dual-theme `<picture>` embed for `docs/assets/star-history-{dark,light}.svg`
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import scan_repo  # noqa: E402

SUPPORTED_SECTIONS: tuple[str, ...] = (
    "toc",
    "badges",
    "install",
    "contributors",
    "star-history",
)

START_MARKER_RE = re.compile(
    r"^\s*<!--\s*readme-craft:([a-z0-9-]+):start(?:\s+([^>]*?))?\s*-->\s*$",
    re.IGNORECASE,
)
END_MARKER_RE = re.compile(
    r"^\s*<!--\s*readme-craft:([a-z0-9-]+):end\s*-->\s*$",
    re.IGNORECASE,
)
FENCE_RE = re.compile(r"^(`{3,}|~{3,})(.*)$")
HEADING_LINE_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")

TOC_SKIP_TITLES = frozenset({"table of contents", "contents", "toc", "目录", "目次"})


def _rel_posix(target: Path, base_dir: Path) -> str:
    return Path(os.path.relpath(target.resolve(), base_dir.resolve())).as_posix()


def _parse_marker_attrs(raw: str | None) -> dict[str, str]:
    attrs: dict[str, str] = {}
    if not raw:
        return attrs
    for m in re.finditer(r'([a-zA-Z0-9_-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s]+))', raw):
        val = m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4))
        attrs[m.group(1).lower()] = val
    return attrs


def _clean_heading_display(raw: str) -> str:
    text = re.sub(r"<[^>]+>", "", raw)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def _is_toc_heading(raw: str) -> bool:
    plain = _clean_heading_display(raw).replace("`", "")
    # Strip leading emoji/symbols and whitespace
    normalized = re.sub(r"^[^\w\u4e00-\u9fff]+", "", plain).strip().lower()
    normalized_no_space = re.sub(r"\s+", "", normalized)
    return normalized in TOC_SKIP_TITLES or normalized_no_space in TOC_SKIP_TITLES


def render_toc(md_text: str, *, depth: int = 2) -> str:
    """Generate a deterministic Markdown TOC using GitHub EN+CJK anchor slugs."""
    max_depth = max(2, min(6, depth))
    lines = md_text.splitlines()
    in_fence = False
    fence_char = ""
    fence_len = 0
    in_toc_block = False

    counts: dict[str, int] = {}
    entries: list[str] = []

    for line in lines:
        stripped = line.lstrip()
        fm = FENCE_RE.match(stripped)
        if fm:
            marker, info = fm.group(1), fm.group(2).strip()
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not info:
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue
        if in_fence:
            continue

        sm = START_MARKER_RE.match(line)
        if sm and sm.group(1).lower() == "toc":
            in_toc_block = True
            continue
        em = END_MARKER_RE.match(line)
        if em and em.group(1).lower() == "toc":
            in_toc_block = False
            continue
        if in_toc_block:
            continue

        hm = HEADING_LINE_RE.match(line)
        if not hm:
            continue
        level = len(hm.group(1))
        raw_title = hm.group(2).strip()
        base = lint_readme.github_anchor_slug(raw_title)
        if not base:
            continue
        idx = counts.get(base, 0)
        counts[base] = idx + 1
        slug = base if idx == 0 else f"{base}-{idx}"

        if level == 1 or level > max_depth:
            continue
        if _is_toc_heading(raw_title):
            continue

        display = _clean_heading_display(raw_title)
        indent = "  " * (level - 2)
        entries.append(f"{indent}- [{display}](#{slug})")

    return "\n".join(entries)


def render_badges(readme_path: Path, repo_root: Path) -> str | None:
    """Render inline `<a><img></a>` HTML badge strip from `docs/assets/badges.json`."""
    manifest_path = repo_root / "docs" / "assets" / "badges.json"
    if not manifest_path.is_file():
        return None
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    items = data.get("badges", data) if isinstance(data, dict) else data
    if not isinstance(items, list) or not items:
        return None

    badges_dir = repo_root / "docs" / "assets" / "badges"
    rel_prefix = _rel_posix(badges_dir, readme_path.parent).rstrip("/")
    rendered: list[str] = []

    for entry in items:
        if not isinstance(entry, dict) or not entry.get("message"):
            continue
        label = str(entry.get("label", ""))
        message = str(entry["message"])
        filename = str(entry.get("filename") or f"{make_badges.slugify(f'{label}-{message}' if label else message)}.svg")
        if not filename.endswith(".svg"):
            filename += ".svg"
        rel_src = f"{rel_prefix}/{filename}" if rel_prefix and rel_prefix != "." else filename
        alt = str(entry.get("alt") or (f"{label}: {message}" if label else message))
        href = entry.get("href")
        resolved_href: str | None = None
        if isinstance(href, str) and href.strip():
            raw_href = href.strip()
            if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", raw_href, re.IGNORECASE):
                resolved_href = raw_href
            else:
                resolved_href = _rel_posix(repo_root / raw_href, readme_path.parent)
        rendered.append(make_badges.format_snippet(rel_src, alt=alt, href=resolved_href, fmt="html"))

    return "\n".join(rendered) if rendered else None


def render_install(facts: dict[str, Any]) -> str | None:
    """Render a truthful install fenced code block from `scan_repo` distributions."""
    dists = facts.get("distributions") or []
    lines: list[str] = []
    if dists:
        multiple = len(dists) > 1
        for idx, dist in enumerate(dists):
            cmds = [str(c) for c in (dist.get("commands") or []) if str(c).strip()]
            if not cmds:
                continue
            if multiple:
                if idx > 0 and lines:
                    lines.append("")
                lines.append(f"# {dist.get('label') or dist.get('channel')}")
            lines.extend(cmds)
    elif facts.get("repo"):
        lines.append(f"git clone https://github.com/{facts['repo']}.git")

    if not lines:
        return None
    return "```bash\n" + "\n".join(lines) + "\n```"


def render_contributors(readme_path: Path, repo_root: Path, facts: dict[str, Any]) -> str | None:
    """Render `<picture>` or `<img>` embed if `docs/assets/contributors*.svg` exists."""
    assets_dir = repo_root / "docs" / "assets"
    if not assets_dir.is_dir():
        return None
    dark_svg = assets_dir / "contributors-dark.svg"
    light_svg = assets_dir / "contributors-light.svg"
    href = f"https://github.com/{facts['repo']}/graphs/contributors" if facts.get("repo") else None

    if dark_svg.is_file() and light_svg.is_file():
        dark_rel = _rel_posix(dark_svg, readme_path.parent)
        light_rel = _rel_posix(light_svg, readme_path.parent)
        inner = (
            "  <picture>\n"
            f'    <source media="(prefers-color-scheme: dark)" srcset="{dark_rel}" />\n'
            f'    <source media="(prefers-color-scheme: light)" srcset="{light_rel}" />\n'
            f'    <img src="{light_rel}" alt="Contributors" />\n'
            "  </picture>"
        )
        if href:
            esc_href = saxutils.escape(href, {'"': "&quot;"})
            return f'<p align="center">\n  <a href="{esc_href}">\n{inner}\n  </a>\n</p>'
        return f'<p align="center">\n{inner}\n</p>'

    single: Path | None = None
    for cand in (assets_dir / "contributors.svg", *sorted(assets_dir.glob("contributors*.svg"))):
        if cand.is_file():
            single = cand
            break
    if single is None:
        return None
    rel = _rel_posix(single, readme_path.parent)
    img = f'<img src="{rel}" alt="Contributors" />'
    if href:
        esc_href = saxutils.escape(href, {'"': "&quot;"})
        return f'<p align="center">\n  <a href="{esc_href}">{img}</a>\n</p>'
    return f'<p align="center">\n  {img}\n</p>'


def render_star_history(readme_path: Path, repo_root: Path, facts: dict[str, Any]) -> str | None:
    """Render dual-theme `<picture>` embed when both star-history SVGs exist."""
    assets_dir = repo_root / "docs" / "assets"
    dark_svg = assets_dir / "star-history-dark.svg"
    light_svg = assets_dir / "star-history-light.svg"
    if not (dark_svg.is_file() and light_svg.is_file()):
        return None

    dark_rel = _rel_posix(dark_svg, readme_path.parent)
    light_rel = _rel_posix(light_svg, readme_path.parent)
    inner = (
        "  <picture>\n"
        f'    <source media="(prefers-color-scheme: dark)" srcset="{dark_rel}" />\n'
        f'    <source media="(prefers-color-scheme: light)" srcset="{light_rel}" />\n'
        f'    <img src="{light_rel}" alt="Star History Chart" width="100%" />\n'
        "  </picture>"
    )
    if facts.get("repo"):
        esc_href = saxutils.escape(f"https://github.com/{facts['repo']}/stargazers", {'"': "&quot;"})
        return f'<p align="center">\n  <a href="{esc_href}">\n{inner}\n  </a>\n</p>'
    return f'<p align="center">\n{inner}\n</p>'


def _find_marker_blocks(lines: list[str]) -> list[tuple[int, int, str, dict[str, str]]]:
    """Locate matched (start_idx, end_idx, section, attrs) blocks outside fenced code."""
    blocks: list[tuple[int, int, str, dict[str, str]]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    open_block: tuple[int, str, dict[str, str]] | None = None

    for idx, line in enumerate(lines):
        stripped = line.lstrip()
        fm = FENCE_RE.match(stripped)
        if fm:
            marker, info = fm.group(1), fm.group(2).strip()
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not info:
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue
        if in_fence:
            continue

        sm = START_MARKER_RE.match(line)
        if sm and open_block is None:
            open_block = (idx, sm.group(1).lower(), _parse_marker_attrs(sm.group(2)))
            continue
        em = END_MARKER_RE.match(line)
        if em and open_block is not None and em.group(1).lower() == open_block[1]:
            blocks.append((open_block[0], idx, open_block[1], open_block[2]))
            open_block = None

    return blocks


def sync_single_readme(
    readme_path: Path,
    repo_root: Path,
    *,
    facts: dict[str, Any],
    only: set[str] | None = None,
    dry_run: bool = False,
    check: bool = False,
) -> dict[str, Any]:
    raw_bytes = readme_path.read_bytes()
    eol = "\r\n" if b"\r\n" in raw_bytes else "\n"
    original = raw_bytes.decode("utf-8")
    has_trailing_newline = original.endswith("\n")
    lines = original.splitlines()
    blocks = _find_marker_blocks(lines)

    rel_name = readme_path.relative_to(repo_root).as_posix()
    updated_sections: list[str] = []
    unchanged_sections: list[str] = []
    skipped_sections: list[str] = []

    new_lines = list(lines)
    # Apply replacements in reverse line order so earlier indices stay valid
    for start_idx, end_idx, section, attrs in reversed(blocks):
        if section not in SUPPORTED_SECTIONS:
            skipped_sections.append(section)
            continue
        if only is not None and section not in only:
            skipped_sections.append(section)
            continue

        rendered: str | None = None
        if section == "toc":
            raw_depth = attrs.get("depth", "2")
            try:
                depth = int(raw_depth)
            except ValueError:
                depth = 2
            rendered = render_toc(original, depth=depth)
        elif section == "badges":
            rendered = render_badges(readme_path, repo_root)
        elif section == "install":
            rendered = render_install(facts)
        elif section == "contributors":
            rendered = render_contributors(readme_path, repo_root, facts)
        elif section == "star-history":
            rendered = render_star_history(readme_path, repo_root, facts)

        if rendered is None:
            skipped_sections.append(section)
            continue

        replacement_lines = rendered.splitlines() if rendered else []
        existing_body = new_lines[start_idx + 1 : end_idx]
        if existing_body == replacement_lines:
            unchanged_sections.append(section)
        else:
            new_lines[start_idx + 1 : end_idx] = replacement_lines
            updated_sections.append(section)

    updated_sections.reverse()
    unchanged_sections.reverse()
    skipped_sections.reverse()

    new_text = eol.join(new_lines) + (eol if has_trailing_newline else "")
    changed = new_text != original
    if changed and not dry_run and not check:
        readme_path.write_bytes(new_text.encode("utf-8"))

    return {
        "file": rel_name,
        "markersFound": len(blocks),
        "changed": changed,
        "updated": updated_sections,
        "unchanged": unchanged_sections,
        "skipped": skipped_sections,
    }


def sync_repository(
    repo_root: Path,
    *,
    files: list[Path] | None = None,
    only: set[str] | None = None,
    dry_run: bool = False,
    check: bool = False,
) -> dict[str, Any]:
    repo_root = repo_root.resolve()
    readmes = lint_readme.discover_readmes(repo_root, files)
    facts = scan_repo.scan_repository(repo_root)

    file_reports: list[dict[str, Any]] = []
    total_updated = 0
    any_drifted = False
    for rm in readmes:
        if not rm.is_file():
            continue
        rep = sync_single_readme(
            rm,
            repo_root,
            facts=facts,
            only=only,
            dry_run=dry_run,
            check=check,
        )
        file_reports.append(rep)
        total_updated += len(rep["updated"])
        if rep["changed"]:
            any_drifted = True

    return {
        "ok": (not any_drifted) if check else True,
        "drifted": any_drifted,
        "dryRun": dry_run,
        "check": check,
        "updatedBlocks": total_updated,
        "files": file_reports,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synchronize <!-- readme-craft:<section>:start/end --> marker blocks across README*.md."
    )
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path("."), help="Repository root directory.")
    parser.add_argument("--files", nargs="*", type=Path, help="Explicit README files to sync instead of root README*.md.")
    parser.add_argument(
        "--only",
        help=f"Comma-separated sections to update (choices: {', '.join(SUPPORTED_SECTIONS)}).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Compute updates without modifying any files.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify markers are up to date without modifying files (exit 1 on drift).",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    only_set: set[str] | None = None
    if args.only:
        only_set = {s.strip().lower() for s in args.only.split(",") if s.strip()}
        invalid = sorted(only_set - set(SUPPORTED_SECTIONS))
        if invalid:
            print(
                f"Error: Unsupported section(s) in --only: {', '.join(invalid)}. "
                f"Valid: {', '.join(SUPPORTED_SECTIONS)}",
                file=sys.stderr,
            )
            return 2

    try:
        report = sync_repository(
            args.repo_root,
            files=args.files,
            only=only_set,
            dry_run=args.dry_run,
            check=args.check,
        )
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        mode = "[CHECK] " if args.check else ("[DRY-RUN] " if args.dry_run else "")
        print(
            f"{mode}readme-craft sync: checked {len(report['files'])} README(s) -> "
            f"{report['updatedBlocks']} block(s) {'drifted' if args.check else 'updated'}."
        )
        for rep in report["files"]:
            if rep["updated"]:
                verb = "drifted" if args.check else ("would update" if args.dry_run else "updated")
                print(f"  * {rep['file']}: {verb} [{', '.join(rep['updated'])}]")
            elif rep["markersFound"] == 0:
                print(f"  - {rep['file']}: 0 markers")
            else:
                print(f"  = {rep['file']}: up to date ({rep['markersFound']} marker block(s))")

    return 1 if (args.check and report["drifted"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
