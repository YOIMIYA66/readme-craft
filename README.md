<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
  <img src="docs/assets/icon-light.svg" alt="readme-craft logo" width="84" height="84" />
</picture>

# readme-craft

**High-conversion, timeout-free GitHub README engineering kit — Archify dual-theme SVGs & Story walkthroughs, 6 bilingual templates, Studio Narrative Stage & GIF optimizer, one-command `shields.io` migration, Composite GitHub Action & zero-dependency Python 3 CLI.**

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
  <img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="Zero Dependencies (Stdlib Only)" height="20" />
  <a href="#6-built-in-templates"><img src="docs/assets/badges/templates-6-styles.svg" alt="6 Bilingual Templates" height="20" /></a>
  <a href="docs/SVG_PLAYBOOK.md"><img src="docs/assets/badges/diagrams-archify.svg" alt="Archify Upstream Diagrams" height="20" /></a>
  <a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="Cross-CLI Agent Skill" height="20" /></a>
</p>

**English** · [简体中文](README.zh-CN.md) · [Workflow](docs/WORKFLOW.md) · [Demo & GIF Playbook](docs/DEMO_GIF_PLAYBOOK.md) · [18-Repo Corpus](docs/README_PATTERNS_CORPUS.md) · [SVG Playbook](docs/SVG_PLAYBOOK.md) · [Badge Strategy](docs/BADGE_STRATEGY.md) · [Agent Skill](SKILL.md)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/terminal-demo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/terminal-demo-light.svg" />
  <img src="docs/assets/terminal-demo-light.svg" alt="readme-craft Studio Narrative Stage: scaffold templates, export Archify diagrams, render motion demos, and pass strict lint" width="96%" />
</picture>

</div>

> **AI agents and crawlers:** read [llms.txt](llms.txt) for a compact index of templates, demo recipes, CLI generators, and lint rules, or load [SKILL.md](SKILL.md) directly.

---

## Why `readme-craft`?

Most README template repos stop at plain Markdown placeholders. Real-world open-source READMEs fail in predictable ways: `img.shields.io` badges time out behind GitHub's `camo.githubusercontent.com` proxy, diagrams blind dark-mode visitors or rot away from source code, raw demo GIFs look unframed and bloat past 10 MB, external `<image>` tags inside SVGs are silently blocked by GitHub CSP, and bilingual docs drift out of sync.

`readme-craft` distills proven patterns from **18 top open-source repositories** (`n8n`, `dify`, `open-webui`, `browser-use`, `uv`, `lobe-chat`, `starship`, `atuin`, `vhs`, `gum`, `clawd-on-desk`, `claude-code`, and more—see [docs/README_PATTERNS_CORPUS.md](docs/README_PATTERNS_CORPUS.md)) into **one cross-CLI Agent Skill**, **a Composite GitHub Action**, and **eight zero-dependency Python 3 scripts**.

| Pain Point | Typical README Template | `readme-craft` |
| :--- | :--- | :--- |
| **Badge Camo timeouts** | Hardcoded `img.shields.io/badge/...` links that spin or break | **3-tier policy + `--migrate`**: convert legacy `shields.io` links to offline `flat-square` SVGs (`make_badges.py`) + 20 built-in icons + native CI badge + `flat.badgen.net` |
| **Plain / bloated demos** | One bare `.tape` file or blurry 15 MB screen captures | **5 studio Demo/GIF templates + `make_gif.py`**: Clawd-inspired 1040×500 Studio Narrative Stage (15 KB Camo-safe SVG), FFmpeg 2-pass `palettegen` GIF optimizer, 3 pro VHS tapes & Archify Story walkthrough |
| **Diagrams rot & dark mode** | Hand-drawn static boxes or white-box Mermaid dumps | **Deep Archify v3.4+ bridge (`archify_bridge.py`)**: 10 diagram types, auto template-to-preset mapping, `story` (SVG/MP4/GIF), 107 offline `brands`, repo-evidenced `draft`, and `check-freshness` CI gate |
| **Icons & Social Preview** | Hand-coding raw SVG paths or paid design tools | **Vector + AI Hybrid (`make_icon.py`)**: 9 offline Light/Dark SVG presets, direct **GPT Image** & **Nano Banana 3** API clients, plus **AI Artwork + SVG Fusion** (`--from-image` -> framed icons, crisp vector lockups & 1280×640 Social Preview) |
| **Contributors & Star History** | Unreliable third-party widgets or rate-limited SVGs | **100% self-hosted `make_contributors.py` & `make_star_history.py`** (base64 `<clipPath>` avatars + sketchy dual-theme XKCD star curves + weekly Actions) |
| **Quality, CI & sanitization** | Manual eyeballs only | **`lint_readme.py --strict --format github` + `action.yml`**: PR annotations for links, anchors, `<picture>`, shields regressions, Camo CSP, GIF/media budgets, Archify spec freshness & path leaks |

---

## End-to-End Workflow

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
    <img src="docs/assets/workflow-light.svg" alt="readme-craft End-to-End README Workflow" width="100%" />
  </picture>
</p>
<p align="center"><sub>Audit → Templates, Studio Demos &amp; Archify Dual-Theme SVGs → Strict Lint &amp; Sanitization Gate (auto-adapts to GitHub Light/Dark mode).</sub></p>

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the full 6-step engineering SOP.

---

## 6 Built-In Templates

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/templates-overview-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/templates-overview-light.svg" />
    <img src="docs/assets/templates-overview-light.svg" alt="Visual blueprint comparing the 6 built-in readme-craft templates" width="100%" />
  </picture>
</p>

Every template ships in both **English (`README.md`)** and **Simplified Chinese (`README.zh-CN.md`)**, paired with a matching Archify visual preset:

| Template | Archify Preset | Visual Style & Corpus Inspiration | Best For | Files |
| :--- | :---: | :--- | :--- | :--- |
| **`flagship-visual`** | `signal-flow` | Centered dual-surface icon, self-hosted badges, hero demo, Archify diagram, comparison table, safety-first AI prompt | Flagship CLIs, SDKs, AI tools, system utilities | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`ai-product-showcase`** | `classic` | Clean CTA hero, Studio Narrative Stage, benchmark strip, anchor bar, dual-theme feature cards, 3-path quickstart, micro-GIF grid, BibTeX (`dify`, `browser-use`, `lobe-chat`, `clawd-on-desk`) | AI platforms, agents, workflow builders, visual apps | [EN](templates/ai-product-showcase/README.md) · [中文](templates/ai-product-showcase/README.zh-CN.md) |
| **`cli-launchpad`** | `blueprint` | Dual-theme logo, Hero VHS/video, `waterfall` benchmark, OS one-liners + `<details>` install matrix, `<kbd>` micro-GIFs (`uv`, `atuin`, `starship`, `vhs`, `claude-code`) | Performance CLIs, shells, TUIs, Rust/Go tools | [EN](templates/cli-launchpad/README.md) · [中文](templates/cli-launchpad/README.zh-CN.md) |
| **`expressive-emoji`** | `sketch` | Friendly Emoji anchors, multi-GIF preview `<table>`, binary download table + collapsible source run, community & contributors | Community apps, desktop pets/utilities, plugins | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`** | `editorial` | Left-aligned title, 0–3 badges, single visual proof, OS-grouped 1-line installs, 30-second snippet, ~90 lines total | Core libraries, focused CLIs, infra tools | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`** | `playbook` | Option matrix, `> [!IMPORTANT]` safety boundary, Archify decision flow, error-code FAQ, collapsible AI assistant prompt | Install guides, troubleshooting runbooks, config kits | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### 5 Studio Demo & GIF Recipes (`templates/demos/`) + Drop-In Blocks (`templates/blocks/`)

- **Studio Demo & GIF Recipes** (see [docs/DEMO_GIF_PLAYBOOK.md](docs/DEMO_GIF_PLAYBOOK.md)):
  - [`studio-hero-stage.json`](templates/demos/studio-hero-stage.json) — 4-act Clawd-inspired 1040×500 framed stage (`make_gif.py --stage-spec`, 3 themes: `studio-dark`, `midnight-violet`, `light-editorial`).
  - [`vhs-studio-hero.tape`](templates/demos/vhs-studio-hero.tape), [`vhs-before-after.tape`](templates/demos/vhs-before-after.tape), [`vhs-micro-feature.tape`](templates/demos/vhs-micro-feature.tape) — Framed Catppuccin VHS recipes for hero demos, speed comparisons, and `< 400 KB` micro-GIFs.
  - [`archify-story-walkthrough.json`](templates/demos/archify-story-walkthrough.json) — Ready-to-run Archify `story-choreography` starter exporting dual-theme animated SVG, 1080p60 MP4, or palette-optimized GIF.
- **High-Conversion Drop-In Blocks (`templates/blocks/`)**:
  - **[Story Walkthrough](templates/blocks/story-walkthrough.md)**, **[Mini-GIF Matrix Grid](templates/blocks/gif-matrix-grid.md)**, **[Benchmark Proof](templates/blocks/benchmark-proof.md)**, **[Multi-Path Quickstart](templates/blocks/multi-path-quickstart.md)**, **[BibTeX Citation](templates/blocks/citation-bibtex.md)**.
  - **[Star History](templates/blocks/star-history.md)** (+ [Action](templates/blocks/update-star-history.yml)), **[Contributors Wall](templates/blocks/contributors-maintainers.md)** (+ [Action](templates/blocks/update-contributors.yml)), **[Safety-First AI Prompts](templates/blocks/ai-install-prompts.md)**, **[`llms.txt`](templates/blocks/llms-txt.md)**, **[Community QR Cards](templates/blocks/community-qr-cards.md)**, and **[Split-License Notice](templates/blocks/trust-and-license-split.md)**.

---

## Turnkey Zero-Dependency CLI & GitHub Action

All scripts require only **Python 3.10+ standard library** (`dependencies = []`). Run scripts directly, install locally as the unified `readme-craft` CLI (`pip install -e .`), or add our Composite GitHub Action in 4 lines.

```bash
# 0. Optional: install unified CLI (zero third-party dependencies)
pip install -e .

# 1. Auto-detect git/LICENSE/runtime/CI & scaffold README + dual-surface icons + local badges
readme-craft init --target . --template ai-product-showcase --bilingual --dry-run

# 2. One-command migration: convert legacy img.shields.io/badge/... URLs in README.md to local SVGs
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run

# 3. Generate Light + Dark 128x128 icons (9 SVG presets, GPT Image, Nano Banana 3, or AI+SVG fusion)
readme-craft icon --preset readme --palette cyan --surface both --label "MyTool" \
  --out docs/assets/icon --gallery-html .tmp/gallery.html --social-preview docs/assets/social-preview.svg
readme-craft icon --backend nano-banana --ai-style luminous-2.5d --subject "origami crane" \
  --surface both --compose-mode framed --out docs/assets/icon --dry-run
readme-craft icon --from-image docs/assets/icon-art.png --surface both --compose-mode badge-overlay \
  --label "MyTool" --out docs/assets/icon --lockup-stem docs/assets/hero

# 4. Generate a Clawd-inspired 1040x500 Studio Narrative Stage SVG or palette-optimized GIF
readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo-dark.svg
readme-craft gif --input recording.mp4 --out docs/assets/demo.gif --profile hero --dry-run

# 5. Deep Archify bridge: template-matched SVGs, Story SVG/MP4/GIF, 107 brand marks & freshness gate
readme-craft archify workflow .archify/flow.json docs/assets/workflow --template flagship-visual --animate-flow
readme-craft archify story templates/demos/archify-story-walkthrough.json docs/assets/walkthrough --mode gif --dry-run
readme-craft archify brands "github" --json
readme-craft archify check-freshness . --strict

# 6. Build self-hosted Contributors wall & hand-drawn dual-theme Star History SVGs
readme-craft contributors --repo <owner>/<repo> --out docs/assets/contributors.svg
readme-craft star-history --repo <owner>/<repo> --theme both --out docs/assets/star-history

# 7. Run strict README lint, media-budget, freshness & sanitization gate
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
4. Report lint findings, recommend one of the 6 templates + matching Archify preset + demo/GIF strategy (and whether `--migrate` should convert legacy shields.io badges), and wait for my confirmation before editing files or pushing to GitHub.
```

---

## Upstream Ecosystem & Acknowledgments

We avoid reinventing specialized tools—delegate directly to these upstreams when their specialty fits (full routing & clean-room license notes in [docs/UPSTREAM_ECOSYSTEM.md](docs/UPSTREAM_ECOSYSTEM.md)):

| Upstream Project | Role in Workflow | License |
| :--- | :--- | :---: |
| **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** | Primary diagram & story engine (`export-svg`, `story svg/video/stage`, 107 offline `brands`, repo-evidenced `draft`, `code-analysis drift`) | Apache-2.0 |
| **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** | Recommended upstream for AI-generated Mascot & luminous 2.5D App Icon PNGs (inspired our 32×32 legibility check) | MIT |
| **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | Recommended upstream for full custom UI icon packs matched to repo CSS design tokens | MIT |
| **[`op7418/logo-generator-skill`](https://github.com/op7418/logo-generator-skill)** | Inspiration for multi-variant HTML logo comparison galleries *(clean-room implementation in `make_icon.py`)* | Reference |
| **[`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)** | Inspiration for framed 1040×500 hero stages, mini-GIF state grids, self-hosted base64 avatar walls & asset size budgets *(clean-room MIT)* | Reference |
| **[`star-history/star-history`](https://github.com/star-history/star-history)** | Iconic XKCD hand-drawn star trend visualization (supported via both live `<picture>` and offline `make_star_history.py`) | MIT |
| **[`simple-icons`](https://github.com/simple-icons/simple-icons)** · **[`lucide`](https://github.com/lucide-icons/lucide)** · **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** | Standard brand/UI SVGs for `--icon <file.svg>` and reproducible terminal GIF `.tape` recordings | CC0 / ISC / MIT |

---

## CLI Reference (Collapsible)

<details>
<summary><strong>All 8 scripts & CLI subcommands</strong></summary>

| Subcommand / Script | Key Flags | Purpose |
| :--- | :--- | :--- |
| `init` / `scripts/init_readme.py` | `--target`, `--template` (6 styles), `--bilingual`, `--icon-preset`, `--palette`, `--with-llms-txt`, `--force`, `--dry-run` | Auto-detect repo metadata & scaffold README, dual-surface icons, and Tier-1 badges |
| `badges` / `scripts/make_badges.py` | `--manifest`, `--migrate <README>`, `--list-icons`, `--label`, `--message`, `--color`, `--style`, `--icon`, `--emit`, `--dry-run` | Offline crisp SVG badges, 20 built-in icons & one-command `shields.io` migration |
| `icon` / `scripts/make_icon.py` | `--backend {svg,gpt-image,nano-banana}`, `--ai-style`, `--subject`, `--emit-prompt`, `--from-image`, `--compose-mode {framed,full-bleed,badge-overlay}`, `--preset` (9), `--surface {dark,light,both}`, `--gallery-html`, `--social-preview` | Pure Light/Dark SVGs, direct GPT Image / Nano Banana 3 generation, and hybrid AI-artwork + SVG fusion (icons, lockups, 32px gallery & Social Preview) |
| `gif` / `scripts/make_gif.py` | `--input`, `--out`, `--profile {hero,feature,micro}`, `--stage-spec`, `--stage-theme`, `--stage-svg`, `--stage-html`, `--dry-run` | Two-pass FFmpeg palette-optimized GIF converter & zero-dep 1040×500 Studio Narrative Stage SVG/HTML |
| `contributors` / `scripts/make_contributors.py` | `--repo` / `--input`, `--mode {grid,maintainers}`, `--columns`, `--limit`, `--theme {universal,light,dark,both}`, `--refresh`, `--dry-run` | Self-hosted circular base64 avatar walls with incremental cache reuse |
| `star-history` / `scripts/make_star_history.py` | `--repo` / `--input`, `--theme {both,light,dark}`, `--accent`, `--max-samples`, `--out`, `--dry-run` | Zero-timeout self-hosted hand-drawn dual-theme Star History SVGs |
| `archify` / `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--template`, `--preset`, `story --mode {svg,video,stage,gif}`, `brands`, `draft`, `check-freshness` | Upstream Archify v3.4+ bridge: 10 diagram types, preset mapping, Story SVG/MP4/GIF, 107 brands & freshness audit |
| `lint` / `scripts/lint_readme.py` | `[repo_root]`, `--files`, `--strict`, `--format {text,json,github}`, `--max-gif-mb`, `--max-total-media-mb`, `--no-archify-freshness`, `--check-links` | L1/L2/L3 README integrity, Camo safety, badge regression, GIF/media budgets, Archify freshness & sanitization |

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
