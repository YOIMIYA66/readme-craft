"""Comprehensive unit and behavioral tests for readme-craft scripts & CLI (stdlib only)."""

from __future__ import annotations

import io
import json
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

import archify_bridge  # noqa: E402
import init_readme  # noqa: E402
import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import make_contributors  # noqa: E402
import make_gif  # noqa: E402
import make_icon  # noqa: E402
import make_star_history  # noqa: E402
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

    def test_scaffold_supports_all_6_templates(self) -> None:
        self.assertEqual(len(init_readme.TEMPLATES), 6)
        for tpl in ("ai-product-showcase", "cli-launchpad"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                res = init_readme.scaffold_repo(root, template=tpl, bilingual=True, dry_run=False)
                self.assertIn("README.md", res["written"])
                self.assertIn("README.zh-CN.md", res["written"])
                self.assertIn(res["archifyPreset"], archify_bridge.ARCHIFY_PRESETS)

    def test_unified_cli_help_and_version(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = rc_cli.main(["--version"])
        self.assertEqual(rc, 0)
        self.assertIn("1.2.0", buf.getvalue())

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


if __name__ == "__main__":
    unittest.main()
