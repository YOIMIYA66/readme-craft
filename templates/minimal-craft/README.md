<!-- Template: minimal-craft (English) | High-signal left-aligned style inspired by uv / claude-code / codex -->
<!-- Replace <owner>/<repo>, <project-name>, and asset placeholders before publishing. -->

<p align="right">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

# <project-name>

[![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/ci.yml)
[![License: MIT](docs/assets/badges/license-mit.svg)](LICENSE)

An ultra-fast, single-binary `<domain>` tool written in `<language>`, built for deterministic local and CI workflows.

<!-- Dual-theme benchmark or terminal demo visual -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmark-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/benchmark-light.svg" />
  <img src="docs/assets/benchmark-light.svg" width="760" alt="<project-name> benchmark comparison" />
</picture>

## Highlights

- **Single static binary** — zero runtime dependencies, cold start under 15 ms.
- **Drop-in compatibility** — supports existing `<ecosystem>` config files out of the box.
- **Deterministic outputs** — reproducible across macOS, Linux, and Windows.
- **Safe by default** — `--dry-run` previews every change before touching disk.
- **Structured diagnostics** — machine-readable JSON output and clear exit codes for CI.

## Install

**macOS and Linux:**

```bash
curl -LsSf https://github.com/<owner>/<repo>/releases/latest/download/install.sh | sh
```

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://github.com/<owner>/<repo>/releases/latest/download/install.ps1 | iex"
```

**Homebrew / Cargo / pip:**

```bash
brew install <project-name>   # or: uv tool install <project-name>
```

## Quickstart

Initialize a project and run your first check in 30 seconds:

```bash
<project-name> init demo && cd demo
<project-name> run --verify
```

```text
Initialized demo/config.toml
[1/2] Validating inputs ... ok (4ms)
[2/2] Writing dist/output.json ... ok (9ms)
Done in 13ms.
```

Inspect planned changes without modifying disk, or emit machine-readable JSON for CI:

```bash
<project-name> run --dry-run --format json
```

## Configuration

Create a `config.toml` in your project root to pin defaults across local runs and CI:

```toml
[project]
name = "<project-name>"
output_dir = "dist"
strict = true
```

## Documentation

- [Installation & Upgrade Guide](docs/installation.md)
- [CLI Reference](docs/cli.md)
- [Configuration Schema](docs/configuration.md)
- [Benchmarks & Methodology](docs/benchmarks.md)
- [Changelog](CHANGELOG.md)

## License

Licensed under the [MIT License](LICENSE).
