"""Multi-ecosystem & monorepo anti-false-positive regression suite (stdlib only)."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

import fix_readme  # noqa: E402
import lint_readme  # noqa: E402
import scan_repo  # noqa: E402
import score_readme  # noqa: E402

MIT_LICENSE = (
    "MIT License\n\n"
    "Permission is hereby granted, free of charge, to any person obtaining a copy of this software.\n"
)
APACHE_LICENSE = (
    "Apache License\n"
    "Version 2.0, January 2004\n"
    "http://www.apache.org/licenses/\n"
)
BSD3_LICENSE = (
    "BSD 3-Clause License\n\n"
    "Redistribution and use in source and binary forms, with or without modification, "
    "are permitted provided that the following conditions are met:\n\n"
    "1. Redistributions of source code must retain the above copyright notice.\n"
    "2. Redistributions in binary form must reproduce the above copyright notice.\n"
    "3. Neither the name of the copyright holder nor the names of its contributors may be used "
    "to endorse or promote products derived from this software without specific prior written permission.\n"
)


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def _simple_svg(label: str, fill: str = "#0969da") -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 120" width="320" height="120" role="img">\n'
        f'  <rect width="320" height="120" rx="12" fill="{fill}"/>\n'
        f'  <text x="160" y="68" text-anchor="middle" font-family="sans-serif" font-size="20" fill="#ffffff">{label}</text>\n'
        "</svg>\n"
    )


def _build_pnpm_monorepo(root: Path) -> None:
    _write(root / "LICENSE", MIT_LICENSE)
    _write(
        root / "pnpm-workspace.yaml",
        'packages:\n  - "packages/*"\n',
    )
    _write(
        root / "package.json",
        """{
  "name": "acme-ui",
  "version": "2.4.0",
  "private": true,
  "description": "Typed component toolkit for accessible React interfaces",
  "packageManager": "pnpm@9.12.0",
  "engines": { "node": ">=20" },
  "workspaces": ["packages/*"],
  "scripts": {
    "build": "pnpm -r build",
    "test": "vitest run",
    "lint": "eslint ."
  },
  "dependencies": {
    "react": "^18.3.1",
    "clsx": "^2.1.1"
  }
}
""",
    )
    _write(
        root / "packages" / "core" / "package.json",
        '{\n  "name": "@acme/core",\n  "version": "2.4.0",\n  "type": "module",\n'
        '  "main": "dist/index.js",\n  "dependencies": { "react": "^18.3.1" }\n}\n',
    )
    _write(
        root / "packages" / "core" / "src" / "index.ts",
        "export interface ButtonProps {\n  label: string;\n}\n\n"
        "export function buttonLabel(props: ButtonProps): string {\n  return props.label.trim();\n}\n",
    )
    _write(
        root / "packages" / "cli" / "package.json",
        '{\n  "name": "@acme/cli",\n  "version": "2.4.0",\n  "type": "module",\n'
        '  "bin": { "acme": "dist/cli.js" }\n}\n',
    )
    _write(
        root / "packages" / "cli" / "src" / "cli.ts",
        "export const cliVersion = '2.4.0';\n",
    )
    _write(root / "docs" / "assets" / "cover-dark.svg", _simple_svg("acme-ui", "#0f172a"))
    _write(root / "docs" / "assets" / "cover-light.svg", _simple_svg("acme-ui", "#e2e8f0"))
    _write(
        root / "README.md",
        """<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg" />
  <img src="docs/assets/cover-light.svg" alt="acme-ui component toolkit cover banner" width="100%" />
</picture>

</div>

# acme-ui

`acme-ui` is a typed component toolkit for building accessible React interfaces with predictable theming and fast builds.

## Installation

```bash
pnpm add @acme/core
```

## Features

| Capability | Description |
| :--- | :--- |
| Typed primitives | Accessible React components with full TypeScript types |
| Workspace packages | Shared core and CLI packages managed by pnpm workspaces |
| Local verification | Fast Vitest test suite and strict lint checks |

## Testing

```bash
pnpm install
pnpm test
```

## License

[MIT](LICENSE)
""",
    )


def _build_rust_workspace(root: Path) -> None:
    _write(root / "LICENSE", APACHE_LICENSE)
    _write(
        root / "Cargo.toml",
        '[workspace]\nmembers = ["crates/core", "crates/cli"]\nresolver = "2"\n',
    )
    _write(
        root / "crates" / "core" / "Cargo.toml",
        '[package]\nname = "forge-core"\nversion = "0.4.0"\nedition = "2021"\n'
        'license = "Apache-2.0"\ndescription = "Deterministic build graph planner"\n',
    )
    _write(
        root / "crates" / "core" / "src" / "lib.rs",
        "pub fn plan_order() -> Vec<&'static str> {\n    vec![\"core\"]\n}\n",
    )
    _write(
        root / "crates" / "cli" / "Cargo.toml",
        '[package]\nname = "forge-cli"\nversion = "0.4.0"\nedition = "2021"\n'
        'license = "Apache-2.0"\ndescription = "Command line interface for forge"\n',
    )
    _write(
        root / "crates" / "cli" / "src" / "main.rs",
        "fn main() {\n    println!(\"forge\");\n}\n",
    )
    _write(root / "docs" / "assets" / "arch-dark.svg", _simple_svg("forge", "#0b1220"))
    _write(root / "docs" / "assets" / "arch-light.svg", _simple_svg("forge", "#f1f5f9"))
    _write(
        root / "README.md",
        """<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/arch-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/arch-light.svg" />
  <img src="docs/assets/arch-light.svg" alt="forge architecture diagram" width="100%" />
</picture>

</div>

# forge

`forge` is a deterministic Cargo workspace planner that validates crate dependency graphs and builds reproducibly.

## Installation

```bash
cargo install forge-cli
```

## Capabilities

| Capability | Description |
| :--- | :--- |
| Graph planning | Resolves crate build order deterministically |
| Workspace aware | Supports multi-crate Cargo workspaces |
| Reproducible | Emits stable build plans for CI caches |

## Testing

```bash
cargo test --workspace
```

## License

[Apache-2.0](LICENSE)
""",
    )


def _build_go_module(root: Path) -> None:
    _write(root / "LICENSE", BSD3_LICENSE)
    _write(
        root / "go.mod",
        "module github.com/acme/gokit\n\ngo 1.23\n",
    )
    _write(
        root / "cmd" / "gokit" / "main.go",
        'package main\n\nimport "fmt"\n\nfunc main() {\n\tfmt.Println("gokit")\n}\n',
    )
    _write(
        root / "README.md",
        """# gokit

`gokit` is a small Go toolkit that streamlines configuration parsing and structured logging for production services.

## Installation

```bash
go install github.com/acme/gokit@latest
```

## Usage

```go
package main

import "github.com/acme/gokit"

func main() {
	_ = gokit.Version
}
```

## Capabilities

| Capability | Description |
| :--- | :--- |
| Config loading | Typed environment parsing with clear errors |
| Logging | Structured JSON output for production services |
| CLI entrypoint | Single static binary installed via go install |

## Testing

```bash
go test ./...
```

## License

[BSD-3-Clause](LICENSE)
""",
    )


def _build_minimal_portal_library(root: Path) -> None:
    _write(root / "LICENSE", MIT_LICENSE)
    _write(
        root / "pyproject.toml",
        """[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "nimbus-kit"
version = "0.6.0"
description = "Focused schema validation library with clear error messages"
requires-python = ">=3.10"
dependencies = ["pydantic>=2.6"]
""",
    )
    _write(
        root / "README.md",
        """# nimbus-kit

Nimbus-kit is a focused schema validation library with explicit defaults and clear error messages for Python services.

Full guides and API reference live on the [documentation portal](https://docs.example.com/nimbus-kit).

## Installation

```bash
pip install nimbus-kit
```

## Quick Start

```python
from nimbus_kit import Schema

schema = Schema({"name": str, "retries": int})
print(schema.validate({"name": "api", "retries": 3}))
```

## Testing

```bash
pytest
```

## License

[MIT](LICENSE)
""",
    )


def _build_bilingual_docker_service(root: Path) -> None:
    _write(root / "LICENSE", MIT_LICENSE)
    _write(
        root / "package.json",
        """{
  "name": "stream-relay",
  "version": "3.1.0",
  "description": "Reliable event relay service with Docker and Node.js runtime",
  "type": "module",
  "engines": { "node": ">=20" },
  "scripts": {
    "start": "node src/server.js",
    "test": "node --test"
  },
  "dependencies": {
    "fastify": "^4.26.0",
    "pino": "^8.19.0"
  }
}
""",
    )
    _write(
        root / "Dockerfile",
        "FROM node:20-alpine\n"
        "WORKDIR /app\n"
        "COPY package.json ./\n"
        "RUN npm install --omit=dev\n"
        "COPY src ./src\n"
        "EXPOSE 8080\n"
        'CMD ["node", "src/server.js"]\n',
    )
    _write(
        root / "compose.yaml",
        "services:\n  relay:\n    build: .\n    ports:\n      - \"8080:8080\"\n",
    )
    _write(
        root / ".github" / "workflows" / "ci.yml",
        "name: CI\n"
        "on: [push, pull_request]\n"
        "jobs:\n"
        "  test:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - run: npm install\n"
        "      - run: npm test\n",
    )
    _write(
        root / "llms.txt",
        "# stream-relay\n\n"
        "> Reliable event relay service with Docker and Node.js runtime.\n\n"
        "## Install\n\n"
        "- Docker Compose: `docker compose up -d`\n"
        "- npm: `npm install stream-relay`\n",
    )
    _write(
        root / "src" / "server.js",
        "export function handler(req, res) {\n  res.send({ ok: true, path: req.url });\n}\n",
    )
    _write(root / "docs" / "assets" / "cover-dark.svg", _simple_svg("stream-relay", "#0f172a"))
    _write(root / "docs" / "assets" / "cover-light.svg", _simple_svg("stream-relay", "#e2e8f0"))
    _write(root / "docs" / "assets" / "badges" / "license-mit.svg", _simple_svg("MIT License", "#2ea44f"))
    _write(root / "docs" / "assets" / "badges" / "node-20.svg", _simple_svg("Node 20", "#0969da"))
    _write(
        root / "README.md",
        """<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg" />
  <img src="docs/assets/cover-light.svg" alt="stream-relay event relay cover banner" width="100%" />
</picture>

<p>
  <img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" />
  <img src="docs/assets/badges/node-20.svg" alt="Node.js 20" height="20" />
</p>

[English](README.md) | [中文](README.zh-CN.md)

</div>

# stream-relay

`stream-relay` is a reliable event relay service that buffers, validates, and forwards webhooks with at-least-once delivery.

## Quick Start

```bash
npm install stream-relay
docker compose up -d
```

## Capabilities

| Capability | Description |
| :--- | :--- |
| Buffered delivery | Persists events before forwarding to downstream sinks |
| Docker ready | Multi-stage friendly container image with Compose file |
| Node.js runtime | Runs on Node.js 20 with structured JSON logs |

## Testing

```bash
npm test
```

## License

[MIT](LICENSE)
""",
    )
    _write(
        root / "README.zh-CN.md",
        """<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg" />
  <img src="docs/assets/cover-light.svg" alt="stream-relay 事件中继服务封面横幅" width="100%" />
</picture>

<p>
  <img src="docs/assets/badges/license-mit.svg" alt="MIT 许可证" height="20" />
  <img src="docs/assets/badges/node-20.svg" alt="Node.js 20 运行时" height="20" />
</p>

[English](README.md) | [中文](README.zh-CN.md)

</div>

# stream-relay

`stream-relay` 是一个可靠的事件中继服务，提供至少一次投递、校验和转发 Webhook 的能力。

## 快速开始

```bash
npm install stream-relay
docker compose up -d
```

## 核心能力

| 能力 | 说明 |
| :--- | :--- |
| 缓冲投递 | 转发前持久化事件，保障下游可靠接收 |
| Docker 支持 | 提供容器镜像与 Docker Compose 启动配置 |
| Node.js 运行时 | 基于 Node.js 20，输出结构化 JSON 日志 |

## 测试验证

```bash
npm test
```

## 许可证

[MIT](LICENSE)
""",
    )


class TestEcosystemParity(unittest.TestCase):
    def _verify_clean_repo(self, root: Path, *, min_score: int) -> dict:
        facts = scan_repo.scan_repository(root)
        self.assertIsInstance(facts, dict)

        readmes = lint_readme.discover_readmes(root)
        self.assertTrue(readmes)
        for rm in readmes:
            findings, _, _ = lint_readme.audit_single_readme(rm, root)
            self.assertEqual(findings, [], f"Unexpected lint findings in {rm.name}: {findings}")
        self.assertEqual(lint_readme.audit_bilingual_parity(readmes, root), [])

        lint_buf = io.StringIO()
        with redirect_stdout(lint_buf):
            rc = lint_readme.main([str(root), "--strict"])
        self.assertEqual(rc, 0, lint_buf.getvalue())

        report = score_readme.score_repository(root)
        self.assertGreaterEqual(report["score"], min_score, score_readme.format_text_report(report))
        self.assertEqual(report["lint_summary"]["error_count"], 0)
        self.assertEqual(report["lint_summary"]["warn_count"], 0)

        fix_res = fix_readme.fix_repository(root, dry_run=False)
        self.assertEqual(fix_res["actions"], [])
        self.assertEqual(fix_res["delta"], 0)
        self.assertEqual(fix_res["after_score"], report["score"])
        return facts

    def test_typescript_pnpm_monorepo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build_pnpm_monorepo(root)
            facts = self._verify_clean_repo(root, min_score=85)

            self.assertTrue(str(facts.get("runtime") or "").startswith("Node.js"))
            self.assertIn("TypeScript", facts["languages_detected"])
            self.assertIs(facts["zero_deps"], False)
            self.assertEqual(facts["license"], "MIT")
            self.assertEqual(facts["name"], "acme-ui")
            self.assertIn("@acme/core", (root / "README.md").read_text(encoding="utf-8"))

    def test_rust_cargo_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build_rust_workspace(root)
            facts = self._verify_clean_repo(root, min_score=85)

            self.assertTrue(str(facts.get("runtime") or "").startswith("Rust"))
            self.assertEqual(facts["license"], "Apache-2.0")
            self.assertIn("Rust", facts["languages_detected"])
            self.assertIs(facts["zero_deps"], False)
            readme = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("cargo install forge-cli", readme)
            self.assertIn("<picture>", readme)

    def test_go_module(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build_go_module(root)
            facts = self._verify_clean_repo(root, min_score=85)

            self.assertTrue(str(facts.get("runtime") or "").startswith("Go"))
            self.assertEqual(facts["license"], "BSD-3-Clause")
            self.assertIn("Go", facts["languages_detected"])
            self.assertEqual(facts["name"], "gokit")
            channels = {d["channel"] for d in facts["distributions"]}
            self.assertIn("go", channels)
            self.assertIn("go install github.com/acme/gokit@latest", (root / "README.md").read_text(encoding="utf-8"))

    def test_concise_minimal_portal_library(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build_minimal_portal_library(root)
            facts = self._verify_clean_repo(root, min_score=80)

            self.assertTrue(str(facts.get("runtime") or "").startswith("Python"))
            self.assertEqual(facts["license"], "MIT")
            self.assertIs(facts["zero_deps"], False)
            readme = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("https://docs.example.com/nimbus-kit", readme)
            self.assertNotIn("docs/assets", readme)

    def test_bilingual_node_docker_service(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build_bilingual_docker_service(root)
            facts = self._verify_clean_repo(root, min_score=95)

            self.assertTrue(str(facts.get("runtime") or "").startswith("Node.js"))
            self.assertEqual(facts["license"], "MIT")
            channels = {d["channel"] for d in facts["distributions"]}
            self.assertIn("docker", channels)
            self.assertIs(facts["docker"]["has_dockerfile"], True)
            self.assertEqual(facts["ci_workflow"], "ci.yml")
            self.assertEqual(facts["existing_readmes"], ["README.md", "README.zh-CN.md"])
            zh = (root / "README.zh-CN.md").read_text(encoding="utf-8")
            self.assertIn("README.md", zh)
            self.assertIn("README.zh-CN.md", (root / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
