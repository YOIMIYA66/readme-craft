"""Comprehensive unit and behavioral tests for score_readme.py and fix_readme.py (stdlib only)."""

from __future__ import annotations

import hashlib
import io
import json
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

import fix_readme  # noqa: E402
import lint_readme  # noqa: E402
import make_badges  # noqa: E402
import make_banner  # noqa: E402
import score_readme  # noqa: E402


def _snapshot_tree(root: Path) -> dict[str, tuple[str, int]]:
    """Capture relative paths -> (sha256, mtime_ns) for dry-run nonmutation assertions."""
    snap: dict[str, tuple[str, int]] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            snap[rel] = (digest, p.stat().st_mtime_ns)
    return snap


def _build_flagship_repo(root: Path) -> None:
    """Create a clean, flagship readme-craft-grade repository fixture."""
    (root / "LICENSE").write_text("MIT License\n\nPermission is hereby granted, free of charge.\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(
        '[build-system]\nrequires = ["setuptools"]\n\n'
        '[project]\nname = "demo-kit"\nversion = "1.2.0"\n'
        'description = "Fast zero-dependency developer CLI toolkit"\n'
        'requires-python = ">=3.10"\ndependencies = []\n',
        encoding="utf-8",
    )
    (root / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
    (root / ".github" / "workflows" / "ci.yml").write_text("name: CI\non: [push]\n", encoding="utf-8")
    (root / "llms.txt").write_text("# demo-kit\n\n> Fast zero-dependency developer CLI toolkit.\n", encoding="utf-8")

    assets = root / "docs" / "assets"
    badges = assets / "badges"
    badges.mkdir(parents=True, exist_ok=True)

    (assets / "cover-dark.svg").write_text(
        make_banner.render_cover_svg(title="demo-kit", subtitle="Zero-dep CLI", theme="dark"),
        encoding="utf-8",
    )
    (assets / "cover-light.svg").write_text(
        make_banner.render_cover_svg(title="demo-kit", subtitle="Zero-dep CLI", theme="light"),
        encoding="utf-8",
    )
    (badges / "license-mit.svg").write_text(
        make_badges.render_badge_svg(label="License", message="MIT", color="#2ea44f"),
        encoding="utf-8",
    )
    (badges / "python-3-10.svg").write_text(
        make_badges.render_badge_svg(label="Python", message="3.10+", color="#0969da"),
        encoding="utf-8",
    )

    (root / "README.md").write_text(
        """<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg" />
  <img src="docs/assets/cover-light.svg" alt="demo-kit — Fast zero-dependency developer CLI toolkit" width="100%" />
</picture>

<p>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
</p>

</div>

`demo-kit` helps engineering teams ship reliable, zero-dependency Python CLIs with fast local checks and reproducible artifacts.

> **AI agents:** see [llms.txt](llms.txt) for a concise structured index.

## Quick Start

```bash
pip install demo-kit
demo-kit --help
```

## Capabilities

| Feature | Benefit |
| :--- | :--- |
| Zero Dependencies | Pure Python 3.10+ stdlib |
| Dual-Theme Visuals | Crisp GitHub Light & Dark parity |

## Verification

```bash
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
""",
        encoding="utf-8",
    )


def _build_poor_repo(root: Path) -> None:
    """Create a minimal poor README with broken links, shields.io, secret/path leak, and no visuals."""
    fake_token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1L2"
    fake_local_path = "C:/Users/alice/dev/secret-project/config.json"
    (root / "pyproject.toml").write_text(
        '[project]\nname = "leaky-app"\nversion = "0.1.0"\ndependencies = ["requests>=2.0"]\n',
        encoding="utf-8",
    )
    (root / "README.md").write_text(
        f"""# leaky-app

Zero dependencies tool.

![Build](https://img.shields.io/badge/Build-Passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)
![Version](https://img.shields.io/badge/Version-0.1.0-orange)
![](https://capsule-render.vercel.app/api?type=waving&text=leaky)

See [missing guide](docs/NO_SUCH_FILE.md) and [broken](#does-not-exist).

Open in [Cursor](cursor://install-mcp?name=leaky).

```
echo hello
```

Config path: {fake_local_path}
Token example: {fake_token}
""",
        encoding="utf-8",
    )


class TestScoreReadme(unittest.TestCase):
    def test_grade_boundaries(self) -> None:
        self.assertEqual(score_readme.grade_for_score(100), "S")
        self.assertEqual(score_readme.grade_for_score(95), "S")
        self.assertEqual(score_readme.grade_for_score(94), "A+")
        self.assertEqual(score_readme.grade_for_score(90), "A+")
        self.assertEqual(score_readme.grade_for_score(89), "A")
        self.assertEqual(score_readme.grade_for_score(85), "A")
        self.assertEqual(score_readme.grade_for_score(84), "B+")
        self.assertEqual(score_readme.grade_for_score(78), "B+")
        self.assertEqual(score_readme.grade_for_score(77), "B")
        self.assertEqual(score_readme.grade_for_score(70), "B")
        self.assertEqual(score_readme.grade_for_score(69), "C")
        self.assertEqual(score_readme.grade_for_score(55), "C")
        self.assertEqual(score_readme.grade_for_score(54), "D")
        self.assertEqual(score_readme.grade_for_score(0), "D")

    def test_poor_vs_flagship_separation_and_caps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_poor, tempfile.TemporaryDirectory() as tmp_good:
            poor_root = Path(tmp_poor)
            good_root = Path(tmp_good)
            _build_poor_repo(poor_root)
            _build_flagship_repo(good_root)

            poor = score_readme.score_repository(poor_root)
            good = score_readme.score_repository(good_root)

            # Bounds & dimension max sum == 100
            self.assertEqual(sum(d["max"] for d in good["dimensions"]), 100)
            self.assertEqual(len(good["dimensions"]), 6)
            self.assertGreaterEqual(poor["score"], 0)
            self.assertLessEqual(poor["score"], 50)  # Secret leak cap
            self.assertEqual(poor["grade"], "D")
            self.assertEqual(poor["score_cap"], 50)

            self.assertGreaterEqual(good["score"], 95)
            self.assertLessEqual(good["score"], 100)
            self.assertIn(good["grade"], ("S", "A+"))

            # Verify false zero_deps claim & recommendations ranking
            poor_rec_ids = [r["id"] for r in poor["recommendations"]]
            self.assertIn("redact-sanitization-leaks", poor_rec_ids)
            self.assertIn("fix-zero-deps-claim", poor_rec_ids)
            self.assertIn("migrate-static-shields", poor_rec_ids)
            self.assertIn("fix-broken-links", poor_rec_ids)
            gains = [r["gain"] for r in poor["recommendations"]]
            self.assertEqual(gains, sorted(gains, reverse=True))

    def test_score_readme_craft_itself(self) -> None:
        report = score_readme.score_repository(REPO_ROOT)
        self.assertGreaterEqual(report["score"], 90)
        self.assertIn(report["grade"], ("S", "A+"))
        self.assertFalse(report["remote"])
        self.assertEqual(report["lint_summary"]["error_count"], 0)
        self.assertEqual(sum(d["max"] for d in report["dimensions"]), 100)

    def test_remote_spec_parsing_and_mocked_github_tree_scoring(self) -> None:
        self.assertTrue(score_readme.is_remote_repo_spec("YOIMIYA66/readme-craft"))
        self.assertTrue(score_readme.is_remote_repo_spec("https://github.com/YOIMIYA66/readme-craft"))
        self.assertTrue(score_readme.is_remote_repo_spec("https://github.com/YOIMIYA66/readme-craft.git"))
        self.assertTrue(score_readme.is_remote_repo_spec("https://github.com/YOIMIYA66/readme-craft/tree/main"))
        self.assertFalse(score_readme.is_remote_repo_spec("."))
        self.assertFalse(score_readme.is_remote_repo_spec(str(REPO_ROOT)))
        self.assertFalse(score_readme.is_remote_repo_spec("./relative/path"))

        self.assertEqual(score_readme.parse_remote_repo_spec("https://github.com/acme/widget.git"), "acme/widget")
        self.assertEqual(score_readme.parse_remote_repo_spec("acme/widget/"), "acme/widget")

        remote_readme = (
            "<div align=\"center\">\n\n"
            "<picture>\n"
            "  <source media=\"(prefers-color-scheme: dark)\" srcset=\"docs/assets/hero-dark.png\" />\n"
            "  <source media=\"(prefers-color-scheme: light)\" srcset=\"docs/assets/hero-light.png\" />\n"
            "  <img src=\"docs/assets/hero-light.png\" alt=\"acme/widget — Reliable cloud CLI\" width=\"100%\" />\n"
            "</picture>\n\n"
            "</div>\n\n"
            "`widget` streamlines deployment pipelines with zero configuration drift and instant local validation.\n\n"
            "See [CI workflow](.github/workflows/ci.yml) and [guide](docs/GUIDE.md).\n\n"
            "## Quick Start\n\n"
            "```bash\n"
            "pip install widget\n"
            "```\n\n"
            "## Verification\n\n"
            "```bash\n"
            "pytest\n"
            "```\n\n"
            "## License\n\n"
            "[MIT](LICENSE)\n"
        ).encode("utf-8")

        fake_meta = {
            "full_name": "acme/widget",
            "default_branch": "main",
            "description": "Reliable cloud CLI",
            "license": {"spdx_id": "MIT"},
            "stargazers_count": 420,
            "html_url": "https://github.com/acme/widget",
        }
        fake_tree = {
            "tree": [
                {"path": "README.md", "type": "blob", "size": len(remote_readme)},
                {"path": "LICENSE", "type": "blob", "size": 100},
                {"path": "llms.txt", "type": "blob", "size": 80},
                {"path": "docs/GUIDE.md", "type": "blob", "size": 300},
                {"path": "docs/assets/hero-dark.png", "type": "blob", "size": 12000},
                {"path": "docs/assets/hero-light.png", "type": "blob", "size": 12000},
                {"path": ".github/workflows/ci.yml", "type": "blob", "size": 250},
            ]
        }
        raw_files = {
            "README.md": remote_readme,
            "LICENSE": b"MIT License\nPermission is hereby granted, free of charge.\n",
            "llms.txt": b"# widget\n\n> Reliable cloud CLI.\n",
            ".github/workflows/ci.yml": b"name: CI\non: [push]\n",
        }

        def _fake_api(endpoint: str, *, timeout: float = 15.0):
            if endpoint == "repos/acme/widget":
                return fake_meta
            if endpoint.startswith("repos/acme/widget/git/trees/"):
                return fake_tree
            raise AssertionError(f"Unexpected GitHub API call: {endpoint}")

        def _fake_raw(repo_slug: str, branch: str, rel_path: str, *, timeout: float = 15.0):
            self.assertEqual(repo_slug, "acme/widget")
            self.assertEqual(branch, "main")
            return raw_files.get(rel_path)

        with mock.patch.object(score_readme, "_github_api_json", side_effect=_fake_api), mock.patch.object(
            score_readme, "_raw_github_fetch", side_effect=_fake_raw
        ):
            report = score_readme.score_repository("https://github.com/acme/widget")

        self.assertTrue(report["remote"])
        self.assertEqual(report["repo"], "acme/widget")
        # Un-downloaded PNGs, docs/GUIDE.md, and .github/workflows/ci.yml must NOT trigger false missing-file errors!
        missing_findings = [
            f for f in report["lint_summary"]["findings"] if f["code"] == "link/missing-file"
        ]
        self.assertEqual(missing_findings, [])
        self.assertGreaterEqual(report["score"], 95)

    def test_cli_formats_svg_badge_and_min_score_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build_flagship_repo(root)
            svg_stem = root / "out" / "score-card"
            badge_path = root / "out" / "score-badge.svg"

            # JSON format + SVG + Badge exports + passing min-score
            buf_json = io.StringIO()
            with redirect_stdout(buf_json):
                rc_ok = score_readme.main(
                    [
                        str(root),
                        "--format",
                        "json",
                        "--svg-out",
                        str(svg_stem),
                        "--theme",
                        "both",
                        "--badge-out",
                        str(badge_path),
                        "--min-score",
                        "80",
                    ]
                )
            self.assertEqual(rc_ok, 0)
            payload = json.loads(buf_json.getvalue())
            self.assertGreaterEqual(payload["score"], 90)
            self.assertIn("dimensions", payload)
            self.assertIn("recommendations", payload)
            self.assertIn("lint_summary", payload)

            # Both dark & light Score Card SVGs + Badge SVG exist, < 6 KB, valid XML, and pass lint_readme SVG audit!
            dark_svg = Path(f"{svg_stem.as_posix()}-dark.svg")
            light_svg = Path(f"{svg_stem.as_posix()}-light.svg")
            for svg_p in (dark_svg, light_svg, badge_path):
                self.assertTrue(svg_p.is_file(), f"Missing generated SVG: {svg_p}")
                raw = svg_p.read_text(encoding="utf-8")
                self.assertLess(len(raw.encode("utf-8")), 6 * 1024)
                ET.fromstring(raw)  # Valid XML
                self.assertNotIn("<foreignObject", raw)
            svg_findings = lint_readme.audit_referenced_svgs({dark_svg, light_svg, badge_path}, root)
            self.assertEqual(svg_findings, [])

            # Markdown format
            buf_md = io.StringIO()
            with redirect_stdout(buf_md):
                rc_md = score_readme.main([str(root), "--format", "markdown"])
            self.assertEqual(rc_md, 0)
            md_out = buf_md.getvalue()
            self.assertIn("## README Health Audit", md_out)
            self.assertIn("| Dimension | Score | Status |", md_out)
            self.assertIn("readme-craft", md_out)

            # Failing --min-score gate
            buf_fail = io.StringIO()
            with redirect_stdout(buf_fail):
                rc_fail = score_readme.main([str(root), "--min-score", "101", "--no-color"])
            self.assertEqual(rc_fail, 1)


class TestCompareReadmes(unittest.TestCase):
    def test_compare_reports_rows_alignment_and_tie(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_a, tempfile.TemporaryDirectory() as tmp_b:
            a_root = Path(tmp_a)
            b_root = Path(tmp_b)
            _build_flagship_repo(a_root)
            _build_poor_repo(b_root)
            rep_a = score_readme.score_repository(a_root)
            rep_b = score_readme.score_repository(b_root)

            cmp = score_readme.compare_reports(rep_a, rep_b)
            self.assertEqual(set(cmp), {"a", "b", "scoreA", "scoreB", "delta", "leader", "rows"})
            self.assertIs(cmp["a"], rep_a)
            self.assertIs(cmp["b"], rep_b)
            self.assertEqual(cmp["scoreA"], int(rep_a["score"]))
            self.assertEqual(cmp["scoreB"], int(rep_b["score"]))
            self.assertEqual(cmp["delta"], cmp["scoreA"] - cmp["scoreB"])
            self.assertGreater(cmp["delta"], 0)
            self.assertEqual(cmp["leader"], "a")
            self.assertEqual(len(cmp["rows"]), 6)
            self.assertEqual(
                [row["id"] for row in cmp["rows"]],
                [d["id"] for d in rep_a["dimensions"]],
            )
            for row in cmp["rows"]:
                self.assertEqual(
                    set(row),
                    {"id", "label", "aScore", "aMax", "bScore", "bMax", "delta", "winner"},
                )
                self.assertEqual(row["delta"], row["aScore"] - row["bScore"])
                ratio_a = row["aScore"] / row["aMax"]
                ratio_b = row["bScore"] / row["bMax"]
                expected = "a" if ratio_a > ratio_b else ("b" if ratio_a < ratio_b else "tie")
                self.assertEqual(row["winner"], expected)

            tie = score_readme.compare_reports(rep_a, rep_a)
            self.assertEqual(tie["delta"], 0)
            self.assertEqual(tie["leader"], "tie")
            self.assertTrue(all(row["winner"] == "tie" and row["delta"] == 0 for row in tie["rows"]))

    def test_format_compare_text_and_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_a, tempfile.TemporaryDirectory() as tmp_b:
            a_root = Path(tmp_a)
            b_root = Path(tmp_b)
            _build_flagship_repo(a_root)
            _build_poor_repo(b_root)
            cmp = score_readme.compare_reports(
                score_readme.score_repository(a_root),
                score_readme.score_repository(b_root),
            )

            txt_unicode = score_readme.format_compare_text(cmp, use_color=False, unicode_bars=True)
            self.assertIn("readme-craft compare", txt_unicode)
            self.assertIn("Delta (A - B)", txt_unicode)
            self.assertIn("Winner", txt_unicode)
            self.assertIn("█", txt_unicode)
            self.assertNotIn("\x1b[", txt_unicode)
            for dim in cmp["a"]["dimensions"]:
                self.assertIn(dim["label"], txt_unicode)

            txt_ascii_color = score_readme.format_compare_text(cmp, use_color=True, unicode_bars=False)
            self.assertIn("#", txt_ascii_color)
            self.assertNotIn("█", txt_ascii_color)
            self.assertIn("\x1b[", txt_ascii_color)

            md = score_readme.format_compare_markdown(cmp)
            self.assertIn("## README Health Head-to-Head", md)
            self.assertIn("| **Score** |", md)
            self.assertIn("| **Delta (A - B)** |", md)
            self.assertIn("### Dimension Breakdown", md)
            self.assertIn("| Dimension | A | B | Winner |", md)
            for dim in cmp["a"]["dimensions"]:
                self.assertIn(f"| {dim['label']} |", md)

    def test_cli_compare_text_json_markdown_tie_and_min_score(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_a, tempfile.TemporaryDirectory() as tmp_b:
            a_root = Path(tmp_a)
            b_root = Path(tmp_b)
            _build_flagship_repo(a_root)
            _build_poor_repo(b_root)

            # Text format
            buf_text = io.StringIO()
            with redirect_stdout(buf_text):
                rc_text = score_readme.main(
                    [str(a_root), "--compare", str(b_root), "--format", "text", "--no-color"]
                )
            self.assertEqual(rc_text, 0)
            text_out = buf_text.getvalue()
            self.assertIn("readme-craft compare", text_out)
            self.assertIn("Delta (A - B)", text_out)

            # JSON format + primary-target badge export + passing min-score
            badge_path = a_root / "out" / "compare-badge.svg"
            buf_json = io.StringIO()
            with redirect_stdout(buf_json):
                rc_json = score_readme.main(
                    [
                        str(a_root),
                        "--compare",
                        str(b_root),
                        "--format",
                        "json",
                        "--badge-out",
                        str(badge_path),
                        "--min-score",
                        "80",
                    ]
                )
            self.assertEqual(rc_json, 0)
            payload = json.loads(buf_json.getvalue())
            self.assertEqual(payload["mode"], "compare")
            self.assertEqual(payload["scoreA"], int(payload["a"]["score"]))
            self.assertEqual(payload["scoreB"], int(payload["b"]["score"]))
            self.assertEqual(payload["delta"], payload["scoreA"] - payload["scoreB"])
            self.assertEqual(payload["leader"], "a")
            self.assertEqual(len(payload["rows"]), 6)
            self.assertEqual(payload["badge_output"], badge_path.as_posix())
            self.assertTrue(badge_path.is_file())

            # Markdown format
            buf_md = io.StringIO()
            with redirect_stdout(buf_md):
                rc_md = score_readme.main([str(a_root), "--compare", str(b_root), "--format", "markdown"])
            self.assertEqual(rc_md, 0)
            md_out = buf_md.getvalue()
            self.assertIn("## README Health Head-to-Head", md_out)
            self.assertIn("Delta (A - B)", md_out)

            # Tie case (--json alias)
            buf_tie = io.StringIO()
            with redirect_stdout(buf_tie):
                rc_tie = score_readme.main([str(a_root), "--compare", str(a_root), "--json"])
            self.assertEqual(rc_tie, 0)
            tie_payload = json.loads(buf_tie.getvalue())
            self.assertEqual(tie_payload["mode"], "compare")
            self.assertEqual(tie_payload["delta"], 0)
            self.assertEqual(tie_payload["leader"], "tie")
            self.assertTrue(all(row["winner"] == "tie" for row in tie_payload["rows"]))

            # --min-score still gates on the PRIMARY target (poor A, flagship B fails)
            buf_gate = io.StringIO()
            with redirect_stdout(buf_gate):
                rc_gate = score_readme.main(
                    [str(b_root), "--compare", str(a_root), "--min-score", "80", "--format", "json"]
                )
            self.assertEqual(rc_gate, 1)
            gate_payload = json.loads(buf_gate.getvalue())
            self.assertEqual(gate_payload["leader"], "b")


class TestFixReadme(unittest.TestCase):
    def _build_fixable_repo(self, root: Path) -> None:
        (root / "LICENSE").write_text("MIT License\n\nPermission is hereby granted, free of charge.\n", encoding="utf-8")
        (root / "pyproject.toml").write_text(
            '[build-system]\nrequires = ["setuptools"]\n\n'
            '[project]\nname = "fix-demo"\nversion = "2.0.0"\n'
            'description = "Auto-fix verification fixture"\n'
            'requires-python = ">=3.10"\ndependencies = []\n',
            encoding="utf-8",
        )
        (root / "docs" / "assets").mkdir(parents=True, exist_ok=True)

        # Animated SVG missing prefers-reduced-motion
        (root / "docs" / "assets" / "pulse.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 60" width="200" height="60">\n'
            "  <style>\n"
            "    @keyframes glow { 0% { opacity: 0.4; } 100% { opacity: 1; } }\n"
            "    .dot { animation: glow 1.2s infinite alternate; }\n"
            "  </style>\n"
            '  <circle class="dot" cx="30" cy="30" r="10" fill="#0969da"/>\n'
            "</svg>\n",
            encoding="utf-8",
        )
        # SMIL-animated SVG missing prefers-reduced-motion
        (root / "docs" / "assets" / "spin.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">\n'
            '  <rect x="20" y="20" width="24" height="24" fill="#10b981">\n'
            '    <animateTransform attributeName="transform" type="rotate" from="0 32 32" to="360 32 32" dur="2s" repeatCount="indefinite"/>\n'
            "  </rect>\n"
            "</svg>\n",
            encoding="utf-8",
        )

        # README with static shields.io links, drifted marker blocks, animated SVGs, and a manual issue (cursor://)
        (root / "README.md").write_text(
            """# fix-demo

`fix-demo` demonstrates safe mechanical README auto-fixes without mutating user prose.

![License](https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10+-0969da?style=flat-square)
![Zero Deps](https://img.shields.io/static/v1?label=Dependencies&message=Zero&color=4f46e5)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pulse.svg" />
  <img src="docs/assets/spin.svg" alt="Animated demo stage" />
</picture>

Install in [Cursor](cursor://anysphere.cursor-deeplink/mcp/install?name=fix-demo).

## Contents

<!-- readme-craft:toc:start -->
- [Old Stale Heading](#old-stale-heading)
<!-- readme-craft:toc:end -->

## Quick Start

<!-- readme-craft:install:start -->
```bash
echo stale
```
<!-- readme-craft:install:end -->

## Verification

```bash
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
""",
            encoding="utf-8",
        )

    def test_dry_run_guarantees_zero_file_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_fixable_repo(root)
            before_snap = _snapshot_tree(root)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = fix_readme.main([str(root), "--with-llms-txt", "--dry-run", "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())

            after_snap = _snapshot_tree(root)
            self.assertEqual(before_snap, after_snap)
            self.assertFalse((root / "llms.txt").exists())
            self.assertFalse((root / "docs" / "assets" / "badges").exists())
            self.assertTrue(data["dryRun"])
            self.assertEqual(data["delta"], 0)
            self.assertGreaterEqual(len(data["actions"]), 5)  # 3 shields + 2 SVGs + sync + llms
            self.assertTrue(all(not a["applied"] for a in data["actions"]))

    def test_full_fix_improves_score_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_fixable_repo(root)

            buf_txt = io.StringIO()
            with redirect_stdout(buf_txt):
                rc = fix_readme.main([str(root), "--with-llms-txt"])
            self.assertEqual(rc, 0)
            txt_out = buf_txt.getvalue()
            self.assertIn("Score:", txt_out)
            self.assertIn("->", txt_out)
            self.assertIn("+", txt_out)

            # 1. Static shields migrated to offline local SVGs
            readme_text = (root / "README.md").read_text(encoding="utf-8")
            self.assertNotIn("img.shields.io", readme_text)
            self.assertIn("docs/assets/badges/license-mit.svg", readme_text)
            self.assertTrue((root / "docs" / "assets" / "badges" / "license-mit.svg").is_file())

            # 2. Both animated SVGs received prefers-reduced-motion and remain valid XML with 0 lint findings
            for svg_name in ("pulse.svg", "spin.svg"):
                svg_p = root / "docs" / "assets" / svg_name
                svg_txt = svg_p.read_text(encoding="utf-8")
                self.assertIn("prefers-reduced-motion", svg_txt)
                ET.fromstring(svg_txt)
            svg_findings = lint_readme.audit_referenced_svgs(
                {root / "docs" / "assets" / "pulse.svg", root / "docs" / "assets" / "spin.svg"},
                root,
            )
            self.assertEqual(svg_findings, [])

            # 3. Drifted TOC & install markers refreshed
            self.assertIn("- [Quick Start](#quick-start)", readme_text)
            self.assertIn("pip install fix-demo", readme_text)
            self.assertNotIn("Old Stale Heading", readme_text)

            # 4. Truthful starter llms.txt created strictly from scan_repo facts
            llms_p = root / "llms.txt"
            self.assertTrue(llms_p.is_file())
            llms_txt = llms_p.read_text(encoding="utf-8")
            self.assertIn("# fix-demo", llms_txt)
            self.assertIn("Auto-fix verification fixture", llms_txt)
            self.assertIn("MIT", llms_txt)
            self.assertIn("pip install fix-demo", llms_txt)

            # 5. User prose & custom URI left untouched, surfaced as manual suggestion
            self.assertIn("cursor://anysphere.cursor-deeplink", readme_text)

            # 6. Verify score measurably improved and second run is cleanly idempotent (0 actions)
            buf_json2 = io.StringIO()
            with redirect_stdout(buf_json2):
                rc2 = fix_readme.main([str(root), "--with-llms-txt", "--json"])
            self.assertEqual(rc2, 0)
            second = json.loads(buf_json2.getvalue())
            self.assertEqual(second["actions"], [])
            self.assertEqual(second["delta"], 0)
            self.assertGreaterEqual(second["after_score"], 90)
            manual_ids = [m["id"] for m in second["manual_suggestions"]]
            self.assertIn("fix-uri-attestation", manual_ids)

    def test_fix_before_after_json_delta_positive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_fixable_repo(root)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = fix_readme.main([str(root), "--with-llms-txt", "--json"])
            self.assertEqual(rc, 0)
            res = json.loads(buf.getvalue())
            self.assertGreater(res["after_score"], res["before_score"])
            self.assertEqual(res["delta"], res["after_score"] - res["before_score"])
            self.assertGreaterEqual(res["delta"], 10)

    def test_only_subset_and_existing_llms_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_fixable_repo(root)
            custom_llms = "# Custom Handcrafted llms.txt\n"
            (root / "llms.txt").write_text(custom_llms, encoding="utf-8")

            res = fix_readme.fix_repository(root, only={"motion", "llms"}, dry_run=False)
            self.assertEqual((root / "llms.txt").read_text(encoding="utf-8"), custom_llms)
            # Only motion should have run; shields and sync should be untouched
            self.assertTrue(all(a["fixer"] == "motion" for a in res["actions"]))
            self.assertEqual(len(res["actions"]), 2)
            self.assertIn("img.shields.io", (root / "README.md").read_text(encoding="utf-8"))

    def _build_alt_repo(self, root: Path) -> None:
        (root / "LICENSE").write_text("MIT License\n\nPermission is hereby granted, free of charge.\n", encoding="utf-8")
        assets = root / "docs" / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        for name in ("workflow-dark.svg", "cover-light.svg", "demo.svg"):
            (assets / name).write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 40" width="80" height="40">'
                '<rect width="80" height="40" fill="#0969da"/></svg>\n',
                encoding="utf-8",
            )
        (root / "README.md").write_text(
            """# alt-demo

`alt-demo` demonstrates safe mechanical alt text fixes without touching user prose or examples.

![](docs/assets/workflow-dark.svg)

![Existing custom alt](docs/assets/demo.svg)
<img src="docs/assets/cover-light.svg" alt="Keep me" width="120" />
<img src="docs/assets/demo.svg" alt="short" />

Inline example: `![](docs/assets/never-touch.svg)` and ``<img src="docs/assets/never-touch.svg">``

```markdown
![](docs/assets/never-touch.svg)
<img src="docs/assets/never-touch.svg" alt="" />
```

~~~html
<img src="docs/assets/never-touch.svg">
~~~

<!--
![](docs/assets/never-touch.svg)
<img src="docs/assets/never-touch.svg">
-->

<!-- <img src="docs/assets/never-touch.svg" alt=""> -->

<p align="center">
  <img src="docs/assets/cover-light.svg" width="100%" />
  <img src="docs/assets/demo.svg" alt="" />
  <img src='docs/assets/workflow-dark.svg' alt='   ' />
</p>
""",
            encoding="utf-8",
        )

    def test_derive_alt_from_src_labels_and_safety(self) -> None:
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/workflow-dark.svg"), "Architecture diagram")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/cover-light.svg?raw=1#top"), "Project cover banner")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/demo.svg"), "Product demo preview")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/hero-demo@2x.png"), "Product demo preview")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/brand-mark_en.svg"), "Project brand icon")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/icon-2x.svg"), "Project brand icon")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/contributors-dark.svg"), "Project contributors")
        self.assertEqual(fix_readme.derive_alt_from_src("star-history-light.svg"), "Star history chart")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/workflow_dark_2x.svg"), "Architecture diagram")
        self.assertEqual(fix_readme.derive_alt_from_src("docs/assets/my-cool_diagram.png"), "My cool diagram")
        for raw in ("[x].svg", "<bad>.svg", 'quote".svg', "a.svg", "docs/assets/x.svg", ""):
            alt = fix_readme.derive_alt_from_src(raw)
            self.assertGreaterEqual(len(alt), 6)
            for bad in '[]"<>':
                self.assertNotIn(bad, alt)

    def test_alt_fixer_dry_run_apply_lint_and_idempotence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_alt_repo(root)
            before_report = score_readme.score_repository(root)
            before_snap = _snapshot_tree(root)

            # Dry-run plans all 4 alt actions without mutating any file
            buf_dry = io.StringIO()
            with redirect_stdout(buf_dry):
                rc_dry = fix_readme.main([str(root), "--only", "alt", "--dry-run", "--json"])
            self.assertEqual(rc_dry, 0)
            dry_data = json.loads(buf_dry.getvalue())
            self.assertEqual(_snapshot_tree(root), before_snap)
            dry_actions = dry_data["actions"]
            self.assertEqual(len(dry_actions), 4)
            self.assertTrue(all(a["fixer"] == "alt" for a in dry_actions))
            self.assertTrue(all(a["applied"] is False for a in dry_actions))
            self.assertTrue(all(a["file"] == "README.md" for a in dry_actions))
            self.assertTrue(all("alt" in a["detail"] for a in dry_actions))
            self.assertEqual(dry_data["delta"], 0)

            # Applying fixes empty alt text, preserves existing prose/code/comments, and improves score
            res = fix_readme.fix_repository(root, only={"alt"}, dry_run=False)
            self.assertEqual(res["before_score"], before_report["score"])
            self.assertEqual(len(res["actions"]), 4)
            self.assertTrue(all(a["fixer"] == "alt" and a["applied"] is True for a in res["actions"]))
            self.assertGreater(res["after_score"], res["before_score"])
            self.assertEqual(res["delta"], res["after_score"] - res["before_score"])

            readme_text = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("![Architecture diagram](docs/assets/workflow-dark.svg)", readme_text)
            self.assertIn('<img src="docs/assets/cover-light.svg" width="100%" alt="Project cover banner" />', readme_text)
            self.assertIn('<img src="docs/assets/demo.svg" alt="Product demo preview" />', readme_text)
            self.assertIn("<img src='docs/assets/workflow-dark.svg' alt='Architecture diagram' />", readme_text)
            self.assertNotIn("![](docs/assets/workflow-dark.svg)", readme_text)
            self.assertNotIn('<img src="docs/assets/cover-light.svg" width="100%" />', readme_text)
            self.assertNotIn('<img src="docs/assets/demo.svg" alt="" />', readme_text)
            self.assertNotIn("<img src='docs/assets/workflow-dark.svg' alt='   ' />", readme_text)

            # Existing non-empty alt text, inline code, fenced blocks, and HTML comments are untouched
            untouched_snippets = (
                "![Existing custom alt](docs/assets/demo.svg)",
                'alt="Keep me"',
                'alt="short"',
                "`![](docs/assets/never-touch.svg)`",
                '``<img src="docs/assets/never-touch.svg">``',
                "```markdown\n![](docs/assets/never-touch.svg)\n<img src=\"docs/assets/never-touch.svg\" alt=\"\" />\n```",
                '~~~html\n<img src="docs/assets/never-touch.svg">\n~~~',
                "<!--\n![](docs/assets/never-touch.svg)\n<img src=\"docs/assets/never-touch.svg\">\n-->",
                '<!-- <img src="docs/assets/never-touch.svg" alt=""> -->',
            )
            for snippet in untouched_snippets:
                self.assertIn(snippet, readme_text)

            # Lint passes strictly after applying alt fixes
            findings, _, _ = lint_readme.audit_single_readme(root / "README.md", root)
            self.assertEqual(findings, [])
            buf_lint = io.StringIO()
            with redirect_stdout(buf_lint):
                rc_lint = lint_readme.main([str(root), "--strict"])
            self.assertEqual(rc_lint, 0)

            # Second run is cleanly idempotent
            again = fix_readme.fix_repository(root, only={"alt"}, dry_run=False, no_score=True)
            self.assertEqual(again["actions"], [])

    def test_alt_only_skips_other_fixers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            assets = root / "docs" / "assets"
            assets.mkdir(parents=True, exist_ok=True)
            animated_svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 40" width="80" height="40">\n'
                "  <style>@keyframes pulse { from { opacity: 0.4; } to { opacity: 1; } } .p { animation: pulse 1s infinite; }</style>\n"
                '  <rect class="p" width="80" height="40" fill="#0969da"/>\n'
                "</svg>\n"
            )
            svg_path = assets / "demo.svg"
            svg_path.write_text(animated_svg, encoding="utf-8")
            (root / "README.md").write_text(
                "# demo\n\n"
                "![License](https://img.shields.io/badge/License-MIT-blue)\n\n"
                "![](docs/assets/demo.svg)\n",
                encoding="utf-8",
            )

            res = fix_readme.fix_repository(root, only={"alt"}, dry_run=False, no_score=True)
            self.assertEqual(len(res["actions"]), 1)
            self.assertTrue(all(a["fixer"] == "alt" for a in res["actions"]))
            readme_text = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("img.shields.io", readme_text)
            self.assertIn("![Product demo preview](docs/assets/demo.svg)", readme_text)
            self.assertEqual(svg_path.read_text(encoding="utf-8"), animated_svg)

    def test_p1_security_and_edge_case_regressions(self) -> None:
        # 1. URL query/fragment accepted; dot-segment slugs rejected
        self.assertTrue(score_readme.is_remote_repo_spec("https://github.com/YOIMIYA66/readme-craft?tab=readme-ov-file"))
        self.assertEqual(
            score_readme.parse_remote_repo_spec("https://github.com/YOIMIYA66/readme-craft#readme"),
            "YOIMIYA66/readme-craft",
        )
        self.assertFalse(score_readme.is_remote_repo_spec("foo/.."))
        self.assertIsNone(score_readme.parse_remote_repo_spec("https://github.com/foo/.."))
        self.assertIsNone(score_readme.parse_remote_repo_spec("foo/."))

        # 2. Remote safe destination path rejects traversal & drive prefixes
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.assertIsNone(score_readme._safe_dest_path(base, ".github/workflows/../../../pwn.yml"))
            self.assertIsNone(score_readme._safe_dest_path(base, "C:/Windows/win.ini"))
            self.assertIsNone(score_readme._safe_dest_path(base, "/etc/passwd"))
            self.assertIsNotNone(score_readme._safe_dest_path(base, ".github/workflows/ci.yml"))
            with self.assertRaises(ValueError):
                score_readme._validate_git_ref("main/../secret")

        # 3. inject_reduced_motion_svg skips leading XML comment with <svg> and handles '>' in attr safely
        svg_comment = (
            '<?xml version="1.0"?>\n'
            "<!-- Generated <svg> helper -->\n"
            '<svg xmlns="http://www.w3.org/2000/svg" aria-label="54 -> 98" viewBox="0 0 100 40">\n'
            "  <style>@keyframes p{0%{opacity:.4}100%{opacity:1}}.a{animation:p 1s infinite}</style>\n"
            '  <circle class="a" cx="20" cy="20" r="8" fill="#0969da"/>\n'
            "</svg>\n"
        )
        fixed = fix_readme.inject_reduced_motion_svg(svg_comment)
        self.assertIsNotNone(fixed)
        assert fixed is not None
        # Must stay outside the leading comment and remain valid XML
        self.assertIn("<!-- Generated <svg> helper -->\n<svg", fixed)
        ET.fromstring(fixed)
        # Self-closing <svg/> safely returns None
        self.assertIsNone(fix_readme.inject_reduced_motion_svg('<svg xmlns="http://www.w3.org/2000/svg" style="animation:a 1s"/>'))

        # 4. shields migration must NOT mutate fenced code blocks, inline code, or suppressed lines
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rm = root / "README.md"
            rm.write_text(
                "# Demo\n\n"
                "![Live](https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square)\n\n"
                "<!-- readme-craft-disable-next-line badge/static-shields -->\n"
                "![Suppressed](https://img.shields.io/badge/Status-Suppressed-blue)\n\n"
                "Inline example: `https://img.shields.io/badge/Inline-Code-orange`\n\n"
                "```markdown\n"
                "![Fence](https://img.shields.io/badge/Fence-Example-red)\n"
                "```\n",
                encoding="utf-8",
            )
            res = fix_readme.fix_repository(root, only={"shields"}, dry_run=False, no_score=True)
            self.assertEqual(len(res["actions"]), 1)
            new_text = rm.read_text(encoding="utf-8")
            self.assertIn("docs/assets/badges/license-mit.svg", new_text)
            self.assertIn("https://img.shields.io/badge/Status-Suppressed-blue", new_text)
            self.assertIn("`https://img.shields.io/badge/Inline-Code-orange`", new_text)
            self.assertIn("https://img.shields.io/badge/Fence-Example-red", new_text)

        # 5. Local-path-only leak caps score at <= 74, and invalid --only returns exit code 2
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (root / "llms.txt").write_text("# Demo\n", encoding="utf-8")
            (root / "README.md").write_text(
                "# Demo\n\nFast CLI.\n\n```bash\npip install demo\n```\n\nLog at /Users/alice/private.log\n",
                encoding="utf-8",
            )
            rep = score_readme.score_repository(root)
            self.assertLessEqual(rep["score"], 74)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_bad = fix_readme.main([str(root), "--only", "unknown-fixer"])
            self.assertEqual(rc_bad, 2)


if __name__ == "__main__":
    unittest.main()
