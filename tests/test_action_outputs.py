"""Structural and behavioral tests for action.yml outputs, SARIF support, and Node 24 action pins."""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ACTION_YML = REPO_ROOT / "action.yml"


def _to_posix_path(path: Path) -> str:
    raw = path.as_posix()
    match = re.match(r"^([A-Za-z]):/(.*)$", raw)
    if match:
        return "/" + match.group(1).lower() + "/" + match.group(2)
    return raw


def _find_bash() -> str | None:
    if os.name != "nt":
        return shutil.which("bash")
    candidates: list[str] = []
    exepath = os.environ.get("EXEPATH")
    if exepath:
        git_root = Path(exepath).parent.parent
        candidates.extend([str(git_root / "bin" / "bash.exe"), str(git_root / "usr" / "bin" / "bash.exe")])
    for env_var in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        base = os.environ.get(env_var)
        if not base:
            continue
        candidates.extend(
            [
                str(Path(base) / "Git" / "bin" / "bash.exe"),
                str(Path(base) / "Git" / "usr" / "bin" / "bash.exe"),
                str(Path(base) / "Programs" / "Git" / "bin" / "bash.exe"),
            ]
        )
    which = shutil.which("bash")
    if which:
        candidates.append(which)
    probe_path = REPO_ROOT.as_posix()
    seen: set[str] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if not Path(candidate).is_file():
            continue
        try:
            probe = subprocess.run(
                [candidate, "-c", 'test -d "$1" && echo OK', "_", probe_path],
                env=os.environ.copy(),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if probe.returncode == 0 and "OK" in probe.stdout:
            return candidate
    return None


BASH = _find_bash()
OUTPUT_KEYS = ("score", "grade", "passed", "error-count", "warn-count", "sarif-file")
LEGACY_ACTION_PINS = (
    "actions/checkout@v4",
    "actions/setup-node@v4",
    "actions/setup-python@v5",
    "actions/upload-artifact@v4",
)


def _action_text() -> str:
    return ACTION_YML.read_text(encoding="utf-8")


def _extract_action_run_script(text: str) -> str:
    lines = text.splitlines()
    step_idx = next(i for i, line in enumerate(lines) if line.strip() == "id: run-readme-craft")
    run_idx = next(i for i in range(step_idx, len(lines)) if lines[i].strip() == "run: |")
    run_indent = len(lines[run_idx]) - len(lines[run_idx].lstrip(" "))
    block: list[str] = []
    for line in lines[run_idx + 1 :]:
        if line.strip() == "":
            block.append("")
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent <= run_indent:
            break
        block.append(line)
    nonblank = [ln for ln in block if ln.strip()]
    dedent = min(len(ln) - len(ln.lstrip(" ")) for ln in nonblank)
    return "\n".join(ln[dedent:] if ln.strip() else "" for ln in block).strip() + "\n"


def _write_fake_scripts(base: Path) -> None:
    scripts = base / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    (scripts / "score_readme.py").write_text(
        textwrap.dedent(
            """\
            import json, sys
            args = sys.argv[1:]
            fmt = args[args.index("--format") + 1] if "--format" in args else "text"
            if fmt == "json":
                print(json.dumps({"score": 93, "grade": "A+", "lint_summary": {"error_count": 0, "warn_count": 2}}))
                sys.exit(0)
            print("## README Health Audit - demo")
            print("**Score:** 93/100 (Grade A+)")
            if "--min-score" in args:
                threshold = int(args[args.index("--min-score") + 1])
                sys.exit(1 if 93 < threshold else 0)
            sys.exit(0)
            """
        ),
        encoding="utf-8",
    )
    (scripts / "lint_readme.py").write_text(
        textwrap.dedent(
            """\
            import json, os, sys
            args = sys.argv[1:]
            fmt = args[args.index("--format") + 1] if "--format" in args else "text"
            rc = int(os.environ.get("FAKE_LINT_RC", "1"))
            if fmt == "sarif":
                report = {
                    "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
                    "version": "2.1.0",
                    "runs": [
                        {
                            "tool": {"driver": {"name": "readme-craft", "version": "1.0.0", "rules": []}},
                            "results": [
                                {"ruleId": "link/missing-file", "level": "error", "message": {"text": "broken"}},
                                {"ruleId": "badge/static-shields", "level": "warning", "message": {"text": "w1"}},
                                {"ruleId": "code/missing-fence-lang", "level": "warning", "message": {"text": "w2"}},
                                {"ruleId": "prose/hardcoded-stars", "level": "note", "message": {"text": "ignored"}},
                            ],
                        }
                    ],
                }
                print(json.dumps(report))
            elif fmt == "json":
                print(json.dumps({"ok": False, "errorCount": 1, "warnCount": 2, "findings": []}))
            else:
                print("::error file=README.md,title=link/missing-file::broken")
                print("readme-craft lint: checked 1 README(s), 0 SVG(s) -> 1 error(s), 2 warning(s).")
            sys.exit(rc)
            """
        ),
        encoding="utf-8",
    )
    (scripts / "sync_readme.py").write_text(
        textwrap.dedent(
            """\
            import os, sys
            print("readme-craft sync: checked 1 README(s).")
            sys.exit(int(os.environ.get("FAKE_SYNC_RC", "0")))
            """
        ),
        encoding="utf-8",
    )
    (scripts / "pr_comment.py").write_text(
        textwrap.dedent(
            """\
            import os, sys
            body = sys.stdin.read()
            log = os.environ.get("FAKE_PR_COMMENT_LOG")
            if log:
                with open(log, "w", encoding="utf-8") as fh:
                    fh.write(" ".join(sys.argv[1:]) + "\\n" + body)
            """
        ),
        encoding="utf-8",
    )


def _parse_github_output(path: Path) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            parsed[key] = value
    return parsed


class TestActionYmlContract(unittest.TestCase):
    def test_description_under_marketplace_limit(self) -> None:
        text = _action_text()
        match = re.search(r"(?m)^description:\s*(.+?)\s*$", text)
        self.assertIsNotNone(match)
        description = match.group(1).strip().strip('"')
        self.assertLess(len(description), 125, f"action.yml description is {len(description)} chars")

    def test_outputs_block_references_step_outputs(self) -> None:
        text = _action_text()
        self.assertIn("\noutputs:\n", text)
        outputs_section = text.split("\noutputs:\n", 1)[1].split("\nruns:", 1)[0]
        for key in OUTPUT_KEYS:
            with self.subTest(key=key):
                self.assertRegex(outputs_section, rf"(?m)^  {re.escape(key)}:\s*$")
                self.assertIn(
                    f"value: ${{{{ steps.run-readme-craft.outputs.{key} }}}}",
                    outputs_section,
                )
        self.assertRegex(outputs_section, r"(?m)^  passed:\s*$")
        self.assertRegex(outputs_section, r"(?m)^  error-count:\s*$")
        self.assertRegex(outputs_section, r"(?m)^  warn-count:\s*$")

    def test_inputs_expose_sarif_file_and_sarif_format(self) -> None:
        text = _action_text()
        inputs_section = text.split("\ninputs:\n", 1)[1].split("\noutputs:\n", 1)[0]
        self.assertRegex(inputs_section, r"(?m)^  sarif-file:\s*$")
        sarif_match = re.search(r"(?m)^  sarif-file:\n((?:    .*\n?)+)", inputs_section)
        self.assertIsNotNone(sarif_match)
        sarif_input = sarif_match.group(1)
        self.assertIn('default: ""', sarif_input)
        self.assertIn("required: false", sarif_input)
        format_match = re.search(r"(?m)^  format:\n((?:    .*\n?)+)", inputs_section)
        self.assertIsNotNone(format_match)
        self.assertIn("sarif", format_match.group(1))

    def test_run_step_wires_id_and_sarif_env(self) -> None:
        text = _action_text()
        self.assertRegex(text, r"(?m)^\s+id:\s*run-readme-craft\s*$")
        self.assertRegex(text, r"(?m)^\s+RC_SARIF_FILE:\s*\$\{\{\s*inputs\.sarif-file\s*\}\}\s*$")


class TestNode24ActionPins(unittest.TestCase):
    def test_no_legacy_node20_action_pins_remain(self) -> None:
        files = [
            *sorted((REPO_ROOT / ".github" / "workflows").glob("*.yml")),
            ACTION_YML,
            REPO_ROOT / "scripts" / "setup_ci.py",
            *sorted((REPO_ROOT / "templates" / "blocks").glob("*.yml")),
        ]
        self.assertTrue(files)
        for path in files:
            text = path.read_text(encoding="utf-8")
            for pin in LEGACY_ACTION_PINS:
                with self.subTest(path=path.name, pin=pin):
                    self.assertNotIn(pin, text, f"{pin} still present in {path}")

    def test_expected_node24_majors_are_pinned(self) -> None:
        ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("actions/checkout@v7", ci)
        self.assertIn("actions/setup-node@v7", ci)
        for rel in (
            Path(".github") / "workflows" / "pages.yml",
            Path(".github") / "workflows" / "release.yml",
            Path("templates") / "blocks" / "sync-readme.yml",
            Path("templates") / "blocks" / "update-contributors.yml",
            Path("templates") / "blocks" / "update-star-history.yml",
        ):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(path=str(rel)):
                self.assertIn("actions/checkout@v7", text)
        setup_ci_text = (REPO_ROOT / "scripts" / "setup_ci.py").read_text(encoding="utf-8")
        self.assertIn("actions/checkout@v7", setup_ci_text)


@unittest.skipUnless(BASH, "bash is not available")
class TestActionShellLogic(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.action_path = self.root / "action"
        _write_fake_scripts(self.action_path)
        self.repo_path = self.root / "repo"
        self.repo_path.mkdir(parents=True, exist_ok=True)
        (self.repo_path / "README.md").write_text("# Demo\n", encoding="utf-8")
        self.workdir = self.root / "work"
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.github_output = self.root / "github_output.txt"
        self.github_step_summary = self.root / "github_step_summary.md"
        self.python_shim = self.root / "python_shim.sh"
        self.python_shim.write_text(
            "python() {\n  " + shlex.quote(_to_posix_path(Path(sys.executable))) + ' "$@"\n}\n',
            encoding="utf-8",
        )
        self.script = _extract_action_run_script(_action_text())

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _base_env(self, **overrides: str) -> dict[str, str]:
        env = os.environ.copy()
        env.update(
            {
                "RC_ACTION_PATH": self.action_path.as_posix(),
                "RC_PATH": self.repo_path.as_posix(),
                "RC_MODE": "lint",
                "RC_MIN_SCORE": "",
                "RC_STRICT": "true",
                "RC_ALLOW_SHIELDS": "false",
                "RC_CHECK_LINKS": "false",
                "RC_FORMAT": "github",
                "RC_SARIF_FILE": "",
                "RC_MAX_GIF_MB": "",
                "RC_MAX_SVG_KB": "",
                "RC_MAX_TOTAL_MEDIA_MB": "",
                "RC_NO_FRESHNESS": "false",
                "RC_COMMENT_PR": "false",
                "GITHUB_TOKEN": "",
                "GITHUB_OUTPUT": self.github_output.as_posix(),
                "GITHUB_STEP_SUMMARY": self.github_step_summary.as_posix(),
                "BASH_ENV": _to_posix_path(self.python_shim),
            }
        )
        env.update(overrides)
        return env

    def _run_action(self, **overrides: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [BASH, "-c", self.script],
            cwd=self.workdir,
            env=self._base_env(**overrides),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )

    def test_shell_syntax_is_valid(self) -> None:
        proc = subprocess.run(
            [BASH, "-n", "-c", self.script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_score_mode_populates_outputs_and_summary(self) -> None:
        proc = self._run_action(RC_MODE="score", RC_MIN_SCORE="90")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["score"], "93")
        self.assertEqual(outputs["grade"], "A+")
        self.assertEqual(outputs["passed"], "true")
        self.assertEqual(outputs["error-count"], "0")
        self.assertEqual(outputs["warn-count"], "2")
        self.assertEqual(outputs["sarif-file"], "")
        self.assertIn("README Health Audit", proc.stdout)
        self.assertIn("README Health Audit", self.github_step_summary.read_text(encoding="utf-8"))

    def test_score_gate_failure_sets_passed_false(self) -> None:
        proc = self._run_action(RC_MODE="score", RC_MIN_SCORE="99")
        self.assertEqual(proc.returncode, 1)
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["score"], "93")
        self.assertEqual(outputs["grade"], "A+")
        self.assertEqual(outputs["passed"], "false")

    def test_github_lint_mode_preserves_stdout_and_extracts_counts(self) -> None:
        proc = self._run_action(RC_MODE="lint", RC_FORMAT="github")
        self.assertEqual(proc.returncode, 1)
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["error-count"], "1")
        self.assertEqual(outputs["warn-count"], "2")
        self.assertEqual(outputs["passed"], "false")
        self.assertEqual(outputs["score"], "")
        self.assertEqual(outputs["grade"], "")
        self.assertEqual(outputs["sarif-file"], "")
        self.assertIn("::error file=README.md", proc.stdout)
        self.assertIn("-> 1 error(s), 2 warning(s).", proc.stdout)

    def test_json_lint_mode_extracts_counts(self) -> None:
        proc = self._run_action(RC_MODE="lint", RC_FORMAT="json")
        self.assertEqual(proc.returncode, 1)
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["error-count"], "1")
        self.assertEqual(outputs["warn-count"], "2")
        self.assertEqual(outputs["passed"], "false")
        self.assertIn('"errorCount": 1', proc.stdout)

    def test_sarif_mode_writes_file_and_counts_exact_results(self) -> None:
        sarif_path = self.root / "nested" / "out" / "report.sarif"
        proc = self._run_action(
            RC_MODE="lint",
            RC_FORMAT="sarif",
            RC_SARIF_FILE=sarif_path.as_posix(),
        )
        self.assertEqual(proc.returncode, 1)
        self.assertTrue(sarif_path.is_file())
        report = json.loads(sarif_path.read_text(encoding="utf-8"))
        self.assertEqual(report["version"], "2.1.0")
        self.assertEqual(report["$schema"], "https://json.schemastore.org/sarif-2.1.0.json")
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["error-count"], "1")
        self.assertEqual(outputs["warn-count"], "2")
        self.assertEqual(outputs["sarif-file"], sarif_path.as_posix())
        self.assertEqual(outputs["passed"], "false")
        self.assertIn(
            f"readme-craft lint (sarif): wrote {sarif_path.as_posix()} (1 error(s), 2 warning(s))",
            proc.stdout,
        )
        self.assertNotIn("$schema", proc.stdout)

    def test_sarif_mode_defaults_to_readme_craft_sarif(self) -> None:
        proc = self._run_action(RC_MODE="lint", RC_FORMAT="sarif", RC_SARIF_FILE="")
        self.assertEqual(proc.returncode, 1)
        default_sarif = self.workdir / "readme-craft.sarif"
        self.assertTrue(default_sarif.is_file())
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["sarif-file"], "readme-craft.sarif")
        self.assertIn("readme-craft lint (sarif): wrote readme-craft.sarif", proc.stdout)

    def test_sarif_mode_pr_comment_receives_summary_not_raw_json(self) -> None:
        sarif_path = self.root / "out" / "report.sarif"
        log_path = self.root / "pr_comment.log"
        proc = self._run_action(
            RC_MODE="lint",
            RC_FORMAT="sarif",
            RC_SARIF_FILE=sarif_path.as_posix(),
            RC_COMMENT_PR="true",
            FAKE_PR_COMMENT_LOG=log_path.as_posix(),
        )
        self.assertEqual(proc.returncode, 1)
        logged = log_path.read_text(encoding="utf-8")
        self.assertIn("--mode lint --passed false", logged)
        self.assertIn("readme-craft lint (sarif): wrote", logged)
        self.assertNotIn("$schema", logged)
        self.assertNotIn('"results"', logged)

    def test_sync_check_failure_propagates_to_passed(self) -> None:
        proc = self._run_action(
            RC_MODE="sync-check",
            RC_FORMAT="github",
            FAKE_LINT_RC="0",
            FAKE_SYNC_RC="1",
        )
        self.assertEqual(proc.returncode, 1)
        outputs = _parse_github_output(self.github_output)
        self.assertEqual(outputs["passed"], "false")
        self.assertIn("readme-craft sync: checked 1 README(s).", proc.stdout)


if __name__ == "__main__":
    unittest.main()
