"""Comprehensive unit and behavioral tests for readme-craft scripts & CLI (stdlib only)."""

from __future__ import annotations

import io
import json
import os
import struct
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

import archify_bridge  # noqa: E402
import doctor  # noqa: E402
import init_readme  # noqa: E402
import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import make_banner  # noqa: E402
import make_contributors  # noqa: E402
import make_gif  # noqa: E402
import make_icon  # noqa: E402
import make_star_history  # noqa: E402
import scan_repo  # noqa: E402
import sync_readme  # noqa: E402
from readme_craft import cli as rc_cli  # noqa: E402


class TestMakeBadges(unittest.TestCase):
    def test_render_flat_square_with_cjk_and_contrast(self) -> None:
        svg = make_badges.render_badge_svg(label="依赖", message="零依赖 · Stdlib", color="#f7df1e")
        self.assertIn('shape-rendering="crispEdges"', svg)
        self.assertIn('fill="#1f2328"', svg)
        self.assertIn("零依赖 · Stdlib", svg)

    def test_builtin_icons_and_local_icon_dry_run_nonmutation(self) -> None:
        self.assertGreaterEqual(len(make_badges.BUILTIN_ICONS), 20)
        uri = make_badges.load_icon_data_uri("terminal", "#ffffff")
        self.assertTrue(uri.startswith("data:image/svg+xml;base64,"))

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
                            },
                            {
                                "label": "CLI",
                                "message": "Fast",
                                "color": "cyan",
                                "icon": "builtin:bolt",
                                "filename": "cli-fast.svg",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            out_dir = root / "out"
            dry = make_badges.build_from_manifest(manifest, out_dir, dry_run=True)
            self.assertEqual(len(dry), 2)
            self.assertFalse(out_dir.exists())

            written = make_badges.build_from_manifest(manifest, out_dir, dry_run=False)
            self.assertEqual(len(written), 2)
            svg_text = (out_dir / "tool-ready.svg").read_text(encoding="utf-8")
            self.assertIn("data:image/svg+xml;base64,", svg_text)
            self.assertNotIn('href="http', svg_text)

    def test_migrate_static_shields_dry_run_and_apply(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme = root / "README.md"
            original = (
                "# Legacy\n\n"
                "![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)\n"
                '<img src="https://img.shields.io/badge/Account_Ban_Risk-Zero_(Official_Hooks)-38BDF8?style=flat-square" />\n'
                "![StaticV1](https://img.shields.io/static/v1?label=Zero--Deps&message=Stdlib_Only&color=2ea44f)\n"
            )
            readme.write_text(original, encoding="utf-8")
            out_dir = root / "docs" / "assets" / "badges"

            dry = make_badges.migrate_readme_badges(readme, out_dir=out_dir, dry_run=True)
            self.assertEqual(len(dry), 3)
            self.assertFalse(out_dir.exists())
            self.assertEqual(readme.read_text(encoding="utf-8"), original)

            applied = make_badges.migrate_readme_badges(readme, out_dir=out_dir, dry_run=False)
            self.assertEqual(len(applied), 3)
            updated = readme.read_text(encoding="utf-8")
            self.assertNotIn("img.shields.io", updated)
            self.assertIn("docs/assets/badges/license-mit.svg", updated)
            self.assertTrue((out_dir / "license-mit.svg").is_file())


class TestMakeIcon(unittest.TestCase):
    def test_all_9_presets_light_dark_surfaces_gallery_and_social_preview(self) -> None:
        self.assertEqual(len(make_icon.PRESETS), 9)
        for preset in make_icon.PRESETS:
            for surface in ("light", "dark"):
                svg = make_icon.render_icon_svg(preset=preset, palette="cyan", surface=surface, label="Demo", text="DM")
                self.assertIn('viewBox="0 0 128 128"', svg)
                self.assertNotIn("<script", svg.lower())
        light_icon = make_icon.render_icon_svg(preset="readme", palette="cyan", surface="light")
        dark_icon = make_icon.render_icon_svg(preset="readme", palette="cyan", surface="dark")
        self.assertIn('id="l_bgGrad"', light_icon)
        self.assertIn('id="d_bgGrad"', dark_icon)

        light = make_icon.render_lockup_svg(title="Demo 工具", subtitle="Fast CLI", theme="light")
        dark = make_icon.render_lockup_svg(title="Demo 工具", subtitle="Fast CLI", theme="dark")
        self.assertIn("#0f172a", light)
        self.assertIn("#f8fafc", dark)

        gallery = make_icon.render_gallery_html(palette="violet", text="RC", label="Demo")
        self.assertIn("readme", gallery)
        self.assertIn("dotgrid", gallery)
        self.assertIn("32px", gallery)

        sp = make_icon.render_social_preview_svg(title="readme-craft", subtitle="Zero-timeout kit", pills=["A", "B"], surface="light")
        self.assertIn('viewBox="0 0 1280 640"', sp)
        self.assertIn("#F8FAFC", sp)

    def test_ai_prompt_gpt_image_nano_banana_and_hybrid_svg_fusion(self) -> None:
        # 1. Prompt composer across all 4 styles & --emit-prompt JSON handoff
        for style in make_icon.AI_STYLES:
            prompt = make_icon.build_ai_icon_prompt(subject="origami crane", ai_style=style, palette="cyan")
            self.assertIn("origami crane", prompt)
            self.assertIn("32x32", prompt)

        buf_p = io.StringIO()
        with redirect_stdout(buf_p):
            rc_p = make_icon.main(
                ["--emit-prompt", "--ai-style", "ip-mascot", "--subject", "pixel crab", "--palette", "cyan", "--json"]
            )
        self.assertEqual(rc_p, 0)
        emitted = json.loads(buf_p.getvalue())
        self.assertIn("pixel crab", emitted["prompt"])
        self.assertIn("--from-image", emitted["nextStep"])

        # 2. GPT Image & Nano Banana 3 request builders + --dry-run (no API key required)
        gpt_url, gpt_body = make_icon.build_gpt_image_request(
            "test icon", model="gpt-image-1.5", base_url="https://relay.example.com/v1/"
        )
        self.assertEqual(gpt_url, "https://relay.example.com/v1/images/generations")
        self.assertEqual(gpt_body["model"], "gpt-image-1.5")
        self.assertEqual(gpt_body["background"], "transparent")

        nb_url, nb_body = make_icon.build_nano_banana_request("test icon")
        self.assertIn("gemini-nano-banana-3:generateContent", nb_url)
        gen_cfg = nb_body["generationConfig"]
        self.assertEqual(gen_cfg["responseModalities"], ["IMAGE"])
        self.assertEqual(gen_cfg["imageConfig"]["background"], "transparent")
        for forbidden in ("temperature", "topP", "topK", "seed"):
            self.assertNotIn(forbidden, gen_cfg)

        buf_dry = io.StringIO()
        with redirect_stdout(buf_dry):
            rc_dry = make_icon.main(
                ["--backend", "nano-banana", "--subject", "glass crane", "--dry-run", "--json"]
            )
        self.assertEqual(rc_dry, 0)
        dry_json = json.loads(buf_dry.getvalue())
        self.assertTrue(dry_json["dryRun"])
        self.assertEqual(dry_json["backend"], "nano-banana")

        # 3. Mocked HTTP round-trip for GPT Image & Nano Banana 3 decoders
        import base64
        from unittest import mock

        tiny_png = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
            b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        tiny_b64 = base64.b64encode(tiny_png).decode("ascii")

        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "test-placeholder"}), mock.patch.object(
            make_icon, "_http_post_json", return_value={"data": [{"b64_json": tiny_b64}]}
        ):
            raw_g, mime_g = make_icon.generate_icon_gpt_image("test")
            self.assertEqual(raw_g, tiny_png)
            self.assertEqual(mime_g, "image/png")

        with mock.patch.dict("os.environ", {"GEMINI_API_KEY": "test-placeholder"}), mock.patch.object(
            make_icon,
            "_http_post_json",
            return_value={"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": tiny_b64}}]}}]},
        ):
            raw_n, mime_n = make_icon.generate_icon_nano_banana("test")
            self.assertEqual(raw_n, tiny_png)
            self.assertEqual(mime_n, "image/png")

        # 4. Hybrid AI Artwork + SVG fusion (--from-image) across all 3 compose modes + Lockup + Gallery + Social Preview
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            art = root / "art.png"
            art.write_bytes(tiny_png)
            for mode in make_icon.COMPOSE_MODES:
                out_stem = root / f"icon-{mode}"
                lock_stem = root / f"hero-{mode}"
                sp_out = root / f"sp-{mode}.svg"
                gal_out = root / f"gal-{mode}.html"
                buf_f = io.StringIO()
                with redirect_stdout(buf_f):
                    rc_f = make_icon.main(
                        [
                            "--from-image",
                            str(art),
                            "--compose-mode",
                            mode,
                            "--surface",
                            "both",
                            "--palette",
                            "cyan",
                            "--label",
                            "HybridApp",
                            "--subtitle",
                            "AI art + vector SVG",
                            "--out",
                            str(out_stem),
                            "--lockup-stem",
                            str(lock_stem),
                            "--social-preview",
                            str(sp_out),
                            "--gallery-html",
                            str(gal_out),
                        ]
                    )
                self.assertEqual(rc_f, 0)
                dark_svg = Path(f"{out_stem}-dark.svg").read_text(encoding="utf-8")
                light_svg = Path(f"{out_stem}-light.svg").read_text(encoding="utf-8")
                self.assertIn("data:image/png;base64,", dark_svg)
                self.assertIn("data:image/png;base64,", light_svg)
                self.assertIn("clipPath", dark_svg)
                self.assertNotIn("<script", dark_svg.lower())
                self.assertNotIn('href="http', dark_svg.lower())
                self.assertIn("data:image/png;base64,", Path(f"{lock_stem}-dark.svg").read_text(encoding="utf-8"))
                self.assertIn("data:image/png;base64,", sp_out.read_text(encoding="utf-8"))
                self.assertIn("AI + SVG Fusion Modes", gal_out.read_text(encoding="utf-8"))


class TestMakeContributors(unittest.TestCase):
    def test_offline_grid_and_incremental_cache_reuse(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inp = root / "users.json"
            inp.write_text(
                json.dumps([{"login": "alice", "role": "creator"}, {"login": "bob", "role": "maintainer"}]),
                encoding="utf-8",
            )
            out_svg = root / "maintainers.svg"
            rc = make_contributors.main(
                ["--input", str(inp), "--mode", "maintainers", "--offline-placeholder", "--out", str(out_svg)]
            )
            self.assertEqual(rc, 0)
            content = out_svg.read_text(encoding="utf-8")
            self.assertIn('data-login="alice"', content)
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


class TestMakeStarHistory(unittest.TestCase):
    def test_offline_dual_theme_hand_drawn_svgs_and_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inp = root / "stars.json"
            inp.write_text(
                json.dumps(
                    {
                        "repo": "example/demo",
                        "points": [
                            {"date": "2026-01-01", "stars": 1},
                            {"date": "2026-03-15", "stars": 120},
                            {"date": "2026-06-01", "stars": 480},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            stem = root / "out" / "star-history"
            rc_dry = make_star_history.main(["--input", str(inp), "--theme", "both", "--out", str(stem), "--dry-run"])
            self.assertEqual(rc_dry, 0)
            self.assertFalse(stem.parent.exists())

            rc = make_star_history.main(["--input", str(inp), "--theme", "both", "--out", str(stem)])
            self.assertEqual(rc, 0)
            light_txt = (root / "out" / "star-history-light.svg").read_text(encoding="utf-8")
            dark_txt = (root / "out" / "star-history-dark.svg").read_text(encoding="utf-8")
            self.assertIn("example/demo", light_txt)
            self.assertIn("#ffffff", light_txt)
            self.assertIn("#0d1117", dark_txt)
            self.assertNotIn("<script", dark_txt.lower())


class TestInitReadmeAndCli(unittest.TestCase):
    def test_scaffold_detects_metadata_and_respects_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "sample-cli"\nrequires-python = ">=3.11"\ndependencies = []\n',
                encoding="utf-8",
            )
            (root / "LICENSE").write_text("Apache License Version 2.0", encoding="utf-8")
            wf_dir = root / ".github" / "workflows"
            wf_dir.mkdir(parents=True)
            (wf_dir / "test.yml").write_text("name: Test\n", encoding="utf-8")

            dry = init_readme.scaffold_repo(root, template="minimal-craft", bilingual=True, with_llms_txt=True, dry_run=True)
            self.assertEqual(dry["metadata"]["name"], "sample-cli")
            self.assertEqual(dry["metadata"]["license"], "Apache-2.0")
            self.assertEqual(dry["metadata"]["ci_workflow"], "test.yml")
            self.assertFalse((root / "README.md").exists())

            applied = init_readme.scaffold_repo(root, template="minimal-craft", bilingual=True, with_llms_txt=True, dry_run=False)
            self.assertIn("README.md", applied["written"])
            self.assertIn("README.zh-CN.md", applied["written"])
            self.assertIn("llms.txt", applied["written"])
            self.assertEqual(applied["archifyPreset"], "editorial")
            self.assertIn("sample-cli", (root / "README.md").read_text(encoding="utf-8"))
            self.assertTrue((root / "docs" / "assets" / "icon.svg").is_file())
            self.assertTrue((root / "docs" / "assets" / "icon-light.svg").is_file())
            self.assertTrue((root / "docs" / "assets" / "icon-dark.svg").is_file())

    def test_scaffold_supports_all_7_templates(self) -> None:
        self.assertEqual(len(init_readme.TEMPLATES), 7)
        self.assertIn("portal-minimal", init_readme.TEMPLATES)
        for tpl in init_readme.TEMPLATES:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                res = init_readme.scaffold_repo(root, template=tpl, bilingual=True, dry_run=False)
                self.assertIn("README.md", res["written"])
                self.assertIn("README.zh-CN.md", res["written"])
                self.assertTrue((root / "README.md").is_file())
                self.assertTrue((root / "README.zh-CN.md").is_file())
                self.assertIn(res["archifyPreset"], archify_bridge.ARCHIFY_PRESETS)

    def test_unified_cli_help_and_version(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = rc_cli.main(["--version"])
        self.assertEqual(rc, 0)
        self.assertIn(rc_cli.__version__, buf.getvalue())

        expected_subcommands = {
            "scan",
            "init",
            "badges",
            "icon",
            "banner",
            "gif",
            "contributors",
            "star-history",
            "archify",
            "sync",
            "score",
            "fix",
            "doctor",
            "lint",
            "setup-ci",
            "mcp",
        }
        self.assertEqual(set(rc_cli.SUBCOMMANDS.keys()), expected_subcommands)
        buf_help = io.StringIO()
        with redirect_stdout(buf_help):
            rc_help = rc_cli.main(["--help"])
        self.assertEqual(rc_help, 0)
        help_text = buf_help.getvalue()
        self.assertIn(rc_cli.__version__, help_text)
        for sub in expected_subcommands:
            self.assertIn(sub, help_text)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = rc_cli.main(["badges", "--list-icons"])
        self.assertEqual(rc2, 0)
        self.assertIn("terminal", buf2.getvalue())

        buf3 = io.StringIO()
        with redirect_stdout(buf3):
            rc3 = rc_cli.main(["gif", "--list-profiles"])
        self.assertEqual(rc3, 0)
        self.assertIn("studio-dark", buf3.getvalue())

        # Regression: unified CLI must load @dataclass scripts (lint/score/fix) cleanly via sys.modules
        buf4 = io.StringIO()
        with redirect_stdout(buf4):
            rc4 = rc_cli.main(["lint", str(REPO_ROOT), "--strict"])
        self.assertEqual(rc4, 0)
        self.assertIn("0 error(s), 0 warning(s)", buf4.getvalue())

        buf_mcp = io.StringIO()
        with redirect_stdout(buf_mcp):
            rc_mcp = rc_cli.main(["mcp", "--list-tools"])
        self.assertEqual(rc_mcp, 0)
        self.assertEqual(len(json.loads(buf_mcp.getvalue())), 8)

        # Regression: init --dry-run must succeed on a non-existent greenfield target dir
        with tempfile.TemporaryDirectory() as tmp_new:
            nonexistent = Path(tmp_new) / "brand-new-repo"
            buf_init = io.StringIO()
            with redirect_stdout(buf_init):
                rc_init = rc_cli.main(
                    ["init", "--target", str(nonexistent), "--template", "flagship-visual", "--bilingual", "--dry-run"]
                )
            self.assertEqual(rc_init, 0)
            self.assertFalse(nonexistent.exists())

        buf5 = io.StringIO()
        with redirect_stdout(buf5):
            rc5 = rc_cli.main(["score", str(REPO_ROOT), "--min-score", "95", "--no-color"])
        self.assertEqual(rc5, 0)
        self.assertIn("Total Score:", buf5.getvalue())


class TestMakeGif(unittest.TestCase):
    def test_ffmpeg_two_pass_commands_and_dry_run(self) -> None:
        p1, p2 = make_gif.build_ffmpeg_gif_commands(
            Path("in.mp4"), Path("out.gif"), Path("pal.png"), profile="hero", start_sec=1.5, duration_sec=8.0
        )
        self.assertIn("palettegen=max_colors=192:stats_mode=diff", " ".join(p1))
        self.assertIn("paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle", " ".join(p2))
        self.assertIn("-ss", p1)
        self.assertIn("-t", p1)

        with tempfile.TemporaryDirectory() as tmp:
            out_gif = Path(tmp) / "demo.gif"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = make_gif.main(["--input", "in.mp4", "--out", str(out_gif), "--profile", "micro", "--dry-run", "--json"])
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertTrue(payload["gif"]["dryRun"])
            self.assertFalse(out_gif.exists())

    def test_studio_stage_svg_and_html_all_themes_and_demo_spec(self) -> None:
        spec_path = REPO_ROOT / "templates" / "demos" / "studio-hero-stage.json"
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        for theme in make_gif.STAGE_THEMES:
            svg = make_gif.render_studio_stage_svg(spec, theme_override=theme)
            self.assertIn('viewBox="0 0 1040 500"', svg)
            self.assertIn("prefers-reduced-motion", svg)
            self.assertNotIn("<script", svg.lower())
            self.assertNotIn('href="http', svg.lower())
            self.assertNotIn("&amp;amp;", svg)

        # Regression: explicit empty acts must raise, n==1 must not emit flickering keyframes, XML must not double-escape
        with self.assertRaises(ValueError):
            make_gif.render_studio_stage_svg({"title": "Empty", "acts": []})
        one_act = make_gif.render_studio_stage_svg(
            {"title": "One", "acts": [{"badge": "A & B", "status": "lint & verify", "command": "$ run", "lines": ["ok"]}]}
        )
        self.assertIn("A &amp; B", one_act)
        self.assertNotIn("&amp;amp;", one_act)
        self.assertNotIn("@keyframes act0", one_act)
        self.assertIn(".prog-0 { animation: none;", one_act)

        with tempfile.TemporaryDirectory() as tmp:
            svg_out = Path(tmp) / "stage.svg"
            html_out = Path(tmp) / "stage.html"
            rc = make_gif.main(
                ["--stage-spec", str(spec_path), "--stage-svg", str(svg_out), "--stage-html", str(html_out), "--json"]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(svg_out.is_file())
            self.assertTrue(html_out.is_file())
            self.assertIn("<svg ", html_out.read_text(encoding="utf-8"))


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

    def test_template_preset_mapping_story_brands_draft_and_freshness(self) -> None:
        self.assertEqual(archify_bridge.resolve_preset(template="flagship-visual"), "signal-flow")
        self.assertEqual(archify_bridge.resolve_preset(template="expressive-emoji"), "sketch")
        self.assertEqual(archify_bridge.resolve_preset(template="minimal-craft"), "editorial")
        self.assertEqual(archify_bridge.resolve_preset(template="guide-runbook"), "playbook")
        self.assertEqual(archify_bridge.resolve_preset(preset="pastel", template="minimal-craft"), "pastel")

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = archify_bridge.main(
                [
                    "story",
                    str(REPO_ROOT / "templates" / "demos" / "archify-story-walkthrough.json"),
                    "docs/assets/walkthrough",
                    "--mode",
                    "gif",
                    "--template",
                    "ai-product-showcase",
                    "--dry-run",
                    "--json",
                ]
            )
        self.assertEqual(rc, 0)
        story_payload = json.loads(buf.getvalue())
        self.assertEqual(story_payload["mode"], "gif")
        self.assertEqual(story_payload["preset"], "classic")
        self.assertEqual(len(story_payload["commands"]), 3)

        buf_b = io.StringIO()
        with redirect_stdout(buf_b):
            rc_b = archify_bridge.main(["brands", "github", "--dry-run", "--json"])
        self.assertEqual(rc_b, 0)
        self.assertIn("brands", json.loads(buf_b.getvalue())["command"])

        buf_d = io.StringIO()
        with redirect_stdout(buf_d):
            rc_d = archify_bridge.main(["draft", "architecture", "--repo-root", ".", "--brief", "Overview", "--dry-run", "--json"])
        self.assertEqual(rc_d, 0)
        draft_cmd = json.loads(buf_d.getvalue())["command"]
        self.assertIn("draft", draft_cmd)
        self.assertIn("--json", draft_cmd)

        # Regression: single-theme export emits <stem>.svg (no -dark/-light suffix) and includes notebook preset
        self.assertIn("notebook", archify_bridge.ARCHIFY_PRESETS)
        buf_s = io.StringIO()
        with redirect_stdout(buf_s):
            rc_s = archify_bridge.main(["architecture", "spec.json", "docs/assets/arch", "--theme", "dark", "--dry-run", "--json"])
        self.assertEqual(rc_s, 0)
        self.assertIn('src="docs/assets/arch.svg"', json.loads(buf_s.getvalue())["snippet"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec_dir = root / "docs" / "archify"
            assets_dir = root / "docs" / "assets"
            spec_dir.mkdir(parents=True)
            assets_dir.mkdir(parents=True)
            light = assets_dir / "flow-light.svg"
            light.write_text("<svg/>", encoding="utf-8")
            spec = spec_dir / "flow.json"
            spec.write_text("{}", encoding="utf-8")
            import os

            # Force spec mtime 30s newer than light export, and omit dark export
            os.utime(light, (1700000000, 1700000000))
            os.utime(spec, (1700000030, 1700000030))
            fresh = archify_bridge.check_spec_freshness(root)
            self.assertFalse(fresh["ok"])
            codes = {f["code"] for f in fresh["findings"]}
            self.assertIn("archify/spec-stale", codes)
            self.assertIn("archify/missing-pair", codes)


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

    def test_regression_line_numbers_inline_code_hygiene_and_github_annotations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            svg_evt = root / "evt.svg"
            svg_evt.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" onload="evil()"><style>@import url(https://fonts.example/a.css);</style></svg>',
                encoding="utf-8",
            )
            # Minimal valid PNG header claiming 5000x1000 px
            huge_png = root / "huge.png"
            huge_png.write_bytes(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 5000, 1000) + b"\x00" * 8)
            readme = root / "README.md"
            readme.write_text(
                "# Title\n"
                "```\n"
                "unlabeled fence\n"
                "```\n"
                "Inline example `https://img.shields.io/badge/Ignored-OK-blue` is ignored.\n"
                "Real static badge: ![Static](https://img.shields.io/badge/Real-Bad-red)\n"
                "![Evt](evt.svg)\n"
                "![Huge](huge.png)\n"
                "Forward slash path: C:/Users/alice/dev/secret.txt\n",
                encoding="utf-8",
            )
            findings, svgs, _ = lint_readme.audit_single_readme(readme, root)
            findings.extend(lint_readme.audit_referenced_svgs(svgs, root))
            shields = [f for f in findings if f.code == "badge/static-shields"]
            self.assertEqual(len(shields), 1)
            self.assertEqual(shields[0].line, 6)
            codes = {f.code for f in findings}
            self.assertIn("code/missing-fence-lang", codes)
            self.assertIn("media/image-oversized-dims", codes)
            self.assertIn("sanitize/local-path", codes)
            self.assertIn("svg/event-handler", codes)
            self.assertIn("svg/external-import", codes)

            gha_line = lint_readme.format_github_annotation(shields[0])
            self.assertTrue(gha_line.startswith("::warning file=README.md,line=6,title=badge/static-shields::"))

    def test_files_flag_resolves_relative_to_repo_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "sub"
            sub.mkdir()
            (sub / "README.md").write_text("# En\n\n[ZH](README.zh-CN.md)\n", encoding="utf-8")
            (sub / "README.zh-CN.md").write_text("# 中文\n\n[EN](README.md)\n", encoding="utf-8")
            rc = lint_readme.main([str(root), "--files", "sub/README.md", "sub/README.zh-CN.md", "--strict"])
            self.assertEqual(rc, 0)

    def test_dogfood_repo_passes_strict_lint(self) -> None:
        rc = lint_readme.main([str(REPO_ROOT), "--strict"])
        self.assertEqual(rc, 0)

    def test_lint_detects_stale_archify_spec_and_oversized_gif(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "archify").mkdir(parents=True)
            (root / "docs" / "assets").mkdir(parents=True)
            (root / "docs" / "archify" / "arch.json").write_text("{}", encoding="utf-8")
            big_gif = root / "docs" / "assets" / "big.gif"
            # Minimal GIF89a header padded just past 3.1 MB to trigger soft warning
            big_gif.write_bytes(b"GIF89a" + struct.pack("<HH", 100, 100) + b"\x00" * (3_250_000))
            (root / "README.md").write_text("# Demo\n\n![Demo](docs/assets/big.gif)\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_readme.main([str(root), "--strict", "--json"])
            self.assertEqual(rc, 1)
            report = json.loads(buf.getvalue())
            codes = {f["code"] for f in report["findings"]}
            self.assertIn("media/gif-oversized", codes)
            self.assertIn("archify/unexported-spec", codes)

    def test_format_sarif_clean_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Demo\n\nClean README.\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_readme.main([str(root), "--format", "sarif"])
            self.assertEqual(rc, 0)
            report = json.loads(buf.getvalue())
            self.assertEqual(report["$schema"], "https://json.schemastore.org/sarif-2.1.0.json")
            self.assertEqual(report["version"], "2.1.0")
            run = report["runs"][0]
            driver = run["tool"]["driver"]
            self.assertEqual(driver["name"], "readme-craft")
            self.assertEqual(driver["informationUri"], "https://github.com/YOIMIYA66/readme-craft")
            self.assertTrue(driver["version"])
            self.assertEqual(driver["rules"], [])
            self.assertEqual(run["results"], [])

    def test_format_sarif_maps_findings_rules_and_region(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Demo\n\n"
                "![Static](https://img.shields.io/badge/License-MIT-blue)\n"
                "![Static2](https://img.shields.io/badge/Build-Passing-green)\n"
                "[Broken](#missing-anchor)\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_readme.main([str(root), "--format", "sarif", "--strict"])
            self.assertEqual(rc, 1)
            report = json.loads(buf.getvalue())
            self.assertEqual(report["version"], "2.1.0")
            run = report["runs"][0]
            rules = run["tool"]["driver"]["rules"]
            rule_ids = [r["id"] for r in rules]
            self.assertEqual(rule_ids, sorted(set(rule_ids)))
            self.assertIn("badge/static-shields", rule_ids)
            self.assertIn("link/missing-anchor", rule_ids)
            by_id = {r["id"]: r for r in rules}
            self.assertEqual(by_id["badge/static-shields"]["defaultConfiguration"]["level"], "warning")
            self.assertEqual(by_id["link/missing-anchor"]["defaultConfiguration"]["level"], "error")
            for rule in rules:
                self.assertTrue(rule["name"])
                self.assertTrue(rule["shortDescription"]["text"])

            results = run["results"]
            static_results = [res for res in results if res["ruleId"] == "badge/static-shields"]
            self.assertEqual(len(static_results), 2)
            self.assertEqual(static_results[0]["level"], "warning")
            phys = static_results[0]["locations"][0]["physicalLocation"]
            self.assertEqual(phys["artifactLocation"]["uri"], "README.md")
            self.assertEqual(phys["region"]["startLine"], 3)

            anchor_results = [res for res in results if res["ruleId"] == "link/missing-anchor"]
            self.assertEqual(len(anchor_results), 1)
            self.assertEqual(anchor_results[0]["level"], "error")
            self.assertNotIn("region", anchor_results[0]["locations"][0]["physicalLocation"])

            override = lint_readme.format_sarif_report([], version="9.9.9")
            self.assertEqual(override["runs"][0]["tool"]["driver"]["version"], "9.9.9")


class TestBrandKitAndBanner(unittest.TestCase):
    def test_make_icon_brand_mark_mono_geek_and_all_9_presets(self) -> None:
        self.assertEqual(len(make_icon.PRESETS), 9)
        for icon_mode in ("brand-mark", "mono-geek"):
            for surface in ("light", "dark", "mono"):
                svg = make_icon.render_icon_svg(
                    preset="readme",
                    palette="cyan",
                    surface=surface,
                    label="BrandMark",
                    icon_mode=icon_mode,
                )
                ET.fromstring(svg)
                self.assertIn('fill="none"', svg)
                self.assertNotIn("<filter", svg)
                self.assertNotIn('<rect width="128" height="128" rx=', svg)
                self.assertNotIn('width="120" height="120" rx="28"', svg)
                self.assertNotIn("<script", svg.lower())
                if surface == "mono":
                    self.assertIn("currentColor", svg)

        for preset in make_icon.PRESETS:
            svg = make_icon.render_icon_svg(
                preset=preset,
                palette="violet",
                surface="dark",
                label=f"Mark {preset}",
                text="RC",
                icon_mode="brand-mark",
            )
            ET.fromstring(svg)
            self.assertIn('viewBox="0 0 128 128"', svg)
            self.assertIn('fill="none"', svg)
            self.assertNotIn("<filter", svg)
            self.assertNotIn('rx="28"', svg)

    def test_make_icon_kit_dir_and_gallery_silhouette_checks(self) -> None:
        expected_files = [
            "brand-mark-light.svg",
            "brand-mark-dark.svg",
            "brand-mark-mono.svg",
            "app-icon-light.svg",
            "app-icon-dark.svg",
            "lockup-light.svg",
            "lockup-dark.svg",
            "social-preview.svg",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kit_dir = root / "brand-kit"
            gal_path = root / "gallery.html"

            buf_dry = io.StringIO()
            with redirect_stdout(buf_dry):
                rc_dry = make_icon.main(
                    [
                        "--kit-dir",
                        str(kit_dir),
                        "--preset",
                        "prism",
                        "--palette",
                        "emerald",
                        "--title",
                        "AcmeKit",
                        "--subtitle",
                        "Cohesive vector brand kit",
                        "--gallery-html",
                        str(gal_path),
                        "--dry-run",
                        "--json",
                    ]
                )
            self.assertEqual(rc_dry, 0)
            self.assertFalse(kit_dir.exists())
            self.assertFalse(gal_path.exists())

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = make_icon.main(
                    [
                        "--kit-dir",
                        str(kit_dir),
                        "--preset",
                        "prism",
                        "--palette",
                        "emerald",
                        "--title",
                        "AcmeKit",
                        "--subtitle",
                        "Cohesive vector brand kit",
                        "--gallery-html",
                        str(gal_path),
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertEqual(len(payload["files"]), 8)
            for fname in expected_files:
                fpath = kit_dir / fname
                self.assertTrue(fpath.is_file(), f"Missing brand kit asset: {fname}")
                svg_text = fpath.read_text(encoding="utf-8")
                ET.fromstring(svg_text)
                self.assertNotIn("<script", svg_text.lower())

            self.assertIn("currentColor", (kit_dir / "brand-mark-mono.svg").read_text(encoding="utf-8"))
            self.assertIn('fill="none"', (kit_dir / "lockup-dark.svg").read_text(encoding="utf-8"))

            gal_html = gal_path.read_text(encoding="utf-8")
            self.assertIn("128px", gal_html)
            self.assertIn("32px", gal_html)
            self.assertIn("16px", gal_html)
            self.assertIn("brightness(0)", gal_html)

    def test_make_banner_covers_lockup_install_pill_and_sponsor_cards(self) -> None:
        self.assertEqual(
            make_banner.COVER_STYLES,
            ("editorial-glass", "blueprint-grid", "minimal-mono", "signal-wave"),
        )
        for style in make_banner.COVER_STYLES:
            for lang, title, sub, pills in (
                ("en", "readme-craft", "Zero-dependency README engineering kit", ["Zero-Deps", "Dual-Theme", "CI Lint"]),
                ("zh", "readme-craft 中文版", "零依赖、免超时的 GitHub README 工程套件", ["零依赖", "双主题", "严格校验"]),
            ):
                for theme in ("light", "dark"):
                    svg = make_banner.render_cover_svg(
                        title=title,
                        subtitle=sub,
                        pills=pills,
                        style=style,
                        theme=theme,
                        palette="cyan",
                        preset="readme",
                        lang=lang,
                    )
                    ET.fromstring(svg)
                    self.assertLess(len(svg.encode("utf-8")), 10 * 1024, f"{style}/{lang}/{theme} exceeded 10 KB")
                    self.assertNotIn("<script", svg.lower())
                    self.assertNotIn('href="http', svg.lower())
                    self.assertNotIn("onload=", svg.lower())

        lockup = make_banner.render_lockup_banner_svg(
            title="readme-craft",
            subtitle="Frameless transparent lockup",
            theme="dark",
            palette="cyan",
            preset="flow",
        )
        ET.fromstring(lockup)
        self.assertIn('fill="none"', lockup)
        self.assertNotIn("<script", lockup.lower())

        pill = make_banner.render_install_pill_svg(
            command="pip install readme-craft",
            theme="dark",
            palette="cyan",
        )
        ET.fromstring(pill)
        self.assertIn('viewBox="0 0 462 62"', pill)
        self.assertIn("steps(", pill)
        self.assertIn("@media (prefers-reduced-motion: reduce)", pill)
        self.assertNotIn("<script", pill.lower())

        sponsor_std = make_banner.render_sponsor_card_svg(
            title="Acme Cloud",
            subtitle="Fast edge compute for open source",
            pill="Gold",
            theme="dark",
            palette="blue",
        )
        ET.fromstring(sponsor_std)
        self.assertIn('viewBox="0 0 270 94"', sponsor_std)
        self.assertIn("Acme Cloud", sponsor_std)
        self.assertIn("Gold", sponsor_std)

        for lang, expected_text in (("en", "Your logo here"), ("zh", "您的品牌 Logo")):
            sponsor_ph = make_banner.render_sponsor_card_svg(
                placeholder=True,
                theme="light",
                palette="emerald",
                lang=lang,
            )
            ET.fromstring(sponsor_ph)
            self.assertIn('viewBox="0 0 270 94"', sponsor_ph)
            self.assertIn("stroke-dasharray", sponsor_ph)
            self.assertIn(expected_text, sponsor_ph)

        with tempfile.TemporaryDirectory() as tmp:
            out_stem = Path(tmp) / "sponsor-cta"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = make_banner.main(
                    [
                        "--mode",
                        "sponsor-card",
                        "--placeholder",
                        "--lang",
                        "zh",
                        "--theme",
                        "both",
                        "--out",
                        str(out_stem),
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            res = json.loads(buf.getvalue())
            self.assertEqual(len(res["files"]), 2)
            self.assertTrue(Path(f"{out_stem}-light.svg").is_file())
            self.assertTrue(Path(f"{out_stem}-dark.svg").is_file())


class TestScanSyncDoctorAndInit(unittest.TestCase):
    def test_scan_repo_ecosystems_fallback_toml_and_out_flag(self) -> None:
        # Direct _parse_toml_fallback check (Python 3.10 fallback path)
        parsed = scan_repo._parse_toml_fallback(
            '[project]\n'
            'name = "demo-tool" # inline comment\n'
            'version = "1.3.0"\n'
            'requires-python = ">=3.10"\n'
            'dependencies = [\n'
            '  "click>=8.0",\n'
            '  "rich>=13.0",\n'
            ']\n'
            '[project.scripts]\n'
            'demo = "demo.cli:main"\n'
            '[[bin]]\n'
            'name = "demo-bin"\n'
            'path = "src/main.rs"\n'
        )
        self.assertEqual(parsed["project"]["name"], "demo-tool")
        self.assertEqual(parsed["project"]["dependencies"], ["click>=8.0", "rich>=13.0"])
        self.assertEqual(parsed["project"]["scripts"]["demo"], "demo.cli:main")
        self.assertEqual(parsed["bin"][0]["name"], "demo-bin")

        # 1. Python with dependencies -> zero_deps=False + --out CLI flag
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text(
                '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n\n'
                '[project]\nname = "py-with-deps"\nversion = "0.2.0"\nrequires-python = ">=3.11"\n'
                'dependencies = ["click>=8"]\n',
                encoding="utf-8",
            )
            out_json = root / "facts.json"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = scan_repo.main([str(root), "--out", str(out_json), "--json"])
            self.assertEqual(rc, 0)
            self.assertTrue(out_json.is_file())
            facts = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(facts["name"], "py-with-deps")
            self.assertFalse(facts["zero_deps"])
            self.assertIn("pypi", {d["channel"] for d in facts["distributions"]})

        # 2. Python with empty dependencies -> zero_deps=True
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "py-zero"\ndependencies = []\n',
                encoding="utf-8",
            )
            facts = scan_repo.scan_repository(root)
            self.assertTrue(facts["zero_deps"])

        # 3. Node.js (private: false -> npm distribution)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps(
                    {
                        "name": "fast-cli",
                        "version": "2.0.0",
                        "private": False,
                        "bin": {"fast-cli": "bin/cli.js"},
                        "engines": {"node": ">=20"},
                        "dependencies": {},
                    }
                ),
                encoding="utf-8",
            )
            facts = scan_repo.scan_repository(root)
            self.assertEqual(facts["runtime"], "Node.js|20+")
            self.assertTrue(facts["zero_deps"])
            self.assertIn("npm", {d["channel"] for d in facts["distributions"]})
            self.assertIn("fast-cli", facts["cli_entrypoints"]["bin"])

        # 4. Rust
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
            (root / "Cargo.toml").write_text(
                '[package]\nname = "ferris-run"\nversion = "0.5.0"\nrust-version = "1.78"\n',
                encoding="utf-8",
            )
            facts = scan_repo.scan_repository(root)
            self.assertEqual(facts["runtime"], "Rust|1.78+")
            self.assertIn("crates.io", {d["channel"] for d in facts["distributions"]})
            self.assertIn("ferris-run", facts["cli_entrypoints"]["bin"])

        # 5. Go
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.go").write_text("package main\nfunc main() {}\n", encoding="utf-8")
            (root / "go.mod").write_text("module github.com/acme/gopherctl\n\ngo 1.22\n", encoding="utf-8")
            facts = scan_repo.scan_repository(root)
            self.assertEqual(facts["name"], "gopherctl")
            self.assertEqual(facts["runtime"], "Go|1.22+")
            self.assertIn("go", {d["channel"] for d in facts["distributions"]})

        # 6. Docker / Compose + Homebrew
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Dockerfile").write_text("FROM alpine:3.20\n", encoding="utf-8")
            (root / "docker-compose.yml").write_text("services:\n  app:\n    image: ghcr.io/acme/demo:latest\n", encoding="utf-8")
            (root / "Formula").mkdir()
            (root / "Formula" / "demo.rb").write_text("class Demo < Formula\nend\n", encoding="utf-8")
            facts = scan_repo.scan_repository(root)
            self.assertTrue(facts["docker"]["has_dockerfile"])
            self.assertTrue(facts["docker"]["has_compose"])
            self.assertTrue(facts["docker"]["ghcr_detected"])
            channels = {d["channel"] for d in facts["distributions"]}
            self.assertIn("docker", channels)
            self.assertIn("homebrew", channels)

    def test_bug1_regression_init_no_zero_deps_badge_when_dependencies_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "has-deps"\nrequires-python = ">=3.11"\ndependencies = ["click>=8"]\n',
                encoding="utf-8",
            )
            res = init_readme.scaffold_repo(root, template="flagship-visual", dry_run=False)
            self.assertFalse(res["metadata"]["zero_deps"])
            self.assertFalse((root / "docs" / "assets" / "badges" / "dependencies-zero.svg").exists())
            self.assertNotIn("docs/assets/badges/dependencies-zero.svg", res["written"])
            manifest = json.loads((root / "docs" / "assets" / "badges.json").read_text(encoding="utf-8"))
            self.assertNotIn("dependencies-zero.svg", [b.get("filename") for b in manifest["badges"]])

    def test_sync_readme_all_sections_dry_run_and_check_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text(
                '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n\n'
                '[project]\nname = "sync-demo"\ndependencies = []\n',
                encoding="utf-8",
            )
            assets = root / "docs" / "assets"
            badges_dir = assets / "badges"
            badges_dir.mkdir(parents=True)
            (assets / "badges.json").write_text(
                json.dumps(
                    {
                        "badges": [
                            {
                                "label": "License",
                                "message": "MIT",
                                "color": "#2ea44f",
                                "filename": "license-mit.svg",
                                "href": "LICENSE",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            (assets / "contributors-light.svg").write_text("<svg/>", encoding="utf-8")
            (assets / "contributors-dark.svg").write_text("<svg/>", encoding="utf-8")
            (assets / "star-history-light.svg").write_text("<svg/>", encoding="utf-8")
            (assets / "star-history-dark.svg").write_text("<svg/>", encoding="utf-8")

            readme = root / "README.md"
            original = (
                "# Sync Demo\n\n"
                "<!-- readme-craft:badges:start -->\n"
                "stale badges\n"
                "<!-- readme-craft:badges:end -->\n\n"
                "## Table of Contents\n\n"
                "<!-- readme-craft:toc:start depth=3 -->\n"
                "stale toc\n"
                "<!-- readme-craft:toc:end -->\n\n"
                "## Quick Start\n\n"
                "### 安装指南\n\n"
                "```bash\n"
                "# Fake heading inside fence should be ignored\n"
                "## Also ignored heading\n"
                "```\n\n"
                "<!-- readme-craft:install:start -->\n"
                "stale install\n"
                "<!-- readme-craft:install:end -->\n\n"
                "## Community\n\n"
                "<!-- readme-craft:contributors:start -->\n"
                "stale contributors\n"
                "<!-- readme-craft:contributors:end -->\n\n"
                "<!-- readme-craft:star-history:start -->\n"
                "stale stars\n"
                "<!-- readme-craft:star-history:end -->\n"
            )
            readme.write_text(original, encoding="utf-8")

            # 1. --dry-run must NOT mutate README.md
            buf_dry = io.StringIO()
            with redirect_stdout(buf_dry):
                rc_dry = sync_readme.main([str(root), "--dry-run", "--json"])
            self.assertEqual(rc_dry, 0)
            self.assertEqual(readme.read_text(encoding="utf-8"), original)
            dry_rep = json.loads(buf_dry.getvalue())
            self.assertEqual(dry_rep["updatedBlocks"], 5)

            # 2. --check returns 1 on drift without mutating
            buf_chk1 = io.StringIO()
            with redirect_stdout(buf_chk1):
                rc_chk1 = sync_readme.main([str(root), "--check", "--json"])
            self.assertEqual(rc_chk1, 1)
            self.assertEqual(readme.read_text(encoding="utf-8"), original)

            # 3. Apply sync -> updates all 5 marker sections
            buf_apply = io.StringIO()
            with redirect_stdout(buf_apply):
                rc_apply = sync_readme.main([str(root), "--json"])
            self.assertEqual(rc_apply, 0)
            synced = readme.read_text(encoding="utf-8")
            self.assertIn("- [Quick Start](#quick-start)", synced)
            self.assertIn("  - [安装指南](#安装指南)", synced)
            self.assertNotIn("Fake heading inside fence", synced.split("<!-- readme-craft:toc:end -->")[0])
            self.assertNotIn("Also ignored heading", synced.split("<!-- readme-craft:toc:end -->")[0])
            self.assertIn("docs/assets/badges/license-mit.svg", synced)
            self.assertIn("pip install sync-demo", synced)
            self.assertIn("docs/assets/contributors-dark.svg", synced)
            self.assertIn("docs/assets/star-history-dark.svg", synced)

            # 4. --check returns 0 after sync
            buf_chk2 = io.StringIO()
            with redirect_stdout(buf_chk2):
                rc_chk2 = sync_readme.main([str(root), "--check", "--json"])
            self.assertEqual(rc_chk2, 0)
            chk2_rep = json.loads(buf_chk2.getvalue())
            self.assertFalse(chk2_rep["drifted"])

    def test_doctor_json_structure_and_zero_secret_leak(self) -> None:
        fake_secret = "sk-test-secret-do-not-leak-12345"
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": fake_secret}), mock.patch.object(
            doctor.shutil, "which", return_value=None
        ):
            buf_json = io.StringIO()
            with redirect_stdout(buf_json):
                rc_json = doctor.main(["--json"])
            self.assertEqual(rc_json, 0)
            raw_json = buf_json.getvalue()
            self.assertNotIn(fake_secret, raw_json)
            payload = json.loads(raw_json)
            for key in ("ok", "platform", "python", "core", "media", "rasterizers", "env", "capabilities", "hints"):
                self.assertIn(key, payload)
            self.assertIs(payload["env"]["OPENAI_API_KEY"], True)
            self.assertIs(payload["capabilities"]["ai_icon_openai"], True)

            buf_txt = io.StringIO()
            with redirect_stdout(buf_txt):
                rc_txt = doctor.main([])
            self.assertEqual(rc_txt, 0)
            self.assertNotIn(fake_secret, buf_txt.getvalue())


class TestLintContributorsAndGifV13(unittest.TestCase):
    def test_bug2_regression_lint_detects_stale_dot_archify_spec(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dot_archify = root / ".archify"
            assets_dir = root / "docs" / "assets"
            dot_archify.mkdir(parents=True)
            assets_dir.mkdir(parents=True)
            light = assets_dir / "demo-light.svg"
            dark = assets_dir / "demo-dark.svg"
            light.write_text("<svg/>", encoding="utf-8")
            dark.write_text("<svg/>", encoding="utf-8")
            spec = dot_archify / "demo.json"
            spec.write_text("{}", encoding="utf-8")
            os.utime(light, (1700000000, 1700000000))
            os.utime(dark, (1700000000, 1700000000))
            os.utime(spec, (1700000030, 1700000030))
            (root / "README.md").write_text("# Demo\n\nClean readme.\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_readme.main([str(root), "--strict", "--json"])
            self.assertEqual(rc, 1)
            report = json.loads(buf.getvalue())
            codes = {f["code"] for f in report["findings"]}
            self.assertIn("archify/spec-stale", codes)

    def test_webp_header_dimension_parsing_vp8x_vp8_vp8l(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # VP8X: 1280 x 720
            vp8x = root / "vp8x.webp"
            vp8x.write_bytes(
                b"RIFF"
                + struct.pack("<I", 22)
                + b"WEBP"
                + b"VP8X"
                + struct.pack("<I", 10)
                + b"\x00\x00\x00\x00"
                + (1280 - 1).to_bytes(3, "little")
                + (720 - 1).to_bytes(3, "little")
            )
            self.assertEqual(lint_readme.inspect_image_dimensions(vp8x), (1280, 720))

            # VP8 lossy: 800 x 600
            vp8 = root / "vp8.webp"
            vp8.write_bytes(
                b"RIFF"
                + struct.pack("<I", 22)
                + b"WEBP"
                + b"VP8 "
                + struct.pack("<I", 10)
                + b"\x00\x00\x00"
                + b"\x9d\x01\x2a"
                + struct.pack("<HH", 800, 600)
            )
            self.assertEqual(lint_readme.inspect_image_dimensions(vp8), (800, 600))

            # VP8L lossless: 4500 x 900 (also triggers media/image-oversized-dims in lint)
            vp8l = root / "vp8l.webp"
            bits = ((4500 - 1) & 0x3FFF) | (((900 - 1) & 0x3FFF) << 14)
            vp8l.write_bytes(
                b"RIFF"
                + struct.pack("<I", 17)
                + b"WEBP"
                + b"VP8L"
                + struct.pack("<I", 5)
                + b"\x2f"
                + struct.pack("<I", bits)
            )
            self.assertEqual(lint_readme.inspect_image_dimensions(vp8l), (4500, 900))

            (root / "README.md").write_text("# WebP\n\n![Huge](vp8l.webp)\n", encoding="utf-8")
            findings, _, _ = lint_readme.audit_single_readme(root / "README.md", root)
            self.assertIn("media/image-oversized-dims", {f.code for f in findings})

    def test_lint_config_override_and_inline_suppression(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".readme-craft.json").write_text(
                json.dumps(
                    {
                        "disabled_rules": ["prose/hardcoded-stars"],
                        "allow_static_shields": True,
                    }
                ),
                encoding="utf-8",
            )
            (root / "README.md").write_text(
                "# Config Demo\n\n"
                "Over 15k+ stars on GitHub!\n"
                "![Static](https://img.shields.io/badge/Build-OK-green)\n"
                "<!-- readme-craft-disable-next-line badge/flaky-external -->\n"
                "![Banner](https://capsule-render.vercel.app/api?type=wave)\n"
                "<!-- readme-craft-disable link/deprecated-redirect -->\n"
                "[Deploy](https://railway.app/button.svg)\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_readme.main([str(root), "--strict", "--json"])
            self.assertEqual(rc, 0, buf.getvalue())
            report = json.loads(buf.getvalue())
            self.assertEqual(report["findings"], [])

    def test_all_new_v13_lint_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            anim_no_rm = root / "anim.svg"
            anim_no_rm.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><style>@keyframes spin { to { opacity: 1; } }</style></svg>',
                encoding="utf-8",
            )
            img_a = root / "a.svg"
            img_b = root / "b.svg"
            img_c = root / "c.svg"
            for p in (img_a, img_b, img_c):
                p.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")

            (root / "README.md").write_text(
                "# Demo v1.3.0\n\n"
                "[中文](README.zh-CN.md)\n\n"
                "![B64](https://img.shields.io/badge/Logo-Demo-blue?logo=data:image/svg+xml;base64,PHN2Zz4=)\n"
                "[Cursor](cursor://anysphere.cursor-deeplink/mcp/install)\n"
                "[OldMCP](https://cursor.com/en/install-mcp)\n"
                "![Flaky](https://capsule-render.vercel.app/api?type=waving)\n"
                "Trusted by 12.5k+ stars worldwide.\n"
                "![Anim](anim.svg)\n"
                "![A](a.svg) ![B](b.svg) ![C](c.svg)\n\n"
                "<details>\n<summary>Unclosed details</summary>\n\n"
                "```bash\n"
                "gh attestation verify dist/demo.tar.gz\n"
                "```\n",
                encoding="utf-8",
            )
            (root / "README.zh-CN.md").write_text(
                "# Demo v1.2.0\n\n"
                "[English](README.md)\n\n"
                "```bash\n"
                "gh attestation verify dist/demo.tar.gz --repo acme/demo --signer-workflow acme/demo/.github/workflows/release.yml\n"
                "```\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_readme.main([str(root), "--strict", "--json"])
            self.assertEqual(rc, 1)
            report = json.loads(buf.getvalue())
            by_code = {f["code"]: f for f in report["findings"]}

            expected_codes = (
                "badge/shields-base64",
                "link/custom-uri-stripped",
                "link/deprecated-redirect",
                "badge/flaky-external",
                "trust/unpinned-attestation",
                "svg/missing-reduced-motion",
                "html/unclosed-tag",
                "prose/hardcoded-stars",
                "i18n/asset-drift",
                "i18n/version-drift",
            )
            for code in expected_codes:
                self.assertIn(code, by_code, f"Expected lint rule '{code}' not triggered")

            self.assertEqual(by_code["badge/shields-base64"]["level"], "error")
            # Verify the properly pinned attestation in README.zh-CN.md did NOT trigger trust/unpinned-attestation
            zh_unpinned = [
                f for f in report["findings"]
                if f["code"] == "trust/unpinned-attestation" and f["file"] == "README.zh-CN.md"
            ]
            self.assertEqual(zh_unpinned, [])

    def test_make_contributors_merge_extra_show_types_and_emit_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            primary = root / "primary.json"
            primary.write_text(
                json.dumps([{"login": "alice", "types": ["code"]}, {"login": "bob", "types": ["code"]}]),
                encoding="utf-8",
            )
            extra = root / ".all-contributorsrc"
            extra.write_text(
                json.dumps(
                    {
                        "contributors": [
                            {"login": "Alice", "contributions": ["doc", "design"]},
                            {"login": "dana", "name": "Dana Lin", "contributions": ["translation", "ideas"]},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            out_svg = root / "contributors.svg"
            with redirect_stdout(io.StringIO()):
                rc = make_contributors.main(
                    [
                        "--input",
                        str(primary),
                        "--merge-extra",
                        str(extra),
                        "--show-types",
                        "--offline-placeholder",
                        "--out",
                        str(out_svg),
                    ]
                )
            self.assertEqual(rc, 0)
            svg_text = out_svg.read_text(encoding="utf-8")
            ET.fromstring(svg_text)
            self.assertIn('data-login="alice"', svg_text)
            self.assertIn('data-login="dana"', svg_text)
            # Case-insensitive dedup: alice appears once, with unioned pure-SVG type micro-badges (CD, DC, DS)
            self.assertEqual(svg_text.count('data-login="alice"'), 1)
            for badge_code in ("CD", "DC", "DS", "TR", "ID"):
                self.assertIn(f">{badge_code}</text>", svg_text)

            buf_md = io.StringIO()
            with redirect_stdout(buf_md):
                rc_md = make_contributors.main(
                    [
                        "--input",
                        str(primary),
                        "--merge-extra",
                        str(extra),
                        "--show-types",
                        "--emit-markdown",
                    ]
                )
            self.assertEqual(rc_md, 0)
            md_out = buf_md.getvalue()
            self.assertIn("<table>", md_out)
            self.assertIn("Dana Lin", md_out)
            self.assertIn("<code>translation</code>", md_out)
            self.assertIn("<code>design</code>", md_out)

    def test_make_gif_webp_and_mp4_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_webp = Path(tmp) / "demo.webp"
            buf_w = io.StringIO()
            with redirect_stdout(buf_w):
                rc_w = make_gif.main(
                    ["--input", "in.mp4", "--out", str(out_webp), "--format", "webp", "--profile", "hero", "--dry-run", "--json"]
                )
            self.assertEqual(rc_w, 0)
            payload_w = json.loads(buf_w.getvalue())
            self.assertTrue(payload_w["webp"]["dryRun"])
            self.assertEqual(payload_w["webp"]["format"], "webp")
            self.assertIn("libwebp", " ".join(payload_w["webp"]["commands"][0]))
            self.assertEqual(payload_w["webp"]["budgetTarget"]["softBudgetMB"], 1.5)
            self.assertFalse(out_webp.exists())

            out_mp4 = Path(tmp) / "demo-web.mp4"
            buf_m = io.StringIO()
            with redirect_stdout(buf_m):
                rc_m = make_gif.main(
                    ["--input", "in.mp4", "--out", str(out_mp4), "--format", "mp4", "--profile", "feature", "--dry-run", "--json"]
                )
            self.assertEqual(rc_m, 0)
            payload_m = json.loads(buf_m.getvalue())
            self.assertTrue(payload_m["mp4"]["dryRun"])
            self.assertEqual(payload_m["mp4"]["format"], "mp4")
            cmd_str = " ".join(payload_m["mp4"]["commands"][0])
            self.assertIn("libx264", cmd_str)
            self.assertIn("yuv420p", cmd_str)
            self.assertIn("+faststart", cmd_str)
            self.assertFalse(out_mp4.exists())

    def test_p1_regressions_comments_toml_extras_init_and_subtitle(self) -> None:
        # 1. Python 3.10 TOML fallback handles multi-line arrays & PEP 508 extras brackets
        raw_toml = (
            "[project]\n"
            'name = "demo-extra"\n'
            "dependencies = [\n"
            '  "requests[socks]>=2.31",\n'
            '  "pydantic[email]>=2.0",\n'
            "]\n"
            "[tool.readme-craft]\n"
            "disabled_rules = [\n"
            '  "badge/static-shields",\n'
            '  "prose/hardcoded-stars",\n'
            "]\n"
        )
        parsed = scan_repo._parse_toml_fallback(raw_toml)
        self.assertEqual(parsed["project"]["dependencies"], ["requests[socks]>=2.31", "pydantic[email]>=2.0"])
        lint_cfg = lint_readme._parse_toml_tool_readme_craft_fallback(raw_toml)
        self.assertEqual(lint_cfg["disabled_rules"], ["badge/static-shields", "prose/hardcoded-stars"])

        # 2. Inline code containing HTML comments & commented-out HTML do not trigger false lint errors
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Clean Comments\n\n"
                "Document inline `<!-- readme-craft-disable-next-line html/unclosed-tag -->` and `<details>` / `<picture>` safely.\n\n"
                "<!--\n"
                "<picture><img src=\"docs/assets/does-not-exist.png\" alt=\"commented\" /></picture>\n"
                "-->\n",
                encoding="utf-8",
            )
            findings, _, _ = lint_readme.audit_single_readme(root / "README.md", root)
            self.assertEqual(findings, [])

        # 3. init_readme strips dependencies-zero.svg from flagship-visual README when zero_deps is False
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text('[project]\nname = "has-deps"\ndependencies = ["httpx>=0.27"]\n', encoding="utf-8")
            init_readme.scaffold_repo(root, template="flagship-visual", bilingual=True)
            self.assertNotIn("dependencies-zero.svg", (root / "README.md").read_text(encoding="utf-8"))
            self.assertNotIn("dependencies-zero.svg", (root / "README.zh-CN.md").read_text(encoding="utf-8"))
            self.assertFalse((root / "docs" / "assets" / "badges" / "dependencies-zero.svg").exists())
            # Also verify default scaffold uses frameless brand-mark (fill="none")
            self.assertIn('fill="none"', (root / "docs" / "assets" / "icon-dark.svg").read_text(encoding="utf-8"))

        # 4. make_icon does not stamp readme-craft's own tagline onto user Social Previews when --subtitle is omitted
        with tempfile.TemporaryDirectory() as tmp:
            kit_dir = Path(tmp) / "kit"
            make_icon.export_brand_kit(kit_dir, preset="prism", palette="cyan", title="UserApp")
            sp_svg = (kit_dir / "social-preview.svg").read_text(encoding="utf-8")
            self.assertNotIn("High-conversion, timeout-free GitHub README kit", sp_svg)


if __name__ == "__main__":
    unittest.main()
