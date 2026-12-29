#!/usr/bin/env python3
"""Zero-dependency environment diagnostics for readme-craft (`readme-craft doctor`).

Checks Python runtime, core CLI tools (`git`, `gh`), optional media/diagram
tooling (`ffmpeg` + `libwebp`, `gifsicle`, `vhs`, `node`, `archify`), Social
Preview PNG rasterizers (`rsvg-convert`, `resvg`, `inkscape`, Chrome/Edge), and
boolean presence of optional API environment variables without ever reading or
printing any secret values.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    import archify_bridge  # noqa: E402
except Exception:
    archify_bridge = None  # type: ignore[assignment]

ENV_VAR_NAMES: tuple[str, ...] = (
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GITHUB_TOKEN",
)


def _redact_home(path_str: str | None) -> str | None:
    if not path_str:
        return None
    try:
        p = Path(path_str)
        home = Path.home()
        rel = p.resolve().relative_to(home.resolve())
        return f"~/{rel.as_posix()}"
    except Exception:
        return Path(path_str).name


def _probe_version(cmd: list[str], *, timeout: float = 5.0) -> str | None:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0].strip() if out else None
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return None


def _check_tool(name: str, version_args: list[str]) -> dict[str, Any]:
    exe = shutil.which(name)
    if not exe:
        return {"available": False, "version": None}
    return {
        "available": True,
        "version": _probe_version([exe, *version_args]),
    }


def _check_gh_authenticated(gh_exe: str) -> bool:
    """Return True iff `gh auth status` succeeds; never expose stdout/stderr."""
    try:
        proc = subprocess.run(
            [gh_exe, "auth", "status"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=6,
            check=False,
        )
        return proc.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return False


def _check_ffmpeg_libwebp(ffmpeg_exe: str) -> bool:
    try:
        proc = subprocess.run(
            [ffmpeg_exe, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=6,
            check=False,
        )
        if proc.returncode != 0:
            return False
        return "libwebp" in (proc.stdout or "")
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return False


def _find_browser_rasterizer() -> tuple[str | None, str | None]:
    """Locate Chrome/Chromium/Edge on PATH or standard OS install directories."""
    for name in ("chrome", "google-chrome", "chromium", "chromium-browser", "msedge"):
        found = shutil.which(name)
        if found:
            return name, found

    candidates: list[tuple[str, Path]] = []
    if platform.system() == "Windows":
        for env_key in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData"):
            base = os.environ.get(env_key)
            if not base:
                continue
            b = Path(base)
            candidates.append(("chrome", b / "Google" / "Chrome" / "Application" / "chrome.exe"))
            candidates.append(("msedge", b / "Microsoft" / "Edge" / "Application" / "msedge.exe"))
    elif platform.system() == "Darwin":
        candidates.extend(
            [
                ("chrome", Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")),
                ("msedge", Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")),
                ("chromium", Path("/Applications/Chromium.app/Contents/MacOS/Chromium")),
            ]
        )

    for label, path in candidates:
        if path.is_file():
            return label, str(path)
    return None, None


def _check_archify() -> dict[str, Any]:
    launcher: Path | None = None
    if archify_bridge is not None:
        finder = getattr(archify_bridge, "find_archify_launcher", None) or getattr(
            archify_bridge, "discover_archify_launcher", None
        )
        if callable(finder):
            launcher = finder()
    return {
        "available": launcher is not None,
        "launcher": _redact_home(str(launcher)) if launcher else None,
    }


def run_diagnostics() -> dict[str, Any]:
    py_ver = sys.version_info
    py_ok = py_ver >= (3, 10)
    python_info = {
        "ok": py_ok,
        "version": f"{py_ver.major}.{py_ver.minor}.{py_ver.micro}",
        "tomllib_builtin": py_ver >= (3, 11),
    }

    git_info = _check_tool("git", ["--version"])
    gh_exe = shutil.which("gh")
    gh_info: dict[str, Any] = {
        "available": bool(gh_exe),
        "version": _probe_version([gh_exe, "--version"]) if gh_exe else None,
        "authenticated": _check_gh_authenticated(gh_exe) if gh_exe else False,
    }

    ffmpeg_exe = shutil.which("ffmpeg")
    ffmpeg_info: dict[str, Any] = {
        "available": bool(ffmpeg_exe),
        "version": _probe_version([ffmpeg_exe, "-version"]) if ffmpeg_exe else None,
        "libwebp": _check_ffmpeg_libwebp(ffmpeg_exe) if ffmpeg_exe else False,
    }
    gifsicle_info = _check_tool("gifsicle", ["--version"])
    vhs_info = _check_tool("vhs", ["--version"])
    node_info = _check_tool("node", ["--version"])
    archify_info = _check_archify()

    rsvg_info = _check_tool("rsvg-convert", ["--version"])
    resvg_info = _check_tool("resvg", ["--version"])
    inkscape_info = _check_tool("inkscape", ["--version"])
    browser_name, browser_path = _find_browser_rasterizer()
    browser_info = {
        "available": browser_path is not None,
        "name": browser_name,
    }

    preferred_rasterizer: str | None = None
    for cand_name, cand_ok in (
        ("rsvg-convert", rsvg_info["available"]),
        ("resvg", resvg_info["available"]),
        ("inkscape", inkscape_info["available"]),
        (browser_name or "browser", browser_info["available"]),
    ):
        if cand_ok:
            preferred_rasterizer = cand_name
            break

    # Strictly boolean presence only — never read, slice, or store secret values!
    env_presence = {name: bool(os.environ.get(name)) for name in ENV_VAR_NAMES}

    capabilities = {
        "core_toolkit": py_ok,
        "git_metadata": git_info["available"],
        "github_cli_authenticated": gh_info["available"] and gh_info["authenticated"],
        "gif_encoding": ffmpeg_info["available"],
        "webp_encoding": ffmpeg_info["available"] and ffmpeg_info["libwebp"],
        "gif_post_optimize": gifsicle_info["available"],
        "terminal_recording_vhs": vhs_info["available"],
        "archify_diagrams": node_info["available"] and archify_info["available"],
        "social_preview_png": preferred_rasterizer is not None,
        "ai_icon_openai": env_presence["OPENAI_API_KEY"],
        "ai_icon_gemini": env_presence["GEMINI_API_KEY"] or env_presence["GOOGLE_API_KEY"],
    }

    hints: list[str] = []
    is_win = platform.system() == "Windows"
    if not py_ok:
        hints.append("Upgrade Python to 3.10+ (3.11+ recommended for built-in tomllib).")
    if not git_info["available"]:
        hints.append("Install git: winget install Git.Git" if is_win else "Install git via your package manager.")
    if not gh_info["available"]:
        hints.append("Install GitHub CLI: winget install GitHub.cli" if is_win else "Install GitHub CLI: brew install gh")
    elif not gh_info["authenticated"]:
        hints.append("Authenticate GitHub CLI for live Star History / Contributors fetches: gh auth login")
    if not ffmpeg_info["available"]:
        hints.append("Install ffmpeg for MP4/WebM -> GIF/WebP conversion: winget install Gyan.FFmpeg" if is_win else "Install ffmpeg: brew install ffmpeg")
    elif not ffmpeg_info["libwebp"]:
        hints.append("Your ffmpeg build lacks libwebp; install a full ffmpeg build to export animated WebP.")
    if not gifsicle_info["available"]:
        hints.append("Optional: install gifsicle for extra -O3 lossy GIF size reduction.")
    if not vhs_info["available"]:
        hints.append("Optional: install Charmbracelet VHS (brew install vhs / go install github.com/charmbracelet/vhs@latest) for scripted terminal demos.")
    if not node_info["available"]:
        hints.append("Install Node.js 20+ to run Archify dual-theme SVG diagram exports.")
    elif not archify_info["available"]:
        hints.append("Install the archify skill (or set ARCHIFY_BIN) to enable `readme-craft archify` exports.")
    if preferred_rasterizer is None:
        hints.append("Install rsvg-convert, resvg, inkscape, or Chrome/Edge to rasterize Social Preview SVGs to 1280x640 PNG.")

    return {
        "ok": py_ok,
        "platform": platform.system(),
        "python": python_info,
        "core": {
            "git": git_info,
            "gh": gh_info,
        },
        "media": {
            "ffmpeg": ffmpeg_info,
            "gifsicle": gifsicle_info,
            "vhs": vhs_info,
            "node": node_info,
            "archify": archify_info,
        },
        "rasterizers": {
            "rsvg-convert": rsvg_info,
            "resvg": resvg_info,
            "inkscape": inkscape_info,
            "browser": browser_info,
            "preferred": preferred_rasterizer,
        },
        "env": env_presence,
        "capabilities": capabilities,
        "hints": hints,
    }


def _fmt_status(ok: bool, detail: str = "") -> str:
    tag = "[OK]  " if ok else "[MISS]"
    return f"{tag} {detail}".rstrip()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect local Python, CLI, media, diagram, rasterizer, and API env readiness for readme-craft."
    )
    parser.add_argument("--json", action="store_true", help="Emit structured JSON diagnostics.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report = run_diagnostics()

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        py = report["python"]
        core = report["core"]
        media = report["media"]
        rast = report["rasterizers"]
        env = report["env"]

        py_ver_s = py["version"]
        py_toml = py["tomllib_builtin"]
        git_ver = core["git"]["version"] or "not found"
        gh_ver = core["gh"]["version"] or "found"
        gh_auth = "ok" if core["gh"]["authenticated"] else "not logged in"
        ff_webp = "yes" if media["ffmpeg"]["libwebp"] else "no"
        node_ver = media["node"]["version"] or "not found"
        arch_launcher = media["archify"]["launcher"] or "not found"
        rast_pref = rast["preferred"] or "none"

        print(f"readme-craft doctor ({report['platform']})")
        print(f"  {_fmt_status(py['ok'], f'Python {py_ver_s} (tomllib builtin={py_toml})')}")
        print(f"  {_fmt_status(core['git']['available'], f'git ({git_ver})')}")
        gh_detail = f"gh ({gh_ver}, auth={gh_auth})" if core["gh"]["available"] else "gh (not found)"
        print(f"  {_fmt_status(core['gh']['available'], gh_detail)}")

        ff_detail = f"ffmpeg (libwebp={ff_webp})" if media["ffmpeg"]["available"] else "ffmpeg (not found)"
        print(f"  {_fmt_status(media['ffmpeg']['available'], ff_detail)}")
        print(f"  {_fmt_status(media['gifsicle']['available'], 'gifsicle')}")
        print(f"  {_fmt_status(media['vhs']['available'], 'vhs')}")
        print(f"  {_fmt_status(media['node']['available'], f'node ({node_ver})')}")
        print(f"  {_fmt_status(media['archify']['available'], f'archify ({arch_launcher})')}")
        print(f"  {_fmt_status(rast['preferred'] is not None, f'PNG rasterizer (preferred={rast_pref})')}")
        env_summary = ", ".join(f"{k}={'set' if v else 'unset'}" for k, v in env.items())
        print(f"  Env vars (presence only): {env_summary}")

        if report["hints"]:
            print("\nHints:")
            for h in report["hints"]:
                print(f"  - {h}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
