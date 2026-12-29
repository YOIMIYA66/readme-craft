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

# Clean-room contribution type badges: (2-letter code, accent hex, human label).
# Pure SVG primitives — zero emoji font breakage across Linux/Windows/macOS.
CONTRIBUTION_TYPE_META: dict[str, tuple[str, str, str]] = {
    "code": ("CD", "#2563eb", "Code"),
    "doc": ("DC", "#0d9488", "Docs"),
    "design": ("DS", "#8b5cf6", "Design"),
    "bug": ("BG", "#e11d48", "Bug Reports"),
    "ideas": ("ID", "#d97706", "Ideas"),
    "translation": ("TR", "#0ea5e9", "Translation"),
    "infra": ("IN", "#4f46e5", "Infrastructure"),
    "review": ("RV", "#10b981", "Review"),
}

CONTRIBUTION_TYPE_ALIASES: dict[str, str] = {
    "docs": "doc",
    "documentation": "doc",
    "bugs": "bug",
    "idea": "ideas",
    "translations": "translation",
    "i18n": "translation",
    "infrastructure": "infra",
    "reviews": "review",
}


def normalize_contribution_types(item: dict[str, Any]) -> list[str]:
    """Extract normalized lowercase contribution types from readme-craft or .all-contributorsrc entries."""
    raw: list[Any] = []
    if isinstance(item.get("types"), list):
        raw.extend(item["types"])
    # .all-contributorsrc stores type strings under "contributions"; GitHub API stores commit count int.
    if isinstance(item.get("contributions"), list):
        raw.extend(item["contributions"])
    seen: set[str] = set()
    normalized: list[str] = []
    for entry in raw:
        key = str(entry).strip().lower()
        if not key:
            continue
        key = CONTRIBUTION_TYPE_ALIASES.get(key, key)
        if key not in seen:
            seen.add(key)
            normalized.append(key)
    return normalized


def load_contributors_json(path: Path) -> list[dict[str, Any]]:
    """Load contributors from a readme-craft JSON list/dict or an .all-contributorsrc file."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        if isinstance(raw.get("contributors"), list):
            items = raw["contributors"]
        elif isinstance(raw.get("entries"), list):
            items = raw["entries"]
        else:
            raise ValueError(f"Unrecognized contributors JSON object in {path} (expected 'entries' or 'contributors').")
    elif isinstance(raw, list):
        items = raw
    else:
        raise ValueError(f"Contributors JSON in {path} must be a list or object.")

    base_dir = path.parent
    result: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        login = str(item.get("login") or "").strip()
        if not login:
            continue
        types = normalize_contribution_types(item)
        entry: dict[str, Any] = {
            **item,
            "login": login,
            "types": types,
            "_base_dir": base_dir,
        }
        result.append(entry)
    return result


def merge_contributor_entries(
    primary: list[dict[str, Any]],
    extra: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Merge extra/non-code contributors into primary list, deduplicating case-insensitively and unioning types."""
    merged: list[dict[str, Any]] = []
    index_by_login: dict[str, int] = {}

    for item in primary:
        login = str(item.get("login") or "").strip()
        if not login:
            continue
        key = login.lower()
        types = normalize_contribution_types(item)
        if key in index_by_login:
            existing = merged[index_by_login[key]]
            for t in types:
                if t not in existing["types"]:
                    existing["types"].append(t)
            continue
        copy_item = {**item, "login": login, "types": list(types)}
        index_by_login[key] = len(merged)
        merged.append(copy_item)

    for item in extra:
        login = str(item.get("login") or "").strip()
        if not login:
            continue
        key = login.lower()
        types = normalize_contribution_types(item)
        if key in index_by_login:
            existing = merged[index_by_login[key]]
            for t in types:
                if t not in existing["types"]:
                    existing["types"].append(t)
            for field in ("role", "name", "avatar_url", "avatar_path", "data_uri", "profile", "_base_dir"):
                if not existing.get(field) and item.get(field):
                    existing[field] = item[field]
        else:
            copy_item = {**item, "login": login, "types": list(types)}
            index_by_login[key] = len(merged)
            merged.append(copy_item)

    return merged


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
                "types": ["code"],
            }
        )
        if len(result) >= limit:
            break
    return result


def _truncate(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[: max_chars - 1] + "…"


def _theme_colors(theme: str) -> dict[str, str]:
    if theme == "light":
        return {"primary": "#1f2328", "secondary": "#59636e", "ring": "#d0d7de", "pillBg": "#f6f8fa"}
    if theme == "dark":
        return {"primary": "#f0f6fc", "secondary": "#8b949e", "ring": "#30363d", "pillBg": "#161b22"}
    # Universal neutral tones legible on both GitHub Light (#ffffff) and Dark (#0d1117).
    return {"primary": "#6e7781", "secondary": "#7d8590", "ring": "#8b949e", "pillBg": "#6e7781"}


def _type_pill_info(type_key: str) -> tuple[str, str, str]:
    norm = CONTRIBUTION_TYPE_ALIASES.get(type_key.lower(), type_key.lower())
    if norm in CONTRIBUTION_TYPE_META:
        return CONTRIBUTION_TYPE_META[norm]
    cleaned = re.sub(r"[^a-zA-Z0-9]", "", norm).upper()
    code = (cleaned[:2] or "CT").ljust(2, "X")[:2]
    digest = hashlib.sha256(norm.encode("utf-8")).digest()
    color = AVATAR_BG_PALETTE[digest[0] % len(AVATAR_BG_PALETTE)]
    return code, color, norm.capitalize() or "Contributor"


def _render_type_pills_svg(
    types: list[str],
    *,
    cx: int,
    y: int,
    max_pills: int,
    compact: bool,
    theme: str,
    colors: dict[str, str],
) -> str:
    if not types:
        return ""
    shown = types[:max_pills]
    if compact:
        pill_w, pill_h, gap, font_sz, dot_r = 19, 13, 3, 7.5, 2.0
    else:
        pill_w, pill_h, gap, font_sz, dot_r = 28, 15, 4, 8.5, 2.5
    total_w = len(shown) * pill_w + (len(shown) - 1) * gap
    start_x = cx - total_w / 2.0
    fill_opacity = "0.14" if theme == "universal" else "0.18"
    nodes: list[str] = []
    for idx, t_key in enumerate(shown):
        code, accent, label = _type_pill_info(t_key)
        px = start_x + idx * (pill_w + gap)
        cy = y + pill_h / 2.0
        if compact:
            nodes.append(
                f'    <g aria-label="{saxutils.escape(label, {chr(34): "&quot;"})}">'
                f'<rect x="{px:.1f}" y="{y}" width="{pill_w}" height="{pill_h}" rx="6.5" '
                f'fill="{accent}" fill-opacity="{fill_opacity}" stroke="{accent}" stroke-opacity="0.7" stroke-width="0.9"/>'
                f'<text x="{px + pill_w / 2.0:.1f}" y="{cy + 2.7:.1f}" text-anchor="middle" '
                f'font-family="{FONT_FAMILY}" font-size="{font_sz}" font-weight="700" fill="{accent}">{saxutils.escape(code)}</text>'
                f"</g>"
            )
        else:
            nodes.append(
                f'    <g aria-label="{saxutils.escape(label, {chr(34): "&quot;"})}">'
                f'<rect x="{px:.1f}" y="{y}" width="{pill_w}" height="{pill_h}" rx="7.5" '
                f'fill="{accent}" fill-opacity="{fill_opacity}" stroke="{accent}" stroke-opacity="0.7" stroke-width="1"/>'
                f'<circle cx="{px + 6.0:.1f}" cy="{cy:.1f}" r="{dot_r}" fill="{accent}"/>'
                f'<text x="{px + 11.2:.1f}" y="{cy + 3.0:.1f}" font-family="{FONT_FAMILY}" '
                f'font-size="{font_sz}" font-weight="700" fill="{colors["primary"]}">{saxutils.escape(code)}</text>'
                f"</g>"
            )
    return "\n" + "\n".join(nodes)


def render_contributors_markdown(
    entries: list[dict[str, Any]],
    *,
    columns: int = 6,
    show_types: bool = False,
    mode: str = "grid",
) -> str:
    """Render a clean GFM HTML contributor table suitable for sync_readme.py marker blocks."""
    if not entries:
        raise ValueError("At least one entry is required to render a contributor table")
    cols = max(1, min(columns, len(entries)))
    avatar_px = 72 if mode == "maintainers" else 56
    rows_html: list[str] = ["<table>", "  <tbody>"]
    for start in range(0, len(entries), cols):
        chunk = entries[start : start + cols]
        rows_html.append("    <tr>")
        for item in chunk:
            login = str(item["login"]).strip()
            display = str(item.get("name") or login).strip()
            profile_url = str(item.get("profile") or f"https://github.com/{urllib.parse.quote(login)}")
            avatar_url = str(item.get("avatar_url") or f"https://avatars.githubusercontent.com/{urllib.parse.quote(login)}?s={avatar_px * 2}")
            esc_login = saxutils.escape(login, {'"': "&quot;"})
            esc_display = saxutils.escape(display)
            esc_profile = saxutils.escape(profile_url, {'"': "&quot;"})
            esc_avatar = saxutils.escape(avatar_url, {'"': "&quot;"})
            parts = [
                f'<a href="{esc_profile}"><img src="{esc_avatar}" width="{avatar_px}" height="{avatar_px}" alt="@{esc_login}" /><br /><sub><b>{esc_display}</b></sub></a>'
            ]
            role = str(item.get("role") or "").strip()
            if role:
                parts.append(f"<br /><sub>{saxutils.escape(role)}</sub>")
            if show_types:
                types = normalize_contribution_types(item)
                if types:
                    badges = " ".join(f"<code>{saxutils.escape(t)}</code>" for t in types)
                    parts.append(f"<br /><sub>{badges}</sub>")
            rows_html.append(f'      <td align="center" valign="top">{"".join(parts)}</td>')
        rows_html.append("    </tr>")
    rows_html.extend(["  </tbody>", "</table>"])
    return "\n".join(rows_html)


def render_contributors_svg(
    entries: list[dict[str, Any]],
    *,
    mode: str = "grid",
    columns: int = 10,
    theme: str = "universal",
    title: str = "Contributors",
    show_names: bool = True,
    show_types: bool = False,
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
        cell_h = 160 if show_types else 138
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
            types_el = (
                _render_type_pills_svg(
                    normalize_contribution_types(item),
                    cx=cx,
                    y=avatar_d + 46,
                    max_pills=5,
                    compact=False,
                    theme=theme,
                    colors=colors,
                )
                if show_types
                else ""
            )
            groups.append(
                f'  <g transform="translate({x}, {y})" data-login="{saxutils.escape(login, {chr(34): "&quot;"})}">\n'
                f'    <defs><clipPath id="{cp_id}"><circle cx="{cx}" cy="{radius}" r="{radius}"/></clipPath></defs>\n'
                f'    <image x="{img_x}" y="0" width="{avatar_d}" height="{avatar_d}" href="{href}" '
                f'clip-path="url(#{cp_id})" preserveAspectRatio="xMidYMid slice"/>\n'
                f'    <circle cx="{cx}" cy="{radius}" r="{radius}" fill="none" stroke="{colors["ring"]}" stroke-opacity="0.45" stroke-width="1.5"/>\n'
                f'    <text x="{cx}" y="{avatar_d + 20}" text-anchor="middle" font-family="{FONT_FAMILY}" '
                f'font-size="13" font-weight="600" fill="{colors["primary"]}">{handle}</text>\n'
                f'    <text x="{cx}" y="{avatar_d + 37}" text-anchor="middle" font-family="{FONT_FAMILY}" '
                f'font-size="11.5" fill="{colors["secondary"]}">{role}</text>{types_el}\n'
                f"  </g>"
            )
    else:
        cols = max(1, min(columns, len(entries)))
        cell_w = 90
        avatar_d = 56
        radius = avatar_d // 2
        cell_h = (102 if show_types else 84) if show_names else (86 if show_types else 68)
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
            types_el = (
                _render_type_pills_svg(
                    normalize_contribution_types(item),
                    cx=cx,
                    y=(avatar_d + 23) if show_names else (avatar_d + 8),
                    max_pills=4,
                    compact=True,
                    theme=theme,
                    colors=colors,
                )
                if show_types
                else ""
            )
            groups.append(
                f'  <g transform="translate({x}, {y})" data-login="{saxutils.escape(login, {chr(34): "&quot;"})}">\n'
                f'    <defs><clipPath id="{cp_id}"><circle cx="{cx}" cy="{radius}" r="{radius}"/></clipPath></defs>\n'
                f'    <image x="{img_x}" y="0" width="{avatar_d}" height="{avatar_d}" href="{href}" '
                f'clip-path="url(#{cp_id})" preserveAspectRatio="xMidYMid slice"/>\n'
                f'    <circle cx="{cx}" cy="{radius}" r="{radius}" fill="none" stroke="{colors["ring"]}" stroke-opacity="0.35" stroke-width="1"/>'
                f"{name_el}{types_el}\n"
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
            item_base = item.get("_base_dir") if isinstance(item.get("_base_dir"), Path) else base_dir
            data_uri = load_local_image_data_uri((item_base / str(item["avatar_path"])).resolve())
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
    parser.add_argument(
        "--merge-extra",
        type=Path,
        help="Merge extra non-code contributors from a readme-craft JSON list or .all-contributorsrc file.",
    )
    parser.add_argument("--show-types", action="store_true", help="Render clean-room SVG micro-pills for contribution types.")
    parser.add_argument(
        "--emit-markdown",
        action="store_true",
        help="Print a clean GFM HTML/Markdown contributor table suitable for sync_readme.py marker blocks.",
    )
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
        entries = load_contributors_json(args.input)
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

    if args.merge_extra:
        extra_entries = load_contributors_json(args.merge_extra)
        entries = merge_contributor_entries(entries, extra_entries)

    if args.emit_markdown:
        md_cols = args.columns if args.columns is not None else (3 if args.mode == "maintainers" else 6)
        print(
            render_contributors_markdown(
                entries,
                columns=md_cols,
                show_types=args.show_types,
                mode=args.mode,
            )
        )
        return 0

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
            resolved,
            mode=args.mode,
            columns=columns,
            theme="light",
            title=args.title,
            show_names=not args.no_names,
            show_types=args.show_types,
        )
        dark_svg = render_contributors_svg(
            resolved,
            mode=args.mode,
            columns=columns,
            theme="dark",
            title=args.title,
            show_names=not args.no_names,
            show_types=args.show_types,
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
            resolved,
            mode=args.mode,
            columns=columns,
            theme=args.theme,
            title=args.title,
            show_names=not args.no_names,
            show_types=args.show_types,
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
