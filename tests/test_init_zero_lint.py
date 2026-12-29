"""Zero-lint-error and high-score tests for `readme-craft init` scaffolding."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

import init_readme  # noqa: E402
import lint_readme  # noqa: E402
import score_readme  # noqa: E402


def _seed_repo(root: Path, *, name: str = "my-demo") -> None:
    (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(
        "[project]\n"
        f'name = "{name}"\n'
        'version = "0.1.0"\n'
        'description = "Deterministic local demo toolkit"\n'
        'requires-python = ">=3.10"\n'
        "dependencies = []\n",
        encoding="utf-8",
    )
    workflows = root / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text("name: CI\non: [push]\n", encoding="utf-8")


def _run_strict_lint(root: Path) -> tuple[int, str]:
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(buf):
        rc = lint_readme.main([str(root), "--strict"])
    return rc, buf.getvalue()


class TestInitZeroLint(unittest.TestCase):
    def test_all_templates_bilingual_pass_strict_lint_and_score(self) -> None:
        for template in init_readme.TEMPLATES:
            with self.subTest(template=template), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                _seed_repo(root)
                init_readme.scaffold_repo(
                    root,
                    template=template,
                    bilingual=True,
                    with_llms_txt=True,
                )
                rc, output = _run_strict_lint(root)
                self.assertEqual(rc, 0, f"{template} failed strict lint:\n{output}")
                self.assertIn("0 error(s), 0 warning(s)", output)

                report = score_readme.score_repository(root)
                min_score = 95 if template == "flagship-visual" else 90
                self.assertGreaterEqual(
                    report["score"],
                    min_score,
                    f"{template} scored {report['score']}: {report['lint_summary']}",
                )

    def test_all_templates_english_only_pass_strict_lint(self) -> None:
        for template in init_readme.TEMPLATES:
            with self.subTest(template=template), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                _seed_repo(root)
                init_readme.scaffold_repo(root, template=template, bilingual=False)
                rc, output = _run_strict_lint(root)
                self.assertEqual(rc, 0, f"{template} (English-only) failed strict lint:\n{output}")
                self.assertIn("0 error(s), 0 warning(s)", output)
                readme = (root / "README.md").read_text(encoding="utf-8")
                self.assertNotIn("README.zh-CN.md", readme)

    def test_scaffold_empty_directory_without_license_passes_strict_lint(self) -> None:
        for template in init_readme.TEMPLATES:
            with self.subTest(template=template), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                init_readme.scaffold_repo(root, template=template, bilingual=True, with_llms_txt=False)
                rc, output = _run_strict_lint(root)
                self.assertEqual(rc, 0, f"{template} (empty repo) failed strict lint:\n{output}")
                self.assertNotIn("](LICENSE)", (root / "README.md").read_text(encoding="utf-8"))

    def test_dry_run_on_missing_directory_is_non_mutating(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "brand-new-repo"
            report = init_readme.scaffold_repo(
                root,
                template="flagship-visual",
                bilingual=True,
                with_llms_txt=True,
                dry_run=True,
            )
            self.assertTrue(report["dryRun"])
            self.assertFalse(root.exists())
            self.assertIn("README.md", report["written"])
            self.assertIn("README.zh-CN.md", report["written"])
            self.assertIn("llms.txt", report["written"])
            for key in ("dryRun", "target", "template", "archifyPreset", "metadata", "written", "skipped"):
                self.assertIn(key, report)

    def test_mixed_case_project_name_produces_matching_anchors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_repo(root, name="My_Cool-Tool")
            init_readme.scaffold_repo(
                root,
                template="flagship-visual",
                bilingual=True,
                with_llms_txt=True,
            )
            en_readme = (root / "README.md").read_text(encoding="utf-8")
            zh_readme = (root / "README.zh-CN.md").read_text(encoding="utf-8")
            self.assertIn("#why-my_cool-tool", en_readme)
            self.assertNotIn("#why-project-name", en_readme)
            self.assertIn("#为什么选择-my_cool-tool", zh_readme)
            self.assertNotIn("#为什么选择-project-name", zh_readme)

            rc, output = _run_strict_lint(root)
            self.assertEqual(rc, 0, output)
            self.assertNotIn("link/missing-anchor", output)


if __name__ == "__main__":
    unittest.main()
