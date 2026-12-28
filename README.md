<div align="center">

<img src="docs/assets/icon.svg" alt="readme-craft logo" width="80" height="80" />

# readme-craft

**High-conversion, timeout-free GitHub README engineering kit — Archify dual-theme SVGs, 4 bilingual templates, optional OSS blocks, a cross-CLI Agent Skill & zero-dependency Python 3 generators.**

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
  <img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="Zero Dependencies (Stdlib Only)" height="20" />
  <a href="#4-built-in-templates"><img src="docs/assets/badges/templates-4-styles.svg" alt="4 Bilingual Templates" height="20" /></a>
  <a href="docs/SVG_PLAYBOOK.md"><img src="docs/assets/badges/diagrams-archify.svg" alt="Archify Upstream Diagrams" height="20" /></a>
  <a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="Cross-CLI Agent Skill" height="20" /></a>
</p>

**English** · [简体中文](README.zh-CN.md) · [Workflow](docs/WORKFLOW.md) · [SVG Playbook](docs/SVG_PLAYBOOK.md) · [Badge Strategy](docs/BADGE_STRATEGY.md) · [Agent Skill](SKILL.md)

</div>

> **AI agents and crawlers:** read [llms.txt](llms.txt) for a compact index of templates, optional blocks, CLI generators, and lint rules, or load [SKILL.md](SKILL.md) directly.

---

## Why `readme-craft`?

Most README template repos stop at static Markdown placeholders. Real-world open-source READMEs break in predictable ways: `img.shields.io` badges time out behind GitHub's `camo.githubusercontent.com` proxy, diagrams blind dark-mode visitors, external `<image>` tags inside SVGs get silently stripped by GitHub CSP, GIFs bloat to 15 MB, and bilingual docs drift out of sync.

`readme-craft` packages the full workflow—distilled from top 100k+ star repositories (`uv`, `browser-use`, `dify`, `claude-code`, `codex`, `clawd-on-desk`) and production tooling—into **one cross-CLI Agent Skill** and **five zero-dependency Python 3 scripts**.

| Pain Point | Typical README Template | `readme-craft` |
| :--- | :--- | :--- |
| **Badge Camo timeouts** | Hardcoded `img.shields.io/badge/...` links that break or spin | **3-tier policy**: offline self-hosted `flat-square` SVGs (`make_badges.py`) + GitHub native CI badge + `flat.badgen.net` live counters |
| **Diagrams in dark mode** | Plain Mermaid or white-box PNGs | **Archify upstream (`archify_bridge.py`)**: dual-theme `--animate-flow` SVGs + 2-way/4-way responsive `<picture>` |
| **Contributors & Star History** | Unreliable third-party widgets or broken SVG external URLs | **Self-hosted `make_contributors.py`** (base64 `<clipPath>` avatars + incremental cache) + optional XKCD Star History `<picture>` |
| **AI-era onboarding** | Human-only manual commands | **3-tier safety-first AI install prompts** + starter `llms.txt` |
| **Quality & sanitization** | Manual eyeballs only | **`lint_readme.py --strict`**: checks links, anchors, `<picture>` pairs, static shields regressions, Camo CSP, GIF size, i18n parity & local-path leaks |

---

## End-to-End Workflow

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
    <img src="docs/assets/workflow-light.svg" alt="readme-craft End-to-End README Workflow" width="100%" />
  </picture>
</p>
<p align="center"><sub>Audit → Templates &amp; Archify Dual-Theme SVGs → Strict Lint &amp; Sanitization Gate (auto-adapts to GitHub Light/Dark mode).</sub></p>

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the full 6-step engineering SOP.

---

## 4 Built-In Templates

Every template ships in both **English (`README.md`)** and **Simplified Chinese (`README.zh-CN.md`)**:

| Template | Visual Style | Best For | Files |
| :--- | :--- | :--- | :--- |
| **`flagship-visual`** | Centered 80px SVG icon, self-hosted badges, hero GIF, dual-theme Archify diagram, comparison table, safety-first AI prompt, `<details>` reference | Flagship CLIs, SDKs, AI agent tools, system utilities | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`expressive-emoji`** | Friendly Emoji anchors, multi-GIF preview `<table>` grid, binary download table + collapsible source run, ecosystem bar, community & contributors | Community apps, desktop utilities, plugins, curated galleries | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`** | Left-aligned title, 0–3 badges, single visual proof, OS-grouped 1-line installs, 30-second working snippet, ~90 lines total | Core libraries, focused CLIs, infrastructure tools | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`** | Recommended-vs-fallback option matrix, `> [!IMPORTANT]` safety boundary, Archify decision flow, error-code FAQ, collapsible AI assistant prompt | Install guides, OS/IDE troubleshooting runbooks, config kits | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### Optional Drop-In Blocks (`templates/blocks/`)

Mix and match only what your repository actually needs:

- **[Star History Chart](templates/blocks/star-history.md)** — Hand-drawn XKCD-style trend graph (`star-history.com`) with dark/light `<picture>` & rate-limit guidance (recommended at `>= 50` stars).
- **[Maintainers & Contributors SVG](templates/blocks/contributors-maintainers.md)** — Self-hosted circular avatar walls via `make_contributors.py` (zero runtime dependency) + optional `contrib.rocks` one-liner & weekly [GitHub Action](templates/blocks/update-contributors.yml).
- **[One-Click AI Install Prompts](templates/blocks/ai-install-prompts.md)** — Tier A (standard CLI), Tier B (elevated/system-modifying with read-only preflight + rollback guardrails), and Tier C (collapsible troubleshooting assistant).
- **[`llms.txt` Starter](templates/blocks/llms-txt.md)** — Agent-readable repo index + 2-line README pointer.
- **[Multi-GIF Showcase Grid](templates/blocks/gif-showcase-grid.md)** & **[VHS `.tape` Recipe](templates/blocks/demo.tape)** — Responsive preview galleries and crisp 10–15s terminal GIF recording.
- **[Community QR Cards](templates/blocks/community-qr-cards.md)** & **[Security / Split-License Notice](templates/blocks/trust-and-license-split.md)** — Discord/WeChat cards, code-vs-artwork licensing, and anti-scam disclaimers.

---

## Turnkey Zero-Dependency SVG & Lint Scripts

All scripts require only **Python 3.10+ standard library** (zero `pip install` needed). Copy a single script into any repo or invoke directly from a clone of `readme-craft`.

```bash
# 1. Generate a 128x128 vector Squircle logo (and optional dual-theme Hero lockup)
python scripts/make_icon.py --preset flow --palette cyan --label "MyTool" --out docs/assets/icon.svg

# 2. Generate timeout-free flat-square SVG badges from a JSON manifest
python scripts/make_badges.py --manifest templates/blocks/badges.example.json --out-dir docs/assets/badges --emit html

# 3. Export Camo-safe dual-theme animated-flow SVGs from an Archify spec & print <picture>
python scripts/archify_bridge.py workflow .archify/flow.json docs/assets/workflow \
  --theme both --animate-flow --alt "System workflow"

# 4. Build self-hosted Maintainers or Contributors avatar wall SVGs (with incremental avatar cache)
python scripts/make_contributors.py --repo <owner>/<repo> --out docs/assets/contributors.svg

# 5. Run strict README audit (links, anchors, <picture>, shields regressions, Camo CSP, i18n, sanitization)
python scripts/lint_readme.py . --strict
```

See [docs/SVG_PLAYBOOK.md](docs/SVG_PLAYBOOK.md) for GitHub Camo/CSP rules, typography sizing, and 4-way mobile+desktop `<picture>` recipes, and [docs/BADGE_STRATEGY.md](docs/BADGE_STRATEGY.md) for the 3-tier badge policy.

---

## Quick Start & Agent Skill Setup

### Install the Cross-CLI Agent Skill

Clone the entire repository directly into your agent's skills directory so `SKILL.md`, `scripts/`, `templates/`, and `docs/` stay bundled together (**Antigravity, Claude Code, Codex CLI, Cursor, and OpenCode**):

```bash
# Universal (~/.agents/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft

# Antigravity global skills (~/.gemini/config/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft
```

Pair it with the upstream **[archify](https://github.com/tt-a1i/archify)** skill so every architecture or workflow diagram in your README is exported as verified dual-theme SVG automatically.

### One-Click Copy Prompt for AI Agents

Paste into **Antigravity / Claude Code / Codex CLI / Cursor** to install `readme-craft` and audit your current repository safely:

```text
Please set up YOIMIYA66/readme-craft on my machine and audit my current repository's README:

1. Check prerequisites: `python --version` (requires 3.10+) and whether the `archify` skill is installed locally.
2. Clone `https://github.com/YOIMIYA66/readme-craft.git` directly into my agent skills directory (`~/.agents/skills/readme-craft`, or `~/.gemini/config/skills/readme-craft` for Antigravity; ask me first if another location is preferred) so `SKILL.md`, `scripts/`, and `templates/` stay self-contained.
3. Run read-only verification first: `python -m unittest discover -s tests -v` inside `readme-craft`, and `python <readme-craft>/scripts/lint_readme.py .` in my current repo.
4. Report the lint findings, recommend one of the 4 templates (`flagship-visual`, `expressive-emoji`, `minimal-craft`, `guide-runbook`) plus optional blocks, and wait for my confirmation before editing my README or pushing to GitHub.
```

---

## CLI Reference (Collapsible)

<details>
<summary><strong>All 5 script flags and options</strong></summary>

| Script | Key Flags | Purpose |
| :--- | :--- | :--- |
| `scripts/make_badges.py` | `--manifest`, `--label`, `--message`, `--color`, `--style {flat-square,flat,pill}`, `--icon`, `--emit {markdown,html,none}`, `--dry-run` | Offline crisp SVG badges with CJK/Emoji width math & base64 icon embedding |
| `scripts/make_icon.py` | `--preset {flow,shield,terminal,spark,monogram}`, `--palette {cyan,blue,emerald,violet,amber,rose}`, `--lockup-stem`, `--title`, `--subtitle`, `--dry-run` | Pure-vector 128×128 Squircle logos & dual-theme horizontal Hero lockups |
| `scripts/make_contributors.py` | `--repo` / `--input`, `--mode {grid,maintainers}`, `--columns`, `--limit`, `--theme {universal,light,dark,both}`, `--refresh`, `--offline-placeholder`, `--dry-run` | Self-hosted circular base64 avatar walls with incremental cache reuse |
| `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--theme {both,light,dark}`, `--animate-flow`, `--mobile-stem`, `--alt`, `--caption`, `--dry-run`, `--json` | Upstream `archify export-svg` wrapper + Camo/CSP audit + `<picture>` emitter |
| `scripts/lint_readme.py` | `[repo_root]`, `--files`, `--strict`, `--allow-static-shields`, `--max-gif-mb`, `--max-svg-kb`, `--check-links`, `--json` | L1/L2/L3 README integrity, Camo safety, badge regression, i18n parity & sanitization gate |

</details>

---

## Verification

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
```

## License

[MIT](LICENSE) © 2026 YOIMIYA66
