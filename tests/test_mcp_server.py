"""Unit tests for the zero-dependency readme-craft stdio MCP Server (`scripts/mcp_server.py`)."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import mcp_server  # noqa: E402
import readme_craft  # noqa: E402


def _call_tool(server: mcp_server.MCPServer, name: str, arguments: dict | None = None, req_id: int = 1) -> tuple[dict, dict]:
    """Invoke a tool via MCPServer.handle_message and return (raw_response, parsed_json_payload)."""
    msg = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments if arguments is not None else {}},
    }
    resp = server.handle_message(msg)
    assert resp is not None, "tools/call must return a response"
    assert "result" in resp, f"Expected result, got: {resp}"
    content = resp["result"]["content"]
    assert isinstance(content, list) and len(content) == 1
    assert content[0]["type"] == "text"
    return resp, json.loads(content[0]["text"])


class TestMCPProtocol(unittest.TestCase):
    def setUp(self) -> None:
        self.server = mcp_server.MCPServer()

    def test_initialize_negotiates_supported_and_fallback_protocol(self) -> None:
        resp_supported = self.server.handle_message(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "test"}},
            }
        )
        assert resp_supported is not None
        res = resp_supported["result"]
        self.assertEqual(res["protocolVersion"], "2025-03-26")
        self.assertEqual(res["capabilities"], {"tools": {}})
        self.assertEqual(res["serverInfo"], {"name": "readme-craft", "version": readme_craft.__version__})

        resp_fallback = self.server.handle_message(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "initialize",
                "params": {"protocolVersion": "1999-01-01"},
            }
        )
        assert resp_fallback is not None
        self.assertEqual(resp_fallback["result"]["protocolVersion"], "2024-11-05")

    def test_notifications_emit_no_response(self) -> None:
        self.assertFalse(self.server.initialized)
        resp = self.server.handle_message({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertIsNone(resp)
        self.assertTrue(self.server.initialized)

        other = self.server.handle_message({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 9}})
        self.assertIsNone(other)

    def test_ping_returns_empty_object(self) -> None:
        resp = self.server.handle_message({"jsonrpc": "2.0", "id": "p-1", "method": "ping"})
        self.assertEqual(resp, {"jsonrpc": "2.0", "id": "p-1", "result": {}})

    def test_unknown_method_returns_32601(self) -> None:
        resp = self.server.handle_message({"jsonrpc": "2.0", "id": 42, "method": "resources/nonexistent"})
        assert resp is not None
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32601)
        self.assertEqual(resp["id"], 42)

        resp_missing_ver = self.server.handle_message({"id": 43, "method": "ping"})
        assert resp_missing_ver is not None
        self.assertEqual(resp_missing_ver["error"]["code"], -32600)

    def test_unknown_tool_returns_32602(self) -> None:
        resp = self.server.handle_message(
            {
                "jsonrpc": "2.0",
                "id": 7,
                "method": "tools/call",
                "params": {"name": "does_not_exist", "arguments": {}},
            }
        )
        assert resp is not None
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32602)

    def test_tools_list_returns_all_eight_tools_with_valid_schemas(self) -> None:
        resp = self.server.handle_message({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
        assert resp is not None
        tools = resp["result"]["tools"]
        names = [t["name"] for t in tools]
        self.assertEqual(
            names,
            [
                "scan_repo",
                "score_readme",
                "compare_readmes",
                "lint_readme",
                "fix_readme",
                "setup_ci",
                "generate_banner",
                "generate_brand_mark",
            ],
        )
        for tool in tools:
            self.assertTrue(tool.get("description"))
            schema = tool.get("inputSchema")
            self.assertIsInstance(schema, dict)
            self.assertEqual(schema.get("type"), "object")
            self.assertIsInstance(schema.get("properties"), dict)

        fix_tool = next(t for t in tools if t["name"] == "fix_readme")
        self.assertIs(fix_tool["inputSchema"]["properties"]["dry_run"]["default"], True)
        setup_tool = next(t for t in tools if t["name"] == "setup_ci")
        self.assertIs(setup_tool["inputSchema"]["properties"]["dry_run"]["default"], True)
        compare_tool = next(t for t in tools if t["name"] == "compare_readmes")
        self.assertEqual(compare_tool["inputSchema"]["properties"]["target_a"]["default"], ".")
        self.assertIn("target_b", compare_tool["inputSchema"]["properties"])
        self.assertIs(compare_tool["inputSchema"]["properties"]["include_markdown"]["default"], True)

    def test_tool_failure_returns_is_error_true(self) -> None:
        resp, payload = _call_tool(
            self.server,
            "scan_repo",
            {"path": str(REPO_ROOT / "definitely_missing_dir_xyz")},
        )
        self.assertTrue(resp["result"]["isError"])
        self.assertIn("error", payload)

        resp_type, payload_type = _call_tool(self.server, "scan_repo", {"probe_cli": "not-a-bool"})
        self.assertTrue(resp_type["result"]["isError"])
        self.assertIn("boolean", payload_type["error"])


class TestMCPTools(unittest.TestCase):
    def setUp(self) -> None:
        self.server = mcp_server.MCPServer()

    def test_scan_repo_on_this_repository(self) -> None:
        resp, data = _call_tool(self.server, "scan_repo", {"path": str(REPO_ROOT), "probe_cli": False})
        self.assertFalse(resp["result"]["isError"])
        self.assertEqual(data["name"], "readme-craft-kit")
        self.assertEqual(data["license"], "MIT")
        self.assertTrue(data["zero_deps"])
        self.assertIn("README.md", data["existing_readmes"])

    def test_score_readme_on_this_repository(self) -> None:
        resp, data = _call_tool(
            self.server,
            "score_readme",
            {"target": str(REPO_ROOT), "include_markdown": True},
        )
        self.assertFalse(resp["result"]["isError"])
        self.assertGreaterEqual(data["score"], 95)
        self.assertEqual(data["grade"], "S")
        self.assertEqual(len(data["dimensions"]), 6)
        self.assertIn("markdown", data)
        self.assertIn("## README Health Audit", data["markdown"])

        resp_no_md, data_no_md = _call_tool(
            self.server,
            "score_readme",
            {"target": str(REPO_ROOT), "include_markdown": False},
        )
        self.assertFalse(resp_no_md["result"]["isError"])
        self.assertNotIn("markdown", data_no_md)

    def test_compare_readmes_on_two_temp_repos(self) -> None:
        good_readme = (
            "# demo-good\n\n"
            "`demo-good` is a zero-dependency toolkit that validates and scores repository "
            "documentation with fast local checks.\n\n"
            "## Quick Start\n\n"
            "```bash\npip install demo-good\n```\n\n"
            "## Verification\n\n"
            "```bash\npython -m unittest\n```\n\n"
            "## License\n\nMIT\n"
        )
        with tempfile.TemporaryDirectory(prefix="mcp-compare-test-") as tmp:
            root = Path(tmp)
            good = root / "good"
            bad = root / "bad"
            good.mkdir()
            bad.mkdir()
            (good / "LICENSE").write_text("MIT License\nPermission is hereby granted.\n", encoding="utf-8")
            (good / "README.md").write_text(good_readme, encoding="utf-8")
            (bad / "README.md").write_text("# demo-bad\n\nNothing here.\n", encoding="utf-8")

            resp, data = _call_tool(
                self.server,
                "compare_readmes",
                {"target_a": str(good), "target_b": str(bad)},
            )
            self.assertFalse(resp["result"]["isError"])
            self.assertGreater(data["scoreA"], data["scoreB"])
            self.assertEqual(data["delta"], data["scoreA"] - data["scoreB"])
            self.assertEqual(data["leader"], "a")
            self.assertEqual(len(data["rows"]), 6)
            for row in data["rows"]:
                self.assertTrue(
                    {"id", "label", "aScore", "aMax", "bScore", "bMax", "delta", "winner"} <= set(row)
                )
                self.assertEqual(row["delta"], row["aScore"] - row["bScore"])
            self.assertIn("## README Health Head-to-Head", data["markdown"])
            self.assertIn("Dimension Breakdown", data["markdown"])

            resp_no_md, data_no_md = _call_tool(
                self.server,
                "compare_readmes",
                {"target_a": str(good), "target_b": str(bad), "include_markdown": False},
            )
            self.assertFalse(resp_no_md["result"]["isError"])
            self.assertNotIn("markdown", data_no_md)
            self.assertEqual(data_no_md["scoreA"], data["scoreA"])

            resp_missing, payload_missing = _call_tool(self.server, "compare_readmes", {})
            self.assertTrue(resp_missing["result"]["isError"])
            self.assertIn("target_b", payload_missing["error"])

    def test_setup_ci_defaults_to_dry_run_and_explicit_apply_writes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mcp-setup-ci-test-") as tmp:
            root = Path(tmp)

            # 1. Omit dry_run -> MUST default to dry_run=True and make ZERO file mutations
            resp_dry, data_dry = _call_tool(self.server, "setup_ci", {"path": str(root)})
            self.assertFalse(resp_dry["result"]["isError"])
            self.assertTrue(data_dry["dry_run"])
            self.assertEqual(
                data_dry["created"],
                [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"],
            )
            self.assertFalse((root / ".github").exists())
            self.assertFalse((root / ".pre-commit-config.yaml").exists())

            # 2. Strict integer validation rejects bool for min_score (isinstance(True, int) trap)
            resp_bool, payload_bool = _call_tool(
                self.server,
                "setup_ci",
                {"path": str(root), "min_score": True},
            )
            self.assertTrue(resp_bool["result"]["isError"])
            self.assertIn("integer", payload_bool["error"])
            self.assertFalse((root / ".github").exists())

            # 3. Explicit dry_run=False writes workflow + pre-commit files
            resp_apply, data_apply = _call_tool(
                self.server,
                "setup_ci",
                {"path": str(root), "dry_run": False},
            )
            self.assertFalse(resp_apply["result"]["isError"])
            self.assertFalse(data_apply["dry_run"])
            self.assertEqual(
                data_apply["created"],
                [".github/workflows/readme-audit.yml", ".pre-commit-config.yaml"],
            )
            workflow = (root / ".github" / "workflows" / "readme-audit.yml").read_text(encoding="utf-8")
            self.assertIn("YOIMIYA66/readme-craft@v1", workflow)
            self.assertIn('min-score: "80"', workflow)
            pre_commit = (root / ".pre-commit-config.yaml").read_text(encoding="utf-8")
            self.assertIn(f"rev: v{readme_craft.__version__}", pre_commit)

    def test_lint_readme_on_this_repository(self) -> None:
        resp, data = _call_tool(self.server, "lint_readme", {"path": str(REPO_ROOT), "strict": True})
        self.assertFalse(resp["result"]["isError"])
        self.assertTrue(data["ok"])
        self.assertEqual(data["errorCount"], 0)
        self.assertEqual(data["warnCount"], 0)

    def test_fix_readme_defaults_to_dry_run_and_can_apply_fixes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mcp-fix-test-") as tmp:
            root = Path(tmp)
            (root / "LICENSE").write_text("MIT License\nPermission is hereby granted, free of charge...", encoding="utf-8")
            (root / "pyproject.toml").write_text(
                '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n'
                '[project]\nname = "demo-pkg"\nversion = "0.1.0"\ndescription = "Demo tool"\ndependencies = []\n',
                encoding="utf-8",
            )
            assets = root / "docs" / "assets"
            assets.mkdir(parents=True, exist_ok=True)
            anim_svg_path = assets / "demo.svg"
            original_svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 40" width="120" height="40">\n'
                "  <style>@keyframes pulse { from { opacity: 0.4; } to { opacity: 1; } } .p { animation: pulse 1s infinite; }</style>\n"
                '  <rect class="p" width="120" height="40" fill="#0ea5e9"/>\n'
                "</svg>\n"
            )
            anim_svg_path.write_text(original_svg, encoding="utf-8")
            readme_path = root / "README.md"
            original_readme = (
                "# demo-pkg\n\n"
                "![MIT](https://img.shields.io/badge/License-MIT-blue)\n\n"
                "A fast zero-dependency demonstration package for automated README health checks.\n\n"
                "![Demo](docs/assets/demo.svg)\n\n"
                "## Install\n\n"
                "```bash\npip install demo-pkg\n```\n\n"
                "## License\n\nMIT\n"
            )
            readme_path.write_text(original_readme, encoding="utf-8")

            # 1. Omit dry_run -> MUST default to dry_run=True and make ZERO file mutations
            resp_dry, data_dry = _call_tool(
                self.server,
                "fix_readme",
                {"path": str(root), "with_llms_txt": True},
            )
            self.assertFalse(resp_dry["result"]["isError"])
            self.assertTrue(data_dry["dryRun"])
            self.assertGreaterEqual(len(data_dry["actions"]), 3)  # shields + motion + llms
            self.assertEqual(readme_path.read_text(encoding="utf-8"), original_readme)
            self.assertEqual(anim_svg_path.read_text(encoding="utf-8"), original_svg)
            self.assertFalse((root / "llms.txt").exists())
            self.assertFalse((assets / "badges").exists())

            # 2. Explicit dry_run=False -> applies fixes and improves score
            resp_apply, data_apply = _call_tool(
                self.server,
                "fix_readme",
                {"path": str(root), "with_llms_txt": True, "dry_run": False},
            )
            self.assertFalse(resp_apply["result"]["isError"])
            self.assertFalse(data_apply["dryRun"])
            self.assertGreater(data_apply["after_score"], data_apply["before_score"])
            self.assertGreater(data_apply["delta"], 0)
            self.assertTrue((root / "llms.txt").is_file())
            self.assertIn("prefers-reduced-motion", anim_svg_path.read_text(encoding="utf-8"))
            self.assertIn("docs/assets/badges/", readme_path.read_text(encoding="utf-8"))

    def test_generate_banner_readonly_and_optional_write(self) -> None:
        resp, data = _call_tool(
            self.server,
            "generate_banner",
            {
                "mode": "cover",
                "title": "DemoCraft",
                "subtitle": "Zero-dependency README engineering",
                "style": "editorial-glass",
                "palette": "cyan",
                "preset": "readme",
                "theme": "both",
                "pills": ["MIT", "Python 3.10+", "Stdlib"],
            },
        )
        self.assertFalse(resp["result"]["isError"])
        self.assertFalse(data["written"])
        self.assertEqual(data["written_files"], [])
        self.assertIn("<picture>", data["snippet"])
        for theme_key in ("dark", "light"):
            svg_str = data["svgs"][theme_key]
            self.assertLess(len(svg_str.encode("utf-8")), 10 * 1024)
            root_el = ET.fromstring(svg_str)
            self.assertTrue(root_el.tag.endswith("svg"))

        # Install-pill & sponsor-card placeholder modes
        _, pill_data = _call_tool(
            self.server,
            "generate_banner",
            {"mode": "install-pill", "command": "pip install readme-craft", "theme": "dark"},
        )
        self.assertIn("prefers-reduced-motion", pill_data["svgs"]["dark"])
        ET.fromstring(pill_data["svgs"]["dark"])

        _, sponsor_data = _call_tool(
            self.server,
            "generate_banner",
            {"mode": "sponsor-card", "placeholder": True, "theme": "light"},
        )
        ET.fromstring(sponsor_data["svgs"]["light"])

        # Explicit relative out_stem writes safely inside base_dir
        with tempfile.TemporaryDirectory(prefix="mcp-banner-test-") as tmp:
            resp_w, data_w = _call_tool(
                self.server,
                "generate_banner",
                {"mode": "cover", "title": "Written", "theme": "both", "base_dir": tmp, "out_stem": "docs/hero-cover"},
            )
            self.assertFalse(resp_w["result"]["isError"])
            self.assertTrue(data_w["written"])
            self.assertEqual(data_w["written_files"], ["docs/hero-cover-dark.svg", "docs/hero-cover-light.svg"])
            for rel_fp in data_w["written_files"]:
                p = Path(tmp) / rel_fp
                self.assertTrue(p.is_file())
                ET.fromstring(p.read_text(encoding="utf-8"))

            # Security: reject '..' traversal and absolute paths
            for bad_stem in ("../escape", "/tmp/abs-escape", "C:\\Windows\\Temp\\escape"):
                resp_bad, payload_bad = _call_tool(
                    self.server,
                    "generate_banner",
                    {"mode": "cover", "title": "Bad", "base_dir": tmp, "out_stem": bad_stem},
                )
                self.assertTrue(resp_bad["result"]["isError"], msg=f"Should reject {bad_stem!r}")
                self.assertIn("error", payload_bad)

    def test_generate_brand_mark_readonly_and_optional_write(self) -> None:
        resp, data = _call_tool(
            self.server,
            "generate_brand_mark",
            {
                "preset": "readme",
                "palette": "cyan",
                "icon_mode": "brand-mark",
                "theme": "both",
            },
        )
        self.assertFalse(resp["result"]["isError"])
        self.assertFalse(data["written"])
        self.assertIn("<picture>", data["snippet"])
        for theme_key in ("dark", "light"):
            svg_str = data["svgs"][theme_key]
            self.assertIn('fill="none"', svg_str)
            self.assertNotIn("<filter", svg_str)
            ET.fromstring(svg_str)

        with tempfile.TemporaryDirectory(prefix="mcp-mark-test-") as tmp:
            resp_w, data_w = _call_tool(
                self.server,
                "generate_brand_mark",
                {
                    "preset": "monogram",
                    "monogram": "RC",
                    "icon_mode": "mono-geek",
                    "theme": "both",
                    "base_dir": tmp,
                    "out_stem": "assets/mark",
                },
            )
            self.assertFalse(resp_w["result"]["isError"])
            self.assertTrue(data_w["written"])
            self.assertEqual(data_w["written_files"], ["assets/mark-dark.svg", "assets/mark-light.svg"])
            for rel_fp in data_w["written_files"]:
                self.assertTrue((Path(tmp) / rel_fp).is_file())

            resp_bad, _ = _call_tool(
                self.server,
                "generate_brand_mark",
                {"preset": "readme", "base_dir": tmp, "out_stem": "../../outside"},
            )
            self.assertTrue(resp_bad["result"]["isError"])


class TestMCPStreamAndCLI(unittest.TestCase):
    def test_serve_stream_framing_sequential_messages(self) -> None:
        lines = [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}),
            "",
            "   ",
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}),
            "{not valid json",
            json.dumps([1, 2, 3]),
            json.dumps({"jsonrpc": "2.0", "id": 4, "method": "unknown/method"}),
        ]
        in_stream = io.StringIO("\n".join(lines) + "\n")
        out_stream = io.StringIO()

        server = mcp_server.MCPServer()
        server.serve(in_stream, out_stream)

        raw_out = [ln for ln in out_stream.getvalue().splitlines() if ln.strip()]
        # 6 responses expected (initialize, ping, tools/list, parse error, invalid request, method not found;
        # empty lines + notifications/initialized emit nothing)
        self.assertEqual(len(raw_out), 6)
        parsed = [json.loads(ln) for ln in raw_out]

        self.assertEqual(parsed[0]["id"], 1)
        self.assertEqual(parsed[0]["result"]["serverInfo"]["name"], "readme-craft")
        self.assertEqual(parsed[1], {"jsonrpc": "2.0", "id": 2, "result": {}})
        self.assertEqual(parsed[2]["id"], 3)
        self.assertEqual(len(parsed[2]["result"]["tools"]), 8)
        self.assertIsNone(parsed[3]["id"])
        self.assertEqual(parsed[3]["error"]["code"], -32700)
        self.assertIsNone(parsed[4]["id"])
        self.assertEqual(parsed[4]["error"]["code"], -32600)
        self.assertEqual(parsed[5]["id"], 4)
        self.assertEqual(parsed[5]["error"]["code"], -32601)

    def test_cli_list_tools_and_version(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "mcp_server.py"), "--list-tools"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        catalog = json.loads(proc.stdout)
        self.assertEqual(len(catalog), 8)
        self.assertEqual([t["name"] for t in catalog], list(mcp_server.TOOL_HANDLERS.keys()))

        proc_ver = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "mcp_server.py"), "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc_ver.returncode, 0)
        self.assertEqual(proc_ver.stdout.strip(), f"readme-craft {readme_craft.__version__}")

    def test_real_stdio_subprocess_roundtrip(self) -> None:
        stdin_payload = (
            json.dumps({"jsonrpc": "2.0", "id": 10, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}})
            + "\n"
            + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})
            + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 11, "method": "ping"})
            + "\n"
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "mcp_server.py")],
            input=stdin_payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(proc.stderr.strip(), "")
        out_lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(out_lines), 2)
        self.assertEqual(json.loads(out_lines[0])["id"], 10)
        self.assertEqual(json.loads(out_lines[1]), {"jsonrpc": "2.0", "id": 11, "result": {}})


if __name__ == "__main__":
    unittest.main()
