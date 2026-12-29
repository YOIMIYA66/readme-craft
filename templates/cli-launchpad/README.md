<!-- Template: cli-launchpad (English) | Best for high-speed CLIs, developer runtimes, shell tools, and terminal utilities -->
<!-- Replace <owner>/<repo>, <project-name>, and asset placeholders before publishing. -->

<div align="center">

<!-- Dual-surface icon / lockup -->
<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
    <img src="docs/assets/icon-light.svg" width="80" height="80" alt="<project-name> icon" />
  </picture>
</a>

# <project-name>

**An extremely fast, single-binary CLI that replaces slow multi-tool developer workflows with one deterministic command.**

<!-- Lean badges (<= 5): GitHub native CI + flat.badgen.net release + local self-hosted SVGs (zero timeouts) -->
<p>
  <a href="https://github.com/<owner>/<repo>/actions/workflows/ci.yml">
    <img src="https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg" alt="CI status" />
  </a>
  <a href="https://github.com/<owner>/<repo>/releases">
    <img src="https://flat.badgen.net/github/release/<owner>/<repo>" alt="Latest release" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="License: MIT" />
  </a>
  <img src="docs/assets/badges/platform-cross-platform.svg" alt="Platform: macOS / Linux / Windows" />
  <img src="docs/assets/badges/dependencies-zero.svg" alt="Zero runtime dependencies" />
</p>

<!-- Bilingual switcher -->
<p>
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<br />

<!-- Hero VHS terminal recording (generate via: vhs templates/demos/vhs-studio-hero.tape) -->
<!-- Tip: You can also replace this GIF with a GitHub drag-and-drop MP4 <video> asset for 60fps crispness. -->
<img src="docs/assets/demo.gif" width="820" alt="<project-name> terminal demo" />

</div>

---

## Highlights

- **10–100x faster cold starts** with parallel resolution and global content-addressed caching ([see benchmarks](#performance)).
- **Single static binary** with zero runtime dependencies across macOS, Linux, and Windows ([install in 5 seconds](#installation)).
- **Ergonomic interactive TUI & shortcuts** with instant fuzzy search and non-destructive `--dry-run` previews ([see command showcase](#interactive-command-showcase)).
- **Drop-in CI compatibility** emitting structured JSON, SARIF, and deterministic exit codes ([see architecture](#architecture)).

## Workflows & Surfaces

| Surface | Entry Command | Best For | Reference |
| :--- | :--- | :--- | :--- |
| **CLI Pipeline** | `<project-name> run --verify` | Deterministic local builds and CI checks | [CLI Reference](docs/cli.md) |
| **Interactive TUI** | `<project-name> run --watch` | Live diff preview and fuzzy target filtering | [Command Showcase](#interactive-command-showcase) |
| **Coding Agent Skill** | `npx skills add <owner>/<repo>` | Automated agent workflows and MCP tool calls | [Agent Guide](docs/agents.md) |

## Performance

<!-- Dual-theme Archify waterfall benchmark chart -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmark-waterfall-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/benchmark-waterfall-light.svg" />
  <img src="docs/assets/benchmark-waterfall-light.svg" width="100%" alt="<project-name> cold and warm cache latency benchmark" />
</picture>

| Scenario (1,000-file workspace) | Legacy Tool | `<project-name>` | Speedup |
| :--- | :---: | :---: | :---: |
| **Cold Run (empty cache)** | 18.4 s | **0.62 s** | **29.7x** |
| **Warm Run (cached graph)** | 4.9 s | **0.04 s** | **122.5x** |
| **Peak RSS Memory** | 412 MB | **38 MB** | **10.8x lower** |

## Installation

### macOS & Linux

```bash
curl -LsSf https://github.com/<owner>/<repo>/releases/latest/download/install.sh | sh
```

### Windows (PowerShell)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://github.com/<owner>/<repo>/releases/latest/download/install.ps1 | iex"
```

### Homebrew, Python (`uv`), or Cargo

```bash
# Homebrew
brew install <owner>/tap/<project-name>

# uv / pip
uv tool install <project-name>

# Cargo
cargo install --locked <project-name>
```

### Coding Agent Skill

```bash
# Install agent skill directly for Claude Code, Codex, Cursor, or Antigravity
npx skills add <owner>/<repo>
```

<details>
<summary><strong>More package managers (Scoop, WinGet, Nix, Arch AUR)</strong></summary>

```bash
# Windows (Scoop)
scoop install <project-name>

# Windows (WinGet)
winget install --id <owner>.<project-name> -e

# Nix (flakes)
nix profile install github:<owner>/<repo>

# Arch Linux (AUR)
paru -S <project-name>
```

</details>

## Interactive Command Showcase

Get started in any repository:

```bash
<project-name> init --dry-run
<project-name> run --watch
<project-name> search "deploy"
```

| Shortcut | Action |
| :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>R</kbd> | Open interactive fuzzy command history & filter |
| <kbd>Tab</kbd> | Toggle diff preview pane before applying changes |
| <kbd>Enter</kbd> | Execute selected target or confirm action |
| <kbd>Esc</kbd> / <kbd>q</kbd> | Cancel safely without mutating the workspace |

<!-- Per-command micro-GIFs (generate via: vhs templates/demos/vhs-micro-feature.tape, target < 400 KB each) -->
<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/assets/cmd-init.gif" width="100%" alt="<project-name> init micro-demo" /><br />
      <sub><code>&lt;project-name&gt; init --dry-run</code> · Zero-config workspace detection</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/assets/cmd-watch.gif" width="100%" alt="<project-name> watch micro-demo" /><br />
      <sub><code>&lt;project-name&gt; run --watch</code> · Sub-50ms incremental rebuilds</sub>
    </td>
  </tr>
</table>

## Architecture

<!-- Dual-theme Archify workflow/architecture SVG -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
  <img src="docs/assets/workflow-light.svg" width="100%" alt="<project-name> execution pipeline and cache architecture" />
</picture>

## Telemetry & Privacy

- **Zero background telemetry by default.** `<project-name>` runs offline unless you explicitly invoke remote sync or update checks.
- **No source code or secrets leave your machine.** Diagnostics stay local and respect `DO_NOT_TRACK=1` and `<PROJECT_NAME>_NO_TELEMETRY=1`.
- **Verifiable releases.** Checksums and build provenance attestations are published alongside every GitHub Release.

## Contributing

Bug reports, benchmarks, and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR, and run the local test suite before submitting changes.

## License

Dual-licensed under [MIT](LICENSE) or Apache-2.0 at your option.
