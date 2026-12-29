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
import re
import sys
import urllib.parse
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import archify_bridge  # noqa: E402
import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import make_banner  # noqa: E402
import make_icon  # noqa: E402
import scan_repo  # noqa: E402

RASTER_MEDIA_EXTS = frozenset({".gif", ".png", ".webp", ".jpg", ".jpeg", ".avif"})
HTML_ATTR_ASSIGN_RE = re.compile(r"""(\b(?:src|srcset|href)\s*=\s*)(["'])([^"']*)\2""", re.IGNORECASE)
MD_REF_RE = re.compile(
    r"""(?P<bang>!?)\[(?P<label>[^\[\]]*)\]\(\s*"""
    r"""(?:(?P<lb><)(?P<t1>[^>]+)(?P<rb>>)|(?P<t2>[^\s\)]+))"""
    r"""(?P<tail>\s+(?:"[^"]*"|'[^']*'))?\s*\)"""
)
MD_PLAIN_LINK_RE = re.compile(
    r"""(?<!!)\[(?P<label>[^\[\]]*)\]\(\s*"""
    r"""(?:(?P<lb><)(?P<t1>[^>]+)(?P<rb>>)|(?P<t2>[^\s\)]+))"""
    r"""(?P<tail>\s+(?:"[^"]*"|'[^']*'))?\s*\)"""
)
MD_IMAGE_LINK_RE = re.compile(
    r"""\[(?P<inner>!\[[^\]]*\]\(\s*(?:<[^>]+>|[^\s\)]+)(?:\s+(?:"[^"]*"|'[^']*'))?\s*\))\]"""
    r"""\(\s*(?:(?P<lb><)(?P<t1>[^>]+)(?P<rb>>)|(?P<t2>[^\s\)]+))"""
    r"""(?P<tail>\s+(?:"[^"]*"|'[^']*'))?\s*\)"""
)
HTML_ANCHOR_RE = re.compile(r"<a\b([^>]*)>(.*?)</a\s*>", re.IGNORECASE | re.DOTALL)
HREF_ATTR_RE = re.compile(r"""(\bhref\s*=\s*)(["'])([^"']*)\2""", re.IGNORECASE)
HTML_IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
ALT_ATTR_RE = re.compile(r"""(\balt\s*=\s*)(["'])(.*?)\2""", re.IGNORECASE | re.DOTALL)
MD_IMAGE_ALT_RE = re.compile(r"!\[(?P<alt>[^\]]*)\](?=\()")
HTML_COMMENT_BLOCK_RE = re.compile(r"<!--.*?-->", re.DOTALL)
INLINE_CODE_SPAN_RE = re.compile(r"`[^`\n]+`")
FENCED_LINE_RE = re.compile(r"^(`{3,}|~{3,})(.*)$")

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


def _fix_project_name_anchors(text: str, meta: dict[str, Any]) -> str:
    if "project-name" not in text:
        return text
    slug = lint_readme.github_anchor_slug(meta["name"])
    if not slug:
        return text

    def _fix_anchor_value(value: str) -> str:
        return value.replace("project-name", slug) if "project-name" in value else value

    def _html_href_repl(m: re.Match[str]) -> str:
        return f"{m.group(1)}#{_fix_anchor_value(m.group(3))}{m.group(2)}"

    text = re.sub(
        r'(\bhref\s*=\s*)(["\'])#([^"\']*project-name[^"\']*)\2',
        _html_href_repl,
        text,
        flags=re.IGNORECASE,
    )
    return re.sub(
        r"(\]\(\s*)#([^\s\)]*project-name[^\s\)]*)",
        lambda m: f"{m.group(1)}#{_fix_anchor_value(m.group(2))}",
        text,
    )


def _apply_placeholders(text: str, meta: dict[str, Any]) -> str:
    out = text.replace("<owner>/<repo>", meta["repo"])
    out = out.replace("<project-name>", meta["name"])
    repo_segment = meta["repo"].split("/")[-1] or meta["name"]
    out = out.replace("<repo>", repo_segment)
    out = _fix_project_name_anchors(out, meta)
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


def _protected_intervals(text: str, *, protect_inline_code: bool = True) -> list[tuple[int, int]]:
    intervals: list[tuple[int, int]] = []
    pos = 0
    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_start = 0
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        m = FENCED_LINE_RE.match(stripped)
        if m:
            marker, info = m.group(1), m.group(2).strip()
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                fence_start = pos
            elif marker[0] == fence_char and len(marker) >= fence_len and not info:
                in_fence = False
                intervals.append((fence_start, pos + len(line)))
        pos += len(line)
    if in_fence:
        intervals.append((fence_start, len(text)))
    for m in HTML_COMMENT_BLOCK_RE.finditer(text):
        intervals.append((m.start(), m.end()))
    if protect_inline_code:
        for m in INLINE_CODE_SPAN_RE.finditer(text):
            intervals.append((m.start(), m.end()))
    if not intervals:
        return []
    intervals.sort()
    merged: list[tuple[int, int]] = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _map_prose(text: str, fn: Callable[[str], str], *, protect_inline_code: bool = True) -> str:
    intervals = _protected_intervals(text, protect_inline_code=protect_inline_code)
    if not intervals:
        return fn(text)
    parts: list[str] = []
    last = 0
    for start, end in intervals:
        if start > last:
            parts.append(fn(text[last:start]))
        parts.append(text[start:end])
        last = end
    if last < len(text):
        parts.append(fn(text[last:]))
    return "".join(parts)


def _replace_group(match: re.Match[str], group: str, new_value: str) -> str:
    whole = match.group(0)
    start = match.start(group) - match.start()
    end = match.end(group) - match.start()
    return whole[:start] + new_value + whole[end:]


def _split_local_target(raw: str) -> tuple[str, str]:
    m = re.search(r"[#?]", raw)
    if not m:
        return raw, ""
    return raw[: m.start()], raw[m.start() :]


def _norm_rel_path(raw: str) -> str:
    cleaned = urllib.parse.unquote(raw).replace("\\", "/").strip()
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def _is_local_ref(raw: str) -> bool:
    val = raw.strip()
    if not val or val.startswith("#"):
        return False
    if lint_readme.EXTERNAL_SCHEME_RE.match(val):
        return False
    if val.startswith("<") or val.startswith("{{"):
        return False
    return True


def _exists_in_target(target: Path, rel_path: str) -> bool:
    candidate = (target / rel_path).resolve()
    try:
        candidate.relative_to(target)
    except ValueError:
        return False
    return candidate.exists()


def _transform_refs_in_chunk(chunk: str, fn: Callable[[str], str]) -> str:
    def _html_repl(m: re.Match[str]) -> str:
        attr = m.group(1).split("=", 1)[0].strip().lower()
        quote = m.group(2)
        value = m.group(3)
        if attr == "srcset":
            parts: list[str] = []
            changed = False
            for item in value.split(","):
                pieces = item.strip().split()
                if not pieces:
                    continue
                new_url = fn(pieces[0])
                if new_url != pieces[0]:
                    changed = True
                rest = " ".join(pieces[1:])
                parts.append(new_url + (f" {rest}" if rest else ""))
            if not changed:
                return m.group(0)
            new_value = ", ".join(parts)
        else:
            new_value = fn(value)
            if new_value == value:
                return m.group(0)
        return f"{m.group(1)}{quote}{new_value}{quote}"

    chunk = HTML_ATTR_ASSIGN_RE.sub(_html_repl, chunk)

    def _md_repl(m: re.Match[str]) -> str:
        group = "t1" if m.group("t1") is not None else "t2"
        old = m.group(group)
        new = fn(old)
        if new == old:
            return m.group(0)
        return _replace_group(m, group, new)

    return MD_REF_RE.sub(_md_repl, chunk)


def _xml_escape(value: str) -> str:
    return saxutils.escape(value, {'"': "&quot;"})


def _svg_theme(rel_path: str, default: str = "light") -> str:
    low = Path(rel_path).stem.lower()
    if low.endswith("-dark") or low == "dark" or "-dark-" in low:
        return "dark"
    if low.endswith("-light") or low == "light" or "-light-" in low:
        return "light"
    return default


def _pretty_svg_label(rel_path: str) -> str:
    stem = Path(rel_path).stem
    low = stem.lower()
    for suffix in ("-dark", "-light"):
        if low.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    words = [w for w in re.split(r"[-_]+", stem) if w]
    label = " ".join(w.capitalize() if w.isalpha() else w for w in words)
    return label or "Visual Preview"


def _render_starter_svg(rel_path: str, meta: dict[str, Any], *, palette: str = "cyan") -> str:
    theme = _svg_theme(rel_path)
    pretty = _pretty_svg_label(rel_path)
    low = Path(rel_path).stem.lower()
    if "banner" in low or "cover" in low:
        description = (meta.get("description") or "").strip()
        return make_banner.render_cover_svg(
            title=meta["name"],
            subtitle=description or f"{pretty} starter visual — replace with your own artwork",
            style="editorial-glass",
            theme=theme,
            palette=palette if palette in make_icon.PALETTES else "cyan",
            width=1200,
            height=300,
            lang="en",
            text=meta["name"][:2].upper() or "RC",
        )
    is_dark = theme == "dark"
    if is_dark:
        bg0, border, fg, muted, accent, accent2, panel = (
            "#0d1117",
            "#30363d",
            "#f0f6fc",
            "#8b949e",
            "#38bdf8",
            "#a78bfa",
            "#21262d",
        )
    else:
        bg0, border, fg, muted, accent, accent2, panel = (
            "#ffffff",
            "#d0d7de",
            "#1f2328",
            "#57606a",
            "#0969da",
            "#8250df",
            "#eaeef2",
        )
    w, h = 840, 360
    name = meta["name"]
    font = make_banner.FONT_STACK_EN
    title = f"{name} — {pretty}"
    aria = f"{name} {pretty} starter diagram"
    body: list[str] = []
    if "benchmark" in low:
        body.append(
            f'  <text x="48" y="114" font-family="{font}" font-size="16" font-weight="600" fill="{muted}">'
            "Starter benchmark visual</text>"
        )
        bar_specs = (
            ("Baseline", 0.86, muted),
            ("Optimized", 0.34, accent),
            ("Warm cache", 0.18, accent2),
            ("Target", 0.10, accent),
        )
        for idx, (label, ratio, color) in enumerate(bar_specs):
            y = 146 + idx * 42
            bar_w = int(540 * ratio)
            body.append(
                f'  <text x="48" y="{y + 18}" font-family="{font}" font-size="14" fill="{fg}">'
                f"{_xml_escape(label)}</text>"
            )
            body.append(f'  <rect x="190" y="{y}" width="540" height="22" rx="6" fill="{panel}"/>')
            body.append(f'  <rect x="190" y="{y}" width="{bar_w}" height="22" rx="6" fill="{color}" fill-opacity="0.85"/>')
        body.append(
            f'  <text x="48" y="326" font-family="{font}" font-size="12" fill="{muted}">'
            "Starter placeholder — replace with your own exported benchmark chart.</text>"
        )
    elif any(token in low for token in ("flow", "workflow", "architecture", "pipeline")):
        steps = (
            ("Input", "collect", muted),
            ("Plan", "resolve", accent),
            ("Execute", "run", accent2),
            ("Verify", "assert", accent),
        )
        box_w, box_h, gap = 168, 86, 24
        start_x = 52
        y = 158
        for idx, (step, hint, color) in enumerate(steps):
            x = start_x + idx * (box_w + gap)
            body.append(
                f'  <rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="14" fill="{panel}" '
                f'stroke="{color}" stroke-opacity="0.6" stroke-width="1.5"/>'
            )
            body.append(
                f'  <text x="{x + box_w // 2}" y="{y + 38}" text-anchor="middle" font-family="{font}" '
                f'font-size="17" font-weight="700" fill="{fg}">{_xml_escape(step)}</text>'
            )
            body.append(
                f'  <text x="{x + box_w // 2}" y="{y + 62}" text-anchor="middle" font-family="{font}" '
                f'font-size="12" fill="{muted}">{_xml_escape(hint)}</text>'
            )
            if idx < len(steps) - 1:
                x1 = x + box_w
                x2 = x + box_w + gap
                cy = y + box_h // 2
                body.append(f'  <line x1="{x1}" y1="{cy}" x2="{x2 - 6}" y2="{cy}" stroke="{muted}" stroke-width="2"/>')
                body.append(f'  <polygon points="{x2 - 8},{cy - 5} {x2},{cy} {x2 - 8},{cy + 5}" fill="{muted}"/>')
        body.append(
            f'  <text x="48" y="326" font-family="{font}" font-size="12" fill="{muted}">'
            "Starter schematic — replace with your own exported workflow diagram.</text>"
        )
    else:
        body.append(f'  <rect x="48" y="108" width="744" height="184" rx="18" fill="{panel}" stroke="{border}" stroke-width="1.2"/>')
        body.append(f'  <rect x="86" y="140" width="466" height="120" rx="12" fill="{bg0}" stroke="{border}" stroke-width="1.2"/>')
        body.append(f'  <rect x="106" y="158" width="150" height="12" rx="6" fill="{accent}" fill-opacity="0.8"/>')
        body.append(f'  <rect x="106" y="184" width="392" height="9" rx="4.5" fill="{fg}" fill-opacity="0.18"/>')
        body.append(f'  <rect x="106" y="204" width="318" height="9" rx="4.5" fill="{fg}" fill-opacity="0.14"/>')
        body.append(f'  <rect x="106" y="224" width="354" height="9" rx="4.5" fill="{accent2}" fill-opacity="0.38"/>')
        body.append(
            f'  <circle cx="666" cy="200" r="42" fill="{accent}" fill-opacity="0.16" '
            f'stroke="{accent}" stroke-opacity="0.6" stroke-width="1.5"/>'
        )
        body.append(f'  <polygon points="656,182 656,218 686,200" fill="{accent}"/>')
        body.append(
            f'  <text x="48" y="326" font-family="{font}" font-size="12" fill="{muted}">'
            "Starter visual placeholder — replace with your own recording or exported image.</text>"
        )
    safe_title = title if len(title) <= 54 else title[:53].rstrip() + "…"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{_xml_escape(aria)}">\n'
        f"  <title>{saxutils.escape(safe_title)}</title>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="{bg0}" stroke="{border}" stroke-width="1.5"/>\n'
        f'  <rect x="0" y="0" width="{w}" height="8" fill="{accent}"/>\n'
        f'  <text x="48" y="74" font-family="{font}" font-size="30" font-weight="800" fill="{fg}">{saxutils.escape(safe_title)}</text>\n'
        f"{chr(10).join(body)}\n"
        "</svg>\n"
    )


def _render_badge_for_path(rel_path: str, meta: dict[str, Any]) -> str:
    stem = Path(rel_path).stem
    low = stem.lower()
    if low.startswith("license-"):
        label, message, color = "License", meta["license"], "#2ea44f"
    elif low.startswith("platform-"):
        tail = low[len("platform-") :]
        messages = {
            "macos-win-linux": "macOS · Windows · Linux",
            "macos-windows-linux": "macOS · Windows · Linux",
            "cross-platform": "macOS · Linux · Windows",
        }
        label = "Platform"
        message = messages.get(tail, tail.replace("-", " ").title() or "Cross-Platform")
        color = "#1f232b"
    elif low.startswith("dependencies"):
        label, message, color = "Dependencies", "Zero", "#4f46e5"
    elif low.startswith("runtime-"):
        tail = low[len("runtime-") :]
        label = "Runtime"
        message = "Local-First" if tail == "local-first" else (tail.replace("-", " ").title() or "Ready")
        color = "#0e7490"
    else:
        parts = [p for p in re.split(r"[-_]+", stem) if p]
        if len(parts) >= 2:
            label = parts[0].title()
            message = " ".join(p.title() for p in parts[1:])
        else:
            label = ""
            message = parts[0].title() if parts else "Badge"
        color = "#0969da"
    return make_badges.render_badge_svg(label=label, message=message, color=color)


def _boost_alt(alt: str, meta: dict[str, Any]) -> str:
    cleaned = " ".join(alt.strip().split())
    if len(cleaned) >= 6:
        return alt
    name = (meta.get("name") or "project").strip() or "project"
    candidate = f"{name} {cleaned}".strip() if cleaned else f"{name} preview image"
    if len(candidate) < 6:
        candidate = f"{candidate} preview image"
    return candidate


def _process_readme_refs(
    text: str,
    *,
    target: Path,
    planned: set[str],
    generated: dict[str, str],
    meta: dict[str, Any],
    palette: str,
) -> str:
    def _available(rel_path: str) -> bool:
        return rel_path in planned or rel_path in generated or _exists_in_target(target, rel_path)

    def _rewrite_media(raw: str) -> str:
        if not _is_local_ref(raw):
            return raw
        main, suffix = _split_local_target(raw.strip())
        rel = _norm_rel_path(main)
        if not rel or Path(rel).suffix.lower() not in RASTER_MEDIA_EXTS:
            return raw
        if _available(rel):
            return raw
        new_rel = Path(rel).with_suffix(".svg").as_posix()
        return new_rel + suffix

    text = _map_prose(text, lambda chunk: _transform_refs_in_chunk(chunk, _rewrite_media))

    local_targets, _ = lint_readme.extract_refs(text)
    for raw_target in local_targets:
        main, _ = _split_local_target(raw_target.strip())
        rel = _norm_rel_path(main)
        if not rel:
            continue
        suffix = Path(rel).suffix.lower()
        if suffix not in lint_readme.LOCAL_IMAGE_EXTS or _available(rel):
            continue
        if suffix == ".svg":
            if rel.startswith("docs/assets/badges/"):
                generated[rel] = _render_badge_for_path(rel, meta)
            else:
                generated[rel] = _render_starter_svg(rel, meta, palette=palette)

    def _should_delink(raw: str) -> bool:
        if not _is_local_ref(raw):
            return False
        main, _ = _split_local_target(raw.strip())
        rel = _norm_rel_path(main)
        if not rel:
            return False
        if Path(rel).suffix.lower() in lint_readme.LOCAL_IMAGE_EXTS:
            return False
        return not _available(rel)

    def _delink_chunk(chunk: str) -> str:
        def _anchor_repl(m: re.Match[str]) -> str:
            attrs, inner = m.group(1), m.group(2)
            href_m = HREF_ATTR_RE.search(attrs)
            if not href_m:
                return m.group(0)
            if _should_delink(href_m.group(3)):
                return inner
            return m.group(0)

        chunk = HTML_ANCHOR_RE.sub(_anchor_repl, chunk)

        def _md_image_link_repl(m: re.Match[str]) -> str:
            target_raw = m.group("t1") if m.group("t1") is not None else m.group("t2")
            if _should_delink(target_raw):
                return m.group("inner")
            return m.group(0)

        chunk = MD_IMAGE_LINK_RE.sub(_md_image_link_repl, chunk)

        def _md_link_repl(m: re.Match[str]) -> str:
            target_raw = m.group("t1") if m.group("t1") is not None else m.group("t2")
            if _should_delink(target_raw):
                return m.group("label")
            return m.group(0)

        return MD_PLAIN_LINK_RE.sub(_md_link_repl, chunk)

    text = _map_prose(text, _delink_chunk, protect_inline_code=False)

    def _fix_chunk_alts(chunk: str) -> str:
        def _img_repl(m: re.Match[str]) -> str:
            tag = m.group(0)
            alt_m = ALT_ATTR_RE.search(tag)
            if alt_m:
                old = alt_m.group(3)
                new = _boost_alt(old, meta)
                if new == old:
                    return tag
                escaped = saxutils.escape(new, {'"': "&quot;", "'": "&#39;"})
                return tag[: alt_m.start(3)] + escaped + tag[alt_m.end(3) :]
            alt_value = saxutils.escape(_boost_alt("", meta), {'"': "&quot;"})
            close = tag.rfind("/>")
            if close == -1:
                close = tag.rfind(">")
            if close == -1:
                return tag
            return f'{tag[:close]} alt="{alt_value}" {tag[close:]}'

        chunk = HTML_IMG_TAG_RE.sub(_img_repl, chunk)

        def _md_img_repl(m: re.Match[str]) -> str:
            old = m.group("alt")
            new = _boost_alt(old, meta)
            if new == old:
                return m.group(0)
            return _replace_group(m, "alt", new.replace("]", ""))

        return MD_IMAGE_ALT_RE.sub(_md_img_repl, chunk)

    return _map_prose(text, _fix_chunk_alts)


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

    # 1. Render templates (EN + optional ZH)
    en_src = tpl_dir / "README.md"
    readme_en = _apply_placeholders(en_src.read_text(encoding="utf-8"), meta)
    readme_zh: str | None = None
    if bilingual:
        zh_src = tpl_dir / "README.zh-CN.md"
        if zh_src.is_file():
            readme_zh = _apply_placeholders(zh_src.read_text(encoding="utf-8"), meta)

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
    icon_files = [
        ("docs/assets/icon-light.svg", icon_light),
        ("docs/assets/icon-dark.svg", icon_dark),
        ("docs/assets/icon.svg", icon_dark),
    ]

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
    badge_files: list[tuple[str, str]] = [
        (
            "docs/assets/badges.json",
            json.dumps(manifest_payload, indent=2, ensure_ascii=False) + "\n",
        )
    ]
    for spec in badge_specs:
        fname = spec.get("filename") or f"{make_badges.slugify(spec['label'] + '-' + spec['message'])}.svg"
        svg = make_badges.render_badge_svg(
            label=spec["label"],
            message=spec["message"],
            color=spec["color"],
        )
        badge_files.append((f"docs/assets/badges/{fname}", svg))

    # 4. Optional starter llms.txt
    llms_content: str | None = None
    if with_llms_txt:
        llms_content = (
            f"# {meta['name']}\n\n"
            f"> Concise agent-readable index for {meta['repo']}.\n\n"
            "## Entry Points\n"
            "- [README.md](README.md): Overview, quickstart, and architecture.\n"
            "- [LICENSE](LICENSE): Project license.\n"
        )

    # Process local README references so every generated repo passes strict lint out of the box.
    core_planned: set[str] = {
        "README.md",
        "docs/assets/icon-light.svg",
        "docs/assets/icon-dark.svg",
        "docs/assets/icon.svg",
        "docs/assets/badges.json",
    }
    core_planned.update(rel for rel, _ in badge_files)
    if readme_zh is not None:
        core_planned.add("README.zh-CN.md")
    if llms_content is not None:
        core_planned.add("llms.txt")

    generated_assets: dict[str, str] = {}
    readme_en = _process_readme_refs(
        readme_en,
        target=target,
        planned=core_planned,
        generated=generated_assets,
        meta=meta,
        palette=palette,
    )
    if readme_zh is not None:
        readme_zh = _process_readme_refs(
            readme_zh,
            target=target,
            planned=core_planned,
            generated=generated_assets,
            meta=meta,
            palette=palette,
        )

    _write("README.md", readme_en)
    if readme_zh is not None:
        _write("README.zh-CN.md", readme_zh)
    for rel_dest, content in icon_files:
        _write(rel_dest, content)
    for rel_dest, content in badge_files:
        _write(rel_dest, content)
    for rel_dest in sorted(generated_assets):
        _write(rel_dest, generated_assets[rel_dest])
    if llms_content is not None:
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
