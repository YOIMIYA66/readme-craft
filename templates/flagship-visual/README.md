<!-- Template: flagship-visual (English) | Best for developer tools, CLIs, SDKs, and flagship OSS -->
<!-- Replace <owner>/<repo>, <project-name>, and asset placeholders before publishing. -->

<div align="center">

<!-- Generate a crisp 128x128 SVG icon via: python scripts/make_icon.py --preset flow --palette cyan --out docs/assets/icon.svg -->
<a href="https://github.com/<owner>/<repo>">
  <img src="docs/assets/icon.svg" width="80" height="80" alt="<project-name> icon" />
</a>

<!-- Optional Dual-Theme Hero Cover Banner (1200x300): uncomment to use a wide brand cover instead of the square icon above
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-banner-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-banner-light.png" />
  <img src="docs/assets/hero-banner-light.png" width="100%" alt="<project-name> cover banner" />
</picture>
-->

# <project-name>

**One-line value proposition: what `<project-name>` does, who it is for, and the measurable outcome.**

<!-- Self-hosted flat-square badges (zero external timeouts) + GitHub native CI + optional flat.badgen.net release badge -->
<!-- Generate local badges via: python scripts/make_badges.py --manifest badges.json --out-dir docs/assets/badges -->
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

<!-- Language switcher & single-line anchor navigation -->
<p>
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p>
  <a href="#why-project-name">Why</a> ·
  <a href="#whats-new">What's New</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#quickstart">Quickstart</a> ·
  <a href="#security-and-guarantees">Guarantees</a> ·
  <a href="#reference">Reference</a>
</p>

<br />

<!-- 10–15s terminal or product GIF (generate with VHS: vhs demo.tape) -->
<img src="docs/assets/demo.gif" width="820" alt="<project-name> 15-second demo" />

</div>

---

<!-- Optional AI-agent discovery callout (pair with a root llms.txt file) -->
> [!NOTE]
> Using an AI coding agent? Point it to [`llms.txt`](llms.txt) for concise architecture and API context.

## Why `<project-name>`

<!-- Keep to 2–3 crisp sentences framing the bottleneck, followed by a scannable pain-point comparison. -->

Existing workflows force teams to glue fragile scripts together, wait on external network calls, or debug silent state drift. `<project-name>` replaces ad-hoc steps with a single deterministic pipeline that runs locally in milliseconds.

| Pain Point | Traditional Approach | With `<project-name>` |
| :--- | :--- | :--- |
| **Setup & Runtime** | Heavy runtime + transitive dependency conflicts | Single binary / zero runtime dependencies |
| **Reliability** | Flaky external services and undocumented flags | Deterministic offline-first execution |
| **Safety** | Implicit mutations with unclear side effects | Read-only `--dry-run` preflight by default |
| **Observability** | Unstructured logs scattered across steps | Structured exit codes, diffs, and JSON output |

## What's New

### v1.4.0 <sub>· 2026-04-15 · [release notes](https://github.com/<owner>/<repo>/releases/tag/v1.4.0)</sub>

- **Incremental graph cache** — Cuts warm rebuild latency by 68% across monorepo workspaces.
- **Deterministic JSON & SARIF output** — Emits machine-readable diagnostics for CI annotations out of the box.
- **Signed release attestations** — Publishes `SHA256SUMS` and Sigstore provenance bundles for every binary.

<details>
<summary><strong>Previous releases (v1.3.0 – v1.0.0)</strong></summary>

- **v1.3.0** *(2026-02-10)* — Added interactive `--dry-run` diff preview and Windows ARM64 prebuilt binaries.
- **v1.2.0** *(2025-11-18)* — Introduced zero-config workspace detection and `config.toml` schema validation.
- **v1.0.0** *(2025-08-01)* — Initial stable release with cross-platform single-binary distribution.

</details>

## Architecture

<!-- Dual-theme Archify SVG diagram: GitHub automatically selects dark or light based on user theme -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
  <img src="docs/assets/workflow-light.svg" width="100%" alt="<project-name> architecture and data flow" />
</picture>

## Quickstart

### Install

```bash
# macOS / Linux (Homebrew)
brew install <owner>/tap/<project-name>

# Python / uv
uv tool install <project-name>

# Windows (Scoop)
scoop install <project-name>
```

### Run Your First Command

```bash
# Inspect planned changes without modifying any files
<project-name> init --dry-run

# Apply configuration and run verification
<project-name> run --verify
```

Expected output:

```text
[ok] preflight check passed (0 mutations)
[ok] generated artifacts in 42ms -> ./dist/
```

### One-Click AI Agent Install Prompt

<!-- Safety-first Tier A/B prompt: inspect environment first, confirm before elevated/system changes -->
<details>
<summary>Copy-paste prompt for Claude Code, Codex, Cursor, or Antigravity</summary>

```text
Inspect my current workspace and OS, then install `<project-name>` from https://github.com/<owner>/<repo> using the least-privileged user-scoped method available (prefer Homebrew, uv, pipx, or user bin over global sudo).
Before running any install or configuration command that modifies files outside this repo, show me the exact command and wait for confirmation.
After installation, verify with `<project-name> --version` and run `<project-name> --help` (read-only).
```

</details>

## Security and Guarantees

<!-- Explicit trust boundaries reassure enterprise and security-conscious adopters -->

| Guarantee | Scope / Behavior | Verification |
| :--- | :--- | :--- |
| **Local-First Execution** | No telemetry, analytics, or background phone-home | Inspect `src/` network imports |
| **Non-Destructive Default** | `--dry-run` previews every file write before mutation | Unit & CLI dry-run suite |
| **Minimal Permissions** | Runs unprivileged; never writes outside `--out` target | Path traversal & sandbox tests |
| **Reproducible Output** | Byte-for-byte identical artifacts across platforms | Cross-OS CI matrix |

## Reference

<!-- Collapse dense CLI flags and config schemas to keep the landing page scannable -->

<details>
<summary><strong>CLI Commands & Flags</strong></summary>

| Command | Flag | Default | Description |
| :--- | :--- | :--- | :--- |
| `init` | `--dry-run` | `false` | Preview generated config without writing files |
| `run` | `--config <path>` | `./config.toml` | Path to project configuration file |
| `run` | `--format <type>` | `text` | Output format (`text`, `json`, `markdown`) |
| `verify` | `--strict` | `false` | Fail on warnings as well as errors |

</details>

<details>
<summary><strong>Configuration File (<code>config.toml</code>)</strong></summary>

```toml
[project]
name = "<project-name>"
output_dir = "dist"

[safety]
dry_run = false
strict = true
```

</details>

<!-- Optional blocks (see templates/blocks/):
  - Contributors & Maintainers SVG wall (templates/blocks/contributors-maintainers.md)
  - Star History chart once >= 50 stars (templates/blocks/star-history.md)
-->

## License

Code is licensed under the [MIT License](LICENSE). See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
