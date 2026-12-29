"""Tests for sticky PR comment helper, pre-commit hooks, action, and workflow pins (stdlib only)."""

from __future__ import annotations

import io
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import pr_comment  # noqa: E402


class _FakeResponse:
    def __init__(self, payload: object) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *exc: object) -> bool:
        return False


def _parse_yaml_hooks(text: str) -> list[dict[str, str]]:
    hooks: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("- "):
            if current is not None:
                hooks.append(current)
            current = {}
            line = line[2:]
        if current is not None and ":" in line:
            key, value = line.split(":", 1)
            current[key.strip()] = value.strip()
    if current is not None:
        hooks.append(current)
    return hooks


class TestBuildStickyCommentBody(unittest.TestCase):
    def test_marker_header_and_footer(self) -> None:
        body = pr_comment.build_sticky_comment_body(
            "## Score\n\n95 / 100", mode="score", passed=True, repo="octo/demo"
        )
        self.assertTrue(body.startswith(pr_comment.MARKER + "\n"))
        self.assertIn("`score`", body)
        self.assertIn("passed", body)
        self.assertIn("octo/demo", body)
        self.assertTrue(
            body.endswith(
                "<sub>Updated automatically by [readme-craft](https://github.com/YOIMIYA66/readme-craft)"
                " · [Try Live Studio](https://yoimiya66.github.io/readme-craft/)</sub>"
            )
        )
        self.assertNotIn("truncated", body)

    def test_failed_status_badge(self) -> None:
        body = pr_comment.build_sticky_comment_body("issues", mode="lint", passed=False)
        self.assertIn("failed", body)
        self.assertIn("`lint`", body)

    def test_truncates_over_60k_and_keeps_marker_and_footer(self) -> None:
        huge = "x" * 70000
        body = pr_comment.build_sticky_comment_body(huge, mode="score", passed=False)
        self.assertLessEqual(len(body), 60000)
        self.assertTrue(body.startswith(pr_comment.MARKER + "\n"))
        self.assertIn("truncated", body)
        self.assertTrue(body.endswith(pr_comment.FOOTER))


class TestResolvePrNumber(unittest.TestCase):
    def test_pull_request_event(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event.json"
            event.write_text(json.dumps({"pull_request": {"number": 42}}), encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_EVENT_PATH": str(event)}):
                self.assertEqual(pr_comment.resolve_pr_number(), 42)

    def test_issue_event(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event.json"
            event.write_text(json.dumps({"issue": {"number": 7}}), encoding="utf-8")
            self.assertEqual(pr_comment.resolve_pr_number(event_path=str(event)), 7)

    def test_push_event_has_no_pr_number(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event.json"
            event.write_text(json.dumps({"ref": "refs/heads/main"}), encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_EVENT_PATH": str(event)}):
                self.assertIsNone(pr_comment.resolve_pr_number())


class TestUpsertPrComment(unittest.TestCase):
    def test_creates_new_comment_with_post_when_no_marker(self) -> None:
        responses = [_FakeResponse([]), _FakeResponse({"id": 456})]
        with mock.patch.object(
            pr_comment.urllib.request, "urlopen", side_effect=responses
        ) as urlopen_mock:
            summary = pr_comment.upsert_pr_comment(
                repo="octo/demo",
                pr_number=12,
                token="ghp_TESTTOKEN",
                body_markdown="## Report\nAll good",
                mode="score",
                passed=True,
                api_base="https://api.github.com",
            )
        self.assertEqual(summary["status"], "created")
        self.assertEqual(summary["action"], "created")
        self.assertEqual(summary["comment_id"], 456)
        self.assertEqual(summary["exit_code"], 0)
        self.assertEqual(urlopen_mock.call_count, 2)

        get_req = urlopen_mock.call_args_list[0].args[0]
        self.assertEqual(get_req.get_method(), "GET")
        self.assertEqual(
            get_req.full_url,
            "https://api.github.com/repos/octo/demo/issues/12/comments?per_page=100",
        )
        self.assertEqual(get_req.get_header("Authorization"), "Bearer ghp_TESTTOKEN")
        self.assertEqual(get_req.get_header("X-github-api-version"), "2022-11-28")
        self.assertEqual(get_req.get_header("User-agent"), "readme-craft-pr-comment/1.6")

        post_req = urlopen_mock.call_args_list[1].args[0]
        self.assertEqual(post_req.get_method(), "POST")
        self.assertEqual(
            post_req.full_url,
            "https://api.github.com/repos/octo/demo/issues/12/comments",
        )
        payload = json.loads(post_req.data.decode("utf-8"))
        self.assertEqual(payload["body"], summary["body"])
        self.assertIn(pr_comment.MARKER, payload["body"])

    def test_updates_existing_marker_comment_with_patch(self) -> None:
        existing = [
            {"id": 10, "body": "unrelated comment"},
            {"id": 99, "body": f"old report\n{pr_comment.MARKER}\nmore text"},
        ]
        responses = [_FakeResponse(existing), _FakeResponse({"id": 99})]
        with mock.patch.object(
            pr_comment.urllib.request, "urlopen", side_effect=responses
        ) as urlopen_mock:
            summary = pr_comment.upsert_pr_comment(
                repo="octo/demo",
                pr_number=12,
                token="ghp_TESTTOKEN",
                body_markdown="## Updated\nStill good",
                mode="lint",
                passed=True,
            )
        self.assertEqual(summary["status"], "updated")
        self.assertEqual(summary["action"], "updated")
        self.assertEqual(summary["comment_id"], 99)
        self.assertEqual(urlopen_mock.call_count, 2)

        patch_req = urlopen_mock.call_args_list[1].args[0]
        self.assertEqual(patch_req.get_method(), "PATCH")
        self.assertEqual(
            patch_req.full_url,
            "https://api.github.com/repos/octo/demo/issues/comments/99",
        )
        payload = json.loads(patch_req.data.decode("utf-8"))
        self.assertEqual(payload["body"], summary["body"])
        self.assertIn("`lint`", payload["body"])

    def test_http_403_fork_graceful_exit_zero_without_token_leak(self) -> None:
        secret = "ghp_SUPERSECRETTOKEN123"
        error = urllib.error.HTTPError(
            "https://api.github.com/repos/octo/demo/issues/12/comments",
            403,
            "Forbidden",
            hdrs=None,  # type: ignore[arg-type]
            fp=io.BytesIO(b""),
        )
        out, err = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            body_file = Path(tmp) / "body.md"
            body_file.write_text("## Score\n80", encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_TOKEN": secret}):
                with mock.patch.object(
                    pr_comment.urllib.request, "urlopen", side_effect=error
                ), redirect_stdout(out), redirect_stderr(err):
                    rc = pr_comment.main(
                        [
                            "--repo",
                            "octo/demo",
                            "--pr-number",
                            "12",
                            "--body-file",
                            str(body_file),
                            "--json",
                        ]
                    )
        self.assertEqual(rc, 0)
        summary = json.loads(out.getvalue())
        self.assertEqual(summary["status"], "skipped_permission")
        self.assertEqual(summary["exit_code"], 0)
        self.assertIn("403", err.getvalue())
        self.assertNotIn(secret, out.getvalue())
        self.assertNotIn(secret, err.getvalue())

    def test_dry_run_makes_zero_http_calls(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            body_file = Path(tmp) / "body.md"
            body_file.write_text("## Score\n100", encoding="utf-8")
            out = io.StringIO()
            with mock.patch.object(
                pr_comment.urllib.request,
                "urlopen",
                side_effect=AssertionError("dry-run must not call network"),
            ) as urlopen_mock, redirect_stdout(out):
                rc = pr_comment.main(
                    [
                        "--repo",
                        "octo/demo",
                        "--pr-number",
                        "3",
                        "--body-file",
                        str(body_file),
                        "--mode",
                        "score",
                        "--passed",
                        "true",
                        "--dry-run",
                        "--json",
                    ]
                )
        self.assertEqual(rc, 0)
        self.assertEqual(urlopen_mock.call_count, 0)
        summary = json.loads(out.getvalue())
        self.assertEqual(summary["status"], "dry_run")
        self.assertEqual(summary["action"], "would_upsert")
        self.assertTrue(summary["body"].startswith(pr_comment.MARKER + "\n"))

    def test_missing_token_skips_with_zero_exit(self) -> None:
        err = io.StringIO()
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            body_file = Path(tmp) / "body.md"
            body_file.write_text("## Score", encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
                with mock.patch.object(
                    pr_comment.urllib.request,
                    "urlopen",
                    side_effect=AssertionError("no token should not call network"),
                ), redirect_stdout(out), redirect_stderr(err):
                    rc = pr_comment.main(
                        [
                            "--repo",
                            "octo/demo",
                            "--pr-number",
                            "4",
                            "--body-file",
                            str(body_file),
                            "--json",
                        ]
                    )
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out.getvalue())["status"], "skipped_no_token")
        self.assertIn("GITHUB_TOKEN", err.getvalue())

    def test_push_event_skips_without_pr_number(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event.json"
            event.write_text(json.dumps({"ref": "refs/heads/main"}), encoding="utf-8")
            body_file = Path(tmp) / "body.md"
            body_file.write_text("## Lint", encoding="utf-8")
            with mock.patch.dict(
                os.environ,
                {"GITHUB_EVENT_PATH": str(event), "GITHUB_TOKEN": "ghp_X", "GITHUB_REPOSITORY": "octo/demo"},
            ):
                with mock.patch.object(
                    pr_comment.urllib.request,
                    "urlopen",
                    side_effect=AssertionError("no PR should not call network"),
                ), redirect_stdout(out), redirect_stderr(err):
                    rc = pr_comment.main(["--body-file", str(body_file), "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out.getvalue())["status"], "skipped_no_pr")
        self.assertIn("skipping", err.getvalue())

    def test_invalid_repo_slug_rejected_before_network(self) -> None:
        err = io.StringIO()
        with mock.patch.object(
            pr_comment.urllib.request,
            "urlopen",
            side_effect=AssertionError("invalid slug must not call network"),
        ), redirect_stderr(err):
            summary = pr_comment.upsert_pr_comment(
                repo="octo/demo/../../evil",
                pr_number=1,
                token="ghp_X",
                body_markdown="x",
            )
        self.assertEqual(summary["status"], "skipped_invalid_repo")
        self.assertEqual(summary["exit_code"], 0)


class TestPreCommitHooks(unittest.TestCase):
    def test_three_hooks_with_valid_fields(self) -> None:
        text = (REPO_ROOT / ".pre-commit-hooks.yaml").read_text(encoding="utf-8")
        hooks = _parse_yaml_hooks(text)
        by_id = {hook.get("id"): hook for hook in hooks}
        self.assertEqual(
            set(by_id),
            {"readme-craft-lint", "readme-craft-sync-check", "readme-craft-score"},
        )

        expected = {
            "readme-craft-lint": (
                "readme-craft lint . --strict",
                r"(^README.*\.md$|^docs/assets/.*\.svg$|^\.archify/.*\.json$|^docs/archify/.*\.json$)",
            ),
            "readme-craft-sync-check": (
                "readme-craft sync . --check",
                r"(^README.*\.md$|^docs/assets/badges\.json$)",
            ),
            "readme-craft-score": (
                "readme-craft score . --min-score 80",
                r"(^README.*\.md$|^llms\.txt$|^docs/assets/.*\.svg$)",
            ),
        }
        for hook_id, (entry, files) in expected.items():
            hook = by_id[hook_id]
            self.assertTrue(hook.get("name"))
            self.assertEqual(hook.get("entry"), entry)
            self.assertEqual(hook.get("language"), "python")
            self.assertEqual(hook.get("pass_filenames"), "false")
            self.assertEqual(hook.get("files"), files)
            re.compile(hook["files"])


class TestActionAndWorkflows(unittest.TestCase):
    def test_action_yml_contract(self) -> None:
        text = (REPO_ROOT / "action.yml").read_text(encoding="utf-8")
        match = re.search(r'(?m)^description:\s*(.+?)\s*$', text)
        self.assertIsNotNone(match)
        description = match.group(1).strip().strip('"')
        self.assertLess(len(description), 125)
        self.assertRegex(text, r"(?m)^  comment-pr:\s*$")
        self.assertRegex(text, r"(?m)^  github-token:\s*$")
        self.assertIn("actions/setup-python@v7", text)
        self.assertNotIn("actions/setup-python@v5", text)
        self.assertRegex(text, r"(?m)^\s+RC_COMMENT_PR:\s*\$\{\{\s*inputs\.comment-pr\s*\}\}\s*$")
        self.assertRegex(text, r"(?m)^\s+GITHUB_TOKEN:\s*\$\{\{\s*inputs\.github-token\s*\}\}\s*$")

    def test_workflow_action_version_upgrades(self) -> None:
        ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("actions/setup-python@v7", ci)
        self.assertNotIn("actions/setup-python@v5", ci)

        pages = (REPO_ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("actions/configure-pages@v6", pages)
        self.assertIn("actions/upload-pages-artifact@v5", pages)
        self.assertIn("actions/deploy-pages@v5", pages)
        self.assertNotIn("actions/configure-pages@v5", pages)
        self.assertNotIn("actions/upload-pages-artifact@v3", pages)
        self.assertNotIn("actions/deploy-pages@v4", pages)

        release = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        self.assertIn("actions/setup-python@v7", release)
        self.assertIn("actions/download-artifact@v8", release)
        self.assertNotIn("actions/setup-python@v5", release)
        self.assertNotIn("actions/download-artifact@v4", release)


if __name__ == "__main__":
    unittest.main()
