# The 6-Step High-Conversion README Engineering Workflow

A repository's `README.md` is its landing page, onboarding runbook, and trust contract rolled into one document. High-conversion open-source READMEs are engineered—not improvised—around how developers and AI agents scan repositories in under 30 seconds.

This playbook defines the anatomy of high-star GitHub READMEs, how to pick among the **7 templates**, and the 6-step end-to-end engineering workflow powered by `readme-craft`'s **16 CLI commands**.

---

## 1. Anatomy of High-Star GitHub READMEs

Across our [70-Repository Empirical Corpus](README_PATTERNS_CORPUS.md), seven structural invariants consistently separate high-conversion READMEs from walls of prose:

1. **The 30-Second Above-the-Fold Rule**: Within the first viewport, a visitor sees:
   - Frameless Brand Mark, `4:1` Lockup, `< 10 KB` Cover Banner, or clean Zero-Logo H1 (see [BRAND_AND_LOGO_GUIDE.md](BRAND_AND_LOGO_GUIDE.md))
   - A 1-sentence value proposition stating **what it does**, **who it is for**, and **why it exists**
   - 0–6 clean `height="20"` `flat-square` badges using the [3-Tier Badge Strategy](BADGE_STRATEGY.md)
   - Language switcher (`English | 简体中文`) and jump links (`Quickstart · Architecture · Docs`)
2. **Visual Proof Before Prose**: Place a dual-theme Archify diagram, a lightweight Studio Narrative Stage SVG, or a crisp 10–15 s terminal recording immediately below the hero.
3. **Copy-Paste Quickstart (Zero-Friction First Run)**: Provide 1 primary install command + a 3–5 line working example with expected output. Fold secondary OS package managers into `<details>`.
4. **Architecture Clarity**: Summarize system boundaries and data flow in an Archify `<picture>` diagram grounded in real code (`.archify/*.json` or `docs/archify/*.json`).
5. **Progressive Disclosure via `<details>`**: Collapse dense CLI tables, folded news timelines, environment variable matrices, and advanced recipes so first-time onboarding stays scannable.
6. **Security, Supply-Chain Trust & Non-Goals**: State permissions, non-goals, rollback paths, and pinned `gh attestation verify --repo ... --signer-workflow ...` verification commands.
7. **Agent-Native & Auto-Synced**: Expose `llms.txt` or a safety-first AI setup prompt, and keep dynamic sections fresh using `<!-- readme-craft:<section>:start/end -->` markers with PR-safe automation.

---

## 2. Choosing One of the 7 Templates

Pick **one** base template from `templates/` before drafting (see [README_PATTERNS_CORPUS.md](README_PATTERNS_CORPUS.md) for the 70-repo selection matrix):

| Template | Paired Archify Preset | Best For | Visual Density | Avoid When |
|---|---|---|---|---|
| **`flagship-visual`** | `signal-flow` | Flagship frameworks, platforms, developer tools seeking broad adoption | **High** — Frameless mark/cover, local badges, hero demo, Archify `<picture>` diagram, comparison table, contributors wall | Single-file micro-utilities |
| **`ai-product-showcase`** | `classic` | AI platforms, agents, workflow builders, visual desktop/web apps | **High** — Clean CTA hero, Studio Narrative Stage, KPI/benchmark strip, bento cards, 3-path quickstart, micro-GIF matrix, Model Zoo / BibTeX | Minimal single-command CLIs |
| **`cli-launchpad`** | `blueprint` | Performance CLIs, shells, TUIs, Rust/Go developer tools | **Medium-High** — Dual-theme lockup, VHS/video demo, `waterfall` benchmark, OS one-liners + `<details>` Repology/package matrix | GUI-heavy SaaS web apps |
| **`expressive-emoji`** | `sketch` | Community apps, desktop utilities, creative tools, fast-moving OSS | **Medium-High** — Emoji anchors, multi-GIF `<table>`, direct binary download table, uniform sponsor cards, contributors wall | Strict enterprise/compliance SDKs |
| **`minimal-craft`** | `editorial` | Core libraries, zero-dep packages, UNIX-style CLIs, austere infra crates | **Low** — Zero-logo H1, 0–3 badges, 1 crisp code/benchmark proof, 30s example (~80–120 lines) | Multi-service systems needing diagrams |
| **`portal-minimal`** | `editorial` | Mature OSS projects whose full docs live on a dedicated docs website (`react`, `next.js`, `shadcn-ui`, `ghostty`) | **Ultra-Low** — Frameless mark or `4:1` lockup, 3–4 portal links, 1-command start, contributing/license pointers (~60–90 lines) | Repos with no external docs site |
| **`guide-runbook`** | `playbook` | Tutorials, engineering playbooks, config kits, troubleshooting packs | **Medium** — Decision table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, numbered runbook steps, error FAQ | Simple library APIs |

---

## 3. The 16-Command CLI Reference

| Command | Script | Purpose |
|---|---|---|
| `readme-craft score` | `scripts/score_readme.py` | Score or compare (`--compare <target>`) local/remote GitHub (`owner/repo`) READMEs (0–100 across 6 dimensions), export dual-theme Score Card SVGs & enforce `--min-score` |
| `readme-craft fix` | `scripts/fix_readme.py` | Safely auto-fix mechanical README defects (`shields`, `motion`, `sync`, `llms`) with Before→After score delta (dry-run first) |
| `readme-craft scan` | `scripts/scan_repo.py` | Extract strictly repo-evidenced metadata, runtimes, CLI entrypoints (`--probe-cli`), and install channels |
| `readme-craft doctor` | `scripts/doctor.py` | Audit local Python, `git`, `gh`, `ffmpeg`, `vhs`, `archify`, Chromium/PNG rasterizers & API key readiness |
| `readme-craft init` | `scripts/init_readme.py` | Scaffold any of the 7 templates (`--interactive` or `--dry-run`), dual-surface icons, badges & optional `llms.txt` |
| `readme-craft badges` | `scripts/make_badges.py` | Generate offline crisp SVG badges (20 built-in icons) or `--migrate` static `img.shields.io` URLs |
| `readme-craft icon` | `scripts/make_icon.py` | Generate frameless Brand Marks, App Icons, 4-Asset `--kit-dir`, `1280×640` `--rasterize-png`, 16px `--gallery-html`, or AI+SVG fused icons |
| `readme-craft banner` | `scripts/make_banner.py` | Generate `< 10 KB` dual-theme Cover Banners (`en`/`zh`), `4:1` Lockups, animated Install Pills, Sponsor Cards & 2× `--html-to-png` |
| `readme-craft gif` | `scripts/make_gif.py` | Convert recordings to palette-optimized GIF, animated WebP, or H.264 MP4 (`--format gif\|webp\|mp4`) or render Studio Narrative Stage SVGs |
| `readme-craft contributors` | `scripts/make_contributors.py` | Build self-hosted Maintainers/Contributors SVG walls (supports `--merge-extra .all-contributorsrc --show-types` & `--emit-markdown`) |
| `readme-craft star-history` | `scripts/make_star_history.py` | Generate self-hosted hand-drawn dual-theme Star History SVGs |
| `readme-craft archify` | `scripts/archify_bridge.py` | Export Archify SVGs/Stories/GIFs across 10 diagram types, query 107 brands, `draft` from code, and `check-freshness` |
| `readme-craft sync` | `scripts/sync_readme.py` | Refresh `<!-- readme-craft:<section>:start/end -->` marker blocks (`toc`, `badges`, `install`, `contributors`, `star-history`) |
| `readme-craft lint` | `scripts/lint_readme.py` | Run strict L1/L2/L3 quality, Camo/CSP, freshness, media-budget, supply-chain & sanitization checks, with `--format github` PR annotations or `--format sarif` (SARIF 2.1.0) |
| `readme-craft setup-ci` | `scripts/setup_ci.py` | Generate `.github/workflows/readme-audit.yml` (sticky PR comments) and `.pre-commit-config.yaml` in one command with safe `--dry-run` / `--force` guards |
| `readme-craft mcp` | `scripts/mcp_server.py` | Start the zero-dependency stdio JSON-RPC 2.0 MCP server (8 tools, including `compare_readmes` and dry-run-first `fix_readme` & `setup_ci`) for Cursor, Claude Code, Codex CLI, VS Code & Antigravity |

---

## 4. The 6-Step Engineering Workflow

### Step 1: Ground-Truth Scan & Toolchain Check

Never invent metrics, install commands, or "zero-dependency" claims. Start every session with:

```bash
readme-craft scan . --json
readme-craft doctor
```

- `scan` inspects `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `LICENSE`, `git remote`, workflows, and optional `--probe-cli` entrypoints.
- `doctor` confirms which optional binaries (`ffmpeg`, `vhs`, `archify`, headless Chrome/Chromium/Edge/`rsvg-convert`/`resvg`) are available locally.

### Step 2: Template & Optional Blocks Selection

Select 1 of the **7 templates** and add blocks from `templates/blocks/` only when earned (e.g., gate `star-history.md` at `>= 50` stars; use `supply-chain-trust.md` for distributed binaries; use `folded-news-timeline.md` once a repo has > 3 releases). Preview scaffolding with:

```bash
readme-craft init --target . --template flagship-visual --bilingual --dry-run
# Or launch the scan-prefilled interactive wizard:
readme-craft init --target . --interactive
```

### Step 3: Asset Generation (Brand Kit, Banners, Badges, Diagrams & Media)

1. **Brand Kit & `1280×640` PNG Social Preview**: `readme-craft icon --kit-dir docs/assets --rasterize-png --gallery-html .tmp/icon-gallery.html`
2. **Hero Cover / Lockup / Install Pill / Sponsor Cards**: `readme-craft banner --mode cover|lockup|install-pill|sponsor-card --theme both ...`
3. **Timeout-Free Badges**: `readme-craft badges --manifest docs/assets/badges.json --out-dir docs/assets/badges` (or `--migrate README.md`)
4. **Archify Diagrams & Stories**: `readme-craft archify <type> .archify/<spec>.json docs/assets/<name> --template <tpl> --theme both`
5. **Motion & Avatar Walls**: `readme-craft gif` (`gif`/`webp`/`mp4` or `--stage-svg`), `readme-craft contributors`, `readme-craft star-history`

### Step 4: Drafting, Bilingual Parity & Marker Sync

- Keep `README.md` and `README.zh-CN.md` structurally aligned (headings, code blocks, reciprocal language links, shared `docs/assets/`).
- Wrap auto-maintained sections in `<!-- readme-craft:<section>:start -->` ... `<!-- readme-craft:<section>:end -->` markers so `readme-craft sync` (and weekly PR-safe `templates/blocks/sync-readme.yml`) can update them without clobbering hand-written prose.
- Copy `templates/blocks/sync-readme.yml` to `.github/workflows/sync-readme.yml` so scheduled refreshes open a clean Pull Request (`chore/sync-readme-assets`) instead of pushing directly to protected default branches.

### Step 5: Automated Quality Gate & Project Lint Config

Run the strict linter locally and in CI:

```bash
readme-craft lint . --strict
# PR annotations in GitHub Actions:
readme-craft lint . --strict --format github
# Machine-readable SARIF 2.1.0 diagnostics (e.g. GitHub Code Scanning):
readme-craft lint . --strict --format sarif
# Verify marker blocks are in sync (exit 1 on drift):
readme-craft sync . --check
```

**Project-level config (`.readme-craft.json` or `[tool.readme-craft]` in `pyproject.toml`):**

```json
{
  "lint": {
    "max_gif_mb": 3.0,
    "max_svg_kb": 1024,
    "max_total_media_mb": 25.0,
    "max_hero_badges": 8,
    "disabled_rules": ["prose/hardcoded-stars"]
  }
}
```

For targeted one-off exceptions, use inline HTML suppression comments:
- `<!-- readme-craft-disable-next-line badge/flaky-external -->`
- `<!-- readme-craft-disable prose/hardcoded-stars -->` ... `<!-- readme-craft-enable prose/hardcoded-stars -->`

### Step 6: Visual Spot-Check & Release

1. Preview rendered Markdown in **both GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`)**.
2. Inspect `.tmp/icon-gallery.html` at `16px` monochrome silhouette and verify `docs/assets/social-preview.png` is `1280×640` (`< 1 MB`).
3. Confirm `git diff` contains zero local machine paths, leaked token prefixes, or stale placeholder strings before committing.
