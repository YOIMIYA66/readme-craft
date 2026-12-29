#!/usr/bin/env python3
"""Zero-dependency README Health & Conversion Scoring Engine (`readme-craft score`).

Scores any local repository or remote GitHub repository (`owner/repo` or GitHub URL)
on a transparent 0-100 scale across 6 quantified dimensions:
  1. First-Screen Conversion    (20 pts)
  2. Dark/Light & Visual Craft  (15 pts)
  3. Camo & Media Hygiene       (20 pts)
  4. Ground-Truth & Trust       (20 pts)
  5. AI & Agent Readiness       (10 pts)
  6. Maintainer & Bilingual     (15 pts)

Outputs:
  - `--format text` (default): Crisp terminal Scorecard with progress bars & Top Fixes
  - `--format json` (or `--json`): Structured machine-readable report
  - `--format markdown`: Shareable GitHub PR Comment / Issue Audit Card
  - `--svg-out <stem>` + `--theme both|dark|light`: <6 KB Camo-safe Score Card SVG(s)
  - `--badge-out <path.svg>`: Offline flat-square README Score SVG badge
  - `--min-score <int>`: CI quality gate (exit 1 if score < min_score)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.sax.saxutils as saxutils
from dataclasses import asdict
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import archify_bridge  # noqa: E402
import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import scan_repo  # noqa: E402
import sync_readme  # noqa: E402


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


FONT_SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
FONT_MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
USER_AGENT = f"readme-craft-score/{_resolve_version()}"

REMOTE_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,38}/[A-Za-z0-9_.-]{1,100}$")
GITHUB_URL_RE = re.compile(
    r"^https?://(?:www\.)?github\.com/([A-Za-z0-9][A-Za-z0-9_.-]{0,38}/[A-Za-z0-9_.-]{1,100})(?:\.git)?(?:/[^?#]*)?(?:[?#].*)?$",
    re.IGNORECASE,
)

# Visual & copyable install detection patterns
MD_IMG_RE = re.compile(r"!\[([^\]]*)\]\(\s*(?:<([^>]+)>|([^\s\)]+))[^)]*\)")
HTML_IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
HTML_ATTR_ALT_RE = re.compile(r"""\balt\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
HTML_ATTR_SRC_RE = re.compile(r"""\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
USER_ATTACHMENT_RE = re.compile(
    r"https://(?:github\.com/user-attachments/assets/|user-images\.githubusercontent\.com/)[^\s\"'<>)]+",
    re.IGNORECASE,
)
BADGE_SRC_RE = re.compile(
    r"(?:^|[/._-])badges?/|(?:img\.)?shields\.io|badgen\.net|/badge\.svg\b|codecov\.io/.*/graph/badge",
    re.IGNORECASE,
)
SERVERLESS_HERO_RE = re.compile(
    r"(?:capsule-render\.vercel\.app|readme-typing-svg\.demolab\.com|readme-typing-svg\.herokuapp\.com|"
    r"static\.pepy\.tech|badge\.fury\.io)",
    re.IGNORECASE,
)
INSTALL_CMD_RE = re.compile(
    r"(?:^|\s)(?:pipx?\s+install|uv\s+(?:tool\s+install|pip\s+install|add)|"
    r"npm\s+(?:i|install)|npx\s+|pnpm\s+(?:add|i|install)|yarn\s+add|bun\s+(?:add|x)|"
    r"cargo\s+(?:install|add)|go\s+(?:install|get)|brew\s+install|"
    r"docker\s+(?:run|compose\s+up|pull)|git\s+clone|curl\s+-[a-zA-Z]*[sSfL]|"
    r"irm\s+https?://|apt(?:-get)?\s+install|winget\s+install|choco\s+install|"
    r"gem\s+install|composer\s+require|dotnet\s+tool\s+install|readme-craft\s+)",
    re.IGNORECASE | re.MULTILINE,
)
ZERO_DEPS_CLAIM_RE = re.compile(
    r"(?:\bzero[- ]dep(?:endenc(?:y|ies)|s)?\b|\b0\s+dep(?:endenc(?:y|ies)|s)\b|"
    r"no\s+third[- ]party\s+dep(?:endenc(?:y|ies)|s)|零依赖|dependencies-zero)",
    re.IGNORECASE,
)
LICENSE_MENTION_RE = re.compile(
    r"(?:##\s*(?:license|许可证|开源协议)\b|\b(?:MIT|Apache[- ]2\.0|GPL[- ]?[23]|LGPL|AGPL|BSD[- ][23]|MPL[- ]2\.0|ISC|Unlicense)\b|"
    r"\[[^\]]*license[^\]]*\]\([^)]+\)|license-[a-z0-9-]+\.svg)",
    re.IGNORECASE,
)
VERIFICATION_CLUE_RE = re.compile(
    r"(?:##\s*(?:verification|testing|tests|security|contributing|ci|验证|测试|安全|贡献)\b|"
    r"\b(?:pytest|unittest|npm\s+test|cargo\s+test|go\s+test|vitest|jest|lint_readme|readme-craft\s+lint|SECURITY\.md)\b|"
    r"/actions/workflows/[^\"'\s)]+/badge\.svg)",
    re.IGNORECASE,
)
AI_PROMPT_OR_INDEX_RE = re.compile(
    r"(?:\bllms\.txt\b|\bSKILL\.md\b|one-click\s+copy\s+prompt|ai\s+agents?\b|for\s+ai\s+agents|mcp\s+server|npx\s+skills\s+add)",
    re.IGNORECASE,
)
SVG_ANIMATED_RE = re.compile(
    r"(?:@keyframes\b|\banimation(?:-name)?\s*:|<animate\b|<animateTransform\b|<animateMotion\b)",
    re.IGNORECASE,
)

REMOTE_KEY_FILES = (
    "llms.txt",
    "SKILL.md",
    "LICENSE",
    "LICENSE.md",
    "LICENSE.txt",
    "COPYING",
    "SECURITY.md",
    ".readme-craft.json",
    "pyproject.toml",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "Makefile",
    "justfile",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "compose.yml",
    "compose.yaml",
    "docs/assets/badges.json",
)


def grade_for_score(score: int) -> str:
    if score >= 95:
        return "S"
    if score >= 90:
        return "A+"
    if score >= 85:
        return "A"
    if score >= 78:
        return "B+"
    if score >= 70:
        return "B"
    if score >= 55:
        return "C"
    return "D"


def color_for_grade(grade: str) -> str:
    return {
        "S": "#10b981",
        "A+": "#2ea44f",
        "A": "#22c55e",
        "B+": "#0969da",
        "B": "#0284c7",
        "C": "#d97706",
        "D": "#dc2626",
    }.get(grade, "#64748b")


def _normalize_repo_rel_path(raw_path: str) -> str:
    """Normalize a repo-relative path without stripping dot-directories like `.github/`."""
    cleaned = urllib.parse.unquote(raw_path).replace("\\", "/").strip()
    cleaned = re.sub(r"^(?:\./)+", "", cleaned)
    return cleaned.lstrip("/").rstrip("/")


def _is_valid_owner_repo(slug: str) -> bool:
    if "/" not in slug:
        return False
    owner, repo = slug.split("/", 1)
    if owner in ("", ".", "..") or repo in ("", ".", ".."):
        return False
    return bool(REMOTE_SLUG_RE.fullmatch(f"{owner}/{repo}"))


def _safe_dest_path(dest_dir: Path, rel_path: str) -> Path | None:
    """Resolve `rel_path` strictly inside `dest_dir`, rejecting traversal/drive prefixes."""
    cleaned = rel_path.replace("\\", "/").strip()
    if not cleaned or cleaned.startswith("/") or re.match(r"^[A-Za-z]:", cleaned):
        return None
    parts = [p for p in cleaned.split("/") if p]
    if not parts or any(p in (".", "..") for p in parts):
        return None
    base = dest_dir.resolve()
    candidate = (base / Path(*parts)).resolve()
    try:
        candidate.relative_to(base)
    except ValueError:
        return None
    return candidate


def _validate_git_ref(ref: str) -> str:
    cleaned = ref.strip()
    if not cleaned or cleaned.startswith("/") or ".." in cleaned.split("/") or "\\" in cleaned:
        raise ValueError(f"Unsafe or invalid git ref: {ref!r}")
    return cleaned


def is_remote_repo_spec(target: str) -> bool:
    """Return True if `target` looks like a GitHub `owner/repo` slug or GitHub URL (not a local path)."""
    cleaned = target.strip()
    if not cleaned:
        return False
    m = GITHUB_URL_RE.match(cleaned)
    if m:
        return _is_valid_owner_repo(m.group(1).removesuffix(".git"))
    if cleaned.startswith((".", "/", "\\", "~")) or re.match(r"^[A-Za-z]:[/\\]", cleaned):
        return False
    if Path(cleaned).exists():
        return False
    return _is_valid_owner_repo(cleaned.rstrip("/").removesuffix(".git"))


def parse_remote_repo_spec(target: str) -> str | None:
    cleaned = target.strip()
    m = GITHUB_URL_RE.match(cleaned)
    if m:
        slug = m.group(1).removesuffix(".git")
        return slug if _is_valid_owner_repo(slug) else None
    trimmed = cleaned.rstrip("/").removesuffix(".git")
    return trimmed if _is_valid_owner_repo(trimmed) else None


def _github_headers(accept: str = "application/vnd.github+json") -> dict[str, str]:
    headers = {"Accept": accept, "User-Agent": USER_AGENT}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _github_api_json(endpoint: str, *, timeout: float = 15.0) -> Any:
    """Fetch JSON from GitHub API via `gh api` (if installed & authenticated) with stdlib HTTP fallback."""
    clean_ep = endpoint.lstrip("/")
    if shutil.which("gh"):
        try:
            proc = subprocess.run(
                ["gh", "api", "-H", "Accept: application/vnd.github+json", clean_ep],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return json.loads(proc.stdout)
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
            pass

    url = f"https://api.github.com/{clean_ep}"
    req = urllib.request.Request(url, headers=_github_headers())
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _raw_github_fetch(repo_slug: str, branch: str, rel_path: str, *, timeout: float = 15.0) -> bytes | None:
    safe_branch = _validate_git_ref(branch)
    quoted_path = urllib.parse.quote(rel_path.lstrip("/"), safe="/")
    url = f"https://raw.githubusercontent.com/{repo_slug}/{urllib.parse.quote(safe_branch, safe='/')}/{quoted_path}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                return resp.read()
    except (urllib.error.URLError, OSError, TimeoutError):
        return None
    return None


def fetch_remote_repo_snapshot(
    repo_slug: str,
    dest_dir: Path,
    *,
    ref: str | None = None,
    timeout: float = 15.0,
) -> dict[str, Any]:
    """Fetch repo metadata, full Git Tree paths, and key text/SVG files into `dest_dir`."""
    meta = _github_api_json(f"repos/{repo_slug}", timeout=timeout)
    if not isinstance(meta, dict):
        raise RuntimeError(f"Unexpected GitHub metadata response for {repo_slug}")
    branch = _validate_git_ref(ref or str(meta.get("default_branch") or "main"))

    tree_paths: set[str] = set()
    tree_sizes: dict[str, int] = {}
    tree_dirs: set[str] = set()
    tree_truncated = False
    try:
        tree_data = _github_api_json(
            f"repos/{repo_slug}/git/trees/{urllib.parse.quote(branch, safe='')}?recursive=1",
            timeout=timeout,
        )
        if isinstance(tree_data, dict):
            tree_truncated = bool(tree_data.get("truncated"))
        if isinstance(tree_data, dict) and isinstance(tree_data.get("tree"), list):
            for entry in tree_data["tree"]:
                if not isinstance(entry, dict) or not entry.get("path"):
                    continue
                p = str(entry["path"]).lstrip("/")
                if _safe_dest_path(dest_dir, p) is None:
                    continue
                etype = str(entry.get("type", "blob"))
                if etype == "tree":
                    tree_dirs.add(p)
                else:
                    tree_paths.add(p)
                    if isinstance(entry.get("size"), int):
                        tree_sizes[p] = entry["size"]
                    # Track parent directories for directory-link verification
                    parts = p.split("/")
                    for i in range(1, len(parts)):
                        tree_dirs.add("/".join(parts[:i]))
    except Exception:
        # Proceed gracefully with direct raw fetches if tree endpoint fails
        pass

    def _download(rel_path: str) -> Path | None:
        target_p = _safe_dest_path(dest_dir, rel_path)
        if target_p is None:
            return None
        raw = _raw_github_fetch(repo_slug, branch, rel_path, timeout=timeout)
        if raw is None:
            return None
        target_p.parent.mkdir(parents=True, exist_ok=True)
        target_p.write_bytes(raw)
        return target_p

    # 1. Discover root README*.md files
    root_readmes = sorted(
        p for p in tree_paths if "/" not in p and re.fullmatch(r"README(?:\.[A-Za-z0-9_-]+)?\.md", p, re.IGNORECASE)
    )
    if not root_readmes:
        root_readmes = ["README.md"]

    downloaded_readmes: list[Path] = []
    for rm in root_readmes[:6]:
        p = _download(rm)
        if p is not None:
            downloaded_readmes.append(p)

    # 2. Download key repo metadata/trust/agent files if present in tree (or probe essentials if tree empty)
    if tree_paths:
        lower_to_real = {p.lower(): p for p in tree_paths}
        for key in REMOTE_KEY_FILES:
            real_path = lower_to_real.get(key.lower())
            if real_path:
                _download(real_path)
        # Materialize workflow files (download up to 3 for release/CI detection, stub remaining names)
        wf_files = sorted(
            p for p in tree_paths if p.startswith(".github/workflows/") and p.lower().endswith((".yml", ".yaml"))
        )
        for idx, wf in enumerate(wf_files):
            stub = _safe_dest_path(dest_dir, wf)
            if stub is None:
                continue
            if idx < 3:
                if _download(wf) is None:
                    stub.parent.mkdir(parents=True, exist_ok=True)
                    stub.write_text("# remote workflow stub\n", encoding="utf-8")
            else:
                stub.parent.mkdir(parents=True, exist_ok=True)
                stub.write_text("# remote workflow stub\n", encoding="utf-8")
    else:
        for key in ("llms.txt", "SKILL.md", "LICENSE", "pyproject.toml", "package.json", "Cargo.toml", "go.mod"):
            _download(key)

    # 3. Download referenced local SVGs (small ones <= 256 KB, up to 16) so CSP & reduced-motion checks stay accurate!
    referenced_local_svgs: set[str] = set()
    for rm_path in downloaded_readmes:
        local_targets, _ = lint_readme.extract_refs(rm_path.read_text(encoding="utf-8", errors="ignore"))
        for raw_target in local_targets:
            file_part = raw_target.split("#", 1)[0].split("?", 1)[0].strip()
            norm = _normalize_repo_rel_path(file_part)
            if norm.lower().endswith(".svg") and norm in tree_paths:
                if tree_sizes.get(norm, 0) <= 256 * 1024:
                    referenced_local_svgs.add(norm)

    for svg_rel in sorted(referenced_local_svgs)[:16]:
        _download(svg_rel)

    lic_obj = meta.get("license")
    spdx = lic_obj.get("spdx_id") if isinstance(lic_obj, dict) else None
    if spdx in ("NOASSERTION", "NONE", ""):
        spdx = None

    return {
        "repo": str(meta.get("full_name") or repo_slug),
        "branch": branch,
        "description": meta.get("description"),
        "license": spdx,
        "stars": meta.get("stargazers_count"),
        "html_url": meta.get("html_url") or f"https://github.com/{repo_slug}",
        "tree_paths": tree_paths,
        "tree_dirs": tree_dirs,
        "tree_sizes": tree_sizes,
        "tree_truncated": tree_truncated,
    }


def find_svgs_missing_reduced_motion(svgs: set[Path], repo_root: Path) -> list[str]:
    """Return relative POSIX paths of animated SVGs missing a `prefers-reduced-motion` guard."""
    missing: list[str] = []
    for svg_p in sorted(svgs):
        if not svg_p.is_file():
            continue
        text = svg_p.read_text(encoding="utf-8", errors="ignore")
        if SVG_ANIMATED_RE.search(text) and not lint_readme.SVG_REDUCED_MOTION_RE.search(text):
            missing.append(svg_p.relative_to(repo_root).as_posix())
    return missing


def _strip_html_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text)


def _strip_md_links_and_images(text: str) -> str:
    no_imgs = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", no_imgs)


def _has_value_prop_in_top(md_text: str, *, line_limit: int = 50) -> tuple[bool, int]:
    """Detect meaningful value-proposition prose in the top section of a README."""
    prose_clean = lint_readme.strip_prose_code_and_comments(md_text)
    top_lines = prose_clean.splitlines()[:line_limit]

    best_len = 0
    for line in top_lines:
        s = line.strip()
        if not s or s.startswith("#") or s in ("---", "***", "___"):
            continue
        # Skip pure nav rows separated by `·` or `|`
        if s.count("·") >= 3 or s.count("|") >= 3:
            continue
        plain = _strip_md_links_and_images(_strip_html_tags(s))
        plain = re.sub(r"[*_`>]+", " ", plain)
        plain = " ".join(plain.split())
        if len(plain) > best_len:
            best_len = len(plain)

    # Also inspect hero cover/banner alt text in top 25 lines as tagline fallback
    top_hero = "\n".join(top_lines[:25])
    for m in HTML_IMG_TAG_RE.finditer(top_hero):
        tag = m.group(0)
        src_m = HTML_ATTR_SRC_RE.search(tag)
        src = (src_m.group(1) or src_m.group(2)) if src_m else ""
        if BADGE_SRC_RE.search(src):
            continue
        alt_m = HTML_ATTR_ALT_RE.search(tag)
        alt = ((alt_m.group(1) or alt_m.group(2)) if alt_m else "").strip()
        if len(alt) > best_len and ("—" in alt or "-" in alt or len(alt.split()) >= 5):
            best_len = len(alt)

    # CJK text carries more meaning per character
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", "\n".join(top_lines)))
    if best_len >= 32 or cjk_chars >= 18:
        return True, best_len
    return False, best_len


def _has_non_badge_visual(snippet: str) -> bool:
    if "<video" in snippet.lower() or USER_ATTACHMENT_RE.search(snippet):
        return True
    for m in HTML_IMG_TAG_RE.finditer(snippet):
        tag = m.group(0)
        src_m = HTML_ATTR_SRC_RE.search(tag)
        src = (src_m.group(1) or src_m.group(2) or "") if src_m else ""
        if src and not BADGE_SRC_RE.search(src):
            return True
    for m in MD_IMG_RE.finditer(snippet):
        src = (m.group(2) or m.group(3) or "").strip()
        if src and not BADGE_SRC_RE.search(src):
            return True
    return False


def _count_missing_alt_images(prose_clean: str) -> int:
    missing = 0
    for m in HTML_IMG_TAG_RE.finditer(prose_clean):
        tag = m.group(0)
        alt_m = HTML_ATTR_ALT_RE.search(tag)
        if not alt_m:
            missing += 1
        else:
            val = (alt_m.group(1) if alt_m.group(1) is not None else alt_m.group(2) or "").strip()
            if not val:
                missing += 1
    for m in MD_IMG_RE.finditer(prose_clean):
        alt = (m.group(1) or "").strip()
        if not alt:
            missing += 1
    return missing


def _count_non_badge_svgs_and_pictures(readmes: list[Path]) -> tuple[int, int]:
    """Return (non_badge_svg_refs, dual_theme_picture_blocks) across READMEs."""
    non_badge_svgs: set[str] = set()
    dual_pictures = 0
    for rm in readmes:
        txt = rm.read_text(encoding="utf-8", errors="ignore")
        prose_clean = lint_readme.strip_prose_code_and_comments(txt)
        for pm in lint_readme.PICTURE_RE.finditer(prose_clean):
            if re.search(r"prefers-color-scheme\s*:\s*dark", pm.group(1), re.IGNORECASE):
                dual_pictures += 1
        local_targets, _ = lint_readme.extract_refs(txt)
        for raw in local_targets:
            clean = raw.split("#", 1)[0].split("?", 1)[0].strip()
            if clean.lower().endswith(".svg") and not BADGE_SRC_RE.search(clean):
                non_badge_svgs.add(clean)
    return len(non_badge_svgs), dual_pictures


def _extract_fenced_blocks(md_text: str) -> list[tuple[str, str]]:
    """Return list of (lang, body) for each fenced code block."""
    blocks: list[tuple[str, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    lang = ""
    buf: list[str] = []
    for line in md_text.splitlines():
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if m:
            marker, info = m.group(1), m.group(2).strip()
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                lang = info.split()[0].lower() if info else ""
                buf = []
                continue
            elif marker[0] == fence_char and len(marker) >= fence_len and not info:
                blocks.append((lang, "\n".join(buf)))
                in_fence = False
                fence_char = ""
                fence_len = 0
                lang = ""
                buf = []
                continue
        if in_fence:
            buf.append(line)
    return blocks


def _run_lint_suite(
    repo_root: Path,
    *,
    remote_info: dict[str, Any] | None = None,
) -> tuple[list[Path], list[lint_readme.Finding], set[Path]]:
    """Run L1/L2 lint checks via lint_readme.py, filtering remote un-downloaded file false positives."""
    cfg = lint_readme.load_lint_config(repo_root)
    max_gif_mb = float(cfg.get("max_gif_mb", 3.0))
    max_svg_kb = float(cfg.get("max_svg_kb", 1024.0))
    max_total_media_mb = float(cfg.get("max_total_media_mb", 25.0))
    max_hero_badges = int(cfg.get("max_hero_badges", 8))
    allow_static_shields = bool(cfg.get("allow_static_shields", False))
    config_disabled: set[str] = {
        lint_readme._normalize_rule_code(str(c)) for c in (cfg.get("disabled_rules") or []) if str(c).strip()
    }

    readmes = lint_readme.discover_readmes(repo_root)
    all_findings: list[lint_readme.Finding] = []
    all_svgs: set[Path] = set()
    file_suppressions_by_rel: dict[str, set[str]] = {}

    for rm in readmes:
        rel_name = rm.relative_to(repo_root).as_posix()
        rm_file_sup, _ = lint_readme.parse_inline_suppressions(rm.read_text(encoding="utf-8", errors="ignore"))
        if rm_file_sup:
            file_suppressions_by_rel[rel_name] = rm_file_sup
        f_list, svgs, _ = lint_readme.audit_single_readme(
            rm,
            repo_root,
            max_gif_mb=max_gif_mb,
            max_svg_kb=max_svg_kb,
            max_hero_badges=max_hero_badges,
            allow_static_shields=allow_static_shields,
            check_hygiene=True,
        )
        all_findings.extend(f_list)
        all_svgs.update(svgs)

    all_findings.extend(lint_readme.audit_referenced_svgs(all_svgs, repo_root))
    all_findings.extend(lint_readme.audit_bilingual_parity(readmes, repo_root))

    # Media budget check (local)
    assets_dir = repo_root / "docs" / "assets"
    if assets_dir.is_dir() and remote_info is None:
        media_exts = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".svg"}
        total_media_bytes = sum(
            p.stat().st_size for p in assets_dir.rglob("*") if p.is_file() and p.suffix.lower() in media_exts
        )
        if total_media_bytes > max_total_media_mb * 1024 * 1024:
            all_findings.append(
                lint_readme.Finding(
                    "warn",
                    "media/total-budget",
                    "docs/assets",
                    f"Total tracked media in docs/assets is {total_media_bytes / (1024 * 1024):.1f} MB "
                    f"(> {max_total_media_mb:.1f} MB budget).",
                )
            )

    # Archify freshness check (local)
    if remote_info is None and ((repo_root / ".archify").is_dir() or (repo_root / "docs" / "archify").is_dir()):
        fresh = archify_bridge.check_spec_freshness(repo_root)
        for item in fresh.get("findings", []):
            all_findings.append(
                lint_readme.Finding(
                    item.get("level", "warn"),
                    item.get("code", "archify/spec-stale"),
                    item.get("spec", ".archify"),
                    item.get("message", "Archify spec drift detected."),
                )
            )

    # Remote tree reconciliation: eliminate false-positive missing-file errors for un-downloaded files in the remote tree,
    # and enforce GIF/SVG size budgets using remote Git Tree byte sizes.
    if remote_info is not None:
        tree_paths: set[str] = remote_info.get("tree_paths") or set()
        tree_dirs: set[str] = remote_info.get("tree_dirs") or set()
        tree_sizes: dict[str, int] = remote_info.get("tree_sizes") or {}
        tree_truncated = bool(remote_info.get("tree_truncated"))
        if tree_paths or tree_dirs or tree_truncated:
            reconciled: list[lint_readme.Finding] = []
            for f in all_findings:
                if f.code == "link/missing-file":
                    m = re.search(r"Referenced local path does not exist:\s*(.+)$", f.message)
                    if m:
                        raw_ref = m.group(1).strip().split("#", 1)[0].split("?", 1)[0]
                        norm = _normalize_repo_rel_path(raw_ref)
                        if norm in tree_paths or norm in tree_dirs:
                            # File genuinely exists in remote repo; still check GIF/SVG size from tree metadata!
                            size_b = tree_sizes.get(norm, 0)
                            if norm.lower().endswith(".gif"):
                                if size_b > 10.0 * 1024 * 1024:
                                    reconciled.append(
                                        lint_readme.Finding(
                                            "error",
                                            "media/gif-too-large",
                                            f.file,
                                            f"{norm} is {size_b / (1024 * 1024):.2f} MB (> 10.0 MB GitHub hard limit).",
                                        )
                                    )
                                elif size_b > max_gif_mb * 1024 * 1024:
                                    reconciled.append(
                                        lint_readme.Finding(
                                            "warn",
                                            "media/gif-oversized",
                                            f.file,
                                            f"{norm} is {size_b / (1024 * 1024):.2f} MB (> {max_gif_mb:.1f} MB target).",
                                        )
                                    )
                            elif norm.lower().endswith(".svg") and size_b > max_svg_kb * 1024:
                                reconciled.append(
                                    lint_readme.Finding(
                                        "warn",
                                        "media/svg-oversized",
                                        f.file,
                                        f"{norm} is {size_b / 1024:.1f} KB (> {max_svg_kb:.0f} KB).",
                                    )
                                )
                            continue
                        if tree_truncated:
                            # Huge monorepo truncated the Git Tree API response; avoid false-positive missing-file errors
                            continue
                reconciled.append(f)
            all_findings = reconciled

    # Respect .readme-craft.json & inline suppressions
    if config_disabled or file_suppressions_by_rel:
        filtered: list[lint_readme.Finding] = []
        for f in all_findings:
            norm_code = lint_readme._normalize_rule_code(f.code)
            if "all" in config_disabled or "*" in config_disabled or norm_code in config_disabled:
                continue
            per_file = file_suppressions_by_rel.get(f.file, set())
            if "all" in per_file or "*" in per_file or norm_code in per_file:
                continue
            filtered.append(f)
        all_findings = filtered

    return readmes, all_findings, all_svgs


def score_repository(
    target: str | Path,
    *,
    ref: str | None = None,
    timeout: float = 15.0,
) -> dict[str, Any]:
    """Compute the 0-100 README Health & Conversion Score for a local path or remote GitHub repo."""
    target_str = str(target).strip()
    if is_remote_repo_spec(target_str):
        slug = parse_remote_repo_spec(target_str)
        if not slug:
            raise ValueError(f"Invalid GitHub repository target: {target_str!r}")
        with tempfile.TemporaryDirectory(prefix="readme-craft-score-") as tmp:
            tmp_root = Path(tmp)
            remote_info = fetch_remote_repo_snapshot(slug, tmp_root, ref=ref, timeout=timeout)
            return _score_local_dir(tmp_root, target_label=slug, remote_info=remote_info)

    local_root = Path(target_str).resolve()
    if not local_root.is_dir():
        raise FileNotFoundError(f"Repository directory does not exist: {local_root}")
    return _score_local_dir(local_root, target_label=local_root.name, remote_info=None)


def _score_local_dir(
    repo_root: Path,
    *,
    target_label: str,
    remote_info: dict[str, Any] | None,
) -> dict[str, Any]:
    facts = scan_repo.scan_repository(repo_root)
    if remote_info is not None:
        facts["repo"] = remote_info["repo"]
        if not facts.get("license") and remote_info.get("license"):
            facts["license"] = remote_info["license"]
        if not facts.get("description") and remote_info.get("description"):
            facts["description"] = remote_info["description"]

    readmes, findings, svgs = _run_lint_suite(repo_root, remote_info=remote_info)
    if not readmes:
        raise FileNotFoundError(f"No README*.md files found in {target_label}")

    primary_readme = next((p for p in readmes if p.name.lower() == "readme.md"), readmes[0])
    primary_text = primary_readme.read_text(encoding="utf-8", errors="ignore")
    primary_prose = lint_readme.strip_fenced_code(primary_text)
    primary_prose_clean = lint_readme.strip_prose_code_and_comments(primary_text)
    primary_lines = primary_text.splitlines()
    primary_prose_lines = primary_prose_clean.splitlines()

    all_prose_clean = "\n\n".join(
        lint_readme.strip_prose_code_and_comments(p.read_text(encoding="utf-8", errors="ignore")) for p in readmes
    )
    all_raw_text = "\n\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in readmes)

    by_code: dict[str, list[lint_readme.Finding]] = {}
    for f in findings:
        by_code.setdefault(f.code, []).append(f)

    def _findings_matching(*prefixes_or_codes: str) -> list[lint_readme.Finding]:
        out: list[lint_readme.Finding] = []
        for f in findings:
            for pat in prefixes_or_codes:
                if pat.endswith("/*"):
                    if f.code.startswith(pat[:-1]):
                        out.append(f)
                        break
                elif f.code == pat:
                    out.append(f)
                    break
        return out

    recommendations: list[dict[str, Any]] = []

    def _rec(
        rec_id: str,
        dimension: str,
        gain: int,
        summary: str,
        command: str,
        *,
        auto_fixable: bool = False,
    ) -> None:
        if gain <= 0:
            return
        recommendations.append(
            {
                "id": rec_id,
                "dimension": dimension,
                "gain": gain,
                "summary": summary,
                "command": command,
                "auto_fixable": auto_fixable,
            }
        )

    dimensions: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Dimension 1: First-Screen Conversion (20 pts)
    # ------------------------------------------------------------------
    d1_checks: list[dict[str, Any]] = []

    top25 = "\n".join(primary_prose_lines[:25])
    has_h1 = bool(re.search(r"^#\s+\S|<h1\b", top25, re.MULTILINE | re.IGNORECASE))
    has_hero_cover = bool(
        re.search(r'align\s*=\s*["\']center["\']', top25, re.IGNORECASE) and _has_non_badge_visual(top25)
    )
    c_hero = 4 if (has_h1 or has_hero_cover) else 0
    d1_checks.append(
        {
            "id": "hero_title_or_cover",
            "label": "H1 or centered hero visual in top 25 lines",
            "earned": c_hero,
            "max": 4,
            "passed": c_hero == 4,
            "detail": "Hero heading/cover detected" if c_hero == 4 else "Missing H1 or centered hero cover in top 25 lines",
        }
    )
    if c_hero < 4:
        _rec(
            "add-hero-cover",
            "first_screen",
            4 - c_hero,
            "Add a clear H1 title or dual-theme Hero Cover Banner in the top 25 lines.",
            'readme-craft banner --mode cover --theme both --title "Project" --out docs/assets/cover',
        )

    has_vp, vp_len = _has_value_prop_in_top(primary_text, line_limit=50)
    c_vp = 4 if has_vp else (2 if vp_len >= 12 else 0)
    d1_checks.append(
        {
            "id": "value_proposition",
            "label": "Clear value proposition in top section",
            "earned": c_vp,
            "max": 4,
            "passed": c_vp == 4,
            "detail": f"Detected {vp_len}-char value proposition" if c_vp == 4 else "Opening prose lacks a clear value proposition",
        }
    )
    if c_vp < 4:
        _rec(
            "clarify-value-prop",
            "first_screen",
            4 - c_vp,
            "Add a crisp 1-2 sentence value proposition near the top of README.md.",
            "Edit the opening paragraph of README.md to state what the project solves and for whom.",
        )

    top70 = "\n".join(primary_prose_lines[:70])
    has_visual_top = _has_non_badge_visual(top70)
    has_visual_any = has_visual_top or _has_non_badge_visual(primary_prose_clean)
    c_vis = 5 if has_visual_top else (2 if has_visual_any else 0)
    d1_checks.append(
        {
            "id": "visual_proof",
            "label": "Visual proof (cover/demo/diagram/video) in top 70 lines",
            "earned": c_vis,
            "max": 5,
            "passed": c_vis == 5,
            "detail": "Visual proof present above the fold"
            if c_vis == 5
            else ("Visual exists only below line 70" if c_vis > 0 else "No non-badge visual proof found"),
        }
    )
    if c_vis < 5:
        _rec(
            "add-visual-proof",
            "first_screen",
            5 - c_vis,
            "Place a dual-theme cover, Studio Narrative Stage SVG, or demo screenshot within the top 70 lines.",
            "readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo-dark.svg",
        )

    fenced_blocks = _extract_fenced_blocks(primary_text)
    has_install_block = any(INSTALL_CMD_RE.search(body) for _, body in fenced_blocks)
    has_install_pill = bool(re.search(r"install[-_]pill", primary_prose_clean, re.IGNORECASE))
    has_install_heading_and_code = bool(
        re.search(r"^##\s+.*(?:install|quick\s*start|getting\s*started|usage|安装|快速开始)", primary_prose, re.I | re.M)
        and fenced_blocks
    )
    c_inst = 4 if (has_install_block or has_install_pill or has_install_heading_and_code) else (1 if fenced_blocks else 0)
    d1_checks.append(
        {
            "id": "copyable_install",
            "label": "Copyable install / quickstart command block",
            "earned": c_inst,
            "max": 4,
            "passed": c_inst == 4,
            "detail": "Copyable install/quickstart command present" if c_inst == 4 else "Missing copyable install or quickstart snippet",
        }
    )
    if c_inst < 4:
        _rec(
            "add-install-block",
            "first_screen",
            4 - c_inst,
            "Add a copyable quickstart/install fenced code block or animated install pill.",
            "readme-craft sync . --only install",
        )

    top40_raw = primary_prose.splitlines()[:40]
    hero_badge_count = sum(len(lint_readme.HERO_BADGE_RE.findall(lint_readme.strip_inline_code(ln))) for ln in top40_raw)
    hero_overcrowded = bool(_findings_matching("badge/hero-too-many", "badge/hero-overcrowding"))
    if hero_overcrowded or hero_badge_count > 8:
        c_badges = 0
    elif hero_badge_count <= 6:
        c_badges = 3
    else:
        c_badges = 2
    d1_checks.append(
        {
            "id": "hero_badge_restraint",
            "label": "Hero badge restraint (<= 6 ideal, <= 8 max)",
            "earned": c_badges,
            "max": 3,
            "passed": c_badges == 3,
            "detail": f"{hero_badge_count} hero badge(s) in top 40 lines",
        }
    )
    if c_badges < 3:
        _rec(
            "trim-hero-badges",
            "first_screen",
            3 - c_badges,
            f"Trim hero badge strip from {hero_badge_count} down to <= 6 high-signal badges.",
            "Keep 3-6 essential badges (CI, License, Runtime, Version) on one clean row.",
        )

    d1_score = sum(c["earned"] for c in d1_checks)
    dimensions.append(
        {
            "id": "first_screen",
            "label": "First-Screen Conversion",
            "short_label": "First-Screen",
            "score": d1_score,
            "max": 20,
            "checks": d1_checks,
        }
    )

    # ------------------------------------------------------------------
    # Dimension 2: Dark/Light & Visual Craft (15 pts)
    # ------------------------------------------------------------------
    d2_checks: list[dict[str, Any]] = []

    non_badge_svg_count, dual_picture_count = _count_non_badge_svgs_and_pictures(readmes)
    if non_badge_svg_count == 0:
        c_dual = 6
        dual_detail = "No non-badge SVGs present (neutral full credit for clean minimal README)"
    elif dual_picture_count >= max(1, math.ceil(non_badge_svg_count / 3)):
        c_dual = 6
        dual_detail = f"{dual_picture_count} dual-theme <picture> block(s) for {non_badge_svg_count} SVG asset(s)"
    elif dual_picture_count >= 1:
        c_dual = 4
        dual_detail = f"Partial dual-theme coverage ({dual_picture_count} <picture> vs {non_badge_svg_count} SVG assets)"
    else:
        c_dual = 0
        dual_detail = f"{non_badge_svg_count} non-badge SVG asset(s) without dual-theme <picture> pairing"
    d2_checks.append(
        {
            "id": "dual_theme_picture",
            "label": "Dual-theme <picture> dark/light pairing",
            "earned": c_dual,
            "max": 6,
            "passed": c_dual == 6,
            "detail": dual_detail,
        }
    )
    if c_dual < 6:
        _rec(
            "add-dual-theme-picture",
            "visual_craft",
            6 - c_dual,
            "Wrap hero banners and diagrams in dual-theme <picture> blocks (prefers-color-scheme: dark/light).",
            "readme-craft banner --mode cover --theme both --out docs/assets/cover",
        )

    pic_findings = _findings_matching("picture/*")
    pic_errors = [f for f in pic_findings if f.level == "error"]
    unclosed_pic = [f for f in _findings_matching("html/unclosed-tag") if "<picture>" in f.message]
    if not pic_findings and not unclosed_pic:
        c_pic_parity = 4
    elif not pic_errors and not unclosed_pic and len(pic_findings) == 1:
        c_pic_parity = 2
    else:
        c_pic_parity = 0
    d2_checks.append(
        {
            "id": "picture_parity",
            "label": "Zero <picture> parity / missing twin issues",
            "earned": c_pic_parity,
            "max": 4,
            "passed": c_pic_parity == 4,
            "detail": "All <picture> blocks valid"
            if c_pic_parity == 4
            else f"{len(pic_findings) + len(unclosed_pic)} <picture> issue(s) found",
        }
    )
    if c_pic_parity < 4:
        _rec(
            "fix-picture-parity",
            "visual_craft",
            4 - c_pic_parity,
            "Ensure every <picture> pairs prefers-color-scheme: dark with a distinct fallback <img>.",
            "readme-craft lint .",
        )

    missing_alts = _count_missing_alt_images(all_prose_clean)
    alt_pts = 3 if missing_alts == 0 else (1 if missing_alts <= 2 else 0)
    missing_motion_svgs = find_svgs_missing_reduced_motion(svgs, repo_root)
    motion_lint = _findings_matching("svg/missing-reduced-motion")
    motion_issues = max(len(missing_motion_svgs), len(motion_lint))
    motion_pts = 2 if motion_issues == 0 else 0
    c_alt_motion = alt_pts + motion_pts
    d2_checks.append(
        {
            "id": "alt_and_reduced_motion",
            "label": "Descriptive alt text & prefers-reduced-motion SVG guards",
            "earned": c_alt_motion,
            "max": 5,
            "passed": c_alt_motion == 5,
            "detail": f"missing alts: {missing_alts}, animated SVGs lacking reduced-motion: {motion_issues}",
        }
    )
    if motion_pts < 2:
        _rec(
            "fix-reduced-motion",
            "visual_craft",
            2 - motion_pts,
            f"Inject @media (prefers-reduced-motion: reduce) guard into {motion_issues} animated SVG(s).",
            "readme-craft fix --only motion",
            auto_fixable=True,
        )
    if alt_pts < 3:
        _rec(
            "add-alt-text",
            "visual_craft",
            3 - alt_pts,
            f"Add descriptive alt text to {missing_alts} image(s) for accessibility and broken-image fallback.",
            "Add non-empty alt=\"...\" attributes to every <img> and ![alt](...) reference.",
        )

    d2_score = sum(c["earned"] for c in d2_checks)
    dimensions.append(
        {
            "id": "visual_craft",
            "label": "Dark/Light & Visual Craft",
            "short_label": "Visual Craft",
            "score": d2_score,
            "max": 15,
            "checks": d2_checks,
        }
    )

    # ------------------------------------------------------------------
    # Dimension 3: Camo & Media Hygiene (20 pts)
    # ------------------------------------------------------------------
    d3_checks: list[dict[str, Any]] = []

    static_shields = _findings_matching("badge/static-shields")
    base64_shields = _findings_matching("badge/shields-base64")
    if not static_shields and not base64_shields:
        c_shields = 5
    elif not base64_shields and len(static_shields) <= 2:
        c_shields = 2
    else:
        c_shields = 0
    d3_checks.append(
        {
            "id": "no_static_shields",
            "label": "Zero static img.shields.io Camo timeout risks",
            "earned": c_shields,
            "max": 5,
            "passed": c_shields == 5,
            "detail": "Zero static shields.io links"
            if c_shields == 5
            else f"{len(static_shields)} static shields.io + {len(base64_shields)} base64 badge URL(s)",
        }
    )
    if c_shields < 5:
        _rec(
            "migrate-static-shields",
            "camo_media",
            5 - c_shields,
            f"Migrate {len(static_shields) + len(base64_shields)} static shields.io badge(s) to offline self-hosted SVGs.",
            "readme-craft fix --only shields",
            auto_fixable=True,
        )

    flaky_lint = _findings_matching("badge/flaky-external", "media/serverless-hero")
    serverless_hits = SERVERLESS_HERO_RE.findall(all_prose_clean)
    serverless_count = max(len(flaky_lint), len(serverless_hits))
    c_serverless = 4 if serverless_count == 0 else (1 if serverless_count == 1 else 0)
    d3_checks.append(
        {
            "id": "no_serverless_hero",
            "label": "Zero flaky serverless hero/badge generators",
            "earned": c_serverless,
            "max": 4,
            "passed": c_serverless == 4,
            "detail": "Zero flaky serverless hero/widget hosts"
            if c_serverless == 4
            else f"{serverless_count} flaky external widget/hero URL(s) detected",
        }
    )
    if c_serverless < 4:
        _rec(
            "replace-serverless-hero",
            "camo_media",
            4 - c_serverless,
            "Replace flaky third-party hero/typing generators (capsule-render, readme-typing-svg) with self-hosted SVGs.",
            "readme-craft banner --mode cover --theme both --out docs/assets/cover",
        )

    link_errors = [f for f in _findings_matching("link/missing-file", "link/outside-repo", "link/missing-anchor") if f.level == "error"]
    link_warns = _findings_matching("link/missing-cross-anchor", "link/deprecated-redirect")
    if not link_errors and not link_warns:
        c_links = 6
    elif not link_errors:
        c_links = 4
    elif len(link_errors) == 1:
        c_links = 2
    else:
        c_links = 0
    d3_checks.append(
        {
            "id": "links_and_anchors",
            "label": "Zero broken local links & internal anchors",
            "earned": c_links,
            "max": 6,
            "passed": c_links == 6,
            "detail": "All local paths and anchors verified"
            if c_links == 6
            else f"{len(link_errors)} broken link/anchor error(s), {len(link_warns)} warning(s)",
        }
    )
    if c_links < 6:
        _rec(
            "fix-broken-links",
            "camo_media",
            6 - c_links,
            f"Repair {len(link_errors) + len(link_warns)} broken local path(s) or heading anchor(s).",
            "readme-craft lint .",
        )

    csp_errors = _findings_matching("svg/script", "svg/event-handler", "svg/external-image")
    csp_warns = _findings_matching("svg/foreign-object", "svg/external-import")
    media_errors = [f for f in _findings_matching("media/*", "gif/*") if f.level == "error"]
    media_warns = [f for f in _findings_matching("media/*", "gif/*") if f.level == "warn"]
    if not csp_errors and not csp_warns and not media_errors and not media_warns:
        c_media = 5
    elif not csp_errors and not media_errors:
        c_media = 2
    else:
        c_media = 0
    d3_checks.append(
        {
            "id": "svg_csp_and_media_budgets",
            "label": "Zero SVG CSP violations & media size budgets OK",
            "earned": c_media,
            "max": 5,
            "passed": c_media == 5,
            "detail": "All SVGs Camo-safe and media within size budgets"
            if c_media == 5
            else f"{len(csp_errors) + len(csp_warns)} SVG CSP issue(s), {len(media_errors) + len(media_warns)} media budget issue(s)",
        }
    )
    if c_media < 5:
        _rec(
            "fix-svg-csp-media",
            "camo_media",
            5 - c_media,
            "Remove GitHub CSP blockers (<foreignObject>, external <image>) or compress oversized GIF/SVG assets.",
            "readme-craft lint . --strict",
        )

    d3_score = sum(c["earned"] for c in d3_checks)
    dimensions.append(
        {
            "id": "camo_media",
            "label": "Camo & Media Hygiene",
            "short_label": "Camo & Media",
            "score": d3_score,
            "max": 20,
            "checks": d3_checks,
        }
    )

    # ------------------------------------------------------------------
    # Dimension 4: Ground-Truth & Trust (20 pts)
    # ------------------------------------------------------------------
    d4_checks: list[dict[str, Any]] = []

    secret_leaks = _findings_matching("sanitize/secret-prefix", "security/*")
    path_leaks = _findings_matching("sanitize/local-path", "sanitize/svg-local-path")
    all_leaks = secret_leaks + path_leaks
    c_san = 8 if not all_leaks else 0
    d4_checks.append(
        {
            "id": "sanitization_clean",
            "label": "Zero secret token or local user-path leaks",
            "earned": c_san,
            "max": 8,
            "passed": c_san == 8,
            "detail": "Clean of secrets and local machine paths"
            if c_san == 8
            else f"CRITICAL: {len(secret_leaks)} secret leak(s), {len(path_leaks)} local path leak(s)",
        }
    )
    if c_san < 8:
        _rec(
            "redact-sanitization-leaks",
            "ground_truth",
            8 - c_san,
            f"Redact {len(all_leaks)} leaked credential prefix(es) or local user path(s) immediately.",
            "readme-craft lint . (and rotate any exposed token immediately)",
        )

    has_license_file = bool(facts.get("license")) or any(
        (repo_root / fn).is_file() for fn in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
    )
    if remote_info is not None and not has_license_file:
        tp_lower = {p.lower() for p in (remote_info.get("tree_paths") or set())}
        has_license_file = any(fn in tp_lower for fn in ("license", "license.md", "license.txt", "copying"))

    has_manifest = any((repo_root / fn).is_file() for fn in ("pyproject.toml", "package.json", "Cargo.toml", "go.mod"))
    claims_zero_deps = bool(ZERO_DEPS_CLAIM_RE.search(all_prose_clean))
    false_zero_deps = claims_zero_deps and has_manifest and not bool(facts.get("zero_deps"))

    c_truth = (2 if has_license_file else 0) + (0 if false_zero_deps else 2)
    d4_checks.append(
        {
            "id": "truthful_metadata",
            "label": "License file present & truthful zero-deps alignment",
            "earned": c_truth,
            "max": 4,
            "passed": c_truth == 4,
            "detail": (
                "License & manifest dependency claims aligned"
                if c_truth == 4
                else (
                    "False zero-dependencies claim contradicts manifest"
                    if false_zero_deps
                    else "No LICENSE file detected in repository root"
                )
            ),
        }
    )
    if not has_license_file:
        _rec(
            "add-license-file",
            "ground_truth",
            2,
            "Add a LICENSE file in the repository root and link it from README.md.",
            "Add a LICENSE file (e.g. MIT or Apache-2.0) and run `readme-craft scan .`.",
        )
    if false_zero_deps:
        _rec(
            "fix-zero-deps-claim",
            "ground_truth",
            2,
            "README claims zero dependencies, but package manifests declare third-party dependencies.",
            "readme-craft scan . --json (align README claims with actual manifest dependencies)",
        )

    uri_att_findings = _findings_matching(
        "link/custom-uri-stripped",
        "link/stripped-custom-uri",
        "trust/unpinned-attestation",
    )
    c_uri_att = 4 if not uri_att_findings else (2 if len(uri_att_findings) == 1 else 0)
    d4_checks.append(
        {
            "id": "uri_and_attestation",
            "label": "Zero stripped custom URIs & unpinned attestations",
            "earned": c_uri_att,
            "max": 4,
            "passed": c_uri_att == 4,
            "detail": "No stripped custom URIs or unpinned attestations"
            if c_uri_att == 4
            else f"{len(uri_att_findings)} custom-URI or unpinned attestation warning(s)",
        }
    )
    if c_uri_att < 4:
        _rec(
            "fix-uri-attestation",
            "ground_truth",
            4 - c_uri_att,
            "Replace GitHub-stripped custom URIs (cursor://, vscode:) with HTTPS redirects and pin gh attestation flags.",
            "readme-craft lint .",
        )

    has_license_clarity = bool(LICENSE_MENTION_RE.search(all_raw_text))
    has_security_md = (repo_root / "SECURITY.md").is_file() or (
        remote_info is not None and "security.md" in {p.lower() for p in (remote_info.get("tree_paths") or set())}
    )
    has_verif_clarity = bool(VERIFICATION_CLUE_RE.search(all_raw_text)) or bool(facts.get("ci_workflow")) or has_security_md
    c_clarity = (2 if has_license_clarity else 0) + (2 if has_verif_clarity else 0)
    d4_checks.append(
        {
            "id": "trust_and_verification_clarity",
            "label": "Verification/CI/Security and License clarity",
            "earned": c_clarity,
            "max": 4,
            "passed": c_clarity == 4,
            "detail": f"license clarity: {has_license_clarity}, verification/CI clarity: {has_verif_clarity}",
        }
    )
    if c_clarity < 4:
        _rec(
            "add-trust-verification",
            "ground_truth",
            4 - c_clarity,
            "Document how to verify/test the project and state its License clearly in README.md.",
            "Add a Verification/Testing section (or CI status badge) and a License section.",
        )

    d4_score = sum(c["earned"] for c in d4_checks)
    dimensions.append(
        {
            "id": "ground_truth",
            "label": "Ground-Truth & Trust",
            "short_label": "Ground-Truth",
            "score": d4_score,
            "max": 20,
            "checks": d4_checks,
        }
    )

    # ------------------------------------------------------------------
    # Dimension 5: AI & Agent Readiness (10 pts)
    # ------------------------------------------------------------------
    d5_checks: list[dict[str, Any]] = []

    has_llms_txt = (repo_root / "llms.txt").is_file()
    has_skill_md = bool(facts.get("has_skill_md"))
    if remote_info is not None:
        tp_lower = {p.lower() for p in (remote_info.get("tree_paths") or set())}
        has_llms_txt = has_llms_txt or ("llms.txt" in tp_lower)
        has_skill_md = has_skill_md or ("skill.md" in tp_lower)
    c_ai_files = 4 if (has_llms_txt or has_skill_md) else 0
    d5_checks.append(
        {
            "id": "ai_index_files",
            "label": "llms.txt or SKILL.md present",
            "earned": c_ai_files,
            "max": 4,
            "passed": c_ai_files == 4,
            "detail": ", ".join(x for x, ok in (("llms.txt", has_llms_txt), ("SKILL.md", has_skill_md)) if ok)
            or "Neither llms.txt nor SKILL.md found",
        }
    )
    if c_ai_files < 4:
        _rec(
            "add-llms-txt",
            "agent_readiness",
            4,
            "Add a concise starter llms.txt so AI coding agents and crawlers can index your repo cleanly.",
            "readme-craft fix --with-llms-txt",
            auto_fixable=True,
        )

    unlabeled_fences = _findings_matching("code/missing-fence-lang")
    h2_count = len(re.findall(r"^##\s+", primary_prose, re.MULTILINE))
    fence_pts = 2 if not unlabeled_fences else (1 if len(unlabeled_fences) <= 2 else 0)
    heading_pts = 1 if h2_count >= 2 else 0
    c_fences_headings = fence_pts + heading_pts
    d5_checks.append(
        {
            "id": "fences_and_headings",
            "label": "Labeled fenced code blocks & structured headings",
            "earned": c_fences_headings,
            "max": 3,
            "passed": c_fences_headings == 3,
            "detail": f"unlabeled code fences: {len(unlabeled_fences)}, H2 sections: {h2_count}",
        }
    )
    if c_fences_headings < 3:
        _rec(
            "label-code-fences",
            "agent_readiness",
            3 - c_fences_headings,
            "Add explicit language tags (bash, python, json, text) to all fenced code blocks and organize with ## headings.",
            "readme-craft lint .",
        )

    has_ai_prompt_or_index = bool(AI_PROMPT_OR_INDEX_RE.search(all_raw_text))
    has_structured_table = bool(re.search(r"^\|\s*:?---", primary_prose, re.MULTILINE))
    if (has_install_block or has_install_pill) and (has_ai_prompt_or_index or has_structured_table or has_llms_txt or has_skill_md):
        c_machine = 3
    elif has_install_block or has_ai_prompt_or_index or has_structured_table:
        c_machine = 2
    elif fenced_blocks:
        c_machine = 1
    else:
        c_machine = 0
    d5_checks.append(
        {
            "id": "machine_friendly",
            "label": "Machine-friendly quickstart, structured tables, or AI index",
            "earned": c_machine,
            "max": 3,
            "passed": c_machine == 3,
            "detail": "Structured CLI/quickstart and machine-friendly references present"
            if c_machine == 3
            else "Add structured CLI quickstart commands or an AI agent index/prompt",
        }
    )
    if c_machine < 3:
        _rec(
            "improve-machine-readability",
            "agent_readiness",
            3 - c_machine,
            "Include copyable CLI quickstart commands plus a structured reference table or llms.txt link.",
            "readme-craft fix --with-llms-txt",
            auto_fixable=not has_llms_txt,
        )

    d5_score = sum(c["earned"] for c in d5_checks)
    dimensions.append(
        {
            "id": "agent_readiness",
            "label": "AI & Agent Readiness",
            "short_label": "Agent Ready",
            "score": d5_score,
            "max": 10,
            "checks": d5_checks,
        }
    )

    # ------------------------------------------------------------------
    # Dimension 6: Maintainer & Bilingual Hygiene (15 pts)
    # ------------------------------------------------------------------
    d6_checks: list[dict[str, Any]] = []

    is_bilingual = len(readmes) >= 2
    if is_bilingual:
        i18n_issues = _findings_matching("i18n/*")
        if not i18n_issues:
            c_struct = 5
            struct_detail = f"Bilingual parity clean across {len(readmes)} READMEs"
        elif len(i18n_issues) == 1:
            c_struct = 3
            struct_detail = f"1 bilingual parity warning across {len(readmes)} READMEs"
        else:
            c_struct = 1
            struct_detail = f"{len(i18n_issues)} bilingual parity warnings"
        if c_struct < 5:
            _rec(
                "fix-bilingual-parity",
                "maintainer_hygiene",
                5 - c_struct,
                f"Resolve {len(i18n_issues)} bilingual parity warning(s) (backlinks, headings, assets, or version drift).",
                "readme-craft lint .",
            )
    else:
        line_count = len(primary_lines)
        has_details = "<details" in primary_prose_clean.lower()
        internal_anchors = re.findall(r"\]\(#[^)]+\)", primary_prose_clean)
        has_toc = (
            len(internal_anchors) >= 3
            or "<!-- readme-craft:toc:start" in primary_text.lower()
            or bool(re.search(r"^##\s+(?:table of contents|contents|目录)\b", primary_prose, re.I | re.M))
        )
        if line_count <= 150:
            c_struct = 5
            struct_detail = f"Concise single-language README ({line_count} lines)"
        elif has_toc or has_details:
            c_struct = 5
            struct_detail = f"Long README ({line_count} lines) uses TOC or <details> folding"
        else:
            c_struct = 2
            struct_detail = f"Long README ({line_count} lines) without TOC or <details> progressive folding"
            _rec(
                "add-toc-or-details",
                "maintainer_hygiene",
                3,
                f"README is {line_count} lines long; add a marker TOC or <details> folding for secondary tables.",
                "Add `<!-- readme-craft:toc:start -->` / `<!-- readme-craft:toc:end -->` and run `readme-craft sync .`.",
            )
    d6_checks.append(
        {
            "id": "bilingual_or_structure",
            "label": "Bilingual parity or long-doc TOC/<details> structure",
            "earned": c_struct,
            "max": 5,
            "passed": c_struct == 5,
            "detail": struct_detail,
        }
    )

    archify_issues = _findings_matching("archify/*")
    if not archify_issues:
        c_archify = 4
        archify_detail = (
            f"{len(facts.get('has_archify_specs') or [])} Archify spec(s) fresh"
            if facts.get("has_archify_specs")
            else "Archify freshness OK (N/A)"
        )
    else:
        has_arch_err = any(f.level == "error" for f in archify_issues)
        c_archify = 0 if has_arch_err else 1
        archify_detail = f"{len(archify_issues)} stale Archify spec finding(s)"
        _rec(
            "refresh-archify-specs",
            "maintainer_hygiene",
            4 - c_archify,
            f"Re-export {len(archify_issues)} stale Archify diagram(s) so SVGs match specs.",
            "readme-craft archify check-freshness .",
        )
    d6_checks.append(
        {
            "id": "archify_freshness",
            "label": "Archify spec freshness",
            "earned": c_archify,
            "max": 4,
            "passed": c_archify == 4,
            "detail": archify_detail,
        }
    )

    # Marker sync check
    drifted_blocks = 0
    markers_found = 0
    if remote_info is None or "<!-- readme-craft:" in all_raw_text.lower():
        sync_rep = sync_readme.sync_repository(repo_root, check=True)
        drifted_blocks = int(sync_rep.get("updatedBlocks", 0))
        markers_found = sum(int(r.get("markersFound", 0)) for r in sync_rep.get("files", []))
    c_sync = 3 if drifted_blocks == 0 else 0
    d6_checks.append(
        {
            "id": "marker_sync",
            "label": "Marker sync blocks up to date",
            "earned": c_sync,
            "max": 3,
            "passed": c_sync == 3,
            "detail": (
                f"{markers_found} marker block(s) in sync"
                if drifted_blocks == 0
                else f"{drifted_blocks} drifted marker block(s)"
            ),
        }
    )
    if c_sync < 3:
        _rec(
            "sync-markers",
            "maintainer_hygiene",
            3,
            f"Refresh {drifted_blocks} drifted <!-- readme-craft:* --> marker block(s).",
            "readme-craft fix --only sync",
            auto_fixable=True,
        )

    all_errors = [f for f in findings if f.level == "error"]
    all_warns = [f for f in findings if f.level == "warn"]
    c_lint_err = 3 if not all_errors else (1 if len(all_errors) == 1 else 0)
    d6_checks.append(
        {
            "id": "zero_lint_errors",
            "label": "Zero high-severity lint errors overall",
            "earned": c_lint_err,
            "max": 3,
            "passed": c_lint_err == 3,
            "detail": "0 lint errors" if not all_errors else f"{len(all_errors)} lint error(s) remaining",
        }
    )
    if c_lint_err < 3:
        _rec(
            "resolve-lint-errors",
            "maintainer_hygiene",
            3 - c_lint_err,
            f"Resolve {len(all_errors)} high-severity lint error(s) reported by readme-craft lint.",
            "readme-craft lint . --strict",
        )

    d6_score = sum(c["earned"] for c in d6_checks)
    dimensions.append(
        {
            "id": "maintainer_hygiene",
            "label": "Maintainer & Bilingual Hygiene",
            "short_label": "Maintainer",
            "score": d6_score,
            "max": 15,
            "checks": d6_checks,
        }
    )

    # ------------------------------------------------------------------
    # Aggregate Score, Security Cap & Recommendations Ranking
    # ------------------------------------------------------------------
    raw_total = sum(d["score"] for d in dimensions)
    score_cap: int | None = None
    cap_reason: str | None = None
    if secret_leaks:
        score_cap = 50
        cap_reason = "Capped at 50 due to leaked credential/token prefix"
    elif path_leaks:
        score_cap = 74
        cap_reason = "Capped at 74 due to leaked local user path"

    final_score = max(0, min(100, raw_total if score_cap is None else min(raw_total, score_cap)))
    grade = grade_for_score(final_score)

    recommendations.sort(key=lambda r: (-int(r["gain"]), not bool(r["auto_fixable"]), r["id"]))

    repo_display = facts.get("repo") or facts.get("name") or target_label
    return {
        "repo": repo_display,
        "name": facts.get("name") or target_label,
        "target": target_label,
        "remote": remote_info is not None,
        "score": final_score,
        "raw_score": raw_total,
        "score_cap": score_cap,
        "cap_reason": cap_reason,
        "grade": grade,
        "grade_color": color_for_grade(grade),
        "dimensions": dimensions,
        "recommendations": recommendations,
        "lint_summary": {
            "files_checked": [p.relative_to(repo_root).as_posix() for p in readmes],
            "svgs_audited": len(svgs),
            "error_count": len(all_errors),
            "warn_count": len(all_warns),
            "findings": [asdict(f) for f in findings],
        },
    }


def _esc(val: str) -> str:
    return saxutils.escape(val)


def _esc_attr(val: str) -> str:
    return saxutils.escape(val, {'"': "&quot;"})


def _truncate_text(text: str, max_chars: int) -> str:
    s = text.strip()
    if len(s) <= max_chars:
        return s
    return s[: max(1, max_chars - 1)].rstrip() + "…"


def render_score_card_svg(report: dict[str, Any], *, theme: str = "dark") -> str:
    """Render a <6 KB Camo-safe dual-theme README Health Score Card SVG (560x230)."""
    if theme not in ("dark", "light"):
        raise ValueError(f"theme must be 'dark' or 'light', got {theme!r}")
    is_dark = theme == "dark"
    w, h = 560, 230
    score = int(report["score"])
    grade = str(report["grade"])
    grade_col = str(report.get("grade_color") or color_for_grade(grade))
    repo_title = _truncate_text(str(report.get("repo") or report.get("name") or "Repository"), 34)

    bg = "#0d1117" if is_dark else "#ffffff"
    panel_bg = "#161b22" if is_dark else "#f6f8fa"
    border = "#30363d" if is_dark else "#d0d7de"
    fg = "#f0f6fc" if is_dark else "#1f2328"
    muted = "#8b949e" if is_dark else "#57606a"
    track = "#21262d" if is_dark else "#eaeef2"
    divider = "#21262d" if is_dark else "#d8dee4"

    # Ring gauge math
    cx, cy, r = 86, 114, 46
    circ = 2.0 * math.pi * r
    dash_filled = circ * (max(0, min(100, score)) / 100.0)
    dash_rest = max(0.0, circ - dash_filled)
    arc_xml = (
        f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{grade_col}" stroke-width="10" '
        f'stroke-linecap="round" stroke-dasharray="{dash_filled:.1f} {dash_rest:.1f}" '
        f'transform="rotate(-90 {cx} {cy})"/>\n'
        if score > 0
        else ""
    )

    # Dimension bars (right column)
    bar_rows: list[str] = []
    start_y = 62
    row_step = 24
    label_x = 190
    bar_x = 296
    bar_w = 196
    val_x = 540

    for idx, dim in enumerate(report["dimensions"]):
        y = start_y + idx * row_step
        d_score = int(dim["score"])
        d_max = max(1, int(dim["max"]))
        ratio = max(0.0, min(1.0, d_score / d_max))
        fill_w = max(0.0, round(bar_w * ratio, 1))
        if ratio >= 0.85:
            bar_col = "#10b981" if is_dark else "#1a7f37"
        elif ratio >= 0.65:
            bar_col = "#38bdf8" if is_dark else "#0969da"
        elif ratio >= 0.45:
            bar_col = "#f59e0b" if is_dark else "#bf8700"
        else:
            bar_col = "#f85149" if is_dark else "#cf222e"

        short_lbl = _esc(str(dim.get("short_label") or dim["label"]))
        val_txt = f"{d_score}/{d_max}"
        fill_rect = (
            f'<rect x="{bar_x}" y="{y - 8}" width="{fill_w}" height="8" rx="4" fill="{bar_col}"/>'
            if fill_w > 0
            else ""
        )
        bar_rows.append(
            f'  <text x="{label_x}" y="{y}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{fg}">{short_lbl}</text>\n'
            f'  <rect x="{bar_x}" y="{y - 8}" width="{bar_w}" height="8" rx="4" fill="{track}"/>\n'
            f"  {fill_rect}\n"
            f'  <text x="{val_x}" y="{y}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{muted}">{val_txt}</text>'
        )

    aria = f"{repo_title} README Health Score: {score}/100 (Grade {grade})"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{_esc_attr(aria)}">\n'
        f"  <title>{_esc(aria)}</title>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.5"/>\n'
        f'  <rect x="14" y="14" width="144" height="{h - 28}" rx="10" fill="{panel_bg}" stroke="{divider}" stroke-width="1"/>\n'
        f'  <text x="190" y="31" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="{fg}">{_esc(repo_title)}</text>\n'
        f'  <text x="540" y="31" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{muted}">README SCORE</text>\n'
        f'  <line x1="190" y1="42" x2="540" y2="42" stroke="{divider}" stroke-width="1"/>\n'
        f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{track}" stroke-width="10"/>\n'
        f"{arc_xml}"
        f'  <text x="{cx}" y="{cy + 6}" text-anchor="middle" font-family="{FONT_SANS}" font-size="30" font-weight="800" fill="{fg}">{score}</text>\n'
        f'  <text x="{cx}" y="{cy + 22}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{muted}">/ 100</text>\n'
        f'  <rect x="{cx - 38}" y="176" width="76" height="22" rx="11" fill="{grade_col}" fill-opacity="0.18" stroke="{grade_col}" stroke-opacity="0.55" stroke-width="1"/>\n'
        f'  <text x="{cx}" y="191" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="{grade_col}">Grade {_esc(grade)}</text>\n'
        f"{chr(10).join(bar_rows)}\n"
        f'  <text x="540" y="214" text-anchor="end" font-family="{FONT_SANS}" font-size="10" fill="{muted}">Scored by readme-craft</text>\n'
        "</svg>\n"
    )


def format_text_report(report: dict[str, Any], *, use_color: bool = False, unicode_bars: bool = True) -> str:
    def _c(code: str, txt: str) -> str:
        return f"\x1b[{code}m{txt}\x1b[0m" if use_color else txt

    score = int(report["score"])
    grade = str(report["grade"])
    grade_ansi = "1;32" if score >= 85 else ("1;36" if score >= 70 else ("1;33" if score >= 55 else "1;31"))
    full_ch = "█" if unicode_bars else "#"
    empty_ch = "░" if unicode_bars else "-"

    lines: list[str] = []
    mode_tag = " [remote]" if report.get("remote") else ""
    lines.append(_c("1", f"readme-craft score · {report['repo']}{mode_tag}"))
    score_line = f"  Total Score: {_c(grade_ansi, f'{score}/100 ({grade})')}"
    if report.get("cap_reason"):
        score_line += f"  [{_c('1;31', report['cap_reason'])}]"
    lines.append(score_line)
    lines.append("")

    for dim in report["dimensions"]:
        d_score = int(dim["score"])
        d_max = max(1, int(dim["max"]))
        filled = int(round(10 * d_score / d_max))
        bar = full_ch * filled + empty_ch * (10 - filled)
        pct = int(round(100 * d_score / d_max))
        bar_col = "32" if pct >= 85 else ("36" if pct >= 65 else ("33" if pct >= 45 else "31"))
        lines.append(f"  {dim['label']:<30} {_c(bar_col, bar)}  {d_score:>2}/{d_max:<2} ({pct:>3}%)")

    recs = report.get("recommendations") or []
    lines.append("")
    if recs:
        lines.append(_c("1", f"Top Fixes (showing {min(5, len(recs))} of {len(recs)}):"))
        for idx, rec in enumerate(recs[:5], start=1):
            tag = _c("32", "[auto-fix]") if rec.get("auto_fixable") else "[manual]"
            lines.append(f"  {idx}. (+{rec['gain']} pts) {tag} {rec['summary']}")
            lines.append(f"     -> {rec['command']}")
    else:
        lines.append(_c("32", "No fixes needed — README passes every scoring check!"))

    ls = report["lint_summary"]
    lines.append("")
    lines.append(
        f"  Checked {len(ls['files_checked'])} README(s), {ls['svgs_audited']} SVG(s) | "
        f"{ls['error_count']} error(s), {ls['warn_count']} warning(s)"
    )
    return "\n".join(lines)


def format_markdown_report(report: dict[str, Any]) -> str:
    score = int(report["score"])
    grade = str(report["grade"])
    lines: list[str] = [
        f"## README Health Audit — `{report['repo']}`",
        "",
        f"**Score:** **{score}/100** (Grade **{grade}**)"
        + (f" — _{report['cap_reason']}_" if report.get("cap_reason") else ""),
        "",
        "| Dimension | Score | Status |",
        "| :--- | :---: | :--- |",
    ]
    for dim in report["dimensions"]:
        d_score = int(dim["score"])
        d_max = max(1, int(dim["max"]))
        ratio = d_score / d_max
        status = "Pass" if ratio >= 0.85 else ("Fair" if ratio >= 0.65 else "Needs Work")
        lines.append(f"| {dim['label']} | **{d_score} / {d_max}** | {status} |")

    recs = report.get("recommendations") or []
    lines.append("")
    if recs:
        lines.append("### Top Recommended Fixes")
        lines.append("")
        for rec in recs[:5]:
            badge = "`auto-fix`" if rec.get("auto_fixable") else "`manual`"
            lines.append(f"- **+{rec['gain']} pts** {badge} — {rec['summary']}  \n  `{rec['command']}`")
    else:
        lines.append("All README health checks passed.")

    lines.append("")
    lines.append(
        "<sub>Generated by <a href=\"https://github.com/YOIMIYA66/readme-craft\">readme-craft</a></sub>"
    )
    return "\n".join(lines)


def compare_reports(report_a: dict[str, Any], report_b: dict[str, Any]) -> dict[str, Any]:
    """Compare two score reports head-to-head across overall score and all 6 dimensions."""
    score_a = int(report_a["score"])
    score_b = int(report_b["score"])
    delta = score_a - score_b
    leader = "a" if delta > 0 else ("b" if delta < 0 else "tie")

    dims_a = report_a.get("dimensions") or []
    dims_b = report_b.get("dimensions") or []
    map_b = {str(d.get("id") or d.get("label") or ""): d for d in dims_b if isinstance(d, dict)}
    seen: set[str] = set()
    rows: list[dict[str, Any]] = []

    def _push_row(dim_a: dict[str, Any] | None, dim_b: dict[str, Any] | None) -> None:
        dim_id = str((dim_a or {}).get("id") or (dim_b or {}).get("id") or "")
        label = str((dim_a or {}).get("label") or (dim_b or {}).get("label") or "")
        a_score = int(dim_a["score"]) if dim_a else 0
        a_max = max(1, int(dim_a["max"])) if dim_a else 1
        b_score = int(dim_b["score"]) if dim_b else 0
        b_max = max(1, int(dim_b["max"])) if dim_b else 1
        ratio_a = a_score / a_max
        ratio_b = b_score / b_max
        row_winner = "tie"
        if abs(ratio_a - ratio_b) > 1e-9:
            row_winner = "a" if ratio_a > ratio_b else "b"
        rows.append(
            {
                "id": dim_id,
                "label": label,
                "aScore": a_score,
                "aMax": a_max,
                "bScore": b_score,
                "bMax": b_max,
                "delta": a_score - b_score,
                "winner": row_winner,
            }
        )

    for dim in dims_a:
        if not isinstance(dim, dict):
            continue
        key = str(dim.get("id") or dim.get("label") or "")
        if key in seen:
            continue
        seen.add(key)
        _push_row(dim, map_b.get(key))
    for dim in dims_b:
        if not isinstance(dim, dict):
            continue
        key = str(dim.get("id") or dim.get("label") or "")
        if key in seen:
            continue
        seen.add(key)
        _push_row(None, dim)

    return {
        "a": report_a,
        "b": report_b,
        "scoreA": score_a,
        "scoreB": score_b,
        "delta": delta,
        "leader": leader,
        "rows": rows,
    }


def _compare_delta_text(delta: int) -> str:
    return f"+{delta}" if delta > 0 else str(delta)


def _compare_leader_label(cmp: dict[str, Any]) -> str:
    report_a = cmp["a"]
    report_b = cmp["b"]
    repo_a = str(report_a.get("repo") or report_a.get("name") or "A")
    repo_b = str(report_b.get("repo") or report_b.get("name") or "B")
    leader = str(cmp.get("leader") or "tie")
    if leader == "a":
        return repo_a
    if leader == "b":
        return repo_b
    return "Tie"


def format_compare_text(
    cmp: dict[str, Any],
    *,
    use_color: bool = True,
    unicode_bars: bool = True,
) -> str:
    def _c(code: str, txt: str) -> str:
        return f"\x1b[{code}m{txt}\x1b[0m" if use_color else txt

    def _score_ansi(score: int) -> str:
        return "1;32" if score >= 85 else ("1;36" if score >= 70 else ("1;33" if score >= 55 else "1;31"))

    report_a = cmp["a"]
    report_b = cmp["b"]
    repo_a = str(report_a.get("repo") or report_a.get("name") or "A")
    repo_b = str(report_b.get("repo") or report_b.get("name") or "B")
    score_a = int(cmp["scoreA"])
    score_b = int(cmp["scoreB"])
    grade_a = str(report_a.get("grade") or grade_for_score(score_a))
    grade_b = str(report_b.get("grade") or grade_for_score(score_b))
    delta = int(cmp["delta"])
    winner_label = _compare_leader_label(cmp)
    delta_col = "32" if delta > 0 else ("31" if delta < 0 else "36")
    full_ch = "█" if unicode_bars else "#"
    empty_ch = "░" if unicode_bars else "-"

    lines: list[str] = [
        _c("1", "readme-craft compare · Head-to-Head"),
        f"  A: {repo_a}  {_c(_score_ansi(score_a), f'{score_a}/100 ({grade_a})')}",
        f"  B: {repo_b}  {_c(_score_ansi(score_b), f'{score_b}/100 ({grade_b})')}",
        f"  Delta (A - B): {_c(delta_col, _compare_delta_text(delta))}  ·  Winner: {_c('1', winner_label)}",
        "",
    ]
    for row in cmp.get("rows") or []:
        a_score = int(row["aScore"])
        a_max = max(1, int(row["aMax"]))
        b_score = int(row["bScore"])
        b_max = max(1, int(row["bMax"]))
        a_filled = int(round(10 * a_score / a_max))
        b_filled = int(round(10 * b_score / b_max))
        a_bar = full_ch * a_filled + empty_ch * (10 - a_filled)
        b_bar = full_ch * b_filled + empty_ch * (10 - b_filled)
        win = "A" if row.get("winner") == "a" else ("B" if row.get("winner") == "b" else "Tie")
        lines.append(
            f"  {str(row['label']):<30} A {a_score:>2}/{a_max:<2} {a_bar}  B {b_score:>2}/{b_max:<2} {b_bar}  {win}"
        )
    return "\n".join(lines)


def format_compare_markdown(cmp: dict[str, Any]) -> str:
    report_a = cmp["a"]
    report_b = cmp["b"]
    repo_a = str(report_a.get("repo") or report_a.get("name") or "A")
    repo_b = str(report_b.get("repo") or report_b.get("name") or "B")
    score_a = int(cmp["scoreA"])
    score_b = int(cmp["scoreB"])
    grade_a = str(report_a.get("grade") or grade_for_score(score_a))
    grade_b = str(report_b.get("grade") or grade_for_score(score_b))
    delta = int(cmp["delta"])
    winner_label = _compare_leader_label(cmp)
    lines: list[str] = [
        f"## README Health Head-to-Head — `{repo_a}` vs `{repo_b}`",
        "",
        f"| | A · `{repo_a}` | B · `{repo_b}` |",
        "| :--- | :---: | :---: |",
        f"| **Score** | **{score_a}/100** (Grade **{grade_a}**) | **{score_b}/100** (Grade **{grade_b}**) |",
        f"| **Delta (A - B)** | **{_compare_delta_text(delta)}** | Winner: **{winner_label}** |",
        "",
        "### Dimension Breakdown",
        "",
        "| Dimension | A | B | Winner |",
        "| :--- | :---: | :---: | :--- |",
    ]
    for row in cmp.get("rows") or []:
        win = "A" if row.get("winner") == "a" else ("B" if row.get("winner") == "b" else "Tie")
        lines.append(
            f"| {row.get('label') or row.get('id')} | {int(row['aScore'])}/{int(row['aMax'])} | "
            f"{int(row['bScore'])}/{int(row['bMax'])} | {win} |"
        )
    lines.extend(
        [
            "",
            "<sub>Generated by <a href=\"https://github.com/YOIMIYA66/readme-craft\">readme-craft</a></sub>",
        ]
    )
    return "\n".join(lines)


def _supports_unicode_stdout() -> bool:
    enc = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        "█░·".encode(enc)
        return True
    except (UnicodeEncodeError, LookupError):
        return False


def write_score_svgs(
    report: dict[str, Any],
    svg_out: Path,
    *,
    theme: str = "both",
) -> list[Path]:
    written: list[Path] = []
    if theme == "both":
        stem = svg_out.as_posix().removesuffix(".svg")
        for t in ("dark", "light"):
            dest = Path(f"{stem}-{t}.svg")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(render_score_card_svg(report, theme=t), encoding="utf-8", newline="\n")
            written.append(dest)
    else:
        dest = svg_out if svg_out.suffix.lower() == ".svg" else Path(f"{svg_out.as_posix()}.svg")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render_score_card_svg(report, theme=theme), encoding="utf-8", newline="\n")
        written.append(dest)
    return written


def write_score_badge(report: dict[str, Any], badge_out: Path) -> Path:
    svg = make_badges.render_badge_svg(
        label="README Score",
        message=f"{report['score']}/100 · {report['grade']}",
        color=str(report["grade_color"]),
        style="flat-square",
    )
    badge_out.parent.mkdir(parents=True, exist_ok=True)
    badge_out.write_text(svg, encoding="utf-8", newline="\n")
    return badge_out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score a local or remote GitHub repository's README on a 0-100 scale across 6 dimensions."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="Local repository path (default '.') or remote GitHub slug/URL ('owner/repo' or 'https://github.com/owner/repo').",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "markdown"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument("--json", action="store_true", help="Alias for --format json.")
    parser.add_argument("--svg-out", type=Path, help="Output path/stem for self-hosted Score Card SVG(s).")
    parser.add_argument(
        "--theme",
        choices=("both", "dark", "light"),
        default="both",
        help="Theme(s) for --svg-out (default: both).",
    )
    parser.add_argument("--badge-out", type=Path, help="Output path for an offline flat-square README Score SVG badge.")
    parser.add_argument("--min-score", type=int, help="Fail with exit code 1 if score is below this threshold (0-100).")
    parser.add_argument("--ref", help="Optional branch/tag ref when scoring a remote GitHub repository.")
    parser.add_argument(
        "--compare",
        metavar="TARGET_B",
        help="Second local path or remote GitHub slug/URL to compare head-to-head against target.",
    )
    parser.add_argument(
        "--compare-ref",
        help="Optional branch/tag ref when --compare targets a remote GitHub repository.",
    )
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI color output in text mode.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out_fmt = "json" if args.json else args.format

    try:
        report = score_repository(args.target, ref=args.ref)
        report_b = score_repository(args.compare, ref=args.compare_ref) if args.compare else None
    except (FileNotFoundError, ValueError, RuntimeError, urllib.error.URLError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    exported_svgs: list[str] = []
    if args.svg_out:
        written = write_score_svgs(report, args.svg_out, theme=args.theme)
        exported_svgs = [p.as_posix() for p in written]

    exported_badge: str | None = None
    if args.badge_out:
        badge_p = write_score_badge(report, args.badge_out)
        exported_badge = badge_p.as_posix()

    if report_b is not None:
        cmp = compare_reports(report, report_b)
        if out_fmt == "json":
            payload = {"mode": "compare", **cmp}
            if exported_svgs:
                payload["svg_outputs"] = exported_svgs
            if exported_badge:
                payload["badge_output"] = exported_badge
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        elif out_fmt == "markdown":
            print(format_compare_markdown(cmp))
        else:
            use_color = (not args.no_color) and (not os.environ.get("NO_COLOR")) and sys.stdout.isatty()
            print(format_compare_text(cmp, use_color=use_color, unicode_bars=_supports_unicode_stdout()))
            if exported_svgs:
                print(f"  Saved Score Card SVG(s): {', '.join(exported_svgs)}")
            if exported_badge:
                print(f"  Saved Score Badge SVG:   {exported_badge}")
    elif out_fmt == "json":
        payload = dict(report)
        if exported_svgs:
            payload["svg_outputs"] = exported_svgs
        if exported_badge:
            payload["badge_output"] = exported_badge
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    elif out_fmt == "markdown":
        print(format_markdown_report(report))
    else:
        use_color = (not args.no_color) and (not os.environ.get("NO_COLOR")) and sys.stdout.isatty()
        print(format_text_report(report, use_color=use_color, unicode_bars=_supports_unicode_stdout()))
        if exported_svgs:
            print(f"  Saved Score Card SVG(s): {', '.join(exported_svgs)}")
        if exported_badge:
            print(f"  Saved Score Badge SVG:   {exported_badge}")

    if args.min_score is not None and int(report["score"]) < args.min_score:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
