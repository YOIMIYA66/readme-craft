#!/usr/bin/env python3
"""Zero-dependency sticky PR comment helper for readme-craft GitHub Actions.

Upserts a single marked PR comment (create on first run, update afterwards) using
the GitHub REST API via urllib. Intended to be safe on fork PRs with read-only
tokens: permission errors skip gracefully with exit code 0.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


def _resolve_version() -> str:
    """Resolve package version from readme_craft or repo pyproject.toml, with standalone fallback."""
    repo_root = Path(__file__).resolve().parent.parent
    for attempt in range(2):
        try:
            import readme_craft  # noqa: PLC0415

            version = getattr(readme_craft, "__version__", None)
            if isinstance(version, str) and version.strip():
                return version.strip()
            break
        except Exception:
            if attempt == 0:
                root_str = str(repo_root)
                if root_str not in sys.path:
                    sys.path.insert(0, root_str)
    try:
        lines = (repo_root / "pyproject.toml").read_text(encoding="utf-8").splitlines()
    except OSError:
        return "1.7.0"
    in_project = False
    for raw in lines:
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            in_project = line == "[project]"
            continue
        if in_project:
            m = re.match(r'^version\s*=\s*["\']([^"\']+)["\']', line)
            if m:
                return m.group(1)
    return "1.7.0"


MARKER = "<!-- readme-craft:pr-comment -->"
FOOTER = (
    "<sub>Updated automatically by [readme-craft](https://github.com/YOIMIYA66/readme-craft)"
    " · [Try Live Studio](https://yoimiya66.github.io/readme-craft/)</sub>"
)
MAX_BODY_CHARS = 60000
TRUNCATION_NOTE = (
    "\n\n… _(comment truncated to fit GitHub's comment size limit; "
    "see the workflow logs for the full report.)_"
)
USER_AGENT = f"readme-craft-pr-comment/{_resolve_version()}"
API_VERSION = "2022-11-28"
REPO_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def is_valid_repo_slug(slug: str | None) -> bool:
    return bool(slug and REPO_SLUG_RE.match(slug) and ".." not in slug)


def _format_header(mode: str, passed: bool | None, repo: str | None) -> str:
    safe_mode = str(mode or "score").replace("`", "").replace("\n", " ").strip() or "score"
    header = f"### readme-craft · `{safe_mode}`"
    if passed is True:
        header += " · ✅ passed"
    elif passed is False:
        header += " · ❌ failed"
    if repo:
        safe_repo = str(repo).replace("`", "").replace("\n", " ").strip()
        if safe_repo:
            header += f" · `{safe_repo}`"
    return header


def build_sticky_comment_body(
    body_markdown: str,
    *,
    mode: str = "score",
    passed: bool | None = None,
    repo: str | None = None,
) -> str:
    text = (body_markdown or "").strip()
    if (
        mode in ("lint", "sync-check")
        and text
        and "```" not in text
        and not text.lstrip().startswith(("#", "|", "- ", "* ", ">"))
    ):
        text = f"```text\n{text}\n```"
    header = _format_header(mode, passed, repo)
    prefix = f"{MARKER}\n{header}\n\n"
    suffix = f"\n\n{FOOTER}"
    full = f"{prefix}{text}{suffix}"
    if len(full) <= MAX_BODY_CHARS:
        return full

    budget = MAX_BODY_CHARS - len(prefix) - len(suffix) - len(TRUNCATION_NOTE)
    if budget < 0:
        budget = 0
    truncated = text[:budget].rstrip() + TRUNCATION_NOTE
    full = f"{prefix}{truncated}{suffix}"
    if len(full) > MAX_BODY_CHARS:
        full = full[:MAX_BODY_CHARS]
    return full


def resolve_pr_number(pr_number: int | str | None = None, event_path: str | None = None) -> int | None:
    if pr_number is not None:
        try:
            value = int(pr_number)
        except (TypeError, ValueError):
            return None
        return value if value > 0 else None

    path_value = event_path or os.environ.get("GITHUB_EVENT_PATH")
    if not path_value:
        return None
    try:
        payload = json.loads(Path(path_value).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict):
        return None
    for key in ("pull_request", "issue"):
        container = payload.get(key)
        if isinstance(container, dict):
            raw = container.get("number")
            try:
                value = int(raw)
            except (TypeError, ValueError):
                continue
            if value > 0:
                return value
    return None


def _api_headers(token: str) -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": API_VERSION,
        "Authorization": f"Bearer {token}",
        "User-Agent": USER_AGENT,
    }


def _http_json(
    method: str,
    url: str,
    *,
    token: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 30,
) -> Any:
    data = None
    headers = _api_headers(token)
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
    if not raw:
        return None
    return json.loads(raw.decode("utf-8"))


def upsert_pr_comment(
    *,
    repo: str | None,
    pr_number: int | None,
    token: str | None,
    body_markdown: str,
    mode: str = "score",
    passed: bool | None = None,
    api_base: str = "https://api.github.com",
    dry_run: bool = False,
    token_env: str = "GITHUB_TOKEN",
) -> dict[str, Any]:
    full_body = build_sticky_comment_body(body_markdown, mode=mode, passed=passed, repo=repo)

    def _summary(status: str, exit_code: int, action: str, comment_id: int | None = None) -> dict[str, Any]:
        return {
            "status": status,
            "exit_code": exit_code,
            "action": action,
            "repo": repo,
            "pr_number": pr_number,
            "mode": mode,
            "passed": passed,
            "comment_id": comment_id,
            "body": full_body,
        }

    if not is_valid_repo_slug(repo):
        print(
            "readme-craft: skipping PR comment: invalid or missing repository slug "
            "(expected 'owner/repo').",
            file=sys.stderr,
        )
        return _summary("skipped_invalid_repo", 0, "skip")

    if dry_run:
        return _summary("dry_run", 0, "would_upsert")

    if pr_number is None:
        print(
            "readme-craft: skipping PR comment: no pull request number found in the event payload "
            "(push, schedule, or workflow_dispatch runs have no PR to comment on).",
            file=sys.stderr,
        )
        return _summary("skipped_no_pr", 0, "skip")

    if not token:
        print(
            f"readme-craft: skipping PR comment: environment variable '{token_env}' is empty or missing.",
            file=sys.stderr,
        )
        return _summary("skipped_no_token", 0, "skip")

    base = (api_base or "https://api.github.com").rstrip("/")
    owner_repo = str(repo)
    list_url = f"{base}/repos/{owner_repo}/issues/{pr_number}/comments?per_page=100"

    try:
        existing = _http_json("GET", list_url, token=token)
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403, 404):
            print(
                f"readme-craft: skipping PR comment: GitHub API returned HTTP {exc.code} "
                "(token may lack pull-requests: write on fork PRs).",
                file=sys.stderr,
            )
            return _summary("skipped_permission", 0, "skip")
        print(f"readme-craft: failed to list PR comments: HTTP {exc.code}.", file=sys.stderr)
        return _summary("error", 1, "error")
    except urllib.error.URLError as exc:
        print(f"readme-craft: failed to list PR comments: {exc.reason}.", file=sys.stderr)
        return _summary("error", 1, "error")

    marker_id: int | None = None
    if isinstance(existing, list):
        for comment in existing:
            if not isinstance(comment, dict):
                continue
            body = comment.get("body")
            if isinstance(body, str) and MARKER in body:
                raw_id = comment.get("id")
                if isinstance(raw_id, int):
                    marker_id = raw_id
                    break

    try:
        if marker_id is not None:
            update_url = f"{base}/repos/{owner_repo}/issues/comments/{marker_id}"
            result = _http_json("PATCH", update_url, token=token, payload={"body": full_body})
            comment_id = result.get("id") if isinstance(result, dict) else marker_id
            print(f"readme-craft: updated sticky PR comment on {owner_repo}#{pr_number}.")
            return _summary("updated", 0, "updated", comment_id=comment_id if isinstance(comment_id, int) else marker_id)

        create_url = f"{base}/repos/{owner_repo}/issues/{pr_number}/comments"
        result = _http_json("POST", create_url, token=token, payload={"body": full_body})
        comment_id = result.get("id") if isinstance(result, dict) else None
        print(f"readme-craft: created sticky PR comment on {owner_repo}#{pr_number}.")
        return _summary("created", 0, "created", comment_id=comment_id if isinstance(comment_id, int) else None)
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403, 404):
            print(
                f"readme-craft: skipping PR comment: GitHub API returned HTTP {exc.code} "
                "(token may lack pull-requests: write on fork PRs).",
                file=sys.stderr,
            )
            return _summary("skipped_permission", 0, "skip")
        print(f"readme-craft: failed to write PR comment: HTTP {exc.code}.", file=sys.stderr)
        return _summary("error", 1, "error")
    except urllib.error.URLError as exc:
        print(f"readme-craft: failed to write PR comment: {exc.reason}.", file=sys.stderr)
        return _summary("error", 1, "error")


def _parse_passed(raw: str | None) -> bool | None:
    if raw is None:
        return None
    value = str(raw).strip().lower()
    if value in ("true", "1", "yes"):
        return True
    if value in ("false", "0", "no"):
        return False
    return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Post or update a sticky readme-craft PR comment.")
    parser.add_argument("--repo", default=None, help="Repository slug (owner/repo); defaults to GITHUB_REPOSITORY.")
    parser.add_argument("--pr-number", type=int, default=None, help="Pull request number.")
    parser.add_argument(
        "--event-path",
        default=None,
        help="Path to the GitHub event JSON; defaults to GITHUB_EVENT_PATH.",
    )
    parser.add_argument(
        "--body-file",
        default=None,
        help="Markdown body file path; omit or pass '-' to read from stdin.",
    )
    parser.add_argument(
        "--mode",
        choices=("lint", "sync-check", "score"),
        default="score",
        help="readme-craft mode used in the comment header.",
    )
    parser.add_argument("--passed", default=None, help="Optional status badge: true/false.")
    parser.add_argument("--token-env", default="GITHUB_TOKEN", help="Environment variable holding the GitHub token.")
    parser.add_argument("--api-base", default="https://api.github.com", help="GitHub REST API base URL.")
    parser.add_argument("--dry-run", action="store_true", help="Build and print payload without HTTP requests.")
    parser.add_argument("--json", action="store_true", help="Emit a compact JSON summary to stdout.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = args.repo or os.environ.get("GITHUB_REPOSITORY")
    event_path = args.event_path or os.environ.get("GITHUB_EVENT_PATH")
    pr_number = resolve_pr_number(args.pr_number, event_path)
    token = os.environ.get(args.token_env, "")

    if args.body_file and args.body_file != "-":
        body_markdown = Path(args.body_file).read_text(encoding="utf-8")
    else:
        body_markdown = sys.stdin.read()

    summary = upsert_pr_comment(
        repo=repo,
        pr_number=pr_number,
        token=token,
        body_markdown=body_markdown,
        mode=args.mode,
        passed=_parse_passed(args.passed),
        api_base=args.api_base,
        dry_run=args.dry_run,
        token_env=args.token_env,
    )

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))
    elif summary["status"] == "dry_run":
        print(
            f"[dry-run] action={summary['action']} repo={repo} pr={pr_number} mode={args.mode}"
        )
        print(summary["body"])
    return int(summary["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
