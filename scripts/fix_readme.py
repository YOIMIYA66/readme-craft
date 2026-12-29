#!/usr/bin/env python3
"""Zero-dependency safe, reversible, dry-run-first README auto-fixer (`readme-craft fix`).

Applies strictly mechanical, non-prose-destructive fixes that measurably raise
a repository's README Health & Conversion Score:
  - `shields` : Migrate static `img.shields.io/badge/...` links to offline `docs/assets/badges/*.svg`
  - `motion`  : Inject `@media (prefers-reduced-motion: reduce)` guards into animated local SVGs
  - `sync`    : Refresh existing `<!-- readme-craft:<section>:start/end -->` marker blocks
  - `alt`     : Derive descriptive alt text for Markdown/HTML images with missing or empty alt
  - `llms`    : Scaffold a truthful starter `llms.txt` from `scan_repo.scan_repository()` (with `--with-llms-txt` or `--only llms`)

Never rewrites user prose; surfaces non-auto-fixable high-impact items as `manual_suggestions`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import scan_repo  # noqa: E402
import score_readme  # noqa: E402
import sync_readme  # noqa: E402

ALL_FIXERS: tuple[str, ...] = ("shields", "motion", "sync", "alt", "llms")
DEFAULT_FIXERS: tuple[str, ...] = ("shields", "motion", "sync", "alt")

SVG_OPEN_TAG_RE = re.compile(r"<svg\b(?:[^\"'>]|\"[^\"]*\"|'[^']*')*>", re.IGNORECASE | re.DOTALL)
XML_PROLOG_RE = re.compile(
    r"^(?:\s*(?:<\?[\s\S]*?\?>|<!--[\s\S]*?-->|<!DOCTYPE\b[^>]*>))*\s*",
    re.IGNORECASE,
)
REDUCED_MOTION_STYLE = (
    "<style>@media (prefers-reduced-motion: reduce) { "
    "*, *::before, *::after { animation: none !important; transition: none !important; } "
    "}</style>"
)

ALT_THEME_SCALE_SUFFIX_RE = re.compile(r"[-_@](?:dark|light|en|zh|2x)$", re.IGNORECASE)
ALT_LABEL_MAP: dict[str, str] = {
    "cover": "Project cover banner",
    "icon": "Project brand icon",
    "logo": "Project brand icon",
    "brand-mark": "Project brand icon",
    "brandmark": "Project brand icon",
    "workflow": "Architecture diagram",
    "architecture": "Architecture diagram",
    "demo": "Product demo preview",
    "hero-demo": "Product demo preview",
    "contributors": "Project contributors",
    "star-history": "Star history chart",
}
ALT_FALLBACK = "Project image"
ALT_MAX_LEN = 80
FENCE_LINE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
HTML_COMMENT_BLOCK_RE = re.compile(r"<!--[\s\S]*?(?:-->|$)")
INLINE_CODE_SPAN_RE = re.compile(r"(`+)(?!`)([^\n]*?)(?<!`)\1(?!`)")
MD_EMPTY_ALT_IMG_RE = re.compile(r"!\[([ \t]*)\](?=\(\s*(?:<([^>]+)>|([^\s)]+)))")
IMG_TAG_RE = re.compile(r"<img\b(?:[^\"'>]|\"[^\"]*\"|'[^']*')*>", re.IGNORECASE | re.DOTALL)
IMG_SRC_ATTR_RE = re.compile(r"""(?<![A-Za-z0-9_-])src\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
IMG_ALT_ATTR_RE = re.compile(
    r"""((?<![A-Za-z0-9_-])alt\s*=\s*)(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`/]+))""", re.IGNORECASE
)


def derive_alt_from_src(src: str) -> str:
    """Derive concise, Markdown/HTML-safe alt text from an image path or URL."""
    path = re.split(r"[?#]", src.strip(), maxsplit=1)[0].replace("\\", "/").rstrip("/")
    name = path.rsplit("/", maxsplit=1)[-1]
    stem = name.rsplit(".", maxsplit=1)[0] if "." in name else name

    while True:
        stripped = ALT_THEME_SCALE_SUFFIX_RE.sub("", stem)
        if stripped == stem:
            break
        stem = stripped
    if not stem:
        return ALT_FALLBACK

    norm_key = stem.lower().replace("_", "-")
    mapped = ALT_LABEL_MAP.get(norm_key)
    if mapped:
        return mapped

    cleaned = re.sub(r'[\[\]"\'<>`\x00-\x1f]+', " ", stem)
    cleaned = cleaned.replace("&", " and ").replace("-", " ").replace("_", " ")
    cleaned = " ".join(cleaned.split())
    if len(cleaned) > ALT_MAX_LEN:
        cleaned = cleaned[:ALT_MAX_LEN].rsplit(" ", maxsplit=1)[0] or cleaned[:ALT_MAX_LEN]
    if len(cleaned) < 6:
        return ALT_FALLBACK
    return cleaned[0].upper() + cleaned[1:].lower()


def inject_reduced_motion_svg(svg_text: str) -> str | None:
    """Inject a minimal `prefers-reduced-motion` style right after opening `<svg ...>`.

    Returns updated SVG string, or None if no change is needed / SVG tag is absent,
    self-closing, or would produce invalid XML.
    """
    if lint_readme.SVG_REDUCED_MOTION_RE.search(svg_text):
        return None
    if not score_readme.SVG_ANIMATED_RE.search(svg_text):
        return None

    # Advance past leading XML declaration, comments, and DOCTYPE so `<svg>` inside comments is ignored
    prolog = XML_PROLOG_RE.match(svg_text)
    search_start = prolog.end() if prolog else 0
    m = SVG_OPEN_TAG_RE.search(svg_text, pos=search_start)
    if not m:
        return None
    open_tag = m.group(0)
    if open_tag.rstrip().endswith("/>"):
        return None

    insert_pos = m.end()
    eol = "\r\n" if "\r\n" in svg_text else "\n"
    updated = svg_text[:insert_pos] + f"{eol}  {REDUCED_MOTION_STYLE}" + svg_text[insert_pos:]

    # Preserve XML well-formedness if the source SVG was valid XML
    orig_valid_xml = True
    try:
        ET.fromstring(svg_text)
    except ET.ParseError:
        orig_valid_xml = False
    if orig_valid_xml:
        try:
            ET.fromstring(updated)
        except ET.ParseError:
            return None

    return updated


def fix_shields_badges(repo_root: Path, readmes: list[Path], *, dry_run: bool = False) -> list[dict[str, Any]]:
    """Migrate static `img.shields.io` URLs across discovered README*.md files."""
    actions: list[dict[str, Any]] = []
    out_dir = repo_root / "docs" / "assets" / "badges"
    for rm in readmes:
        rel_rm = rm.relative_to(repo_root).as_posix()
        migrated = make_badges.migrate_readme_badges(
            rm,
            out_dir=out_dir,
            rel_prefix="docs/assets/badges",
            default_style="flat-square",
            dry_run=dry_run,
        )
        for item in migrated:
            actions.append(
                {
                    "fixer": "shields",
                    "file": rel_rm,
                    "applied": not dry_run,
                    "detail": f"Migrated static shields.io badge ({item['label'] or item['message']}) -> {item['to']}",
                    "from": item["from"],
                    "to": item["to"],
                }
            )
    return actions


def fix_svg_reduced_motion(repo_root: Path, readmes: list[Path], *, dry_run: bool = False) -> list[dict[str, Any]]:
    """Inject `prefers-reduced-motion` guard into animated local SVGs referenced by README*.md."""
    referenced_svgs: set[Path] = set()
    for rm in readmes:
        _, svgs, _ = lint_readme.audit_single_readme(rm, repo_root, check_hygiene=False)
        referenced_svgs.update(svgs)

    actions: list[dict[str, Any]] = []
    for svg_path in sorted(referenced_svgs):
        if not svg_path.is_file():
            continue
        raw_bytes = svg_path.read_bytes()
        original = raw_bytes.decode("utf-8", errors="ignore")
        updated = inject_reduced_motion_svg(original)
        if updated is None:
            continue
        rel_svg = svg_path.relative_to(repo_root).as_posix()
        if not dry_run:
            svg_path.write_text(updated, encoding="utf-8", newline="\n")
        actions.append(
            {
                "fixer": "motion",
                "file": rel_svg,
                "applied": not dry_run,
                "detail": f"Injected @media (prefers-reduced-motion: reduce) guard into {rel_svg}",
            }
        )
    return actions


def fix_marker_sync(repo_root: Path, *, dry_run: bool = False) -> list[dict[str, Any]]:
    """Refresh any existing `<!-- readme-craft:*:start/end -->` marker blocks."""
    report = sync_readme.sync_repository(repo_root, dry_run=dry_run)
    actions: list[dict[str, Any]] = []
    for file_rep in report.get("files", []):
        updated = file_rep.get("updated") or []
        if not updated:
            continue
        verb = "Would sync" if dry_run else "Synced"
        actions.append(
            {
                "fixer": "sync",
                "file": file_rep["file"],
                "applied": not dry_run,
                "sections": list(updated),
                "detail": f"{verb} marker section(s): {', '.join(updated)}",
            }
        )
    return actions


def _protected_ranges(text: str) -> list[tuple[int, int]]:
    """Return merged [start, end) ranges for fenced code blocks and HTML comments."""
    ranges: list[tuple[int, int]] = []
    offset = 0
    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_start = 0
    for line in text.splitlines(keepends=True):
        m = FENCE_LINE_RE.match(line.rstrip("\r\n"))
        if not in_fence:
            if m:
                in_fence = True
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                fence_start = offset
        elif m and m.group(1)[0] == fence_char and len(m.group(1)) >= fence_len and not m.group(2).strip():
            ranges.append((fence_start, offset + len(line)))
            in_fence = False
        offset += len(line)
    if in_fence:
        ranges.append((fence_start, len(text)))

    for cm in HTML_COMMENT_BLOCK_RE.finditer(text):
        ranges.append((cm.start(), cm.end()))

    for im in INLINE_CODE_SPAN_RE.finditer(text):
        ranges.append((im.start(), im.end()))

    merged: list[tuple[int, int]] = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _transform_unprotected(text: str, transform: Callable[[str], str]) -> str:
    """Apply `transform` only outside fenced code blocks and HTML comments."""
    ranges = _protected_ranges(text)
    if not ranges:
        return transform(text)
    pieces: list[str] = []
    cursor = 0
    for start, end in ranges:
        if start > cursor:
            pieces.append(transform(text[cursor:start]))
        pieces.append(text[start:end])
        cursor = end
    if cursor < len(text):
        pieces.append(transform(text[cursor:]))
    return "".join(pieces)


def fix_missing_image_alt(repo_root: Path, readmes: list[Path], *, dry_run: bool = False) -> list[dict[str, Any]]:
    """Fill missing/empty Markdown & HTML image alt text without touching existing alt prose."""
    actions: list[dict[str, Any]] = []
    for rm in readmes:
        rel_rm = rm.relative_to(repo_root).as_posix()
        raw_text = rm.read_bytes().decode("utf-8")
        records: list[tuple[str, str, str]] = []

        def _fix_chunk(chunk: str) -> str:
            def _md_repl(match: re.Match[str]) -> str:
                target = (match.group(2) or match.group(3) or "").strip()
                if not target:
                    return match.group(0)
                alt = derive_alt_from_src(target)
                records.append((target, alt, "markdown"))
                return f"![{alt}]"

            def _img_repl(tag_match: re.Match[str]) -> str:
                tag = tag_match.group(0)
                src_m = IMG_SRC_ATTR_RE.search(tag)
                if not src_m:
                    return tag
                src = (src_m.group(1) if src_m.group(1) is not None else (src_m.group(2) or "")).strip()
                if not src:
                    return tag
                alt_m = IMG_ALT_ATTR_RE.search(tag)
                if alt_m:
                    if alt_m.group(4) is not None:
                        return tag
                    quote = '"' if alt_m.group(2) is not None else "'"
                    existing = alt_m.group(2) if alt_m.group(2) is not None else (alt_m.group(3) or "")
                    if existing.strip():
                        return tag
                    alt = derive_alt_from_src(src)
                    records.append((src, alt, "html"))
                    return tag[: alt_m.start()] + alt_m.group(1) + quote + alt + quote + tag[alt_m.end() :]
                alt = derive_alt_from_src(src)
                records.append((src, alt, "html"))
                closing = "/>" if tag.endswith("/>") else ">"
                inner = tag[: -len(closing)]
                rstripped = inner.rstrip()
                trailing = inner[len(rstripped) :]
                return f'{rstripped} alt="{alt}"{trailing}{closing}'

            chunk = MD_EMPTY_ALT_IMG_RE.sub(_md_repl, chunk)
            return IMG_TAG_RE.sub(_img_repl, chunk)

        updated = _transform_unprotected(raw_text, _fix_chunk)
        if updated == raw_text or not records:
            continue
        if not dry_run:
            rm.write_text(updated, encoding="utf-8", newline="")
        verb = "Would set" if dry_run else "Set"
        for src, alt, kind in records:
            label = "Markdown image" if kind == "markdown" else "HTML <img>"
            actions.append(
                {
                    "fixer": "alt",
                    "file": rel_rm,
                    "applied": not dry_run,
                    "detail": f'{verb} missing alt text "{alt}" on {label} {src}',
                }
            )
    return actions


def build_starter_llms_txt(repo_root: Path, facts: dict[str, Any]) -> str:
    """Build a truthful starter `llms.txt` populated strictly from `scan_repo.scan_repository()`."""
    name = str(facts.get("name") or repo_root.name)
    repo_slug = facts.get("repo")
    desc = facts.get("description")
    clean_desc = " ".join(str(desc).split()) if isinstance(desc, str) else ""
    summary_line = (
        clean_desc
        if clean_desc
        else (f"Concise agent-readable index for {repo_slug}." if repo_slug else f"Concise agent-readable index for {name}.")
    )

    lines: list[str] = [f"# {name}", "", f"> {summary_line}", ""]

    # Factual metadata section
    meta_items: list[str] = []
    if repo_slug:
        meta_items.append(f"- Repository: `https://github.com/{repo_slug}`")
    if facts.get("version"):
        meta_items.append(f"- Version: `{facts['version']}`")
    if facts.get("license"):
        meta_items.append(f"- License: `{facts['license']}`")
    if facts.get("runtime"):
        meta_items.append(f"- Runtime: `{str(facts['runtime']).replace('|', ' ')}`")
    if facts.get("zero_deps"):
        meta_items.append("- Dependencies: Zero third-party runtime dependencies")
    if facts.get("ci_workflow"):
        meta_items.append(f"- CI Workflow: `.github/workflows/{facts['ci_workflow']}`")

    if meta_items:
        lines.append("## Project Facts")
        lines.extend(meta_items)
        lines.append("")

    # Truthful install channels (only detected distributions)
    dists = facts.get("distributions") or []
    install_lines: list[str] = []
    for dist in dists:
        label = str(dist.get("label") or dist.get("channel") or "Install")
        cmds = [str(c).strip() for c in (dist.get("commands") or []) if str(c).strip() and not str(c).strip().startswith("#")]
        if cmds:
            install_lines.append(f"- {label}: `{cmds[0]}`")
    if install_lines:
        lines.append("## Install")
        lines.extend(install_lines)
        lines.append("")

    # Entry points & existing documentation only (zero fabricated links)
    entry_lines: list[str] = []
    for rm_name in facts.get("existing_readmes") or []:
        if (repo_root / rm_name).is_file():
            role = "Primary project documentation and quickstart." if rm_name.lower() == "readme.md" else "Localized README."
            entry_lines.append(f"- [{rm_name}]({rm_name}): {role}")
    if facts.get("has_skill_md") and (repo_root / "SKILL.md").is_file():
        entry_lines.append("- [SKILL.md](SKILL.md): Agent skill instructions.")
    for lic_name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"):
        if (repo_root / lic_name).is_file():
            lic_label = f"{facts['license']} license." if facts.get("license") else "Project license."
            entry_lines.append(f"- [{lic_name}]({lic_name}): {lic_label}")
            break
    if (repo_root / "CONTRIBUTING.md").is_file():
        entry_lines.append("- [CONTRIBUTING.md](CONTRIBUTING.md): Contribution guidelines.")
    if (repo_root / "SECURITY.md").is_file():
        entry_lines.append("- [SECURITY.md](SECURITY.md): Security policy.")

    docs_dir = repo_root / "docs"
    if docs_dir.is_dir():
        doc_files = sorted(p for p in docs_dir.glob("*.md") if p.is_file())[:10]
        for doc_p in doc_files:
            rel = doc_p.relative_to(repo_root).as_posix()
            title = doc_p.stem.replace("_", " ").replace("-", " ").title()
            entry_lines.append(f"- [{rel}]({rel}): {title}.")

    if entry_lines:
        lines.append("## Entry Points")
        lines.extend(entry_lines)
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def fix_llms_txt(repo_root: Path, *, dry_run: bool = False) -> list[dict[str, Any]]:
    """Scaffold a starter `llms.txt` if missing, populated strictly from `scan_repo`."""
    dest = repo_root / "llms.txt"
    if dest.exists():
        return []
    facts = scan_repo.scan_repository(repo_root)
    content = build_starter_llms_txt(repo_root, facts)
    if not dry_run:
        dest.write_text(content, encoding="utf-8", newline="\n")
    verb = "Would scaffold" if dry_run else "Scaffolded"
    return [
        {
            "fixer": "llms",
            "file": "llms.txt",
            "applied": not dry_run,
            "bytes": len(content.encode("utf-8")),
            "detail": f"{verb} truthful starter llms.txt from repository scan facts",
        }
    ]


def _collect_manual_suggestions(
    repo_root: Path,
    score_report: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    """Surface non-auto-fixable high-value items without mutating user prose."""
    if score_report is not None:
        return [
            {
                "id": rec["id"],
                "dimension": rec["dimension"],
                "gain": rec["gain"],
                "summary": rec["summary"],
                "command": rec["command"],
            }
            for rec in (score_report.get("recommendations") or [])
            if not rec.get("auto_fixable")
        ]

    # Lightweight lint fallback when --no-score is set
    readmes = lint_readme.discover_readmes(repo_root)
    suggestions: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for rm in readmes:
        f_list, _, _ = lint_readme.audit_single_readme(rm, repo_root)
        for f in f_list:
            if f.code in ("link/custom-uri-stripped", "trust/unpinned-attestation") and "uri-att" not in seen_ids:
                seen_ids.add("uri-att")
                suggestions.append(
                    {
                        "id": "fix-uri-attestation",
                        "dimension": "ground_truth",
                        "gain": 4,
                        "summary": f"{f.file}: {f.message}",
                        "command": "readme-craft lint .",
                    }
                )
            elif f.code.startswith("picture/") and "picture" not in seen_ids:
                seen_ids.add("picture")
                suggestions.append(
                    {
                        "id": "fix-picture-parity",
                        "dimension": "visual_craft",
                        "gain": 4,
                        "summary": f"{f.file}: {f.message}",
                        "command": "readme-craft lint .",
                    }
                )
            elif f.code in ("link/missing-file", "link/missing-anchor") and "links" not in seen_ids:
                seen_ids.add("links")
                suggestions.append(
                    {
                        "id": "fix-broken-links",
                        "dimension": "camo_media",
                        "gain": 6,
                        "summary": f"{f.file}: {f.message}",
                        "command": "readme-craft lint .",
                    }
                )
            elif f.code.startswith("sanitize/") and "sanitize" not in seen_ids:
                seen_ids.add("sanitize")
                suggestions.append(
                    {
                        "id": "redact-sanitization-leaks",
                        "dimension": "ground_truth",
                        "gain": 8,
                        "summary": f"{f.file}: {f.message}",
                        "command": "readme-craft lint .",
                    }
                )
    return suggestions


def fix_repository(
    repo_root: Path,
    *,
    only: set[str] | None = None,
    with_llms_txt: bool = False,
    dry_run: bool = False,
    no_score: bool = False,
) -> dict[str, Any]:
    """Run selected mechanical README fixers and compute Before -> After score delta."""
    repo_root = repo_root.resolve()
    if not repo_root.is_dir():
        raise FileNotFoundError(f"Repository directory does not exist: {repo_root}")

    readmes = lint_readme.discover_readmes(repo_root)
    if not readmes:
        raise FileNotFoundError(f"No README*.md files found in {repo_root}")

    if only is not None:
        invalid = sorted(only - set(ALL_FIXERS))
        if invalid:
            raise ValueError(f"Unsupported fixer(s) in --only: {', '.join(invalid)}. Valid: {', '.join(ALL_FIXERS)}")
        enabled = [f for f in ALL_FIXERS if f in only]
        if with_llms_txt and "llms" not in enabled:
            enabled.append("llms")
    else:
        enabled = list(DEFAULT_FIXERS)
        if with_llms_txt:
            enabled.append("llms")

    before_report: dict[str, Any] | None = None
    if not no_score:
        before_report = score_readme.score_repository(repo_root)

    actions: list[dict[str, Any]] = []
    if "shields" in enabled:
        actions.extend(fix_shields_badges(repo_root, readmes, dry_run=dry_run))
    if "motion" in enabled:
        actions.extend(fix_svg_reduced_motion(repo_root, readmes, dry_run=dry_run))
    if "sync" in enabled:
        actions.extend(fix_marker_sync(repo_root, dry_run=dry_run))
    if "alt" in enabled:
        actions.extend(fix_missing_image_alt(repo_root, readmes, dry_run=dry_run))
    if "llms" in enabled:
        actions.extend(fix_llms_txt(repo_root, dry_run=dry_run))

    after_report: dict[str, Any] | None = None
    if not no_score:
        after_report = before_report if dry_run else score_readme.score_repository(repo_root)

    manual_suggestions = _collect_manual_suggestions(repo_root, after_report or before_report)

    before_score = int(before_report["score"]) if before_report is not None else None
    before_grade = str(before_report["grade"]) if before_report is not None else None
    after_score = int(after_report["score"]) if after_report is not None else None
    after_grade = str(after_report["grade"]) if after_report is not None else None
    delta = (after_score - before_score) if (before_score is not None and after_score is not None) else None

    return {
        "repo_root": repo_root.as_posix(),
        "dryRun": dry_run,
        "enabled_fixers": enabled,
        "before_score": before_score,
        "before_grade": before_grade,
        "after_score": after_score,
        "after_grade": after_grade,
        "delta": delta,
        "actions": actions,
        "manual_suggestions": manual_suggestions,
    }


def format_text_summary(result: dict[str, Any]) -> str:
    prefix = "[DRY-RUN] " if result["dryRun"] else ""
    actions = result.get("actions") or []
    lines: list[str] = [
        f"{prefix}readme-craft fix: {len(actions)} action(s) across [{', '.join(result['enabled_fixers'])}]"
    ]

    if actions:
        for act in actions:
            lines.append(f"  * [{act['fixer']}] {act['file']}: {act['detail']}")
    else:
        lines.append("  = No mechanical fixes needed.")

    if result["before_score"] is not None and result["after_score"] is not None:
        b_s, b_g = result["before_score"], result["before_grade"]
        a_s, a_g = result["after_score"], result["after_grade"]
        d = int(result["delta"] or 0)
        sign = "+" if d > 0 else ""
        if result["dryRun"]:
            lines.append(f"Score: {b_s}/100 ({b_g}) [dry-run; no files modified]")
        else:
            lines.append(f"Score: {b_s}/100 ({b_g}) -> {a_s}/100 ({a_g}) [{sign}{d} pts]")

    manual = result.get("manual_suggestions") or []
    if manual:
        lines.append("")
        lines.append(f"Manual Suggestions ({len(manual)} non-destructive next step(s)):")
        for idx, item in enumerate(manual[:5], start=1):
            lines.append(f"  {idx}. (+{item['gain']} pts) {item['summary']}")
            lines.append(f"     -> {item['command']}")

    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Safely auto-fix mechanical README issues (shields.io migration, SVG reduced-motion, marker sync, missing image alt text, starter llms.txt)."
    )
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path("."), help="Repository root directory.")
    parser.add_argument(
        "--only",
        help=f"Comma-separated subset of fixers to run (choices: {', '.join(ALL_FIXERS)}).",
    )
    parser.add_argument(
        "--with-llms-txt",
        action="store_true",
        help="Also scaffold a truthful starter llms.txt from scan_repo facts if missing.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Plan and report every change without modifying any files.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON summary.")
    parser.add_argument("--no-score", action="store_true", help="Skip Before/After score computation.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    only_set: set[str] | None = None
    if args.only:
        only_set = {part.strip().lower() for part in args.only.split(",") if part.strip()}
        invalid = sorted(only_set - set(ALL_FIXERS))
        if invalid:
            print(
                f"Error: Unsupported fixer(s) in --only: {', '.join(invalid)}. Valid: {', '.join(ALL_FIXERS)}",
                file=sys.stderr,
            )
            return 2

    try:
        result = fix_repository(
            args.repo_root,
            only=only_set,
            with_llms_txt=args.with_llms_txt,
            dry_run=args.dry_run,
            no_score=args.no_score,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_text_summary(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
