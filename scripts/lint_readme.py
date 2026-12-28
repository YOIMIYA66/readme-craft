#!/usr/bin/env python3
"""Zero-dependency GitHub README quality, Camo-safety, badge-timeout & sanitization linter.

Checks:
  L1 (Local integrity & visual hygiene):
    - Every local Markdown/HTML asset & relative file reference exists
    - Internal #anchor links match real headings (English + CJK GitHub slug rules)
    - Every <picture> pairs prefers-color-scheme: dark with a fallback <img>
    - Flags static img.shields.io/badge/... URLs (prevents Camo timeout regressions)
    - Flags oversized GIFs (> 5 MB) and SVGs (> 1 MB)
    - Audits referenced SVGs for GitHub CSP blockers (<script>, external http <image>)
    - Pre-publish sanitization: flags local user paths and leaked secret token prefixes
  L2 (Bilingual parity):
    - Cross-links between README.md and README.zh-CN.md (or README_zh.md / README_EN.md)
    - Warns if major heading counts (## ) diverge significantly
  L3 (Optional --check-links):
    - Paced concurrent external URL reachability probe (HEAD -> GET fallback + retries)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

HTML_ATTR_RE = re.compile(r"""\b(src|srcset|href)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
MD_LINK_RE = re.compile(r"""!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s\)]+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""")
EXTERNAL_SCHEME_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)
FENCED_CODE_RE = re.compile(r"(^|\n)(`{3,}|~{3,})[^\n]*\n.*?\n\2[ \t]*(?=\n|$)", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$", re.MULTILINE)
PICTURE_RE = re.compile(r"<picture\b[^>]*>(.*?)</picture>", re.IGNORECASE | re.DOTALL)
STATIC_SHIELDS_RE = re.compile(r"https?://img\.shields\.io/(?:badge|static)/[^\s\"')>]+", re.IGNORECASE)
HTTPS_URL_RE = re.compile(r"https://[^\s\"')<>`]+")

SVG_SCRIPT_RE = re.compile(r"<script\b", re.IGNORECASE)
SVG_EVENT_HANDLER_RE = re.compile(r"""\bon[a-z]+\s*=\s*["']""", re.IGNORECASE)
SVG_EXT_IMG_RE = re.compile(r'<(?:image|use)\b[^>]*\b(?:xlink:)?href\s*=\s*["\']https?://', re.IGNORECASE)
SVG_EXT_IMPORT_RE = re.compile(r'@import\s+url\(\s*["\']?https?://', re.IGNORECASE)
SVG_FOREIGN_OBJ_RE = re.compile(r"<foreignObject\b", re.IGNORECASE)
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
USER_AGENT = "Mozilla/5.0 (compatible; ReadmeCraftLinter/1.0)"


@dataclass
class Finding:
    level: str  # "error" | "warn"
    code: str
    file: str
    message: str


def strip_fenced_code(text: str) -> str:
    return FENCED_CODE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def strip_inline_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", text)


def github_anchor_slug(heading: str) -> str:
    # Strip inline HTML tags & markdown link syntax `[text](url)` -> `text`
    clean = re.sub(r"<[^>]+>", "", heading)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    clean = clean.replace("`", "").strip().lower()
    # Keep word chars (including Unicode CJK), spaces, and hyphens
    out_chars: list[str] = []
    for ch in clean:
        if ch.isalnum() or ch in (" ", "-", "_"):
            out_chars.append(ch)
    slug = "".join(out_chars).strip().replace(" ", "-")
    return slug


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
    # Also honor explicit HTML id="..." or name="..." anchors
    for m in re.finditer(r'\b(?:id|name)\s*=\s*["\']([^"\']+)["\']', stripped, re.IGNORECASE):
        anchors.add(m.group(1).strip().lower())
    return anchors


def extract_refs(md_text: str) -> tuple[list[str], list[str]]:
    """Return (local_targets, anchor_only_targets) from prose outside code fences."""
    prose = strip_inline_code(strip_fenced_code(md_text))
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


def audit_single_readme(
    readme_path: Path,
    repo_root: Path,
    *,
    max_gif_mb: float = 5.0,
    max_svg_kb: float = 1024.0,
    allow_static_shields: bool = False,
) -> tuple[list[Finding], set[Path], set[str]]:
    findings: list[Finding] = []
    referenced_svgs: set[Path] = set()
    external_urls: set[str] = set()

    rel_name = readme_path.relative_to(repo_root).as_posix()
    text = readme_path.read_text(encoding="utf-8")
    prose = strip_fenced_code(text)
    anchors_in_file = collect_anchors(text)

    # 1. Local file references & internal anchors
    local_targets, anchor_targets = extract_refs(text)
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
            if suffix == ".gif" and size_bytes > max_gif_mb * 1024 * 1024:
                findings.append(
                    Finding(
                        "warn",
                        "media/gif-oversized",
                        rel_name,
                        f"{file_part} is {size_bytes / (1024 * 1024):.2f} MB (> {max_gif_mb:.1f} MB); "
                        "compress via VHS/ffmpeg or use GitHub native MP4.",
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

    # 2. <picture> dual-theme check
    for idx, pm in enumerate(PICTURE_RE.finditer(prose), start=1):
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

    # 3. Static img.shields.io timeout regression check
    if not allow_static_shields:
        for line_no, line in enumerate(prose.splitlines(), start=1):
            if "readme-craft:allow-shields" in line:
                continue
            for sm in STATIC_SHIELDS_RE.finditer(strip_inline_code(line)):
                findings.append(
                    Finding(
                        "warn",
                        "badge/static-shields",
                        rel_name,
                        f"Line {line_no}: static shields.io badge ({sm.group(0)[:60]}...) risks GitHub Camo timeouts; "
                        "self-host via scripts/make_badges.py.",
                    )
                )

    # 4. Pre-publish sanitization (scan full file including code blocks, but skip explicit placeholder examples)
    for line_no, line in enumerate(text.splitlines(), start=1):
        if "readme-craft:allow-path" in line:
            continue
        if LOCAL_PATH_RE.search(line):
            findings.append(
                Finding("error", "sanitize/local-path", rel_name, f"Line {line_no}: possible local machine user path detected.")
            )
        if SECRET_PREFIX_RE.search(line):
            findings.append(
                Finding("error", "sanitize/secret-prefix", rel_name, f"Line {line_no}: possible credential/API token prefix detected.")
            )

    # Collect external URLs for optional L3 link check
    for url in HTTPS_URL_RE.findall(prose):
        cleaned = url.rstrip(".,;:)]}")
        if "<" not in cleaned and ">" not in cleaned:
            external_urls.add(cleaned)

    return findings, referenced_svgs, external_urls


def audit_referenced_svgs(svgs: set[Path], repo_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for svg_p in sorted(svgs):
        rel = svg_p.relative_to(repo_root).as_posix()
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
        if LOCAL_PATH_RE.search(text):
            findings.append(Finding("error", "sanitize/svg-local-path", rel, "SVG contains a local user directory path."))
    return findings


def audit_bilingual_parity(readmes: list[Path], repo_root: Path) -> list[Finding]:
    if len(readmes) < 2:
        return []
    findings: list[Finding] = []
    h2_counts: dict[str, int] = {}
    texts: dict[str, str] = {}
    for p in readmes:
        rel = p.relative_to(repo_root).as_posix()
        txt = p.read_text(encoding="utf-8")
        texts[rel] = txt
        h2_counts[rel] = len(re.findall(r"^##\s+", strip_fenced_code(txt), re.MULTILINE))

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
    candidates = [
        p
        for p in sorted(repo_root.glob("README*.md"))
        if p.is_file()
    ]
    return candidates


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit GitHub READMEs for broken links, Camo/badge timeouts, dual-theme parity, and sanitization."
    )
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path("."), help="Repository root directory.")
    parser.add_argument("--files", nargs="*", type=Path, help="Explicit README files to lint instead of root README*.md.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors (non-zero exit).")
    parser.add_argument("--allow-static-shields", action="store_true", help="Disable static img.shields.io timeout warnings.")
    parser.add_argument("--max-gif-mb", type=float, default=5.0, help="Warn if referenced GIF exceeds this size (MB).")
    parser.add_argument("--max-svg-kb", type=float, default=1024.0, help="Warn if referenced SVG exceeds this size (KB).")
    parser.add_argument("--check-links", action="store_true", help="Also probe external HTTPS URLs online (L3).")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = args.repo_root.resolve()
    readmes = discover_readmes(repo_root, args.files)
    if not readmes:
        print(f"Error: No README*.md files found in {repo_root}", file=sys.stderr)
        return 2

    all_findings: list[Finding] = []
    all_svgs: set[Path] = set()
    all_urls: set[str] = set()

    for rm in readmes:
        f_list, svgs, urls = audit_single_readme(
            rm,
            repo_root,
            max_gif_mb=args.max_gif_mb,
            max_svg_kb=args.max_svg_kb,
            allow_static_shields=args.allow_static_shields,
        )
        all_findings.extend(f_list)
        all_svgs.update(svgs)
        all_urls.update(urls)

    all_findings.extend(audit_referenced_svgs(all_svgs, repo_root))
    all_findings.extend(audit_bilingual_parity(readmes, repo_root))
    if args.check_links and all_urls:
        all_findings.extend(check_external_links(all_urls))

    errors = [f for f in all_findings if f.level == "error"]
    warns = [f for f in all_findings if f.level == "warn"]
    failed = bool(errors) or (args.strict and bool(warns))

    if args.json:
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
