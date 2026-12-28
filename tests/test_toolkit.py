"""Comprehensive unit and behavioral tests for readme-craft scripts (stdlib only)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import archify_bridge  # noqa: E402
import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import make_contributors  # noqa: E402
import make_icon  # noqa: E402


class TestMakeBadges(unittest.TestCase):
    def test_render_flat_square_with_cjk_and_contrast(self) -> None:
        svg = make_badges.render_badge_svg(label="依赖", message="零依赖 · Stdlib", color="#f7df1e")
        self.assertIn('shape-rendering="crispEdges"', svg)
        self.assertIn('fill="#1f2328"', svg)  # dark text on bright yellow
        self.assertIn("零依赖 · Stdlib", svg)

    def test_icon_base64_embedding_and_dry_run_nonmutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            icon_p = root / "mini.svg"
            icon_p.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/></svg>', encoding="utf-8")
            manifest = root / "badges.json"
            manifest.write_text(
                json.dumps(
                    {
                        "badges": [
                            {
                                "label": "Tool",
                                "message": "Ready",
                                "color": "emerald",
                                "icon": "mini.svg",
                                "icon_color": "#ffffff",
                                "filename": "tool-ready.svg",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            out_dir = root / "out"
            dry = make_badges.build_from_manifest(manifest, out_dir, dry_run=True)
            self.assertEqual(len(dry), 1)
            self.assertFalse(out_dir.exists())

            written = make_badges.build_from_manifest(manifest, out_dir, dry_run=False)
            self.assertEqual(len(written), 1)
            svg_text = (out_dir / "tool-ready.svg").read_text(encoding="utf-8")
            self.assertIn("data:image/svg+xml;base64,", svg_text)
            self.assertNotIn('href="http', svg_text)


class TestMakeIcon(unittest.TestCase):
    def test_all_presets_and_dual_theme_lockup(self) -> None:
        for preset in make_icon.PRESETS:
            svg = make_icon.render_icon_svg(preset=preset, palette="cyan", label="Demo", text="DM")
            self.assertIn('viewBox="0 0 128 128"', svg)
            self.assertNotIn("<script", svg.lower())

        light = make_icon.render_lockup_svg(title="Demo", subtitle="Fast CLI", theme="light")
        dark = make_icon.render_lockup_svg(title="Demo", subtitle="Fast CLI", theme="dark")
        self.assertIn("#0f172a", light)
        self.assertIn("#f8fafc", dark)


class TestMakeContributors(unittest.TestCase):
    def test_offline_grid_and_incremental_cache_reuse(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inp = root / "users.json"
            inp.write_text(
                json.dumps(
                    [
                        {"login": "alice", "role": "creator"},
                        {"login": "bob", "role": "maintainer"},
                    ]
                ),
                encoding="utf-8",
            )
            out_svg = root / "maintainers.svg"
            rc = make_contributors.main(
                [
                    "--input",
                    str(inp),
                    "--mode",
                    "maintainers",
                    "--offline-placeholder",
                    "--out",
                    str(out_svg),
                ]
            )
            self.assertEqual(rc, 0)
            content = out_svg.read_text(encoding="utf-8")
            self.assertIn('data-login="alice"', content)
            self.assertIn('data-login="bob"', content)
            self.assertIn("data:image/svg+xml;base64,", content)

            cached = make_contributors.load_cached_avatars(out_svg)
            self.assertEqual(set(cached.keys()), {"alice", "bob"})

    def test_dry_run_does_not_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inp = root / "users.json"
            inp.write_text(json.dumps([{"login": "carol"}]), encoding="utf-8")
            out_svg = root / "contrib.svg"
            rc = make_contributors.main(
                ["--input", str(inp), "--offline-placeholder", "--out", str(out_svg), "--dry-run"]
            )
            self.assertEqual(rc, 0)
            self.assertFalse(out_svg.exists())


class TestArchifyBridge(unittest.TestCase):
    def test_camo_audit_catches_unsafe_svg_and_local_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.svg"
            bad.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<script>alert(1)</script>'
                '<image href="https://example.com/a.png"/>'
                '<text>C:\\Users\\alice\\secret.json</text>'
                "</svg>",
                encoding="utf-8",
            )
            findings = archify_bridge.audit_svg_camo_safety(bad)
            codes = {f["code"] for f in findings}
            self.assertIn("svg/script", codes)
            self.assertIn("svg/external-image", codes)
            self.assertIn("svg/local-path-leak", codes)

    def test_four_way_responsive_picture_snippet(self) -> None:
        snippet = archify_bridge.render_picture_snippet(
            light_path="docs/assets/arch-light.svg",
            dark_path="docs/assets/arch-dark.svg",
            mobile_light_path="docs/assets/arch-mobile-light.svg",
            mobile_dark_path="docs/assets/arch-mobile-dark.svg",
            alt="Architecture",
        )
        self.assertIn("(max-width: 600px) and (prefers-color-scheme: dark)", snippet)
        self.assertIn("(prefers-color-scheme: dark)", snippet)
        self.assertIn('src="docs/assets/arch-light.svg"', snippet)


class TestLintReadme(unittest.TestCase):
    def test_detects_missing_file_static_shields_bad_picture_and_leaks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            svg_bad = root / "bad.svg"
            svg_bad.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><image href="https://evil.test/x.png"/></svg>',
                encoding="utf-8",
            )
            readme = root / "README.md"
            readme.write_text(
                "# Demo\n\n"
                "![Static](https://img.shields.io/badge/License-MIT-blue)\n"
                "![Missing](docs/nope.png)\n"
                "![BadSVG](bad.svg)\n"
                "[Broken](#no-such-heading)\n"
                "<picture><img src=\"bad.svg\"></picture>\n"
                "Path leak: C:\\Users\\someone\\project\\file.txt\n",
                encoding="utf-8",
            )
            findings, svgs, _ = lint_readme.audit_single_readme(readme, root)
            findings.extend(lint_readme.audit_referenced_svgs(svgs, root))
            codes = {f.code for f in findings}
            self.assertIn("badge/static-shields", codes)
            self.assertIn("link/missing-file", codes)
            self.assertIn("link/missing-anchor", codes)
            self.assertIn("picture/missing-dark", codes)
            self.assertIn("sanitize/local-path", codes)
            self.assertIn("svg/external-image", codes)

    def test_dogfood_repo_passes_strict_lint(self) -> None:
        rc = lint_readme.main([str(REPO_ROOT), "--strict"])
        self.assertEqual(rc, 0)

    def test_regression_line_numbers_inline_code_and_posix_windows_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            svg_evt = root / "evt.svg"
            svg_evt.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" onload="evil()"><style>@import url(https://fonts.example/a.css);</style></svg>',
                encoding="utf-8",
            )
            readme = root / "README.md"
            readme.write_text(
                "# Title\n"
                "```bash\n"
                "echo hello\n"
                "echo world\n"
                "```\n"
                "Inline example `https://img.shields.io/badge/Ignored-OK-blue` is ignored.\n"
                "Real static badge: ![Static](https://img.shields.io/badge/Real-Bad-red)\n"
                "![Evt](evt.svg)\n"
                "Forward slash path: C:/Users/alice/dev/secret.txt\n",
                encoding="utf-8",
            )
            findings, svgs, _ = lint_readme.audit_single_readme(readme, root)
            findings.extend(lint_readme.audit_referenced_svgs(svgs, root))
            shields = [f for f in findings if f.code == "badge/static-shields"]
            self.assertEqual(len(shields), 1)
            self.assertIn("Line 7:", shields[0].message)
            codes = {f.code for f in findings}
            self.assertIn("sanitize/local-path", codes)
            self.assertIn("svg/event-handler", codes)
            self.assertIn("svg/external-import", codes)

    def test_files_flag_resolves_relative_to_repo_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "sub"
            sub.mkdir()
            (sub / "README.md").write_text("# En\n\n[ZH](README.zh-CN.md)\n", encoding="utf-8")
            (sub / "README.zh-CN.md").write_text("# 中文\n\n[EN](README.md)\n", encoding="utf-8")
            rc = lint_readme.main([str(root), "--files", "sub/README.md", "sub/README.zh-CN.md", "--strict"])
            self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
