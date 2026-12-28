#!/usr/bin/env python3
"""Zero-dependency self-hosted hand-drawn (XKCD-style) Star History SVG generator.

Inspired by star-history/star-history (MIT), this script lets repositories
self-host crisp dual-theme star growth charts with ZERO external runtime
dependencies (immune to api.star-history.com rate limits and GitHub Camo timeouts):
- Fetches stargazer timestamps via `gh api` or GitHub REST API (smart page sampling
  so large repos use <= 15 API requests), OR reads an offline JSON series
- Draws deterministic hand-sketched polylines, axes, gridlines, and milestone labels
- Supports `--theme both|light|dark` and emits ready-to-paste `<picture>` markup
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.request
import xml.sax.saxutils as saxutils
from datetime import datetime
from pathlib import Path
from typing import Any

FONT_HAND = "'Comic Sans MS','Segoe Print','Chalkboard SE',Bradley Hand,cursive,sans-serif"
FONT_SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def _github_get_json(url: str, *, accept: str = "application/vnd.github+json") -> Any:
    headers = {"Accept": accept, "User-Agent": "readme-craft/1.1"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20.0) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _gh_or_http(endpoint: str, *, accept: str = "application/vnd.github+json") -> Any:
    if shutil.which("gh"):
        proc = subprocess.run(
            ["gh", "api", "-H", f"Accept: {accept}", endpoint],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout)
    return _github_get_json(f"https://api.github.com/{endpoint.lstrip('/')}", accept=accept)


def fetch_star_series(repo: str, *, max_samples: int = 12) -> list[dict[str, Any]]:
    """Sample stargazer timestamps for `owner/repo` using <= max_samples API calls."""
    meta = _gh_or_http(f"repos/{repo}")
    total = int(meta.get("stargazers_count", 0))
    created_at = str(meta.get("created_at") or datetime.utcnow().strftime("%Y-%m-%dT00:00:00Z"))[:10]
    today = datetime.utcnow().strftime("%Y-%m-%d")

    if total <= 0:
        return [{"date": created_at, "stars": 0}, {"date": today, "stars": 0}]

    per_page = 30
    total_pages = max(1, math.ceil(total / per_page))
    # Pick evenly spaced page numbers (always including page 1 and last page)
    if total_pages <= max_samples:
        pages = list(range(1, total_pages + 1))
    else:
        pages = sorted(
            {1, total_pages}
            | {
                max(1, min(total_pages, round(1 + i * (total_pages - 1) / (max_samples - 1))))
                for i in range(max_samples)
            }
        )

    points: list[dict[str, Any]] = [{"date": created_at, "stars": 0}]
    for page in pages:
        data = _gh_or_http(
            f"repos/{repo}/stargazers?per_page={per_page}&page={page}",
            accept="application/vnd.github.star+json",
        )
        if not isinstance(data, list) or not data:
            continue
        first_dt = str(data[0].get("starred_at", ""))[:10]
        last_dt = str(data[-1].get("starred_at", ""))[:10]
        first_rank = (page - 1) * per_page + 1
        last_rank = min(total, (page - 1) * per_page + len(data))
        if first_dt:
            points.append({"date": first_dt, "stars": first_rank})
        if last_dt and last_rank != first_rank:
            points.append({"date": last_dt, "stars": last_rank})

    points.append({"date": today, "stars": total})
    return normalize_series(points)


def normalize_series(raw_points: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort by date, keep max star count per date, and guarantee >= 2 points."""
    by_date: dict[str, int] = {}
    for item in raw_points:
        dt = str(item["date"])[:10]
        datetime.strptime(dt, "%Y-%m-%d")  # validate ISO date
        stars = max(0, int(item["stars"]))
        by_date[dt] = max(by_date.get(dt, 0), stars)

    ordered = [{"date": k, "stars": v} for k, v in sorted(by_date.items())]
    if len(ordered) == 1:
        ordered.append({"date": ordered[0]["date"], "stars": ordered[0]["stars"]})
    # Enforce monotonic non-decreasing curve
    running = 0
    for pt in ordered:
        running = max(running, pt["stars"])
        pt["stars"] = running
    return ordered


def _sketch_jitter(seed_key: str, idx: int, amplitude: float = 1.6) -> float:
    h = hashlib.sha256(f"{seed_key}:{idx}".encode("utf-8")).digest()
    val = int.from_bytes(h[:2], "big") / 65535.0
    return (val * 2.0 - 1.0) * amplitude


def _sketch_path(coords: list[tuple[float, float]], seed_key: str, *, amplitude: float = 1.6, subdivisions: int = 4) -> str:
    """Convert polyline vertices into a deterministic hand-drawn sketchy SVG path."""
    if len(coords) < 2:
        return ""
    sampled: list[tuple[float, float]] = [coords[0]]
    counter = 0
    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, min(subdivisions, int(dist / 22)))
        for s in range(1, steps + 1):
            t = s / steps
            px = x1 + (x2 - x1) * t
            py = y1 + (y2 - y1) * t
            if s < steps:
                px += _sketch_jitter(seed_key, counter, amplitude)
                py += _sketch_jitter(seed_key, counter + 997, amplitude)
                counter += 1
            sampled.append((px, py))
    cmds = [f"M {sampled[0][0]:.1f} {sampled[0][1]:.1f}"]
    for x, y in sampled[1:]:
        cmds.append(f"L {x:.1f} {y:.1f}")
    return " ".join(cmds)


def _nice_max(val: int) -> int:
    if val <= 10:
        return 10
    exp = 10 ** int(math.floor(math.log10(val)))
    for mult in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        cand = int(math.ceil(mult * exp))
        if cand >= val:
            return cand
    return val


def _format_count(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}k" if n % 1000 else f"{n // 1000}k"
    return str(n)


def render_star_history_svg(
    series: list[dict[str, Any]],
    *,
    repo_label: str,
    theme: str = "light",
    accent: str = "#e11d48",
) -> str:
    if theme not in ("light", "dark"):
        raise ValueError("theme must be 'light' or 'dark'")
    pts = normalize_series(series)
    w, h = 800, 440
    left, right, top, bottom = 78, 36, 58, 66
    plot_w = w - left - right
    plot_h = h - top - bottom

    if theme == "dark":
        bg = "#0d1117"
        ink = "#e6edf3"
        muted = "#8b949e"
        grid = "#21262d"
        card_bg = "#161b22"
        line_col = "#fb7185" if accent == "#e11d48" else accent
    else:
        bg = "#ffffff"
        ink = "#1f2328"
        muted = "#59636e"
        grid = "#eaeef2"
        card_bg = "#f6f8fa"
        line_col = accent

    dates = [datetime.strptime(p["date"], "%Y-%m-%d").timestamp() for p in pts]
    t_min, t_max = min(dates), max(dates)
    if t_max <= t_min:
        t_max = t_min + 86400.0
    y_max = _nice_max(max(p["stars"] for p in pts))

    coords: list[tuple[float, float]] = []
    for p, ts in zip(pts, dates):
        x = left + ((ts - t_min) / (t_max - t_min)) * plot_w
        y = top + plot_h - (p["stars"] / y_max) * plot_h
        coords.append((x, y))

    # Build sketchy axes, horizontal gridlines, and curve
    x_axis_path = _sketch_path([(left, top + plot_h), (left + plot_w, top + plot_h)], "xaxis", amplitude=1.1, subdivisions=10)
    y_axis_path = _sketch_path([(left, top), (left, top + plot_h)], "yaxis", amplitude=1.1, subdivisions=8)
    curve_path = _sketch_path(coords, f"curve-{repo_label}", amplitude=1.7, subdivisions=5)

    # Area fill under curve
    area_coords = [(coords[0][0], top + plot_h)] + coords + [(coords[-1][0], top + plot_h)]
    area_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in area_coords) + " Z"

    # Y ticks (5 divisions)
    y_ticks_svg: list[str] = []
    for i in range(5):
        val = int(round(y_max * i / 4))
        yy = top + plot_h - (i / 4) * plot_h
        if i > 0:
            y_ticks_svg.append(
                f'  <line x1="{left}" y1="{yy:.1f}" x2="{left + plot_w}" y2="{yy:.1f}" stroke="{grid}" stroke-dasharray="4 4" stroke-width="1"/>'
            )
        y_ticks_svg.append(
            f'  <text x="{left - 12}" y="{yy + 4:.1f}" text-anchor="end" font-family="{FONT_HAND}" font-size="13" fill="{muted}">{_format_count(val)}</text>'
        )

    # X ticks (4 date labels)
    x_ticks_svg: list[str] = []
    for i in range(4):
        ts = t_min + (t_max - t_min) * (i / 3)
        xx = left + plot_w * (i / 3)
        lbl = datetime.utcfromtimestamp(ts).strftime("%Y-%m")
        x_ticks_svg.append(
            f'  <text x="{xx:.1f}" y="{top + plot_h + 24}" text-anchor="middle" font-family="{FONT_HAND}" font-size="13" fill="{muted}">{lbl}</text>'
        )

    end_x, end_y = coords[-1]
    end_stars = pts[-1]["stars"]
    esc_repo = saxutils.escape(repo_label)
    legend_w = max(165, len(repo_label) * 8 + 64)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Star History for {saxutils.escape(repo_label, {chr(34): '&quot;'})}">
  <title>Star History — {esc_repo}</title>
  <rect width="{w}" height="{h}" rx="12" fill="{bg}"/>
  <text x="{w // 2}" y="34" text-anchor="middle" font-family="{FONT_HAND}" font-size="22" font-weight="700" fill="{ink}">Star History</text>
{chr(10).join(y_ticks_svg)}
{chr(10).join(x_ticks_svg)}
  <path d="{area_d}" fill="{line_col}" fill-opacity="0.08"/>
  <path d="{x_axis_path}" fill="none" stroke="{ink}" stroke-width="2.1" stroke-linecap="round"/>
  <path d="{y_axis_path}" fill="none" stroke="{ink}" stroke-width="2.1" stroke-linecap="round"/>
  <path d="{curve_path}" fill="none" stroke="{line_col}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="5.5" fill="{line_col}" stroke="{bg}" stroke-width="2"/>
  <text x="{min(end_x - 8, left + plot_w - 8):.1f}" y="{max(top + 18, end_y - 12):.1f}" text-anchor="end" font-family="{FONT_HAND}" font-size="14" font-weight="700" fill="{line_col}">★ {end_stars:,}</text>
  <rect x="{left + 16}" y="{top + 12}" width="{legend_w}" height="32" rx="6" fill="{card_bg}" stroke="{grid}" stroke-width="1.4"/>
  <line x1="{left + 28}" y1="{top + 28}" x2="{left + 48}" y2="{top + 28}" stroke="{line_col}" stroke-width="3.2" stroke-linecap="round"/>
  <text x="{left + 56}" y="{top + 33}" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{ink}">{esc_repo}</text>
  <text x="{w - right}" y="{h - 16}" text-anchor="end" font-family="{FONT_SANS}" font-size="11" fill="{muted}">Self-hosted SVG · readme-craft</text>
</svg>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate zero-dependency self-hosted hand-drawn Star History SVGs (light + dark)."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", help="GitHub repository in 'owner/name' form.")
    src.add_argument("--input", type=Path, help="Offline JSON file: [{\"date\": \"YYYY-MM-DD\", \"stars\": 42}, ...].")
    parser.add_argument("--label", help="Legend label (defaults to --repo or 'owner/repo').")
    parser.add_argument("--theme", choices=("both", "light", "dark"), default="both", help="Output theme mode.")
    parser.add_argument("--accent", default="#e11d48", help="Primary curve color hex.")
    parser.add_argument("--max-samples", type=int, default=12, help="Max GitHub API pages to sample (default 12).")
    parser.add_argument("--out", type=Path, default=Path("docs/assets/star-history"), help="Output stem or .svg file.")
    parser.add_argument("--dry-run", action="store_true", help="Render without writing files.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.input:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        series = raw.get("points", raw) if isinstance(raw, dict) else raw
        label = args.label or (raw.get("repo") if isinstance(raw, dict) else None) or "owner/repo"
    else:
        series = fetch_star_series(args.repo, max_samples=args.max_samples)
        label = args.label or args.repo

    stem = args.out.as_posix().removesuffix(".svg")
    esc_label = saxutils.escape(label, {'"': "&quot;"})

    if args.theme == "both":
        light_p = Path(f"{stem}-light.svg")
        dark_p = Path(f"{stem}-dark.svg")
        light_svg = render_star_history_svg(series, repo_label=label, theme="light", accent=args.accent)
        dark_svg = render_star_history_svg(series, repo_label=label, theme="dark", accent=args.accent)
        if not args.dry_run:
            light_p.parent.mkdir(parents=True, exist_ok=True)
            light_p.write_text(light_svg, encoding="utf-8", newline="\n")
            dark_p.write_text(dark_svg, encoding="utf-8", newline="\n")
        print(
            "<picture>\n"
            f'  <source media="(prefers-color-scheme: dark)" srcset="{dark_p.as_posix()}" />\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="{light_p.as_posix()}" />\n'
            f'  <img src="{light_p.as_posix()}" alt="Star History Chart for {esc_label}" width="100%" />\n'
            "</picture>"
        )
    else:
        out_p = Path(f"{stem}.svg")
        svg = render_star_history_svg(series, repo_label=label, theme=args.theme, accent=args.accent)
        if not args.dry_run:
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(svg, encoding="utf-8", newline="\n")
        print(f'<img src="{out_p.as_posix()}" alt="Star History Chart for {esc_label}" width="100%" />')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
