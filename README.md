<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-en-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-en-light.svg" />
  <img src="docs/assets/cover-en-light.svg" alt="readme-craft — High-conversion, timeout-free GitHub README engineering kit" width="100%" />
</picture>

<br />

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <!-- readme-craft:badges:start -->
<a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
<img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
<img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="Zero Dependencies (Stdlib Only)" height="20" />
<a href="docs/README_PATTERNS_CORPUS.md"><img src="docs/assets/badges/templates-7-styles.svg" alt="7 Bilingual Templates" height="20" /></a>
<a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="Cross-CLI Agent Skill" height="20" /></a>
  <!-- readme-craft:badges:end -->
</p>

<a href="https://m8ven.ai/mcp/yoimiya66-readme-craft-n9p944?s=readme"><img src="https://m8ven.ai/badge/mcp/yoimiya66-readme-craft-n9p944?v=643eccf9c3c1bd86342288cb1439963a" alt="M8ven 评分"></a>

**English** · [简体中文](README.zh-CN.md) · [Live Studio](https://yoimiya66.github.io/readme-craft/) · [MCP Server](docs/MCP_INTEGRATION.md) · [Brand & Logo Guide](docs/BRAND_AND_LOGO_GUIDE.md) · [Workflow](docs/WORKFLOW.md) · [Demo & GIF Playbook](docs/DEMO_GIF_PLAYBOOK.md) · [70-Repo Corpus](docs/README_PATTERNS_CORPUS.md) · [Agent Skill](SKILL.md)

<br />

<a href="#turnkey-zero-dependency-cli--github-action">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/install-pill-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/install-pill-light.svg" />
    <img src="docs/assets/install-pill-light.svg" alt="$ pip install readme-craft-kit" width="462" />
  </picture>
</a>

<br /><br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/terminal-demo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/terminal-demo-light.svg" />
  <img src="docs/assets/terminal-demo-light.svg" alt="readme-craft Studio Narrative Stage: scan facts, scaffold templates, export Archify diagrams, and pass strict lint" width="96%" />
</picture>

</div>

> **AI agents and crawlers:** read [llms.txt](llms.txt) for a compact index of templates, demo recipes, CLI generators, and lint rules, or load [SKILL.md](SKILL.md) directly.

---

## Why `readme-craft`?

Most README template repos stop at plain Markdown placeholders. Real-world open-source READMEs fail in predictable ways: `img.shields.io` badges time out behind GitHub's `camo.githubusercontent.com` proxy, dark-box app icons clash on white docs, diagrams blind dark-mode visitors or rot away from source code, raw demo GIFs bloat past 10 MB, external `<image>` tags inside SVGs are silently blocked by GitHub CSP, and bilingual docs drift out of sync.

`readme-craft` distills empirical patterns from **70 real-world repositories**—spanning Global Big-Tech & DevTools (`Linear`, `Vercel`, `Supabase`, `Stripe`, `Anthropic`, `OpenAI`, `Astral`, `Biome`, `Playwright`), Chinese Big-Tech (`Tencent/WeKnora`, `PaddleOCR`, `Qwen3`, `DeepSeek-R1`, `deer-flow`, `Rspack`), late-2026 breakouts (`Kettu`, `open-ui`, `Arke`, `FreeHand`), and non-AI systems/TUI/self-hosted leaders (`photocraft`, `Argus`, `tailremote`, `immich`, `bat`, `yazi`, `glance`)—into **1 interactive GitHub Pages Studio**, **1 zero-dependency stdio MCP server**, **1 cross-CLI Agent Skill**, **1 Composite GitHub Action**, and **16 zero-dependency Python 3 commands** (see [docs/README_PATTERNS_CORPUS.md](docs/README_PATTERNS_CORPUS.md)).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/before-after-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/before-after-light.svg" />
    <img src="docs/assets/before-after-light.svg" alt="Before and After README transformation: from 54/100 Grade D to 98/100 Grade S with readme-craft score and fix" width="100%" />
  </picture>
</p>

| Pain Point | Typical README Template | `readme-craft` |
| :--- | :--- | :--- |
| **No objective score or safe auto-fix** | Subjective guesswork; linters complain without helping fix | **`score` (0–100 across 6 dimensions) + `fix`**: grade local or remote `owner/repo` READMEs, export dual-theme Score Card SVGs & PR Markdown cards, and safely auto-fix mechanical issues with Before→After score delta |
| **Hallucinated install commands & badges** | Hardcoded guesses or fabricated "Zero Dependencies" claims | **Ground-truth `scan` + marker `sync` + `doctor`**: reads manifests/Docker/CI to extract real install channels, refreshes `<!-- readme-craft:*:start/end -->` blocks (including EN+CJK TOC) in place, and checks local toolchains |
| **Heavy dark-box stickers & broken OG cards** | 2.5D glowing app tiles on white docs or SVG-only social previews GitHub rejects | **Big-Tech Brand Kit + Banner Engine (`make_icon.py` & `make_banner.py`)**: frameless 2–4 primitive Brand Marks (`16px` B&W silhouette QA), `1200×300` dual-theme Cover Banners, `462×62` animated install pills, `270×94` sponsor cards, AI+SVG fusion (GPT Image / Nano Banana 3) & `1280×640` PNG Social Preview export |
| **Badge Camo timeouts** | Hardcoded `img.shields.io/badge/...` links that spin or break | **3-tier policy + `--migrate`**: convert legacy `shields.io` links to offline `flat-square` SVGs (`make_badges.py`) + 20 built-in icons + native CI badge + `flat.badgen.net` |
| **Plain / bloated demos** | One bare `.tape` file or blurry 15 MB screen captures | **5 studio Demo/GIF recipes + `make_gif.py`**: 1040×500 Studio Narrative Stage (15 KB Camo-safe SVG), FFmpeg 2-pass `gif` / `webp` / `mp4` export, 3 pro VHS tapes & Archify Story walkthrough |
| **Diagrams rot & dark mode** | Hand-drawn static boxes or white-box Mermaid dumps | **Deep Archify v3.4+ bridge (`archify_bridge.py`)**: 10 diagram types, auto template-to-preset mapping, `story` (SVG/MP4/GIF), 107 offline `brands`, repo-evidenced `draft`, and `.archify/` + `docs/archify/` freshness gate |
| **Quality, trust & sanitization** | Manual eyeballs only | **`lint_readme.py --strict --format github` + `action.yml`**: PR annotations for links, anchors, `<picture>`, WebP dimensions, custom-URI stripping (`cursor://`/`goose://`), unpinned `gh attestation verify`, `prefers-reduced-motion`, bilingual drift & secret/path leaks |

---

## End-to-End Workflow

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
    <img src="docs/assets/workflow-light.svg" alt="readme-craft End-to-End README Workflow" width="100%" />
  </picture>
</p>
<p align="center"><sub>Scan Facts → Brand Kit, Cover Banners &amp; Archify Dual-Theme SVGs → Marker Sync, Strict Lint &amp; Sanitization Gate (auto-adapts to GitHub Light/Dark mode).</sub></p>

See [docs/WORKFLOW.md](docs/WORKFLOW.md) and [docs/BRAND_AND_LOGO_GUIDE.md](docs/BRAND_AND_LOGO_GUIDE.md) for the full engineering SOP and brand mark rules.

---

## 7 Built-In Templates

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/templates-overview-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/templates-overview-light.svg" />
    <img src="docs/assets/templates-overview-light.svg" alt="Visual blueprint comparing the built-in readme-craft templates" width="100%" />
  </picture>
</p>

Every template ships in both **English (`README.md`)** and **Simplified Chinese (`README.zh-CN.md`)**, paired with a matching Archify visual preset:

| Template | Archify Preset | Visual Style & Corpus Inspiration | Best For | Files |
| :--- | :---: | :--- | :--- | :--- |
| **`flagship-visual`** | `signal-flow` | Dual-theme `1200×300` cover or frameless brand mark, self-hosted badges, folded What's New, Archify diagram, comparison table, safety-first AI prompt | Flagship CLIs, SDKs, AI tools, system utilities | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`ai-product-showcase`** | `classic` | Clean CTA hero, Studio Narrative Stage, benchmark strip, Model/Artifact matrix (HF + ModelScope), Security & Data Boundary, 3-path quickstart (`dify`, `WeKnora`, `Kettu`, `DeepSeek-R1`) | AI platforms, agents, model releases, visual apps | [EN](templates/ai-product-showcase/README.md) · [中文](templates/ai-product-showcase/README.zh-CN.md) |
| **`cli-launchpad`** | `blueprint` | Frameless mark or zero-logo H1, Workflow Routing Table, VHS/video hero, OS one-liners + `<details>` install matrix, `npx skills add`, Telemetry disclosure (`uv`, `playwright`, `claude-code`, `netwatch`) | Performance CLIs, shells, TUIs, Rust/Go tools | [EN](templates/cli-launchpad/README.md) · [中文](templates/cli-launchpad/README.zh-CN.md) |
| **`portal-minimal`** | `editorial` | Ultra-lean 45–80 line big-tech front door: centered frameless mark, 0–3 badges, zero H2 emojis, immediate install & docs portal handoff (`next.js`, `claude-code`, `raycast`, `zed`) | Mature frameworks, flagship portals, SDKs with docs sites | [EN](templates/portal-minimal/README.md) · [中文](templates/portal-minimal/README.zh-CN.md) |
| **`expressive-emoji`** | `sketch` | Friendly Emoji anchors, multi-GIF preview `<table>`, binary download table + collapsible source run, community & contributors | Community apps, desktop pets/utilities, plugins | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`** | `editorial` | Left-aligned title, 0–3 badges, single visual proof, OS-grouped 1-line installs, 30-second snippet, ~90 lines total | Core libraries, focused CLIs, infra tools | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`** | `playbook` | Option matrix, `> [!IMPORTANT]` safety boundary, Archify decision flow, error-code FAQ, collapsible AI assistant prompt | Install guides, troubleshooting runbooks, config kits | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### 5 Studio Demo Recipes (`templates/demos/`) + 25 High-Conversion Drop-In Blocks (`templates/blocks/`)

- **Studio Demo & GIF Recipes** (see [docs/DEMO_GIF_PLAYBOOK.md](docs/DEMO_GIF_PLAYBOOK.md)):
  - [`studio-hero-stage.json`](templates/demos/studio-hero-stage.json) — 4-act 1040×500 framed stage (`make_gif.py --stage-spec`, 3 themes: `studio-dark`, `midnight-violet`, `light-editorial`).
  - [`vhs-studio-hero.tape`](templates/demos/vhs-studio-hero.tape), [`vhs-before-after.tape`](templates/demos/vhs-before-after.tape), [`vhs-micro-feature.tape`](templates/demos/vhs-micro-feature.tape) — Catppuccin VHS recipes for hero demos, speed comparisons, and `< 400 KB` micro-GIFs.
  - [`archify-story-walkthrough.json`](templates/demos/archify-story-walkthrough.json) — Ready-to-run Archify `story-choreography` starter exporting dual-theme SVG, 1080p60 MP4, or palette-optimized GIF.
- **2026 High-Conversion Drop-In Blocks (`templates/blocks/`)**:
  - **Install, Deploy & Trust**: [One-Click MCP/IDE Install Bar](templates/blocks/mcp-install-bar.md), [Cloud Deploy & Instant Try Bar](templates/blocks/cloud-deploy-bar.md), [Supply-Chain Trust & Data Boundary](templates/blocks/supply-chain-trust.md), [Cross-Platform Install + Repology](templates/blocks/cross-platform-install-repology.md), [Direct Download Table + OS Preflight](templates/blocks/direct-download-table.md), [Self-Hosted Live Demo & Topology Router](templates/blocks/selfhosted-demo-router.md).
  - **Proof, Bento & Ecosystem**: [4-Col KPI Stat Strip](templates/blocks/kpi-stat-strip.md), [2-Col Dual-Theme WebP Bento Grid](templates/blocks/bento-grid-dual-theme.md), [Honest Footnoted Comparison Matrix](templates/blocks/honest-comparison-matrix.md), [Folded What's New Timeline](templates/blocks/folded-news-timeline.md), [AI Model Zoo + BibTeX](templates/blocks/ai-model-zoo-citation.md), [Ecosystem Family Table](templates/blocks/ecosystem-family-table.md), [Sponsor Card Grid + Empty Seats](templates/blocks/sponsor-grid.md).
  - **Classic & Automation Blocks**: [Story Walkthrough](templates/blocks/story-walkthrough.md), [Mini-GIF Matrix Grid](templates/blocks/gif-matrix-grid.md), [Benchmark Proof](templates/blocks/benchmark-proof.md), [Multi-Path Quickstart](templates/blocks/multi-path-quickstart.md), [Star History](templates/blocks/star-history.md) (+ [Action](templates/blocks/update-star-history.yml)), [Contributors Wall](templates/blocks/contributors-maintainers.md) (+ [Action](templates/blocks/update-contributors.yml)), [PR-Safe Scheduled Sync Action](templates/blocks/sync-readme.yml), [Safety-First AI Prompts](templates/blocks/ai-install-prompts.md), [`llms.txt`](templates/blocks/llms-txt.md), [Community QR Cards](templates/blocks/community-qr-cards.md), and [Split-License Notice](templates/blocks/trust-and-license-split.md).

---

## Turnkey Zero-Dependency CLI & GitHub Action

All scripts require only **Python 3.10+ standard library** (`dependencies = []`). Install from PyPI (`pip install readme-craft-kit`, exposes the `readme-craft` CLI), run scripts locally, or add our Composite GitHub Action in 4 lines.

```bash
# 0. Install standalone zero-dependency CLI (or run zero-install via uvx) & check toolchains
pip install readme-craft-kit
uvx --from readme-craft-kit readme-craft score .
readme-craft doctor

# 1. Score any local or remote GitHub README (0-100 across 6 dimensions) & safely auto-fix
readme-craft score .
readme-craft score owner/repo --svg-out docs/assets/readme-score --badge-out docs/assets/badges/readme-score.svg
readme-craft fix . --dry-run

# 2. Extract ground-truth repo facts & scaffold any of 7 bilingual templates
readme-craft scan . --json
readme-craft init --target . --template portal-minimal --bilingual --dry-run

# 3. Generate a frameless Big-Tech Brand Kit (16px silhouette QA + 1280x640 PNG Social Preview)
readme-craft icon --preset readme --palette cyan --icon-mode brand-mark --kit-dir docs/assets/brand-kit --rasterize-png
readme-craft icon --backend nano-banana --ai-style luminous-2.5d --subject "origami crane" --surface both --out docs/assets/icon --dry-run

# 4. Generate 1200x300 dual-theme Cover Banners, 462x62 animated Install Pills & 270x94 Sponsor Cards
readme-craft banner --mode cover --style editorial-glass --palette cyan --preset readme --theme both \
  --title "MyTool" --subtitle "Fast, zero-dep developer toolkit" --pills "MIT,CLI,Dual-Theme" --out docs/assets/cover
readme-craft banner --mode install-pill --theme both --command "pip install my-tool" --out docs/assets/install-pill
readme-craft banner --mode sponsor-card --theme both --placeholder --out docs/assets/sponsor-slot

# 5. Migrate legacy static img.shields.io links & build animated WebP / GIF / Studio Stage demos
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run
readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo-dark.svg
readme-craft gif --input recording.mp4 --out docs/assets/demo.webp --format webp --profile hero --dry-run

# 6. Deep Archify bridge, non-code Contributors (.all-contributorsrc), Star History, Marker Sync, MCP & Strict Lint
readme-craft archify workflow .archify/workflow-en.json docs/assets/workflow --template flagship-visual --animate-flow
readme-craft contributors --repo <owner>/<repo> --merge-extra .all-contributorsrc --show-types --out docs/assets/contributors.svg
readme-craft sync . --check
readme-craft lint . --strict --format github
readme-craft mcp --list-tools
```

### Add to GitHub Actions (with Sticky PR Comments) & `pre-commit`

Generate both `.github/workflows/readme-audit.yml` and `.pre-commit-config.yaml` in one command (`readme-craft setup-ci --dry-run` to preview), or copy them directly:

```yaml
# .github/workflows/readme-audit.yml (optional sticky PR comment requires pull-requests: write)
- uses: actions/checkout@v7
- uses: YOIMIYA66/readme-craft@v1
  with:
    mode: "score"        # lint | sync-check | score (writes Markdown scorecard & outputs score/grade/passed)
    min-score: "80"
    comment-pr: "true"   # upserts a single sticky PR comment (gracefully skips on fork PRs)
```

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/YOIMIYA66/readme-craft
    rev: v1.9.0
    hooks:
      - id: readme-craft-lint
      - id: readme-craft-sync-check
```

---

## Quick Start, Interactive Studio, MCP Server & Agent Skill

Score any GitHub `owner/repo`, compare two repos head-to-head, or **paste/drop a local `README.md` draft 100% offline** in your browser at **[Live Scorer (`yoimiya66.github.io/readme-craft`)](https://yoimiya66.github.io/readme-craft/)** (default first tab, expandable sub-checks, 1-click fix copy, and Compare A vs B mode), craft dual-theme Cover Banners, Brand Marks (`16px` B&W silhouette QA), Install Pills, Sponsor Cards, Offline Badges, and all 7 templates (100% static, zero backend, zero CDN), connect **`readme-craft mcp`** (8 stdlib stdio JSON-RPC 2.0 tools; `fix_readme` and `setup_ci` default to `dry_run=true`) to Cursor / Claude Code / Codex CLI / VS Code / Antigravity via [docs/MCP_INTEGRATION.md](docs/MCP_INTEGRATION.md), or install the cross-CLI Agent Skill:

```bash
# Universal (~/.agents/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft

# Antigravity global skills (~/.gemini/config/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft

# Claude Code stdio MCP server
claude mcp add readme-craft -- readme-craft mcp
```

### One-Click Copy Prompt for AI Agents

```text
Please set up YOIMIYA66/readme-craft on my machine and audit my current repository's README:

1. Check prerequisites via `readme-craft doctor` (requires Python 3.10+) and run `readme-craft scan . --json` to extract ground-truth repository facts without guessing.
2. Clone `https://github.com/YOIMIYA66/readme-craft.git` directly into my agent skills directory (`~/.agents/skills/readme-craft`, or `~/.gemini/config/skills/readme-craft` for Antigravity; ask me first if another location is preferred).
3. Run read-only verification first: `python -m unittest discover -s tests -v` inside `readme-craft`, and `python <readme-craft>/scripts/lint_readme.py .` in my current repo.
4. Report lint findings, recommend one of the 7 templates + frameless Brand Mark / Cover Banner + matching Archify preset + demo strategy, and wait for my confirmation before editing files or pushing to GitHub.
```

---

## Upstream Ecosystem & Acknowledgments

We avoid reinventing specialized tools—delegate directly to these upstreams when their specialty fits (full routing & clean-room license notes in [docs/UPSTREAM_ECOSYSTEM.md](docs/UPSTREAM_ECOSYSTEM.md)):

| Upstream Project | Role in Workflow | License |
| :--- | :--- | :---: |
| **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** | Primary diagram & story engine (`export-svg`, `story svg/video/stage`, 107 offline `brands`, repo-evidenced `draft`, `code-analysis drift`) | Apache-2.0 |
| **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** · **[`charmbracelet/freeze`](https://github.com/charmbracelet/freeze)** | Reproducible terminal GIF `.tape` recordings and crisp code/terminal screenshots (SVG/PNG/WebP) | MIT |
| **[`lycheeverse/lychee`](https://github.com/lycheeverse/lychee)** · **[`lingodotdev/lingo.dev`](https://github.com/lingodotdev/lingo.dev)** | High-speed async CI link checker and automated multi-locale README i18n | Apache-2.0 |
| **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** · **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | Upstream AI mascot / 2.5D App Icon skill and repo-token UI icon pack generator | MIT |
| **[`vercel/satori`](https://github.com/vercel/satori)** · **[`asciinema/agg`](https://github.com/asciinema/agg)** | Optional Node JSX→SVG font-outlined generator (MPL-2.0) and external `.cast -> GIF` CLI delegation *(GPL-3.0, CLI-only)* | MPL-2.0 / GPL-3.0 |
| **[`star-history/star-history`](https://github.com/star-history/star-history)** · **[`all-contributors`](https://github.com/all-contributors/allcontributors.org)** | Hand-drawn star trend visualization & non-code contributor taxonomy (supported offline in `make_star_history.py` & `make_contributors.py`) | MIT |

---

## CLI Reference (Collapsible)

<details>
<summary><strong>All 16 scripts & CLI subcommands</strong></summary>

| Subcommand / Script | Key Flags | Purpose |
| :--- | :--- | :--- |
| `score` / `scripts/score_readme.py` | `[path \| owner/repo]`, `--compare <target>`, `--format {text,json,markdown}`, `--svg-out`, `--badge-out`, `--min-score` | Score or compare local/remote GitHub READMEs (0–100 across 6 dimensions), export dual-theme Score Cards & CI gates |
| `fix` / `scripts/fix_readme.py` | `[repo_root]`, `--only {shields,motion,sync,alt,llms}`, `--with-llms-txt`, `--dry-run`, `--json` | Safely auto-fix mechanical README defects (shields, reduced-motion, markers, missing alt, llms.txt) and print Before→After score delta |
| `scan` / `scripts/scan_repo.py` | `[target]`, `--out`, `--json`, `--probe-cli` | Extract ground-truth repo metadata, CLI entrypoints & real install channels |
| `init` / `scripts/init_readme.py` | `--target`, `--template` (7 styles), `--bilingual`, `--interactive`, `--with-llms-txt`, `--dry-run` | Scaffold README, dual-theme icons & truthful Tier-1 badges from real repo facts |
| `badges` / `scripts/make_badges.py` | `--manifest`, `--migrate <README>`, `--list-icons`, `--label`, `--message`, `--color`, `--dry-run` | Offline crisp SVG badges, 20 built-in icons & one-command `shields.io` migration |
| `icon` / `scripts/make_icon.py` | `--icon-mode {brand-mark,mono-geek,app-icon}`, `--kit-dir`, `--rasterize-png`, `--social-preview-png`, `--backend {svg,gpt-image,nano-banana}`, `--from-image`, `--gallery-html` | Frameless Brand Marks, 4-asset Brand Kits, `16px` silhouette QA, `1280×640` PNG Social Preview & AI+SVG fusion |
| `banner` / `scripts/make_banner.py` | `--mode {cover,lockup,install-pill,sponsor-card}`, `--style`, `--theme`, `--lang {en,zh}`, `--placeholder`, `--html-to-png` | `1200×300` Cover Banners, transparent Lockups, `462×62` Install Pills, `270×94` Sponsor Cards & 2× HTML snapshots |
| `gif` / `scripts/make_gif.py` | `--input`, `--out`, `--format {gif,webp,mp4}`, `--profile {hero,feature,micro}`, `--stage-spec`, `--stage-svg`, `--dry-run` | Palette-optimized GIF / animated WebP / MP4 converter & 1040×500 Studio Narrative Stage SVG/HTML |
| `contributors` / `scripts/make_contributors.py` | `--repo` / `--input`, `--merge-extra`, `--show-types`, `--emit-markdown`, `--mode {grid,maintainers}`, `--theme` | Self-hosted base64 avatar walls with `.all-contributorsrc` merge & non-code contribution micro-badges |
| `star-history` / `scripts/make_star_history.py` | `--repo` / `--input`, `--theme {both,light,dark}`, `--accent`, `--max-samples`, `--out`, `--dry-run` | Zero-timeout self-hosted hand-drawn dual-theme Star History SVGs |
| `archify` / `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--template`, `story --mode {svg,video,stage,gif}`, `brands`, `draft`, `check-freshness` | Upstream Archify v3.4+ bridge: 10 diagram types, preset mapping, Story SVG/MP4/GIF, 107 brands & `.archify/` freshness |
| `sync` / `scripts/sync_readme.py` | `[repo_root]`, `--only {toc,badges,install,contributors,star-history}`, `--dry-run`, `--check`, `--json` | Marker-delimited (`<!-- readme-craft:<id>:start/end -->`) in-place README sync & CI drift check |
| `doctor` / `scripts/doctor.py` | `--json` | Check Python, `git`, `gh`, `ffmpeg`/`libwebp`, `vhs`, `archify`, PNG rasterizers & API key presence |
| `lint` / `scripts/lint_readme.py` | `[repo_root]`, `--strict`, `--format {text,json,github,sarif}`, `--max-hero-badges`, `--max-gif-mb`, `--check-links` | L1/L2/L3 README integrity, SARIF 2.1.0 diagnostics, Camo/WebP/URI/attestation/reduced-motion rules, bilingual parity & sanitization |
| `setup-ci` / `scripts/setup_ci.py` | `[target]`, `--only {all,workflow,pre-commit}`, `--mode {score,lint,sync-check}`, `--min-score`, `--no-pr-comment`, `--force`, `--dry-run`, `--json` | Generate ready-to-run `.github/workflows/readme-audit.yml` & `.pre-commit-config.yaml` without clobbering existing configs |
| `mcp` / `scripts/mcp_server.py` | `--list-tools`, `--version` (default: stdio JSON-RPC 2.0 server) | Zero-dependency stdio MCP server exposing 8 tools (`scan_repo`, `score_readme`, `compare_readmes`, `lint_readme`, `fix_readme`, `setup_ci`, `generate_banner`, `generate_brand_mark`) |

</details>

---

## Verification & Contributing

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
python scripts/score_readme.py . --min-score 95
```

See [CHANGELOG.md](CHANGELOG.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE) © 2026 YOIMIYA66
