"""Unit and behavioral tests for `readme-craft setup-ci` scaffolding (stdlib only)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

import setup_ci  # noqa: E402
import readme_craft  # noqa: E402
from readme_craft import cli as rc_cli  # noqa: E402

WORKFLOW_REL = Path(".github") / "workflows" / "readme-audit.yml"
PRECOMMIT_REL = Path(".pre-commit-config.yaml")


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = setup_ci.main(argv)
    return rc, out.getvalue(), err.getvalue()


class TestSetupCiDryRun(unittest.TestCase):
    def test_dry_run_creates_zero_files_and_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, out, _ = run_cli([str(root), "--dry-run", "--json"])
            self.assertEqual(rc, 0)
            self.assertFalse((root / ".github").exists())
            self.assertFalse((root / WORKFLOW_REL).exists())
            self.assertFalse((root / PRECOMMIT_REL).exists())

            summary = json.loads(out)
            self.assertTrue(summary["dry_run"])
            self.assertEqual(summary["target"], str(root))
            self.assertEqual(
                [f["path"] for f in summary["files"]],
                [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"],
            )
            self.assertEqual([f["status"] for f in summary["files"]], ["would_create", "would_create"])
            self.assertEqual(summary["created"], [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"])
            self.assertEqual(summary["updated"], [])
            self.assertEqual(summary["skipped"], [])

    def test_dry_run_on_missing_target_does_not_create_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "greenfield-repo"
            rc, out, _ = run_cli([str(missing), "--dry-run", "--json"])
            self.assertEqual(rc, 0)
            self.assertFalse(missing.exists())
            self.assertTrue(json.loads(out)["dry_run"])


class TestSetupCiDefaultRun(unittest.TestCase):
    def test_creates_workflow_and_pre_commit_with_expected_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, out, _ = run_cli([str(root), "--json"])
            self.assertEqual(rc, 0)
            summary = json.loads(out)
            self.assertFalse(summary["dry_run"])
            self.assertEqual(summary["updated"], [])
            self.assertEqual(summary["skipped"], [])
            self.assertEqual(
                summary["created"],
                [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"],
            )
            self.assertEqual(
                [f["status"] for f in summary["files"]],
                ["created", "created"],
            )

            workflow = (root / WORKFLOW_REL).read_text(encoding="utf-8")
            self.assertIn("actions/checkout@v7", workflow)
            self.assertIn("YOIMIYA66/readme-craft@v1", workflow)
            self.assertIn('mode: "score"', workflow)
            self.assertIn('min-score: "80"', workflow)
            self.assertIn('comment-pr: "true"', workflow)
            self.assertIn('strict: "true"', workflow)
            self.assertIn('path: "."', workflow)
            self.assertIn("workflow_dispatch:", workflow)
            self.assertIn("pull_request:", workflow)
            self.assertIn("push:", workflow)
            self.assertIn("contents: read", workflow)
            self.assertIn("pull-requests: write", workflow)
            for watched in (
                "README*.md",
                "docs/assets/**",
                "llms.txt",
                ".archify/**",
                "docs/archify/**",
            ):
                self.assertIn(watched, workflow)

            pre_commit = (root / PRECOMMIT_REL).read_text(encoding="utf-8")
            self.assertIn("https://github.com/YOIMIYA66/readme-craft", pre_commit)
            self.assertIn(f"rev: {setup_ci.DEFAULT_PRE_COMMIT_REV}", pre_commit)
            self.assertIn("id: readme-craft-lint", pre_commit)
            self.assertIn("id: readme-craft-sync-check", pre_commit)
            self.assertIn("# - id: readme-craft-score", pre_commit)

    def test_rerun_skips_existing_without_clobbering_then_force_updates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, _, _ = run_cli([str(root)])
            self.assertEqual(rc, 0)
            workflow_path = root / WORKFLOW_REL
            pre_commit_path = root / PRECOMMIT_REL

            custom_workflow = "# user custom workflow\n"
            custom_pre_commit = "# user custom hooks\n"
            workflow_path.write_text(custom_workflow, encoding="utf-8")
            pre_commit_path.write_text(custom_pre_commit, encoding="utf-8")

            rc_again, out_again, _ = run_cli([str(root), "--json"])
            self.assertEqual(rc_again, 0)
            skipped = json.loads(out_again)
            self.assertEqual(skipped["created"], [])
            self.assertEqual(skipped["updated"], [])
            self.assertEqual(
                skipped["skipped"],
                [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"],
            )
            self.assertEqual(
                [f["status"] for f in skipped["files"]],
                ["skipped_exists", "skipped_exists"],
            )
            self.assertEqual(workflow_path.read_text(encoding="utf-8"), custom_workflow)
            self.assertEqual(pre_commit_path.read_text(encoding="utf-8"), custom_pre_commit)

            rc_force, out_force, _ = run_cli([str(root), "--force", "--json"])
            self.assertEqual(rc_force, 0)
            forced = json.loads(out_force)
            self.assertEqual(forced["created"], [])
            self.assertEqual(
                forced["updated"],
                [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"],
            )
            self.assertEqual([f["status"] for f in forced["files"]], ["updated", "updated"])
            self.assertIn("YOIMIYA66/readme-craft@v1", workflow_path.read_text(encoding="utf-8"))
            self.assertIn("readme-craft-lint", pre_commit_path.read_text(encoding="utf-8"))

    def test_force_dry_run_reports_would_update_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / WORKFLOW_REL).parent.mkdir(parents=True)
            (root / WORKFLOW_REL).write_text("# keep\n", encoding="utf-8")
            rc, out, _ = run_cli([str(root), "--only", "workflow", "--force", "--dry-run", "--json"])
            self.assertEqual(rc, 0)
            summary = json.loads(out)
            self.assertEqual(summary["updated"], [".github/workflows/readme-audit.yml"])
            self.assertEqual(summary["files"][0]["status"], "would_update")
            self.assertEqual((root / WORKFLOW_REL).read_text(encoding="utf-8"), "# keep\n")


class TestSetupCiOptions(unittest.TestCase):
    def test_only_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, out, _ = run_cli([str(root), "--only", "workflow", "--json"])
            self.assertEqual(rc, 0)
            self.assertTrue((root / WORKFLOW_REL).is_file())
            self.assertFalse((root / PRECOMMIT_REL).exists())
            self.assertEqual(json.loads(out)["created"], [".github/workflows/readme-audit.yml"])

    def test_only_pre_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, out, _ = run_cli([str(root), "--only", "pre-commit", "--json"])
            self.assertEqual(rc, 0)
            self.assertTrue((root / PRECOMMIT_REL).is_file())
            self.assertFalse((root / WORKFLOW_REL).exists())
            self.assertFalse((root / ".github").exists())
            self.assertEqual(json.loads(out)["created"], [".pre-commit-config.yaml"])

    def test_mode_lint_and_sync_check_omit_score_gate(self) -> None:
        for mode in ("lint", "sync-check"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                rc, _, _ = run_cli([str(root), "--only", "workflow", "--mode", mode, "--min-score", "90"])
                self.assertEqual(rc, 0)
                workflow = (root / WORKFLOW_REL).read_text(encoding="utf-8")
                self.assertIn(f'mode: "{mode}"', workflow)
                self.assertNotIn("min-score:", workflow)
                self.assertIn('format: "github"', workflow)

    def test_no_pr_comment_disables_input_and_permission(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, _, _ = run_cli([str(root), "--only", "workflow", "--no-pr-comment"])
            self.assertEqual(rc, 0)
            workflow = (root / WORKFLOW_REL).read_text(encoding="utf-8")
            self.assertNotIn('comment-pr: "true"', workflow)
            self.assertNotIn("pull-requests: write", workflow)
            self.assertIn("contents: read", workflow)

    def test_min_score_and_custom_refs_written_into_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, _, _ = run_cli(
                [
                    str(root),
                    "--min-score",
                    "90",
                    "--action-ref",
                    "v1.7.0",
                    "--pre-commit-rev",
                    "v1.7.0",
                ]
            )
            self.assertEqual(rc, 0)
            workflow = (root / WORKFLOW_REL).read_text(encoding="utf-8")
            self.assertIn('min-score: "90"', workflow)
            self.assertIn("YOIMIYA66/readme-craft@v1.7.0", workflow)
            pre_commit = (root / PRECOMMIT_REL).read_text(encoding="utf-8")
            self.assertIn("rev: v1.7.0", pre_commit)

    def test_json_schema_keys_and_compact_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, out, _ = run_cli([str(root), "--json"])
            self.assertEqual(rc, 0)
            raw = out.strip()
            self.assertNotIn(": ", raw)
            summary = json.loads(raw)
            self.assertEqual(
                set(summary),
                {"target", "dry_run", "created", "updated", "skipped", "files"},
            )
            for entry in summary["files"]:
                self.assertIn("path", entry)
                self.assertIn("status", entry)
                self.assertGreater(entry["bytes"], 0)

    def test_human_output_lists_file_statuses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, out, _ = run_cli([str(root)])
            self.assertEqual(rc, 0)
            self.assertIn("created", out)
            self.assertIn(".github/workflows/readme-audit.yml", out)
            self.assertIn(".pre-commit-config.yaml", out)


class TestSetupCiValidation(unittest.TestCase):
    def test_invalid_min_score_returns_nonzero_without_writing(self) -> None:
        for bad in ("-1", "101"):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                rc, _, err = run_cli([str(root), "--min-score", bad])
                self.assertNotEqual(rc, 0)
                self.assertEqual(rc, 2)
                self.assertIn("min-score", err)
                self.assertFalse((root / WORKFLOW_REL).exists())
                self.assertFalse((root / PRECOMMIT_REL).exists())

    def test_unsafe_action_ref_rejected(self) -> None:
        unsafe_refs = [
            "v1\ninjected: true",
            "v1; rm -rf /",
            "v1$(evil)",
            "v1 `evil`",
            "v1 && echo pwned",
            "a" * 65,
            "",
            "../main",
        ]
        for ref in unsafe_refs:
            with self.subTest(ref=ref), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                rc, _, err = run_cli([str(root), "--action-ref", ref])
                self.assertEqual(rc, 2)
                self.assertIn("action-ref", err)
                self.assertFalse((root / WORKFLOW_REL).exists())

    def test_unsafe_pre_commit_rev_rejected(self) -> None:
        for rev in ("v1.7.0\nmalicious", "v1; echo hi", "a" * 65):
            with self.subTest(rev=rev), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                rc, _, err = run_cli([str(root), "--pre-commit-rev", rev])
                self.assertEqual(rc, 2)
                self.assertIn("pre-commit-rev", err)
                self.assertFalse((root / PRECOMMIT_REL).exists())

    def test_target_is_file_exits_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target_file = Path(tmp) / "not-a-dir.txt"
            target_file.write_text("x", encoding="utf-8")
            rc, _, err = run_cli([str(target_file)])
            self.assertEqual(rc, 2)
            self.assertIn("not a directory", err.lower())

    def test_invalid_mode_choice_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rc, _, _ = run_cli([tmp, "--mode", "bogus"])
            self.assertEqual(rc, 2)


class TestSetupCiCliIntegration(unittest.TestCase):
    def test_default_pre_commit_rev_matches_package_version(self) -> None:
        self.assertEqual(setup_ci.DEFAULT_PRE_COMMIT_REV, f"v{readme_craft.__version__}")

    def test_subcommands_includes_setup_ci(self) -> None:
        self.assertIn("setup-ci", rc_cli.SUBCOMMANDS)
        script_name, desc = rc_cli.SUBCOMMANDS["setup-ci"]
        self.assertEqual(script_name, "setup_ci.py")
        self.assertTrue(desc)

    def test_cli_setup_ci_help_exits_zero(self) -> None:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = rc_cli.main(["setup-ci", "--help"])
        self.assertEqual(rc, 0)
        help_text = out.getvalue()
        self.assertIn("--only", help_text)
        self.assertIn("--mode", help_text)
        self.assertIn("--min-score", help_text)
        self.assertIn("--dry-run", help_text)

    def test_cli_setup_ci_end_to_end_via_unified_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = io.StringIO()
            with redirect_stdout(out):
                rc = rc_cli.main(["setup-ci", str(root), "--json"])
            self.assertEqual(rc, 0)
            summary = json.loads(out.getvalue())
            self.assertEqual(len(summary["created"]), 2)
            self.assertTrue((root / WORKFLOW_REL).is_file())
            self.assertTrue((root / PRECOMMIT_REL).is_file())


if __name__ == "__main__":
    unittest.main()
