"""Unit and behavioral tests for the public Python API (`readme_craft.api`, stdlib only)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import readme_craft  # noqa: E402

PUBLIC_FUNCTIONS = ("score", "compare", "lint", "fix", "scan", "setup_ci")


def _snapshot(root: Path) -> dict[str, bytes]:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


class TestPublicApiSurface(unittest.TestCase):
    def test_import_readme_craft_exposes_public_api(self) -> None:
        self.assertIsInstance(readme_craft.__version__, str)
        self.assertTrue(readme_craft.__version__.strip())
        for name in PUBLIC_FUNCTIONS:
            self.assertTrue(callable(getattr(readme_craft, name)), f"{name} must be callable")
        self.assertTrue({"__version__", *PUBLIC_FUNCTIONS} <= set(readme_craft.__all__))

    def test_scan_score_compare_lint_return_structured_dicts(self) -> None:
        scan_data = readme_craft.scan(REPO_ROOT)
        self.assertIsInstance(scan_data, dict)
        self.assertEqual(scan_data["name"], "readme-craft-kit")
        self.assertIn("README.md", scan_data["existing_readmes"])

        score_data = readme_craft.score(REPO_ROOT)
        self.assertIsInstance(score_data, dict)
        self.assertGreaterEqual(score_data["score"], 0)
        self.assertLessEqual(score_data["score"], 100)
        self.assertEqual(len(score_data["dimensions"]), 6)
        self.assertIn("grade", score_data)
        self.assertIn("recommendations", score_data)

        compare_data = readme_craft.compare(REPO_ROOT, REPO_ROOT)
        self.assertIsInstance(compare_data, dict)
        self.assertEqual(compare_data["scoreA"], compare_data["scoreB"])
        self.assertEqual(compare_data["delta"], 0)
        self.assertEqual(compare_data["leader"], "tie")
        self.assertEqual(len(compare_data["rows"]), 6)
        self.assertIn("a", compare_data)
        self.assertIn("b", compare_data)
        self.assertIn("markdown", compare_data)

        lint_data = readme_craft.lint(REPO_ROOT, strict=True)
        self.assertIsInstance(lint_data, dict)
        self.assertTrue(
            {"ok", "filesChecked", "svgsAudited", "errorCount", "warnCount", "findings"} <= set(lint_data)
        )
        self.assertIsInstance(lint_data["ok"], bool)
        self.assertIn("README.md", lint_data["filesChecked"])
        errors = [f for f in lint_data["findings"] if f["level"] == "error"]
        warns = [f for f in lint_data["findings"] if f["level"] == "warn"]
        self.assertEqual(lint_data["errorCount"], len(errors))
        self.assertEqual(lint_data["warnCount"], len(warns))
        self.assertEqual(lint_data["ok"], not (errors or warns))

    def test_fix_and_setup_ci_default_to_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme_path = root / "README.md"
            readme_path.write_text(
                "# api-demo\n\n"
                "![MIT](https://img.shields.io/badge/License-MIT-blue)\n\n"
                "A small demonstration repository for public API safety tests.\n",
                encoding="utf-8",
            )
            before = _snapshot(root)

            fix_result = readme_craft.fix(root)
            self.assertTrue(fix_result["dryRun"])
            self.assertEqual(_snapshot(root), before)

            ci_result = readme_craft.setup_ci(root)
            self.assertTrue(ci_result["dry_run"])
            self.assertFalse((root / ".github").exists())
            self.assertFalse((root / ".pre-commit-config.yaml").exists())
            self.assertEqual(_snapshot(root), before)

            applied = readme_craft.setup_ci(root, dry_run=False)
            self.assertFalse(applied["dry_run"])
            self.assertTrue((root / ".github" / "workflows" / "readme-audit.yml").is_file())
            self.assertTrue((root / ".pre-commit-config.yaml").is_file())

            fix_applied = readme_craft.fix(root, only=["shields"], dry_run=False, no_score=True)
            self.assertFalse(fix_applied["dryRun"])
            self.assertTrue(fix_applied["actions"])
            updated = readme_path.read_text(encoding="utf-8")
            self.assertNotIn("img.shields.io", updated)
            self.assertIn("docs/assets/badges/", updated)
            self.assertTrue((root / "docs" / "assets" / "badges").is_dir())

    def test_fix_rejects_empty_only_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# empty-only\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                readme_craft.fix(root, only=[])

    def test_scripts_share_version_resolution_from_version_helper(self) -> None:
        import _version
        import lint_readme
        import mcp_server
        import pr_comment
        import score_readme
        import setup_ci

        version = readme_craft.__version__
        self.assertEqual(Path(_version.__file__).resolve(), (SCRIPTS_DIR / "_version.py").resolve())
        self.assertEqual(_version.resolve_version(), version)
        self.assertEqual(score_readme.USER_AGENT, f"readme-craft-score/{version}")
        self.assertEqual(mcp_server.SERVER_VERSION, version)
        self.assertEqual(setup_ci.DEFAULT_PRE_COMMIT_REV, f"v{version}")
        self.assertEqual(pr_comment.USER_AGENT, f"readme-craft-pr-comment/{version}")
        sarif = lint_readme.format_sarif_report([], version=None)
        self.assertEqual(sarif["runs"][0]["tool"]["driver"]["version"], version)
        for mod in (score_readme, mcp_server, setup_ci, pr_comment, lint_readme):
            self.assertIs(mod.resolve_version, _version.resolve_version)

    def test_pyproject_declares_production_stable(self) -> None:
        raw = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('"Development Status :: 5 - Production/Stable"', raw)
        self.assertNotIn('"Development Status :: 4 - Beta"', raw)
        self.assertIn('"readme_craft._scripts" = ["*.py"]', raw)
        try:
            import tomllib
        except ImportError:
            tomllib = None
        if tomllib is not None:
            parsed = tomllib.loads(raw)
            classifiers = parsed["project"]["classifiers"]
            self.assertIn("Development Status :: 5 - Production/Stable", classifiers)


if __name__ == "__main__":
    unittest.main()
