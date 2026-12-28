#!/usr/bin/env python3
"""Zero-dependency self-hosted Maintainers & Contributors SVG wall generator.

Builds Camo-safe, zero-external-request SVG walls with circular clipped base64
avatars (bypassing GitHub's CSP block on external `<image>` URLs inside SVGs):
- Reads contributors from GitHub (`gh api` or REST API) or an offline JSON file
- Filters `[bot]` accounts automatically
- Reuses already-embedded `data-login` avatars from an existing SVG to avoid redundant downloads
- Supports `grid` (contributors wall) and `maintainers` (featured cards with roles)
- Supports `universal` (single SVG readable on both Light & Dark GitHub) or `both` (`-light.svg` + `-dark.svg`)
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Any

FONT_FAMILY = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
EXISTING_AVATAR_RE = re.compile(
    r'<g\b[^>]*data-login="([^"]+)"[^>]*>.*?<image\b[^>]*href="(data:[^"]+)"',
    re.DOTALL,
)
AVATAR_BG_PALETTE = (
    "#0ea5e9",
    "#2563eb",
    "#10b981",
    "#8b5cf6",
    "#d97706",
    "#e11d48",
    "#0d9488",
    "#4f46e5",
)


def make_placeholder_avatar_uri(login: str, size: int = 72) -> str:
    """Create a deterministic circular initials SVG data URI for offline/fallback mode."""
    digest = hashlib.sha256(login.encode("utf-8")).digest()
    bg = AVATAR_BG_PALETTE[digest[0] % len(AVATAR_BG_PALETTE)]
    cleaned = re.sub(r"[^a-zA-Z0-9]", "", login) or "GH"
    initials = saxutils.escape(cleaned[:2].upper())
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
        f'<rect width="{size}" height="{size}" fill="{bg}"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        f'font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="{int(size * 0.4)}" '
        f'font-weight="700" fill="#ffffff">{initials}</text></svg>'
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def load_cached_avatars(svg_path: Path) -> dict[str, str]:
    if not svg_path.is_file():
        return {}
    content = svg_path.read_text(encoding="utf-8", errors="ignore")
    return {m.group(1): m.group(2) for m in EXISTING_AVATAR_RE.finditer(content)}


def load_local_image_data_uri(image_path: Path) -> str:
    ext = image_path.suffix.lower()
    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }.get(ext, "application/octet-stream")
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def fetch_avatar_data_uri(login: str, *, avatar_url: str | None = None, size: int = 72, timeout: float = 15.0) -> str:
    url = avatar_url or f"https://avatars.githubusercontent.com/{urllib.parse.quote(login)}?s={size}"
    if "avatars.githubusercontent.com" in url and "s=" not in url:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}s={size}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "readme-craft/1.0 (+https://github.com/YOIMIYA66/readme-craft)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        content_type = (resp.headers.get("Content-Type") or "image/jpeg").split(";", 1)[0].strip()
        raw = resp.read()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{content_type};base64,{b64}"


def fetch_github_contributors(
    repo: str,
    *,
    limit: int = 60,
    exclude_bots: bool = True,
    exclude: set[str] | None = None,
) -> list[dict[str, Any]]:
    excluded = {u.lower() for u in (exclude or set())}
    raw_items: list[dict[str, Any]] = []

    if shutil.which("gh"):
        proc = subprocess.run(
            ["gh", "api", f"repos/{repo}/contributors?per_page={min(limit, 100)}"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            parsed = json.loads(proc.stdout)
            if isinstance(parsed, list):
                raw_items = parsed

    if not raw_items:
        url = f"https://api.github.com/repos/{repo}/contributors?per_page={min(limit, 100)}"
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "readme-craft/1.0",
        }
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20.0) as resp:
            parsed = json.loads(resp.read().decode("utf-8"))
            if isinstance(parsed, list):
                raw_items = parsed

    result: list[dict[str, Any]] = []
    for item in raw_items:
        login = str(item.get("login") or "").strip()
        if not login:
            continue
        if exclude_bots and (item.get("type") == "Bot" or login.lower().endswith("[bot]")):
            continue
        if login.lower() in excluded:
            continue
        result.append(
            {
                "login": login,
                "avatar_url": item.get("avatar_url"),
                "contributions": item.get("contributions"),
            }
        )
        if len(result) >= limit:
            break
    return result


def _truncate(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[: max_chars - 1] + "…"


def _theme_colors(theme: str) -> dict[str, str]:
    if theme == "light":
        return {"primary": "#1f2328", "secondary": "#59636e", "ring": "#d0d7de"}
    if theme == "dark":
        return {"primary": "#f0f6fc", "secondary": "#8b949e", "ring": "#30363d"}
    # Universal neutral tones legible on both GitHub Light (#ffffff) and Dark (#0d1117).
    return {"primary": "#6e7781", "secondary": "#7d8590", "ring": "#8b949e"}


def render_contributors_svg(
    entries: list[dict[str, Any]],
    *,
    mode: str = "grid",
    columns: int = 10,
    theme: str = "universal",
    title: str = "Contributors",
    show_names: bool = True,
) -> str:
    if mode not in ("grid", "maintainers"):
        raise ValueError("mode must be 'grid' or 'maintainers'")
    if not entries:
        raise ValueError("At least one entry is required to render an SVG wall")

    colors = _theme_colors(theme)
    safe_title = saxutils.escape(title, {'"': "&quot;"})

    if mode == "maintainers":
        cols = min(max(1, columns), len(entries))
        cell_w = 210
        avatar_d = 84
        radius = avatar_d // 2
        cell_h = 138
        pad_top = 8
        rows = (len(entries) + cols - 1) // cols
        width = cols * cell_w
        height = rows * cell_h + pad_top

        groups: list[str] = []
        for idx, item in enumerate(entries):
            row, col = divmod(idx, cols)
            row_count = min(cols, len(entries) - row * cols)
            row_offset = int((width - row_count * cell_w) / 2)
            x = row_offset + col * cell_w
            y = pad_top + row * cell_h
            login = str(item["login"])
            handle = saxutils.escape(f"@{_truncate(login, 20)}")
            role = saxutils.escape(_truncate(str(item.get("role") or "maintainer"), 28))
            cx = cell_w // 2
            img_x = cx - radius
            cp_id = f"cp-m-{re.sub(r'[^a-zA-Z0-9_-]', '_', login)}-{idx}"
            href = saxutils.escape(str(item["data_uri"]), {'"': "&quot;"})
            groups.append(
                f'  <g transform="translate({x}, {y})" data-login="{saxutils.escape(login, {chr(34): "&quot;"})}">\n'
                f'    <defs><clipPath id="{cp_id}"><circle cx="{cx}" cy="{radius}" r="{radius}"/></clipPath></defs>\n'
                f'    <image x="{img_x}" y="0" width="{avatar_d}" height="{avatar_d}" href="{href}" '
                f'clip-path="url(#{cp_id})" preserveAspectRatio="xMidYMid slice"/>\n'
                f'    <circle cx="{cx}" cy="{radius}" r="{radius}" fill="none" stroke="{colors["ring"]}" stroke-opacity="0.45" stroke-width="1.5"/>\n'
                f'    <text x="{cx}" y="{avatar_d + 20}" text-anchor="middle" font-family="{FONT_FAMILY}" '
                f'font-size="13" font-weight="600" fill="{colors["primary"]}">{handle}</text>\n'
                f'    <text x="{cx}" y="{avatar_d + 37}" text-anchor="middle" font-family="{FONT_FAMILY}" '
                f'font-size="11.5" fill="{colors["secondary"]}">{role}</text>\n'
                f"  </g>"
            )
    else:
        cols = max(1, min(columns, len(entries)))
        cell_w = 90
        avatar_d = 56
        radius = avatar_d // 2
        cell_h = 84 if show_names else 68
        pad_top = 6
        rows = (len(entries) + cols - 1) // cols
        width = cols * cell_w
        height = rows * cell_h + pad_top

        groups = []
        for idx, item in enumerate(entries):
            row, col = divmod(idx, cols)
            x = col * cell_w
            y = pad_top + row * cell_h
            login = str(item["login"])
            label = saxutils.escape(_truncate(login, 12))
            cx = cell_w // 2
            img_x = cx - radius
            cp_id = f"cp-c-{re.sub(r'[^a-zA-Z0-9_-]', '_', login)}-{idx}"
            href = saxutils.escape(str(item["data_uri"]), {'"': "&quot;"})
            name_el = (
                f'\n    <text x="{cx}" y="{avatar_d + 16}" text-anchor="middle" font-family="{FONT_FAMILY}" '
                f'font-size="10.5" fill="{colors["secondary"]}">{label}</text>'
                if show_names
                else ""
            )
            groups.append(
                f'  <g transform="translate({x}, {y})" data-login="{saxutils.escape(login, {chr(34): "&quot;"})}">\n'
                f'    <defs><clipPath id="{cp_id}"><circle cx="{cx}" cy="{radius}" r="{radius}"/></clipPath></defs>\n'
                f'    <image x="{img_x}" y="0" width="{avatar_d}" height="{avatar_d}" href="{href}" '
                f'clip-path="url(#{cp_id})" preserveAspectRatio="xMidYMid slice"/>\n'
                f'    <circle cx="{cx}" cy="{radius}" r="{radius}" fill="none" stroke="{colors["ring"]}" stroke-opacity="0.35" stroke-width="1"/>'
                f"{name_el}\n"
                f"  </g>"
            )

    body = "\n".join(groups)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{safe_title}">\n'
        f"  <title>{saxutils.escape(title)}</title>\n"
        f"{body}\n"
        "</svg>\n"
    )


def resolve_avatars(
    raw_entries: list[dict[str, Any]],
    *,
    base_dir: Path,
    cached: dict[str, str],
    avatar_size: int,
    offline_placeholder: bool = False,
    allow_fallback: bool = True,
) -> list[dict[str, Any]]:
    resolved: list[dict[str, Any]] = []
    for item in raw_entries:
        login = str(item["login"]).strip()
        if not login:
            continue
        data_uri: str | None = None
        if item.get("data_uri"):
            data_uri = str(item["data_uri"])
        elif item.get("avatar_path"):
            data_uri = load_local_image_data_uri((base_dir / str(item["avatar_path"])).resolve())
        elif login in cached:
            data_uri = cached[login]
        elif offline_placeholder:
            data_uri = make_placeholder_avatar_uri(login, size=avatar_size)
        else:
            try:
                data_uri = fetch_avatar_data_uri(login, avatar_url=item.get("avatar_url"), size=avatar_size)
            except (urllib.error.URLError, TimeoutError, OSError):
                if not allow_fallback:
                    raise
                data_uri = make_placeholder_avatar_uri(login, size=avatar_size)
        resolved.append({**item, "login": login, "data_uri": data_uri})
    return resolved


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate self-hosted, Camo-safe Maintainers & Contributors SVG walls."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", help="GitHub repository in 'owner/name' form.")
    src.add_argument("--input", type=Path, help="Offline JSON file listing users ({login, role?, avatar_url?, avatar_path?}).")
    parser.add_argument("--mode", choices=("grid", "maintainers"), default="grid", help="Layout mode.")
    parser.add_argument("--columns", type=int, default=None, help="Avatars per row (default 10 for grid, 3 for maintainers).")
    parser.add_argument("--limit", type=int, default=60, help="Max contributors to fetch from GitHub.")
    parser.add_argument("--include-bots", action="store_true", help="Do not filter [bot] accounts.")
    parser.add_argument("--exclude", default="", help="Comma-separated logins to exclude.")
    parser.add_argument("--theme", choices=("universal", "light", "dark", "both"), default="universal", help="Caption color theme.")
    parser.add_argument("--title", default="Project Contributors", help="Accessible SVG title / aria-label.")
    parser.add_argument("--no-names", action="store_true", help="Hide usernames below avatars in grid mode.")
    parser.add_argument("--refresh", action="store_true", help="Ignore cached data-URIs in existing output SVG.")
    parser.add_argument("--offline-placeholder", action="store_true", help="Generate deterministic monogram avatars without network.")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/contributors.svg"), help="Output SVG path (or stem when --theme both).")
    parser.add_argument("--dry-run", action="store_true", help="Build without writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    columns = args.columns if args.columns is not None else (3 if args.mode == "maintainers" else 10)
    avatar_size = 96 if args.mode == "maintainers" else 70

    if args.input:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        entries = raw.get("entries", raw) if isinstance(raw, dict) else raw
        base_dir = args.input.parent
    else:
        excludes = {x.strip() for x in args.exclude.split(",") if x.strip()}
        entries = fetch_github_contributors(
            args.repo,
            limit=args.limit,
            exclude_bots=not args.include_bots,
            exclude=excludes,
        )
        base_dir = Path.cwd()

    cache_source = Path(f"{args.out.as_posix().removesuffix('.svg')}-light.svg") if args.theme == "both" else args.out
    cached = {} if args.refresh else load_cached_avatars(cache_source)
    resolved = resolve_avatars(
        entries,
        base_dir=base_dir,
        cached=cached,
        avatar_size=avatar_size,
        offline_placeholder=args.offline_placeholder,
    )

    if args.theme == "both":
        stem = args.out.as_posix().removesuffix(".svg")
        light_p = Path(f"{stem}-light.svg")
        dark_p = Path(f"{stem}-dark.svg")
        light_svg = render_contributors_svg(
            resolved, mode=args.mode, columns=columns, theme="light", title=args.title, show_names=not args.no_names
        )
        dark_svg = render_contributors_svg(
            resolved, mode=args.mode, columns=columns, theme="dark", title=args.title, show_names=not args.no_names
        )
        if not args.dry_run:
            light_p.parent.mkdir(parents=True, exist_ok=True)
            light_p.write_text(light_svg, encoding="utf-8", newline="\n")
            dark_p.write_text(dark_svg, encoding="utf-8", newline="\n")
        esc_title = saxutils.escape(args.title, {'"': "&quot;"})
        print(
            "<picture>\n"
            f'  <source media="(prefers-color-scheme: dark)" srcset="{dark_p.as_posix()}" />\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="{light_p.as_posix()}" />\n'
            f'  <img src="{light_p.as_posix()}" alt="{esc_title}" width="100%" />\n'
            "</picture>"
        )
    else:
        svg = render_contributors_svg(
            resolved, mode=args.mode, columns=columns, theme=args.theme, title=args.title, show_names=not args.no_names
        )
        if not args.dry_run:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(svg, encoding="utf-8", newline="\n")
        width_hint = 660 if args.mode == "maintainers" else 900
        esc_title = saxutils.escape(args.title, {'"': "&quot;"})
        print(f'<img src="{args.out.as_posix()}" width="{width_hint}" alt="{esc_title}" />')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
