<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
  <img src="docs/assets/icon-light.svg" alt="readme-craft logo" width="84" height="84" />
</picture>

# readme-craft

**High-conversion, timeout-free GitHub README engineering kit — Archify dual-theme SVGs, 4 bilingual templates, one-command `shields.io` migration, Composite GitHub Action, cross-CLI Agent Skill & zero-dependency Python 3 generators.**

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
  <img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="Zero Dependencies (Stdlib Only)" height="20" />
  <a href="#4-built-in-templates"><img src="docs/assets/badges/templates-4-styles.svg" alt="4 Bilingual Templates" height="20" /></a>
  <a href="docs/SVG_PLAYBOOK.md"><img src="docs/assets/badges/diagrams-archify.svg" alt="Archify Upstream Diagrams" height="20" /></a>
  <a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="Cross-CLI Agent Skill" height="20" /></a>
</p>

**English** · [简体中文](README.zh-CN.md) · [Workflow](docs/WORKFLOW.md) · [SVG Playbook](docs/SVG_PLAYBOOK.md) · [Badge Strategy](docs/BADGE_STRATEGY.md) · [Upstream Ecosystem](docs/UPSTREAM_ECOSYSTEM.md) · [Agent Skill](SKILL.md)

<br />

<img src="docs/assets/terminal-demo.svg" alt="readme-craft CLI demo: scaffold, migrate shields.io badges, export Archify SVGs, and pass strict lint" width="92%" />

</div>

> **AI agents and crawlers:** read [llms.txt](llms.txt) for a compact index of templates, optional blocks, CLI generators, and lint rules, or load [SKILL.md](SKILL.md) directly.

---

## Why `readme-craft`?

Most README template repos stop at static Markdown placeholders. Real-world open-source READMEs fail in predictable ways: `img.shields.io` badges time out behind GitHub's `camo.githubusercontent.com` proxy, diagrams blind dark-mode visitors, external `<image>` tags inside SVGs are silently blocked by GitHub CSP, GIFs bloat to 15 MB, and bilingual docs drift out of sync.

`readme-craft` packages the full workflow—distilled from top 100k+ star repositories (`uv`, `browser-use`, `dify`, `claude-code`, `codex`, `clawd-on-desk`) and specialized open-source Skills—into **one cross-CLI Agent Skill**, **a Composite GitHub Action**, and **seven zero-dependency Python 3 scripts**.

| Pain Point | Typical README Template | `readme-craft` |
| :--- | :--- | :--- |
| **Badge Camo timeouts** | Hardcoded `img.shields.io/badge/...` links that break or spin | **3-tier policy + `--migrate`**: convert legacy `shields.io` links to offline `flat-square` SVGs (`make_badges.py`) + 20 built-in icons + native CI badge + `flat.badgen.net` |
| **Diagrams in dark mode** | Plain Mermaid or white-box PNGs | **Archify upstream (`archify_bridge.py`)**: dual-theme `--animate-flow` SVGs + 2-way/4-way responsive `<picture>` |
| **Icons & Social Preview** | Hand-coding raw SVG coordinates or paying external tools | **Upstream routing** (`ip-as-logo-skill` / `generate-icons`) + offline `make_icon.py` (8 presets, 32px Light/Dark `--gallery-html`, 1280×640 `--social-preview`) |
| **Contributors & Star History** | Unreliable third-party widgets or rate-limited SVGs | **100% self-hosted `make_contributors.py` & `make_star_history.py`** (base64 `<clipPath>` avatars + sketchy dual-theme XKCD star curves + weekly Actions) |
| **Quality, CI & sanitization** | Manual eyeballs only | **`lint_readme.py --strict --format github` + `action.yml`**: inline PR annotations for links, anchors, `<picture>`, static shields, Camo CSP, image dims, fences & path leaks |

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

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/templates-overview-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/templates-overview-light.svg" />
    <img src="docs/assets/templates-overview-light.svg" alt="Visual blueprint comparing the 4 built-in readme-craft templates" width="100%" />
  </picture>
</p>

Every template ships in both **English (`README.md`)** and **Simplified Chinese (`README.zh-CN.md`)**:

| Template | Visual Style | Best For | Files |
| :--- | :--- | :--- | :--- |
| **`flagship-visual`** | Centered 80px SVG icon, self-hosted badges, hero demo, dual-theme Archify diagram, comparison table, safety-first AI prompt, `<details>` reference | Flagship CLIs, SDKs, AI agent tools, system utilities | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`expressive-emoji`** | Friendly Emoji anchors, multi-GIF preview `<table>` grid, binary download table + collapsible source run, ecosystem bar, community & contributors | Community apps, desktop utilities, plugins, curated galleries | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`** | Left-aligned title, 0–3 badges, single visual proof, OS-grouped 1-line installs, 30-second working snippet, ~90 lines total | Core libraries, focused CLIs, infrastructure tools | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`** | Recommended-vs-fallback option matrix, `> [!IMPORTANT]` safety boundary, Archify decision flow, error-code FAQ, collapsible AI assistant prompt | Install guides, OS/IDE troubleshooting runbooks, config kits | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### Optional Drop-In Blocks (`templates/blocks/`)

- **[Star History Chart](templates/blocks/star-history.md)** — Live XKCD `star-history.com` `<picture>` OR 100% self-hosted `make_star_history.py` + weekly [GitHub Action](templates/blocks/update-star-history.yml) (recommended at `>= 50` stars).
- **[Maintainers & Contributors SVG](templates/blocks/contributors-maintainers.md)** — Self-hosted circular base64 avatar walls via `make_contributors.py` + weekly [GitHub Action](templates/blocks/update-contributors.yml) (or `contrib.rocks` one-liner).
- **[One-Click AI Install Prompts](templates/blocks/ai-install-prompts.md)** — Tier A (standard CLI), Tier B (elevated system tools with read-only preflight + rollback), and Tier C (collapsible troubleshooting).
- **[`llms.txt` Starter](templates/blocks/llms-txt.md)**, **[Multi-GIF Grid](templates/blocks/gif-showcase-grid.md)**, **[VHS `.tape`](templates/blocks/demo.tape)**, **[Community QR Cards](templates/blocks/community-qr-cards.md)**, and **[Trust / Split-License Notice](templates/blocks/trust-and-license-split.md)**.

---

## Turnkey Zero-Dependency CLI & GitHub Action

All scripts require only **Python 3.10+ standard library** (`dependencies = []`). Run single scripts directly, install locally as the unified `readme-craft` CLI (`pip install -e .`), or add our Composite GitHub Action in 4 lines.

```bash
# 0. Optional: install unified CLI (zero third-party dependencies)
pip install -e .

# 1. Auto-detect git/LICENSE/runtime/CI & scaffold a complete README + icon + local badges
readme-craft init --target . --template flagship-visual --bilingual --dry-run

# 2. One-command migration: convert legacy img.shields.io/badge/... URLs in README.md to local SVGs
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run

# 3. Generate a dual-theme (Light + Dark) 128x128 logo, 32px comparison gallery & Social Preview
readme-craft icon --preset readme --palette cyan --surface both --label "MyTool" \
  --out docs/assets/icon --gallery-html .tmp/gallery.html --social-preview docs/assets/social-preview.svg

# 4. Export Camo-safe dual-theme animated-flow SVGs from Archify & emit <picture>
readme-craft archify workflow .archify/flow.json docs/assets/workflow --theme both --animate-flow

# 5. Build self-hosted Contributors wall & hand-drawn dual-theme Star History SVGs
readme-craft contributors --repo <owner>/<repo> --out docs/assets/contributors.svg
readme-craft star-history --repo <owner>/<repo> --theme both --out docs/assets/star-history

# 6. Run strict README lint & sanitization gate (supports text, json, and github PR annotations)
readme-craft lint . --strict --format github
```

### Add to GitHub Actions in 4 Lines (`action.yml`)

```yaml
- uses: actions/checkout@v4
- uses: YOIMIYA66/readme-craft@v1
  with:
    strict: "true"
    format: "github"
```

---

## Quick Start & Cross-CLI Agent Skill

Clone the repository directly into your agent's skills folder so `SKILL.md`, `scripts/`, `templates/`, and `docs/` stay bundled (**Antigravity, Claude Code, Codex CLI, Cursor, OpenCode**):

```bash
# Universal (~/.agents/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft

# Antigravity global skills (~/.gemini/config/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft
```

### One-Click Copy Prompt for AI Agents

```text
Please set up YOIMIYA66/readme-craft on my machine and audit my current repository's README:

1. Check prerequisites: `python --version` (requires 3.10+) and whether upstream `archify` is installed locally.
2. Clone `https://github.com/YOIMIYA66/readme-craft.git` directly into my agent skills directory (`~/.agents/skills/readme-craft`, or `~/.gemini/config/skills/readme-craft` for Antigravity; ask me first if another location is preferred).
3. Run read-only verification first: `python -m unittest discover -s tests -v` inside `readme-craft`, and `python <readme-craft>/scripts/lint_readme.py .` in my current repo.
4. Report lint findings, recommend one of the 4 templates plus optional blocks (and whether `--migrate` should convert legacy shields.io badges), and wait for my confirmation before editing files or pushing to GitHub.
```

---

## Upstream Ecosystem & Acknowledgments

We avoid reinventing specialized tools—delegate directly to these upstreams when their specialty fits (full routing & clean-room license notes in [docs/UPSTREAM_ECOSYSTEM.md](docs/UPSTREAM_ECOSYSTEM.md)):

| Upstream Project | Role in Workflow | License |
| :--- | :--- | :---: |
| **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** | Primary diagram engine (`export-svg --theme both --animate-flow`, `story svg/video`) | Apache-2.0 |
| **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** | Recommended upstream for AI-generated Mascot & luminous 2.5D App Icon PNGs (inspired our 32×32 legibility check) | MIT |
| **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | Recommended upstream for full custom UI icon packs matched to repo CSS design tokens | MIT |
| **[`op7418/logo-generator-skill`](https://github.com/op7418/logo-generator-skill)** | Inspiration for multi-variant HTML logo comparison galleries *(clean-room implementation in `make_icon.py`)* | Reference |
| **[`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)** | Inspiration for self-hosted base64 avatar walls & multi-GIF preview grids *(clean-room MIT implementation)* | Reference |
| **[`star-history/star-history`](https://github.com/star-history/star-history)** | Iconic XKCD hand-drawn star trend visualization (supported via both live `<picture>` and offline `make_star_history.py`) | MIT |
| **[`simple-icons`](https://github.com/simple-icons/simple-icons)** · **[`lucide`](https://github.com/lucide-icons/lucide)** · **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** | Standard brand/UI SVGs for `--icon <file.svg>` and reproducible terminal GIF `.tape` recordings | CC0 / ISC / MIT |

---

## CLI Reference (Collapsible)

<details>
<summary><strong>All 7 scripts & CLI subcommands</strong></summary>

| Subcommand / Script | Key Flags | Purpose |
| :--- | :--- | :--- |
| `init` / `scripts/init_readme.py` | `--target`, `--template`, `--bilingual`, `--icon-preset`, `--palette`, `--with-llms-txt`, `--force`, `--dry-run` | Auto-detect repo metadata & scaffold README, icon, and Tier-1 badges |
| `badges` / `scripts/make_badges.py` | `--manifest`, `--migrate <README>`, `--list-icons`, `--label`, `--message`, `--color`, `--style`, `--icon`, `--emit`, `--dry-run` | Offline crisp SVG badges, 20 built-in icons & one-command `shields.io` migration |
| `icon` / `scripts/make_icon.py` | `--preset` (9 styles), `--palette` (6 themes), `--surface {dark,light,both}`, `--lockup-stem`, `--gallery-html`, `--social-preview`, `--dry-run` | Light & Dark 128×128 Squircle logos, dual-theme lockups, 32px gallery & 1280×640 Social Preview |
| `contributors` / `scripts/make_contributors.py` | `--repo` / `--input`, `--mode {grid,maintainers}`, `--columns`, `--limit`, `--theme {universal,light,dark,both}`, `--refresh`, `--dry-run` | Self-hosted circular base64 avatar walls with incremental cache reuse |
| `star-history` / `scripts/make_star_history.py` | `--repo` / `--input`, `--theme {both,light,dark}`, `--accent`, `--max-samples`, `--out`, `--dry-run` | Zero-timeout self-hosted hand-drawn dual-theme Star History SVGs |
| `archify` / `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--theme {both,light,dark}`, `--animate-flow`, `--mobile-stem`, `--alt`, `--caption`, `--dry-run`, `--json` | Upstream `archify export-svg` wrapper + Camo/CSP audit + `<picture>` emitter |
| `lint` / `scripts/lint_readme.py` | `[repo_root]`, `--files`, `--strict`, `--format {text,json,github}`, `--allow-static-shields`, `--no-hygiene`, `--check-links` | L1/L2/L3 README integrity, Camo safety, badge regression, image dims, hygiene & sanitization |

</details>

---

## Verification & Contributing

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
```

See [CHANGELOG.md](CHANGELOG.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE) © 2026 YOIMIYA66
