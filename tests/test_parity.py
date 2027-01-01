"""Python <-> JS README scorer golden parity tests (stdlib only)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURE_PATH = REPO_ROOT / "tests" / "fixtures" / "scorer_golden.json"
# Synthesized at runtime so no token-shaped literal ships in the repo (marketplace secret scan).
FAKE_GH_TOKEN = "ghp_" + "0123456789abcdefghijklmnopqrstuvwxyz"
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import score_readme  # noqa: E402

DIMENSION_IDS = [
    "first_screen",
    "visual_craft",
    "camo_media",
    "ground_truth",
    "agent_readiness",
    "maintainer_hygiene",
]


class TestScorerGoldenParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.golden = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        cls.cases = cls.golden["cases"]

    def test_golden_fixture_shape_and_safe_paths(self) -> None:
        self.assertEqual(len(self.cases), 3)
        case_ids = [case["id"] for case in self.cases]
        for expected_id in ("flagship_clean", "mid_tier_shields", "secret_leak_cap"):
            self.assertIn(expected_id, case_ids)
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(set(case["expected"]["dimensions"]), set(DIMENSION_IDS))
                self.assertTrue(case["files"], f"{case['id']} has no fixture files")
                for rel in case["files"]:
                    self.assertNotIn("\\", rel)
                    self.assertFalse(rel.startswith("/"), rel)
                    self.assertNotRegex(rel, r"^[A-Za-z]:")
                    self.assertNotIn("..", rel.split("/"), rel)

    def test_python_scores_match_shared_golden_expectations(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["id"]):
                with tempfile.TemporaryDirectory(prefix=f"readme-craft-parity-{case['id']}-") as tmp:
                    root = Path(tmp)
                    for rel, text in case["files"].items():
                        dest = root.joinpath(*rel.split("/"))
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_text(text.replace("{{FAKE_GH_TOKEN}}", FAKE_GH_TOKEN), encoding="utf-8")
                    report = score_readme.score_repository(root)

                expected = case["expected"]
                self.assertEqual(report["score"], expected["score"], f"{case['id']}: score")
                self.assertEqual(report["grade"], expected["grade"], f"{case['id']}: grade")
                self.assertEqual(report["score_cap"], expected["score_cap"], f"{case['id']}: score_cap")
                self.assertEqual(len(report["dimensions"]), 6, f"{case['id']}: 6 dimensions")
                self.assertEqual(sum(d["max"] for d in report["dimensions"]), 100)
                dims = {d["id"]: d["score"] for d in report["dimensions"]}
                self.assertEqual(set(dims), set(DIMENSION_IDS), f"{case['id']}: dimension ids")
                self.assertEqual(dims, expected["dimensions"], f"{case['id']}: dimension scores")

    def test_js_studio_scores_match_shared_golden_expectations(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node executable is not available")
        studio_test = REPO_ROOT / "tests" / "test_studio.mjs"
        proc = subprocess.run(
            [node, "--test", str(studio_test)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"node --test {studio_test.name} failed:\n{proc.stdout}\n{proc.stderr}",
        )


if __name__ == "__main__":
    unittest.main()
