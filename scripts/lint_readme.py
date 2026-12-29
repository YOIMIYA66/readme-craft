#!/usr/bin/env python3
"""Zero-dependency GitHub README quality, Camo-safety, badge-timeout & sanitization linter.

Checks:
  L1 (Local integrity & visual hygiene):
    - Every local Markdown/HTML asset & relative file reference exists
    - Internal #anchor links match real headings (English + CJK GitHub slug rules)
    - Every <picture> pairs prefers-color-scheme: dark with a fallback <img>
    - Flags static img.shields.io/badge/... URLs (prevents Camo timeout regressions)
    - Flags oversized GIFs (> 3 MB warn, > 10 MB error), SVGs (> 1 MB), total media (> 25 MB), and raster PNG/GIF/JPEG > 4000px
    - Detects stale Archify specs when docs/archify/*.json is newer than exported SVGs
    - Audits referenced SVGs for GitHub CSP blockers (<script>, on*=, external <image>, @import)
    - Hygiene: flags > 8 badges in top hero block & unlabeled opening code fences
    - Pre-publish sanitization: flags local user paths and leaked secret token prefixes
  L2 (Bilingual parity):
    - Cross-links between README.md and sibling locales (e.g. README.zh-CN.md)
    - Warns if major heading counts (## ) or code-block counts diverge significantly
  L3 (Optional --check-links):
    - Paced concurrent external URL reachability probe (HEAD -> GET fallback + retries)
  Output formats:
    - `--format text` (default), `--format json` (or `--json`), `--format github` (PR annotations),
      `--format sarif` (SARIF 2.1.0 diagnostics)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import socket
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

try:
    import tomllib  # type: ignore[import-not-found]
except ImportError:  # Python 3.10 fallback
    tomllib = None  # type: ignore[assignment]

try:
    from _version import resolve_version
except ImportError:  # standalone single-file copy without _version.py
    def resolve_version(default: str = "1.9.0") -> str:
        return default

HTML_ATTR_RE = re.compile(r"""\b(src|srcset|href)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
MD_LINK_RE = re.compile(r"""!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s\)]+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""")
EXTERNAL_SCHEME_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)
FENCED_CODE_RE = re.compile(r"(^|\n)(`{3,}|~{3,})[^\n]*\n.*?\n\2[ \t]*(?=\n|$)", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$", re.MULTILINE)
PICTURE_RE = re.compile(r"<picture\b[^>]*>(.*?)</picture>", re.IGNORECASE | re.DOTALL)
STATIC_SHIELDS_RE = re.compile(
    r"https?://img\.shields\.io/(?:badge|static)/(?:[^\s\"'<>()]|\([^\s\"'<>()]*\))+",
    re.IGNORECASE,
)
SHIELDS_BASE64_RE = re.compile(
    r"https?://img\.shields\.io/[^\s\"'<>`)]*(?:data:image/|data%3Aimage%2F)",
    re.IGNORECASE,
)
CUSTOM_URI_SCHEME_RE = re.compile(
    r"^(?:cursor://|vscode:|vscode-insiders:|goose://|raycast://|kiro://|zed://)",
    re.IGNORECASE,
)
DEPRECATED_REDIRECTS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (re.compile(r"cursor\.com/en/install-mcp\b", re.IGNORECASE), "cursor.com/en/install-mcp", "cursor.com/install-mcp"),
    (re.compile(r"railway\.app/button\.svg\b", re.IGNORECASE), "railway.app/button.svg", "railway.com/button.svg"),
)
FLAKY_EXTERNAL_RE = re.compile(
    r"\b(?:capsule-render\.vercel\.app|readme-typing-svg\.demolab\.com|static\.pepy\.tech|badge\.fury\.io)\b",
    re.IGNORECASE,
)
GH_ATTESTATION_RE = re.compile(r"\bgh\s+attestation\s+verify\b")
HARDCODED_STARS_RE = re.compile(
    r"\b(?:\d+(?:\.\d+)?[kKmM]\+?|\d{1,3}(?:,\d{3})+\+?)\s+stars?\b",
    re.IGNORECASE,
)
SEMVER_TAG_RE = re.compile(r"\bv(\d+\.\d+\.\d+)\b")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
DISABLE_COMMENT_RE = re.compile(
    r"<!--\s*readme-craft-(disable-next-line|disable|enable)\s+([^>]*?)\s*-->",
    re.IGNORECASE,
)
RULE_CODE_ALIASES: dict[str, str] = {
    "hero/badge-count": "badge/hero-too-many",
}
LOCAL_IMAGE_EXTS = frozenset({".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"})
HTTPS_URL_RE = re.compile(r"https://[^\s\"')<>`]+")
HERO_BADGE_RE = re.compile(r"(?:badges/|badgen\.net|shields\.io|/badge\.svg)", re.IGNORECASE)

SVG_SCRIPT_RE = re.compile(r"<script\b", re.IGNORECASE)
SVG_EVENT_HANDLER_RE = re.compile(r"""\bon[a-z]+\s*=\s*["']""", re.IGNORECASE)
SVG_EXT_IMG_RE = re.compile(r'<(?:image|use)\b[^>]*\b(?:xlink:)?href\s*=\s*["\']https?://', re.IGNORECASE)
SVG_EXT_IMPORT_RE = re.compile(r'@import\s+url\(\s*["\']?https?://', re.IGNORECASE)
SVG_FOREIGN_OBJ_RE = re.compile(r"<foreignObject\b", re.IGNORECASE)
SVG_KEYFRAMES_RE = re.compile(r"@keyframes\b", re.IGNORECASE)
SVG_REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion", re.IGNORECASE)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")

LOCAL_PATH_RE = re.compile(
    r"(?:(?<![A-Za-z0-9_])[A-Za-z]:[/\\](?:Users|Documents and Settings)[/\\][^\s\"'`<>]+|"
    r"(?<![A-Za-z0-9_])/(?:Users|home)/(?!user\b|username\b|<)[A-Za-z0-9._-]+/[^\s\"'`<>]+)",
    re.IGNORECASE,
)
SECRET_PREFIX_RE = re.compile(
    r"\b(?:ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,})\b"
)

SKIP_LINK_HOSTS = frozenset({"linkedin.com", "www.linkedin.com", "x.com", "twitter.com"})
HEAD_FALLBACK_STATUSES = frozenset({403, 404, 405, 429, 501})
TRANSIENT_STATUSES = frozenset({429, 500, 502, 503, 504})
USER_AGENT = "Mozilla/5.0 (compatible; ReadmeCraftLinter/1.4)"


@dataclass
class Finding:
    level: str  # "error" | "warn"
    code: str
    file: str
    message: str
    line: int | None = None


def _normalize_rule_code(code: str) -> str:
    cleaned = code.strip().lower()
    return RULE_CODE_ALIASES.get(cleaned, cleaned)


def _parse_toml_tool_readme_craft_fallback(text: str) -> dict[str, Any]:
    """Parse [tool.readme-craft] on Python 3.10 by delegating to scan_repo._parse_toml_fallback()."""
    script_dir = Path(__file__).resolve().parent
    if str(script_dir) not in sys.path:
        sys.path.insert(0, str(script_dir))
    import scan_repo  # noqa: E402

    parsed = scan_repo._parse_toml_fallback(text)
    tool_tbl = parsed.get("tool")
    if isinstance(tool_tbl, dict):
        cand = tool_tbl.get("readme-craft") or tool_tbl.get("readme_craft")
        if isinstance(cand, dict):
            return {str(k).replace("-", "_"): v for k, v in cand.items()}
    return {}


def load_lint_config(repo_root: Path) -> dict[str, Any]:
    """Load optional lint defaults from [tool.readme-craft] in pyproject.toml and .readme-craft.json."""
    merged: dict[str, Any] = {}
    pyproject = repo_root / "pyproject.toml"
    if pyproject.is_file():
        try:
            raw_text = pyproject.read_text(encoding="utf-8")
            section: dict[str, Any] = {}
            if tomllib is not None:
                parsed = tomllib.loads(raw_text)
                tool_tbl = parsed.get("tool")
                if isinstance(tool_tbl, dict):
                    cand = tool_tbl.get("readme-craft") or tool_tbl.get("readme_craft")
                    if isinstance(cand, dict):
                        section = cand
            else:
                section = _parse_toml_tool_readme_craft_fallback(raw_text)
            for k, v in section.items():
                merged[str(k).replace("-", "_")] = v
        except (OSError, ValueError):
            pass

    rc_json = repo_root / ".readme-craft.json"
    if rc_json.is_file():
        try:
            parsed_json = json.loads(rc_json.read_text(encoding="utf-8"))
            if isinstance(parsed_json, dict):
                # Support nested {"lint": {...}} or flat top-level keys
                source = parsed_json.get("lint") if isinstance(parsed_json.get("lint"), dict) else parsed_json
                for k, v in source.items():
                    merged[str(k).replace("-", "_")] = v
        except (OSError, ValueError):
            pass

    if isinstance(merged.get("disabled_rules"), list):
        merged["disabled_rules"] = [_normalize_rule_code(str(c)) for c in merged["disabled_rules"] if str(c).strip()]
    return merged


def parse_inline_suppressions(md_text: str) -> tuple[set[str], dict[int, set[str]]]:
    """Parse <!-- readme-craft-disable ... --> comments outside fenced/inline code."""
    file_wide: set[str] = set()
    line_codes: dict[int, set[str]] = {}
    cleaned_lines = [strip_inline_code(ln) for ln in strip_fenced_code(md_text).splitlines()]
    active_block: set[str] = set()

    enable_lines_by_code: dict[str, list[int]] = {}
    enable_all_lines: list[int] = []
    for ln_no, line in enumerate(cleaned_lines, start=1):
        for m in DISABLE_COMMENT_RE.finditer(line):
            if m.group(1).lower() != "enable":
                continue
            for raw_c in re.split(r"[\s,]+", m.group(2).strip()):
                c = _normalize_rule_code(raw_c)
                if not c:
                    continue
                if c in ("all", "*"):
                    enable_all_lines.append(ln_no)
                else:
                    enable_lines_by_code.setdefault(c, []).append(ln_no)

    for line_no, line in enumerate(cleaned_lines, start=1):
        if active_block:
            line_codes.setdefault(line_no, set()).update(active_block)
        matches = list(DISABLE_COMMENT_RE.finditer(line))
        if not matches:
            continue
        non_comment = HTML_COMMENT_RE.sub("", line).strip()
        for m in matches:
            directive = m.group(1).lower()
            raw_codes = re.split(r"[\s,]+", m.group(2).strip())
            codes = {_normalize_rule_code(c) for c in raw_codes if c.strip()}
            if not codes:
                continue
            if directive == "disable-next-line":
                line_codes.setdefault(line_no + 1, set()).update(codes)
            elif directive == "enable":
                if "all" in codes or "*" in codes:
                    active_block.clear()
                else:
                    active_block.difference_update(codes)
            else:  # disable
                if non_comment:
                    line_codes.setdefault(line_no, set()).update(codes)
                else:
                    for c in codes:
                        later_enable = any(el > line_no for el in enable_all_lines) or any(
                            el > line_no for el in enable_lines_by_code.get(c, [])
                        )
                        if later_enable:
                            active_block.add(c)
                            line_codes.setdefault(line_no, set()).add(c)
                        else:
                            file_wide.add(c)
    return file_wide, line_codes


def strip_prose_code_and_comments(md_text: str) -> str:
    """Strip fenced code, then inline code, then HTML comments while preserving line counts."""
    no_fences = strip_fenced_code(md_text)
    no_inline = "\n".join(strip_inline_code(ln) for ln in no_fences.splitlines())
    return HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), no_inline)


def _is_suppressed(finding: Finding, file_wide: set[str], line_codes: dict[int, set[str]]) -> bool:
    code = _normalize_rule_code(finding.code)
    if "all" in file_wide or "*" in file_wide or code in file_wide:
        return True
    if finding.line is not None:
        on_line = line_codes.get(finding.line, set())
        if "all" in on_line or "*" in on_line or code in on_line:
            return True
    return False


def strip_fenced_code(text: str) -> str:
    return FENCED_CODE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def strip_inline_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", text)


def inspect_image_dimensions(path: Path) -> tuple[int, int] | None:
    """Parse (width, height) of PNG, GIF, JPEG, or WebP headers using pure Python stdlib."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 24:
        return None

    # PNG: 8-byte signature + 4-byte length + 'IHDR' + 4-byte width + 4-byte height
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return int(w), int(h)

    # GIF87a / GIF89a: 6-byte signature + 2-byte LE width + 2-byte LE height
    if data[:6] in (b"GIF87a", b"GIF89a"):
        w, h = struct.unpack("<HH", data[6:10])
        return int(w), int(h)

    # WebP (RIFF....WEBP): VP8X extended, VP8 lossy, or VP8L lossless
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X" and len(data) >= 30:
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
            return int(w), int(h)
        if chunk == b"VP8 " and len(data) >= 30 and data[23:26] == b"\x9d\x01\x2a":
            raw_w, raw_h = struct.unpack("<HH", data[26:30])
            return int(raw_w & 0x3FFF), int(raw_h & 0x3FFF)
        if chunk == b"VP8L" and len(data) >= 25 and data[20] == 0x2F:
            bits = struct.unpack("<I", data[21:25])[0]
            return int((bits & 0x3FFF) + 1), int(((bits >> 14) & 0x3FFF) + 1)
        return None

    # JPEG: walk SOI (0xFFD8) markers until SOF0..SOF3 (0xFFC0..0xFFC3)
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 4 <= n:
            if data[i] != 0xFF:
                i += 1
                continue
            while i < n and data[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > n:
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if seg_len < 2 or i + seg_len > n:
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3) and i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return int(w), int(h)
            i += seg_len
    return None


def github_anchor_slug(heading: str) -> str:
    clean = re.sub(r"<[^>]+>", "", heading)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    clean = clean.replace("`", "").strip().lower()
    out_chars: list[str] = []
    for ch in clean:
        if ch.isalnum() or ch in (" ", "-", "_"):
            out_chars.append(ch)
    return "".join(out_chars).strip().replace(" ", "-")


def collect_anchors(md_text: str) -> set[str]:
    stripped = strip_fenced_code(md_text)
    counts: dict[str, int] = {}
    anchors: set[str] = set()
    for m in HEADING_RE.finditer(stripped):
        base = github_anchor_slug(m.group(2))
        if not base:
            continue
        idx = counts.get(base, 0)
        counts[base] = idx + 1
        anchors.add(base if idx == 0 else f"{base}-{idx}")
    for m in re.finditer(r'\b(?:id|name)\s*=\s*["\']([^"\']+)["\']', stripped, re.IGNORECASE):
        anchors.add(m.group(1).strip().lower())
    return anchors


def extract_refs(md_text: str) -> tuple[list[str], list[str]]:
    prose = strip_prose_code_and_comments(md_text)
    local_targets: list[str] = []
    anchors: list[str] = []

    def _classify(raw: str) -> None:
        val = raw.strip()
        if not val or EXTERNAL_SCHEME_RE.match(val):
            return
        if val.startswith("#"):
            anchors.append(urllib.parse.unquote(val[1:]).lower())
            return
        local_targets.append(val)

    for m in HTML_ATTR_RE.finditer(prose):
        attr = m.group(1).lower()
        val = m.group(2) if m.group(2) is not None else m.group(3)
        if attr == "srcset":
            for item in val.split(","):
                parts = item.strip().split()
                if parts:
                    _classify(parts[0])
        else:
            _classify(val)

    for m in MD_LINK_RE.finditer(prose):
        target = m.group(1) if m.group(1) is not None else m.group(2)
        _classify(target)

    return local_targets, anchors


def find_unlabeled_fences(md_text: str) -> list[int]:
    """Return 1-based line numbers of opening code fences missing a language tag."""
    unlabeled: list[int] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(md_text.splitlines(), start=1):
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if not m:
            continue
        marker, info = m.group(1), m.group(2).strip()
        if not in_fence:
            in_fence = True
            fence_char = marker[0]
            fence_len = len(marker)
            if not info:
                unlabeled.append(idx)
        else:
            if marker[0] == fence_char and len(marker) >= fence_len and not info:
                in_fence = False
                fence_char = ""
                fence_len = 0
    return unlabeled


def audit_single_readme(
    readme_path: Path,
    repo_root: Path,
    *,
    max_gif_mb: float = 3.0,
    max_svg_kb: float = 1024.0,
    max_image_px: int = 4000,
    max_hero_badges: int = 8,
    allow_static_shields: bool = False,
    check_hygiene: bool = True,
) -> tuple[list[Finding], set[Path], set[str]]:
    findings: list[Finding] = []
    referenced_svgs: set[Path] = set()
    external_urls: set[str] = set()

    resolved_root = repo_root.resolve()
    rel_name = readme_path.resolve().relative_to(resolved_root).as_posix()
    text = readme_path.read_text(encoding="utf-8")
    prose = strip_fenced_code(text)
    prose_clean = strip_prose_code_and_comments(text)
    anchors_in_file = collect_anchors(text)

    # 1. Local file references & internal anchors
    local_targets, anchor_targets = extract_refs(text)
    checked_raster: set[Path] = set()
    for raw_target in local_targets:
        file_part, _, frag = raw_target.partition("#")
        file_part = file_part.split("?", 1)[0].strip()
        if not file_part:
            continue
        resolved = (readme_path.parent / urllib.parse.unquote(file_part)).resolve()
        try:
            resolved.relative_to(repo_root.resolve())
        except ValueError:
            findings.append(
                Finding("error", "link/outside-repo", rel_name, f"Relative link escapes repo root: {raw_target}")
            )
            continue
        if not resolved.exists():
            findings.append(
                Finding("error", "link/missing-file", rel_name, f"Referenced local path does not exist: {raw_target}")
            )
            continue
        if resolved.is_file():
            suffix = resolved.suffix.lower()
            size_bytes = resolved.stat().st_size
            if suffix == ".gif":
                if size_bytes > 10.0 * 1024 * 1024:
                    findings.append(
                        Finding(
                            "error",
                            "media/gif-too-large",
                            rel_name,
                            f"{file_part} is {size_bytes / (1024 * 1024):.2f} MB (> 10.0 MB GitHub hard limit); "
                            "compress via scripts/make_gif.py or switch to GitHub native MP4 / animated SVG.",
                        )
                    )
                elif size_bytes > max_gif_mb * 1024 * 1024:
                    findings.append(
                        Finding(
                            "warn",
                            "media/gif-oversized",
                            rel_name,
                            f"{file_part} is {size_bytes / (1024 * 1024):.2f} MB (> {max_gif_mb:.1f} MB target); "
                            "optimize via scripts/make_gif.py (palettegen) or use Camo-safe animated SVG.",
                        )
                    )
            elif suffix == ".svg":
                referenced_svgs.add(resolved)
                if size_bytes > max_svg_kb * 1024:
                    findings.append(
                        Finding(
                            "warn",
                            "media/svg-oversized",
                            rel_name,
                            f"{file_part} is {size_bytes / 1024:.1f} KB (> {max_svg_kb:.0f} KB).",
                        )
                    )
            if suffix in (".png", ".gif", ".jpg", ".jpeg", ".webp") and resolved not in checked_raster:
                checked_raster.add(resolved)
                dims = inspect_image_dimensions(resolved)
                if dims and (dims[0] > max_image_px or dims[1] > max_image_px):
                    findings.append(
                        Finding(
                            "warn",
                            "media/image-oversized-dims",
                            rel_name,
                            f"{file_part} is {dims[0]}x{dims[1]} px (> {max_image_px}px); resize before committing.",
                        )
                    )
            if frag and suffix == ".md":
                target_anchors = collect_anchors(resolved.read_text(encoding="utf-8", errors="ignore"))
                norm_frag = urllib.parse.unquote(frag).lower()
                if norm_frag not in target_anchors:
                    findings.append(
                        Finding(
                            "warn",
                            "link/missing-cross-anchor",
                            rel_name,
                            f"Anchor #{frag} not found in {file_part}.",
                        )
                    )

    for anc in anchor_targets:
        if anc and anc not in anchors_in_file:
            findings.append(Finding("error", "link/missing-anchor", rel_name, f"Internal anchor #{anc} does not match any heading."))

    # 2. <picture> dual-theme check (ignoring commented-out examples and inline/fenced code)
    for idx, pm in enumerate(PICTURE_RE.finditer(prose_clean), start=1):
        block = pm.group(1)
        has_dark = bool(re.search(r"prefers-color-scheme\s*:\s*dark", block, re.IGNORECASE))
        img_m = re.search(r'<img\b[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']', block, re.IGNORECASE)
        if not img_m:
            findings.append(Finding("error", "picture/missing-img", rel_name, f"<picture> #{idx} is missing a fallback <img> tag."))
        if not has_dark:
            findings.append(
                Finding("warn", "picture/missing-dark", rel_name, f"<picture> #{idx} has no (prefers-color-scheme: dark) <source>.")
            )
        else:
            dark_m = re.search(
                r'<source\b[^>]*prefers-color-scheme\s*:\s*dark[^>]*\bsrcset\s*=\s*["\']([^"\']+)["\']',
                block,
                re.IGNORECASE,
            )
            if dark_m and img_m and dark_m.group(1).strip() == img_m.group(1).strip():
                findings.append(
                    Finding("warn", "picture/same-src", rel_name, f"<picture> #{idx} uses identical dark and fallback image URLs.")
                )

    # 3. Shields.io base64 logos & static timeout regression check
    prose_raw_lines = prose.splitlines()
    for line_no, no_code in enumerate(prose_clean.splitlines(), start=1):
        raw_line = prose_raw_lines[line_no - 1] if line_no - 1 < len(prose_raw_lines) else ""
        for bm in SHIELDS_BASE64_RE.finditer(no_code):
            findings.append(
                Finding(
                    "error",
                    "badge/shields-base64",
                    rel_name,
                    f"Line {line_no}: shields.io URL embeds a base64 data:image/ logo ({bm.group(0)[:60]}...); "
                    "self-host the SVG badge via scripts/make_badges.py instead.",
                    line=line_no,
                )
            )
        if not allow_static_shields and "readme-craft:allow-shields" not in raw_line:
            for sm in STATIC_SHIELDS_RE.finditer(no_code):
                findings.append(
                    Finding(
                        "warn",
                        "badge/static-shields",
                        rel_name,
                        f"Line {line_no}: static shields.io badge ({sm.group(0)[:60]}...) risks GitHub Camo timeouts; "
                        "self-host via scripts/make_badges.py.",
                        line=line_no,
                    )
                )

    # 3b. Custom URI schemes, deprecated redirects, flaky external badges & hardcoded star boasts
    for line_no, no_code in enumerate(prose_clean.splitlines(), start=1):
        # Custom URI schemes stripped by GitHub Markdown sanitizer
        for md_m in MD_LINK_RE.finditer(no_code):
            target = (md_m.group(1) if md_m.group(1) is not None else md_m.group(2)).strip()
            cm = CUSTOM_URI_SCHEME_RE.match(target)
            if cm:
                findings.append(
                    Finding(
                        "warn",
                        "link/custom-uri-stripped",
                        rel_name,
                        f"Line {line_no}: custom URI scheme '{cm.group(0)}' in Markdown link is stripped by GitHub; "
                        "use an HTTPS redirect or copyable CLI command.",
                        line=line_no,
                    )
                )
        for html_m in HTML_ATTR_RE.finditer(no_code):
            if html_m.group(1).lower() != "href":
                continue
            val = (html_m.group(2) if html_m.group(2) is not None else html_m.group(3)).strip()
            cm = CUSTOM_URI_SCHEME_RE.match(val)
            if cm:
                findings.append(
                    Finding(
                        "warn",
                        "link/custom-uri-stripped",
                        rel_name,
                        f"Line {line_no}: custom URI scheme '{cm.group(0)}' in href is stripped by GitHub; "
                        "use an HTTPS redirect or copyable CLI command.",
                        line=line_no,
                    )
                )
        # Deprecated redirect URLs
        for pat, old_url, new_url in DEPRECATED_REDIRECTS:
            if pat.search(no_code):
                findings.append(
                    Finding(
                        "warn",
                        "link/deprecated-redirect",
                        rel_name,
                        f"Line {line_no}: deprecated URL '{old_url}'; update to '{new_url}'.",
                        line=line_no,
                    )
                )
        # Flaky external dynamic widgets/badges
        for fm in FLAKY_EXTERNAL_RE.finditer(no_code):
            findings.append(
                Finding(
                    "warn",
                    "badge/flaky-external",
                    rel_name,
                    f"Line {line_no}: flaky third-party widget/badge host '{fm.group(0)}' frequently times out on GitHub Camo; "
                    "self-host locally or suppress with <!-- readme-craft-disable badge/flaky-external -->.",
                    line=line_no,
                )
            )
        # Hardcoded star count boasts in prose
        for star_m in HARDCODED_STARS_RE.finditer(no_code):
            findings.append(
                Finding(
                    "warn",
                    "prose/hardcoded-stars",
                    rel_name,
                    f"Line {line_no}: hardcoded star count '{star_m.group(0)}' goes stale quickly; "
                    "use a dynamic Star History chart or live badge.",
                    line=line_no,
                )
            )

    # 3c. Balanced HTML <details> and <picture> tags (outside code fences/inline code/comments)
    for tag in ("details", "picture"):
        opens = len(re.findall(rf"<{tag}(?:\s[^<>]*?)?(?<!/)>", prose_clean, re.IGNORECASE))
        closes = len(re.findall(rf"</{tag}\s*>", prose_clean, re.IGNORECASE))
        if opens != closes:
            findings.append(
                Finding(
                    "warn",
                    "html/unclosed-tag",
                    rel_name,
                    f"Unbalanced <{tag}> tags: {opens} opening vs {closes} closing.",
                )
            )

    # 3d. Supply-chain attestation pinning (including inside code fences!)
    raw_lines = text.splitlines()
    idx_line = 0
    while idx_line < len(raw_lines):
        line = raw_lines[idx_line]
        m_att = GH_ATTESTATION_RE.search(line)
        if m_att:
            tail = line[m_att.end() :].lstrip()
            if not tail or tail[0] in ("`", ",", ".", ";", ":", ")", "]", "、", "，", "。"):
                idx_line += 1
                continue
            start_line = idx_line + 1
            cmd_buf = line
            while cmd_buf.rstrip().endswith("\\") and idx_line + 1 < len(raw_lines):
                idx_line += 1
                cmd_buf = cmd_buf.rstrip()[:-1] + " " + raw_lines[idx_line].strip()
            missing_flags: list[str] = []
            if "--signer-workflow" not in cmd_buf:
                missing_flags.append("--signer-workflow")
            if not re.search(r"(?:--repo\b|-R\s)", cmd_buf):
                missing_flags.append("--repo")
            if missing_flags:
                findings.append(
                    Finding(
                        "warn",
                        "trust/unpinned-attestation",
                        rel_name,
                        f"Line {start_line}: 'gh attestation verify' is missing {', '.join(missing_flags)}; "
                        "pin both --repo and --signer-workflow to prevent workflow spoofing.",
                        line=start_line,
                    )
                )
        idx_line += 1

    # 4. Markdown hygiene checks (hero badge cap & labeled code fences)
    if check_hygiene:
        top_lines = prose.splitlines()[:40]
        hero_badges = sum(len(HERO_BADGE_RE.findall(strip_inline_code(ln))) for ln in top_lines)
        if hero_badges > max_hero_badges:
            findings.append(
                Finding(
                    "warn",
                    "badge/hero-too-many",
                    rel_name,
                    f"Found {hero_badges} hero badges in top 40 lines (recommended <= {max_hero_badges} on one clean row).",
                    line=1,
                )
            )
        for fence_line in find_unlabeled_fences(text):
            findings.append(
                Finding(
                    "warn",
                    "code/missing-fence-lang",
                    rel_name,
                    f"Line {fence_line}: opening code fence has no language tag (add e.g. bash, text, python, json).",
                    line=fence_line,
                )
            )

    # 5. Pre-publish sanitization
    for line_no, line in enumerate(text.splitlines(), start=1):
        if "readme-craft:allow-path" in line:
            continue
        if LOCAL_PATH_RE.search(line):
            findings.append(
                Finding("error", "sanitize/local-path", rel_name, f"Line {line_no}: possible local machine user path detected.", line=line_no)
            )
        if SECRET_PREFIX_RE.search(line):
            findings.append(
                Finding("error", "sanitize/secret-prefix", rel_name, f"Line {line_no}: possible credential/API token prefix detected.", line=line_no)
            )

    for url in HTTPS_URL_RE.findall(prose):
        cleaned = url.rstrip(".,;:)]}")
        if "<" not in cleaned and ">" not in cleaned:
            external_urls.add(cleaned)

    file_suppressed, line_suppressed = parse_inline_suppressions(text)
    if file_suppressed or line_suppressed:
        findings = [f for f in findings if not _is_suppressed(f, file_suppressed, line_suppressed)]

    return findings, referenced_svgs, external_urls


def audit_referenced_svgs(svgs: set[Path], repo_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    resolved_root = repo_root.resolve()
    for svg_p in sorted(svgs):
        rel = svg_p.resolve().relative_to(resolved_root).as_posix()
        text = svg_p.read_text(encoding="utf-8", errors="ignore")
        if SVG_SCRIPT_RE.search(text):
            findings.append(Finding("error", "svg/script", rel, "SVG contains <script> (blocked by GitHub Camo)."))
        if SVG_EVENT_HANDLER_RE.search(text):
            findings.append(Finding("error", "svg/event-handler", rel, "SVG contains inline on*= event handler (stripped by GitHub sanitizer)."))
        if SVG_EXT_IMG_RE.search(text):
            findings.append(
                Finding("error", "svg/external-image", rel, "SVG contains external http(s) <image>/<use> (blocked by GitHub CSP; inline as base64).")
            )
        if SVG_EXT_IMPORT_RE.search(text):
            findings.append(Finding("warn", "svg/external-import", rel, "SVG contains external @import CSS URL (blocked inside <img> SVGs)."))
        if SVG_FOREIGN_OBJ_RE.search(text):
            findings.append(Finding("warn", "svg/foreign-object", rel, "SVG contains <foreignObject> (inconsistent rendering on GitHub Camo)."))
        if SVG_KEYFRAMES_RE.search(text) and not SVG_REDUCED_MOTION_RE.search(text):
            findings.append(
                Finding(
                    "warn",
                    "svg/missing-reduced-motion",
                    rel,
                    "Animated SVG defines @keyframes without a @media (prefers-reduced-motion: reduce) fallback.",
                )
            )
        if LOCAL_PATH_RE.search(text):
            findings.append(Finding("error", "sanitize/svg-local-path", rel, "SVG contains a local user directory path."))
    return findings


def _extract_primary_semver(md_text: str) -> str | None:
    """Extract the primary vX.Y.Z release tag from the hero (top 40 lines) or headings."""
    prose = strip_fenced_code(md_text)
    hero_block = "\n".join(prose.splitlines()[:40])
    m = SEMVER_TAG_RE.search(hero_block)
    if m:
        return m.group(1)
    for hm in HEADING_RE.finditer(prose):
        m = SEMVER_TAG_RE.search(hm.group(2))
        if m:
            return m.group(1)
    return None


def _count_local_images(md_text: str) -> int:
    local_targets, _ = extract_refs(md_text)
    count = 0
    for raw in local_targets:
        clean = raw.split("#", 1)[0].split("?", 1)[0].strip()
        if Path(clean).suffix.lower() in LOCAL_IMAGE_EXTS:
            count += 1
    return count


def audit_bilingual_parity(readmes: list[Path], repo_root: Path) -> list[Finding]:
    if len(readmes) < 2:
        return []
    findings: list[Finding] = []
    h2_counts: dict[str, int] = {}
    fence_counts: dict[str, int] = {}
    image_counts: dict[str, int] = {}
    primary_versions: dict[str, str | None] = {}
    texts: dict[str, str] = {}
    resolved_root = repo_root.resolve()
    for p in readmes:
        rel = p.resolve().relative_to(resolved_root).as_posix()
        txt = p.read_text(encoding="utf-8")
        texts[rel] = txt
        h2_counts[rel] = len(re.findall(r"^##\s+", strip_fenced_code(txt), re.MULTILINE))
        fence_counts[rel] = len(FENCED_CODE_RE.findall(txt))
        image_counts[rel] = _count_local_images(txt)
        primary_versions[rel] = _extract_primary_semver(txt)

    names = sorted(texts)
    primary = "README.md" if "README.md" in texts else names[0]
    primary_name = Path(primary).name
    for other in names:
        if other == primary:
            continue
        other_name = Path(other).name
        if other not in texts[primary] and other_name not in texts[primary]:
            findings.append(
                Finding("warn", "i18n/missing-backlink", primary, f"{primary} does not link to sibling {other}.")
            )
        if primary not in texts[other] and primary_name not in texts[other]:
            findings.append(
                Finding("warn", "i18n/missing-backlink", other, f"{other} does not link back to {primary}.")
            )
        diff = abs(h2_counts[primary] - h2_counts[other])
        if diff > 2:
            findings.append(
                Finding(
                    "warn",
                    "i18n/heading-drift",
                    other,
                    f"Section count (##) differs by {diff} ({primary}={h2_counts[primary]}, {other}={h2_counts[other]}).",
                )
            )
        f_diff = abs(fence_counts[primary] - fence_counts[other])
        if f_diff > 2:
            findings.append(
                Finding(
                    "warn",
                    "i18n/codeblock-drift",
                    other,
                    f"Code block count differs by {f_diff} ({primary}={fence_counts[primary]}, {other}={fence_counts[other]}).",
                )
            )
        img_diff = abs(image_counts[primary] - image_counts[other])
        if img_diff > 2:
            findings.append(
                Finding(
                    "warn",
                    "i18n/asset-drift",
                    other,
                    f"Local image reference count differs by {img_diff} ({primary}={image_counts[primary]}, {other}={image_counts[other]}).",
                )
            )
        v_primary = primary_versions[primary]
        v_other = primary_versions[other]
        if v_primary and v_other and v_primary != v_other:
            findings.append(
                Finding(
                    "warn",
                    "i18n/version-drift",
                    other,
                    f"Primary semver tag differs between locales ({primary}=v{v_primary}, {other}=v{v_other}).",
                )
            )
    return findings


def _probe_url(url: str, timeout: float = 10.0, retries: int = 1) -> tuple[str, str]:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if host in SKIP_LINK_HOSTS:
        return "skip", f"bot-walled ({host})"
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    last_kind, last_detail = "fail", "unknown"
    for attempt in range(retries + 1):
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    if 200 <= resp.status < 400:
                        return "ok", f"{resp.status} {method}"
                    last_kind, last_detail = "fail", f"HTTP {resp.status} {method}"
                    break
            except urllib.error.HTTPError as exc:
                if method == "HEAD" and exc.code in HEAD_FALLBACK_STATUSES:
                    continue
                if exc.code in TRANSIENT_STATUSES:
                    last_kind, last_detail = "warn", f"HTTP {exc.code} {method}"
                else:
                    return "fail", f"HTTP {exc.code} {method}"
                break
            except (TimeoutError, socket.timeout) as exc:
                last_kind, last_detail = "warn", f"timeout ({exc})"
                break
            except (urllib.error.URLError, OSError) as exc:
                last_kind, last_detail = "fail", f"network error ({exc})"
                break
        if attempt < retries:
            time.sleep(0.5 * (attempt + 1))
    return last_kind, last_detail


def check_external_links(urls: set[str], *, timeout: float = 10.0) -> list[Finding]:
    findings: list[Finding] = []
    locks: dict[str, threading.Lock] = {}
    last_hit: dict[str, float] = {}
    meta_lock = threading.Lock()

    def _paced(url: str) -> tuple[str, str, str]:
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        with meta_lock:
            lock = locks.setdefault(host, threading.Lock())
        with lock:
            wait = 0.15 - (time.monotonic() - last_hit.get(host, 0.0))
            if wait > 0:
                time.sleep(wait)
            last_hit[host] = time.monotonic()
        kind, detail = _probe_url(url, timeout=timeout)
        return url, kind, detail

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for url, kind, detail in pool.map(_paced, sorted(urls)):
            if kind == "fail":
                findings.append(Finding("error", "link/external-broken", "README", f"{url} -> {detail}"))
            elif kind == "warn":
                findings.append(Finding("warn", "link/external-transient", "README", f"{url} -> {detail}"))
    return findings


def discover_readmes(repo_root: Path, explicit: list[Path] | None = None) -> list[Path]:
    if explicit:
        return [(p if p.is_absolute() else repo_root / p).resolve() for p in explicit]
    return [p for p in sorted(repo_root.glob("README*.md")) if p.is_file()]


def _escape_gha(msg: str) -> str:
    return msg.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def format_github_annotation(f: Finding) -> str:
    cmd = "error" if f.level == "error" else "warning"
    loc = f"file={f.file}"
    if f.line is not None:
        loc += f",line={f.line}"
    loc += f",title={f.code}"
    return f"::{cmd} {loc}::{_escape_gha(f.message)}"


SARIF_RULE_DESCRIPTIONS: dict[str, str] = {
    "archify/spec-stale": "Archify spec is newer than its exported SVG assets.",
    "badge/flaky-external": "External third-party badge/widget host frequently times out on GitHub Camo.",
    "badge/hero-too-many": "Too many hero badges in the top 40 lines of the README.",
    "badge/shields-base64": "shields.io URL embeds a base64 data:image logo; self-host the SVG badge instead.",
    "badge/static-shields": "Static img.shields.io badge risks GitHub Camo timeouts; self-host an offline SVG.",
    "code/missing-fence-lang": "Opening code fence has no language tag.",
    "html/unclosed-tag": "Unbalanced HTML opening/closing tags in README prose.",
    "i18n/asset-drift": "Local image reference count diverges between README locales.",
    "i18n/codeblock-drift": "Code block count diverges between README locales.",
    "i18n/heading-drift": "Section (##) count diverges between README locales.",
    "i18n/missing-backlink": "Locale README does not link to/from its sibling locale.",
    "i18n/version-drift": "Primary semver tag diverges between README locales.",
    "link/custom-uri-stripped": "Custom URI scheme is stripped by GitHub Markdown sanitization.",
    "link/deprecated-redirect": "Deprecated redirect URL should be updated.",
    "link/external-broken": "External URL is unreachable or returns an error status.",
    "link/external-transient": "External URL returned a transient failure or timeout.",
    "link/missing-anchor": "Internal #anchor does not match any heading in the README.",
    "link/missing-cross-anchor": "Anchor not found in the linked local Markdown file.",
    "link/missing-file": "Referenced local path does not exist.",
    "link/outside-repo": "Relative link escapes the repository root.",
    "media/gif-oversized": "Referenced GIF exceeds the configured size budget.",
    "media/gif-too-large": "Referenced GIF exceeds GitHub's 10 MB hard limit.",
    "media/image-oversized-dims": "Referenced raster image exceeds the pixel dimension limit.",
    "media/svg-oversized": "Referenced SVG exceeds the configured size budget.",
    "media/total-budget": "Total tracked media under docs/assets exceeds the repository budget.",
    "picture/missing-dark": "<picture> has no (prefers-color-scheme: dark) <source>.",
    "picture/missing-img": "<picture> is missing a fallback <img> tag.",
    "picture/same-src": "<picture> uses identical dark and fallback image URLs.",
    "prose/hardcoded-stars": "Hardcoded star count in prose goes stale quickly.",
    "sanitize/local-path": "Possible local machine user path detected (pre-publish sanitization).",
    "sanitize/secret-prefix": "Possible credential/API token prefix detected (pre-publish sanitization).",
    "sanitize/svg-local-path": "SVG contains a local user directory path.",
    "svg/event-handler": "SVG contains an inline on* event handler stripped by GitHub.",
    "svg/external-image": "SVG contains an external http(s) image/use blocked by GitHub CSP.",
    "svg/external-import": "SVG contains an external @import CSS URL blocked inside <img> SVGs.",
    "svg/foreign-object": "SVG contains <foreignObject>, which renders inconsistently on GitHub Camo.",
    "svg/missing-reduced-motion": "Animated SVG defines @keyframes without a prefers-reduced-motion fallback.",
    "svg/script": "SVG contains <script>, which is blocked by GitHub Camo.",
    "trust/unpinned-attestation": "gh attestation verify is missing --repo and/or --signer-workflow pinning.",
}


def lint_repository(
    repo_root: Path,
    *,
    strict: bool = True,
    allow_static_shields: bool | None = None,
    no_archify_freshness: bool = False,
) -> dict[str, Any]:
    """Run the local L1/L2 lint suite and return a structured, JSON-serializable report (read-only)."""
    repo_root = Path(repo_root).resolve()
    if not repo_root.is_dir():
        raise FileNotFoundError(f"Repository directory does not exist: {repo_root}")

    cfg = load_lint_config(repo_root)
    max_gif_mb = float(cfg.get("max_gif_mb", 3.0))
    max_svg_kb = float(cfg.get("max_svg_kb", 1024.0))
    max_total_media_mb = float(cfg.get("max_total_media_mb", 25.0))
    max_hero_badges = int(cfg.get("max_hero_badges", 8))
    resolved_allow_static = (
        bool(allow_static_shields)
        if allow_static_shields is not None
        else bool(cfg.get("allow_static_shields", False))
    )
    config_disabled: set[str] = {
        _normalize_rule_code(str(c)) for c in (cfg.get("disabled_rules") or []) if str(c).strip()
    }

    readmes = discover_readmes(repo_root)
    if not readmes:
        raise FileNotFoundError(f"No README*.md files found in {repo_root}")

    all_findings: list[Finding] = []
    all_svgs: set[Path] = set()
    file_suppressions_by_rel: dict[str, set[str]] = {}

    for rm in readmes:
        rel_name = rm.relative_to(repo_root).as_posix()
        rm_file_sup, _ = parse_inline_suppressions(rm.read_text(encoding="utf-8"))
        if rm_file_sup:
            file_suppressions_by_rel[rel_name] = rm_file_sup
        f_list, svgs, _ = audit_single_readme(
            rm,
            repo_root,
            max_gif_mb=max_gif_mb,
            max_svg_kb=max_svg_kb,
            max_hero_badges=max_hero_badges,
            allow_static_shields=resolved_allow_static,
            check_hygiene=True,
        )
        all_findings.extend(f_list)
        all_svgs.update(svgs)

    all_findings.extend(audit_referenced_svgs(all_svgs, repo_root))
    all_findings.extend(audit_bilingual_parity(readmes, repo_root))

    assets_dir = repo_root / "docs" / "assets"
    if assets_dir.is_dir():
        media_exts = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".svg"}
        total_media_bytes = sum(
            p.stat().st_size for p in assets_dir.rglob("*") if p.is_file() and p.suffix.lower() in media_exts
        )
        if total_media_bytes > max_total_media_mb * 1024 * 1024:
            all_findings.append(
                Finding(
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
        script_dir = Path(__file__).resolve().parent
        if str(script_dir) not in sys.path:
            sys.path.insert(0, str(script_dir))
        import archify_bridge  # noqa: E402, PLC0415

        fresh = archify_bridge.check_spec_freshness(repo_root)
        for item in fresh.get("findings", []):
            all_findings.append(
                Finding(
                    item.get("level", "warn"),
                    item.get("code", "archify/spec-stale"),
                    item.get("spec", ".archify"),
                    item.get("message", "Archify spec drift detected."),
                )
            )

    if config_disabled or file_suppressions_by_rel:
        filtered: list[Finding] = []
        for f in all_findings:
            norm_code = _normalize_rule_code(f.code)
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


def format_sarif_report(findings: list[Finding], *, version: str | None = None) -> dict[str, Any]:
    tool_version = version or resolve_version()
    rule_levels: dict[str, str] = {}
    results: list[dict[str, Any]] = []
    for f in findings:
        level = "error" if f.level == "error" else "warning"
        if rule_levels.get(f.code) != "error":
            rule_levels[f.code] = level
        physical: dict[str, Any] = {"artifactLocation": {"uri": f.file.replace("\\", "/")}}
        line = f.line
        if isinstance(line, int) and not isinstance(line, bool) and line > 0:
            physical["region"] = {"startLine": line}
        results.append(
            {
                "ruleId": f.code,
                "level": level,
                "message": {"text": f.message},
                "locations": [{"physicalLocation": physical}],
            }
        )
    rules = [
        {
            "id": code,
            "name": code,
            "shortDescription": {"text": SARIF_RULE_DESCRIPTIONS.get(code, code)},
            "defaultConfiguration": {"level": rule_levels[code]},
        }
        for code in sorted(rule_levels)
    ]
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "readme-craft",
                        "informationUri": "https://github.com/YOIMIYA66/readme-craft",
                        "version": tool_version,
                        "rules": rules,
                    }
                },
                "results": results,
            }
        ],
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit GitHub READMEs for broken links, Camo/badge timeouts, dual-theme parity, and sanitization."
    )
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path("."), help="Repository root directory.")
    parser.add_argument("--files", nargs="*", type=Path, help="Explicit README files to lint instead of root README*.md.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors (non-zero exit).")
    parser.add_argument(
        "--allow-static-shields",
        action="store_true",
        default=None,
        help="Disable static img.shields.io timeout warnings.",
    )
    parser.add_argument("--no-hygiene", action="store_true", help="Skip hero badge count & unlabeled code-fence checks.")
    parser.add_argument(
        "--no-archify-freshness",
        action="store_true",
        help="Skip .archify/*.json and docs/archify/*.json vs docs/assets/ freshness check.",
    )
    parser.add_argument(
        "--max-gif-mb",
        type=float,
        default=None,
        help="Warn if referenced GIF exceeds this size (MB; default 3.0; > 10 MB is always an error).",
    )
    parser.add_argument(
        "--max-svg-kb",
        type=float,
        default=None,
        help="Warn if referenced SVG exceeds this size (KB; default 1024.0).",
    )
    parser.add_argument(
        "--max-total-media-mb",
        type=float,
        default=None,
        help="Warn if total media under docs/assets exceeds this size (MB; default 25.0).",
    )
    parser.add_argument(
        "--max-hero-badges",
        type=int,
        default=None,
        help="Warn if top hero block exceeds this many badges (default 8).",
    )
    parser.add_argument("--check-links", action="store_true", help="Also probe external HTTPS URLs online (L3).")
    parser.add_argument("--format", choices=("text", "json", "github", "sarif"), default="text", help="Output format.")
    parser.add_argument("--json", action="store_true", help="Alias for --format json.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out_fmt = "json" if args.json else args.format
    repo_root = args.repo_root.resolve()
    cfg = load_lint_config(repo_root)
    max_gif_mb = float(args.max_gif_mb if args.max_gif_mb is not None else cfg.get("max_gif_mb", 3.0))
    max_svg_kb = float(args.max_svg_kb if args.max_svg_kb is not None else cfg.get("max_svg_kb", 1024.0))
    max_total_media_mb = float(
        args.max_total_media_mb if args.max_total_media_mb is not None else cfg.get("max_total_media_mb", 25.0)
    )
    max_hero_badges = int(args.max_hero_badges if args.max_hero_badges is not None else cfg.get("max_hero_badges", 8))
    allow_static_shields = bool(
        args.allow_static_shields if args.allow_static_shields is not None else cfg.get("allow_static_shields", False)
    )
    config_disabled: set[str] = {
        _normalize_rule_code(str(c)) for c in (cfg.get("disabled_rules") or []) if str(c).strip()
    }

    readmes = discover_readmes(repo_root, args.files)
    if not readmes:
        print(f"Error: No README*.md files found in {repo_root}", file=sys.stderr)
        return 2

    all_findings: list[Finding] = []
    all_svgs: set[Path] = set()
    all_urls: set[str] = set()
    file_suppressions_by_rel: dict[str, set[str]] = {}

    for rm in readmes:
        rel_name = rm.relative_to(repo_root).as_posix()
        rm_file_sup, _ = parse_inline_suppressions(rm.read_text(encoding="utf-8"))
        if rm_file_sup:
            file_suppressions_by_rel[rel_name] = rm_file_sup
        f_list, svgs, urls = audit_single_readme(
            rm,
            repo_root,
            max_gif_mb=max_gif_mb,
            max_svg_kb=max_svg_kb,
            max_hero_badges=max_hero_badges,
            allow_static_shields=allow_static_shields,
            check_hygiene=not args.no_hygiene,
        )
        all_findings.extend(f_list)
        all_svgs.update(svgs)
        all_urls.update(urls)

    all_findings.extend(audit_referenced_svgs(all_svgs, repo_root))
    all_findings.extend(audit_bilingual_parity(readmes, repo_root))

    # Optional repo-level media budget check (inspired by clawd-on-desk repository-asset-policy)
    assets_dir = repo_root / "docs" / "assets"
    if assets_dir.is_dir():
        media_exts = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".svg"}
        total_media_bytes = sum(
            p.stat().st_size for p in assets_dir.rglob("*") if p.is_file() and p.suffix.lower() in media_exts
        )
        if total_media_bytes > max_total_media_mb * 1024 * 1024:
            all_findings.append(
                Finding(
                    "warn",
                    "media/total-budget",
                    "docs/assets",
                    f"Total tracked media in docs/assets is {total_media_bytes / (1024 * 1024):.1f} MB "
                    f"(> {max_total_media_mb:.1f} MB budget); compress GIFs or host large videos via GitHub attachments.",
                )
            )

    # Optional Archify spec freshness audit (scans both .archify/*.json and docs/archify/*.json)
    if not args.no_archify_freshness and (
        (repo_root / ".archify").is_dir() or (repo_root / "docs" / "archify").is_dir()
    ):
        script_dir = Path(__file__).resolve().parent
        if str(script_dir) not in sys.path:
            sys.path.insert(0, str(script_dir))
        import archify_bridge  # noqa: E402

        fresh = archify_bridge.check_spec_freshness(repo_root)
        for item in fresh.get("findings", []):
            all_findings.append(
                Finding(
                    item.get("level", "warn"),
                    item.get("code", "archify/spec-stale"),
                    item.get("spec", ".archify"),
                    item.get("message", "Archify spec drift detected."),
                )
            )

    if args.check_links and all_urls:
        all_findings.extend(check_external_links(all_urls))

    if config_disabled or file_suppressions_by_rel:
        filtered: list[Finding] = []
        for f in all_findings:
            norm_code = _normalize_rule_code(f.code)
            if "all" in config_disabled or "*" in config_disabled or norm_code in config_disabled:
                continue
            per_file = file_suppressions_by_rel.get(f.file, set())
            if "all" in per_file or "*" in per_file or norm_code in per_file:
                continue
            filtered.append(f)
        all_findings = filtered

    errors = [f for f in all_findings if f.level == "error"]
    warns = [f for f in all_findings if f.level == "warn"]
    failed = bool(errors) or (args.strict and bool(warns))

    if out_fmt == "json":
        print(
            json.dumps(
                {
                    "ok": not failed,
                    "filesChecked": [p.relative_to(repo_root).as_posix() for p in readmes],
                    "svgsAudited": len(all_svgs),
                    "errorCount": len(errors),
                    "warnCount": len(warns),
                    "findings": [asdict(f) for f in all_findings],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    elif out_fmt == "sarif":
        print(json.dumps(format_sarif_report(all_findings), indent=2, ensure_ascii=False))
    elif out_fmt == "github":
        for f in all_findings:
            print(format_github_annotation(f))
        print(
            f"readme-craft lint: checked {len(readmes)} README(s), {len(all_svgs)} SVG(s) -> "
            f"{len(errors)} error(s), {len(warns)} warning(s)."
        )
    else:
        print(
            f"readme-craft lint: checked {len(readmes)} README(s), {len(all_svgs)} SVG(s) -> "
            f"{len(errors)} error(s), {len(warns)} warning(s)."
        )
        for f in all_findings:
            print(f"  [{f.level.upper()}] {f.code} ({f.file}): {f.message}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
