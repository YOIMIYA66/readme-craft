# Changelog

All notable changes to `readme-craft` are documented in this file.

## [1.9.0] - 2026-12-29

### Added
- **Zero-Lint-Error `readme-craft init` & Dual-Theme Template Parity (`scripts/init_readme.py`, `templates/expressive-emoji/`, `templates/minimal-craft/`, `tests/test_init_zero_lint.py`)**:
  - Upgraded `expressive-emoji` (EN & ZH) to dual-theme `<picture>` hero banners matching all other templates.
  - Upgraded `init_readme.py` to normalize heading anchors (`#why-<slug>`), scaffold missing starter dual-theme SVG assets and offline badges, cleanly de-link non-existent optional local docs, and guarantee descriptive `alt` text — so every one of the 7 templates passes `readme-craft lint --strict` with 0 errors and scores `>= 90` (`flagship-visual >= 95`) out of the box.
- **Composite GitHub Action Structured `outputs` & Native SARIF Output (`action.yml`, `tests/test_action_outputs.py`)**:
  - Added 6 structured Action outputs (`score`, `grade`, `passed`, `error-count`, `warn-count`, `sarif-file`) and `sarif-file` input (`format: "sarif"`) ready for `github/codeql-action/upload-sarif`, while keeping Marketplace `description` strictly `< 125` chars.
- **Studio Score Badge SVG Export & 1-Click "Craft in Studio" Fix Jumps (`site/index.html`, `site/styles.css`, `site/js/`)**:
  - Added 1-click offline `README Score` SVG badge download (`scorer-dl-badge`) matching CLI `--badge-out`.
  - Added 1-click "Craft in Studio" buttons on visual/badge Top Fix cards that jump directly to the Banner, Brand Mark, or Offline Badge tab pre-filled with the scored project's name.
- **Public Python API (`readme_craft/api.py`, `readme_craft/__init__.py`, `tests/test_api.py`)**:
  - Exported lazy, zero-dependency `score`, `compare`, `lint`, `fix` (`dry_run=True` default), `scan`, and `setup_ci` (`dry_run=True` default) functions directly from `readme_craft`.
- **Safe `alt` Auto-Fixer & Multi-Ecosystem / Monorepo Regression Suite (`scripts/fix_readme.py`, `tests/test_ecosystems.py`)**:
  - Added `alt` mechanical fixer deriving safe descriptive alt text for empty Markdown/HTML images while preserving existing alt text, fenced code blocks, inline code, and HTML comments.
  - Added 5-archetype anti-false-positive regression suite (`pnpm` monorepo, Rust Cargo workspace, Go module, concise `minimal-craft` library, and bilingual Node+Docker service).

### Changed
- **Native Zero-Build ES Modules Refactor (`site/js/{constants,svg-engines,scorer,app}.js`, `tests/test_studio.mjs`)**:
  - Replaced the 6,106-line `site/studio.js` monolith with 4 modular zero-CDN ES modules loaded via `<script type="module" src="js/app.js">`, and upgraded `tests/test_studio.mjs` to native ESM imports scanning all `site/js/*.js` files.
- **Full Node 24 GitHub Actions Alignment & Version Helper Deduplication (`.github/workflows/*.yml`, `scripts/setup_ci.py`, `scripts/_version.py`, `templates/blocks/*.yml`, `pyproject.toml`)**:
  - Upgraded all remaining `actions/checkout@v4`, `actions/setup-node@v4`, and `actions/setup-python@v5` references to `@v7` (zero Node 20 deprecation warnings).
  - Centralized version resolution into `scripts/_version.py` (with compact standalone single-file fallbacks) and promoted `pyproject.toml` classifier to `Development Status :: 5 - Production/Stable`.

## [1.8.0] - 2026-12-29

### Added
- **Studio Offline Paste / Drag-and-Drop Live Scorer & First-Tab Elevation (`site/index.html`, `site/styles.css`, `site/studio.js`)**:
  - Elevated **Live Scorer** to the default first Studio tab (preserving all deep links `?tab=banner|mark|pill|badge|templates|score&repo=...&compare=...`).
  - Added a 100% offline **Paste / Drop README** mode (`scorerBuildDraftSnapshot`, 2 MB file-size guard, zero network requests, toggleable local repo context signals, full EN/中文 localization) so private-repo maintainers and authors can score drafts before pushing.
- **Python ↔ JS Golden Fixture Parity Tests (`tests/fixtures/scorer_golden.json`, `tests/test_parity.py`, `tests/test_studio.mjs`)**:
  - Added shared golden repository snapshots verified identically by both Python `score_readme.py` and browser `site/studio.js`, guaranteeing cross-engine 6-dimension and cap parity.
- **CLI Head-to-Head Compare Mode (`scripts/score_readme.py`, `tests/test_score_fix.py`)**:
  - Added `--compare <target_b>` and `--compare-ref <ref_b>` to `readme-craft score` supporting local-vs-local, local-vs-remote, and remote-vs-remote comparisons across `text`, `json`, and `markdown` output formats.
- **Expanded 8-Tool Stdio MCP Server (`scripts/mcp_server.py`, `tests/test_mcp_server.py`, `docs/MCP_INTEGRATION.md`)**:
  - Added `compare_readmes` (read-only) and `setup_ci` (strict `dry_run=true` safety default) tools to `readme-craft mcp`.
- **Zero-Dependency SARIF 2.1.0 Lint Output (`scripts/lint_readme.py`, `tests/test_toolkit.py`)**:
  - Added `--format sarif` emitting valid SARIF 2.1.0 JSON (`rules` deduplication, `error`/`warning` mapping, `artifactLocation.uri`, and `startLine` regions) for GitHub Code Scanning integration.

### Changed
- **Single-Source Version Resolution & CI Action Alignment (`scripts/{score_readme,mcp_server,setup_ci,pr_comment}.py`, `.github/workflows/release.yml`)**:
  - Eliminated hardcoded version strings across `SERVER_VERSION`, `DEFAULT_PRE_COMMIT_REV`, and `USER_AGENT` headers by resolving dynamically from `readme_craft.__version__` / `pyproject.toml`.
  - Upgraded `actions/upload-artifact@v4` to `actions/upload-artifact@v7` (Node 24) in `.github/workflows/release.yml` and synced `docs/WORKFLOW.md`, `docs/LAUNCH_KIT.md`, and `llms.txt` to all 16 CLI commands and v1.8.0 capabilities.

## [1.7.0] - 2026-12-29

### Added
- **Live Scorer Flagship Redesign, Head-to-Head Compare Mode & Open Graph Cards (`site/`)**:
  - Added an Audit Hero Summary card (radial score ring, color-coded grade pill, safe external GitHub link, Live vs. Preview badge, Stars/License/Branch/README/SVG metadata pills, and staged fetch progress).
  - Expanded Quick Samples to 6 curated open-source benchmarks and added **Compare Mode (`A vs B`)** with side-by-side 6-dimension delta table, winner highlights, Markdown export, and `?tab=score&repo=owner/a&compare=owner/b` deep-links.
  - Upgraded Dimension Breakdown into expandable `<details>` rows revealing exact passed/partial/missed sub-checks (with Expand/Collapse all toggle), and added inline 1-click Copy Command buttons on every Top Fix card.
  - Added `site/social-preview.png` (`1280×640`) with full `og:image` / `twitter:card` metadata and Emil Kowalski motion/interaction polish (`cubic-bezier(0.23, 1, 0.32, 1)`, `:active` press scale, hover-capable media gating, `tabular-nums`).
- **One-Command CI & `pre-commit` Scaffolding (`scripts/setup_ci.py`, `readme-craft setup-ci`, `tests/test_setup_ci.py`)**:
  - Added the 16th zero-dependency CLI subcommand `readme-craft setup-ci` to scaffold `.github/workflows/readme-audit.yml` (with sticky PR comments) and `.pre-commit-config.yaml` with safe non-clobbering defaults (`--dry-run`, `--force`, `--only`, `--mode`, `--min-score`, `--no-pr-comment`, `--json`).
- **Zero-Dependency Browser Studio Unit Tests (`tests/test_studio.mjs`, `.github/workflows/ci.yml`)**:
  - Added 8 `node --test` behavioral & security assertions verifying slug parsing, 6-dimension scoring, SVG escaping/i18n fonts, Compare delta logic, and zero `innerHTML`/PAT leakage, wired directly into CI (`studio-tests` job).

### Changed
- **Zero-Warning Setuptools 84 Packaging (`pyproject.toml`, `.github/workflows/ci.yml`)**:
  - Upgraded to `setuptools>=77`, SPDX string `license = "MIT"` + `license-files = ["LICENSE"]`, and explicit namespace package configuration to eliminate all setuptools deprecation and discovery warnings during wheel builds.

## [1.6.0] - 2026-12-29

### Added
- **Studio Tab 6 — Client-Side Live GitHub README Scorer (`site/index.html`, `site/styles.css`, `site/studio.js`)**:
  - Zero-backend, zero-CDN browser scorer for any public `owner/repo` (or GitHub URL) across all 6 CLI scoring dimensions (`0–100`, `S`–`D` grades), with instant default demo card, 4 quick sample chips, optional in-memory GitHub PAT (never persisted), dual-theme `560×230` Camo-safe Score Card SVGs (`Blob` `<img>` previews, zero `innerHTML`), PR Scorecard Markdown copy, shareable deep links (`?tab=score&repo=owner/repo`), and full EN/ZH localization.
- **Sticky PR Comment Support in Composite Action (`scripts/pr_comment.py`, `action.yml`, `tests/test_pr_comment.py`)**:
  - Added `comment-pr` and `github-token` inputs to `action.yml` backed by zero-dependency stdlib `scripts/pr_comment.py` (upserts a single `<!-- readme-craft:pr-comment -->` comment, truncates cleanly under 60k chars, wraps raw lint output in fenced blocks, preserves exact exit codes, and skips gracefully on fork PRs with read-only tokens).
- **Standard `pre-commit` Hooks (`.pre-commit-hooks.yaml`)**:
  - Shipped 3 out-of-the-box hooks: `readme-craft-lint`, `readme-craft-sync-check`, and `readme-craft-score`.

### Changed
- **GitHub Actions Node 24 Readiness (`.github/workflows/{ci,pages,release}.yml`, `action.yml`)**:
  - Upgraded `actions/setup-python@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, `actions/deploy-pages@v5`, and `actions/download-artifact@v8`.
- **Hero Install Pill & Quickstart (`docs/assets/install-pill-{dark,light}.svg`, `README.md`, `README.zh-CN.md`)**:
  - Refreshed the hero install pill to `$ pip install readme-craft-kit` and added zero-install `uvx --from readme-craft-kit readme-craft score .` quickstart guidance.

## [1.5.1] - 2026-12-29

### Changed
- **PyPI Distribution Name (`readme-craft-kit`)**: Published the PyPI package under `readme-craft-kit` (`pip install readme-craft-kit`) to avoid PyPI's similarity collision with an unrelated `readmecraft` package, while keeping the installed CLI entrypoint (`readme-craft`) and Python module (`readme_craft`) unchanged.

### Fixed
- **Cross-Platform Path Resolution (`scripts/lint_readme.py`)**: Resolved `repo_root` and inspected paths consistently in `audit_single_readme()`, `audit_referenced_svgs()`, and `audit_bilingual_parity()`, fixing `Path.relative_to()` failures on Windows 8.3 short paths (`RUNNER~1`) and macOS `/var -> /private/var` temp symlinks.

## [1.5.0] - 2026-12-29

### Added
- **Interactive GitHub Pages Visual Studio Playground (`site/`, `.github/workflows/pages.yml`)**:
  - Zero-backend, zero-CDN interactive workbench (`site/index.html`, `site/styles.css`, `site/studio.js`, `site/.nojekyll`) deployed automatically via GitHub Actions Pages workflow (`pages.yml`).
  - Live GitHub Dark (`#0d1117`) & Light (`#ffffff`) preview across **5 interactive studio tabs**: `Cover Banner` (`1200×300`, 4 styles, 6 palettes, EN/ZH), `Brand Mark` (9 geometric presets, 3 icon modes, live `128 / 32 / 16px` monochrome B&W silhouette legibility QA), `Install Pill & Sponsor Card` (`462×62` animated reduced-motion-safe pill + `270×94` sponsor/placeholder card), `Offline Badge` (20 built-in icons, WCAG contrast), and `7 Templates` blueprint gallery.
  - One-click Download Dark/Light SVG, Copy `<picture>` Markdown, Copy reproducible `readme-craft` CLI command, bilingual EN/中文 switcher, and Modern Web Guidance patterns (`light-dark()` + `<meta name="color-scheme">` FOUC-free toggle with cross-tab `storage` sync, single-row accessible tabs with `hidden="until-found"` + `beforematch`, and XSS-safe `Blob` `<img>` previews).
- **Zero-Dependency Stdio MCP Server (`scripts/mcp_server.py`, `readme-craft mcp`, `tests/test_mcp_server.py`)**:
  - Pure Python 3.10+ stdlib newline-delimited JSON-RPC 2.0 MCP server (15th CLI subcommand) exposing **6 tools**: `scan_repo`, `score_readme`, `lint_readme`, `fix_readme` (critical safety default `dry_run=true`), `generate_banner`, and `generate_brand_mark`, plus `--list-tools` and `--version`.
- **MCP Integration & Launch Distribution Guides (`docs/MCP_INTEGRATION.md`, `docs/LAUNCH_KIT.md`)**:
  - Ready-to-paste MCP setup snippets for Cursor (with GitHub HTTPS redirect safety note), Claude Code, Codex CLI, VS Code, Antigravity, and `npx skills add YOIMIYA66/readme-craft`, plus a verified Launch & Distribution Kit for GitHub About/Topics, PyPI Trusted Publishing, GitHub Pages, `awesome-readme`, Show HN, Reddit, and Chinese developer communities.

## [1.4.0] - 2026-12-29

### Added
- **0–100 README Health & Conversion Scoring Engine (`scripts/score_readme.py`, `readme-craft score`)**:
  - Grades local repositories and remote GitHub repositories (`owner/repo` or URL, zero-clone via Git Tree API + Raw fetch) across 6 quantified dimensions (`First-Screen Conversion`, `Dark/Light & Visual Craft`, `Camo & Media Hygiene`, `Ground-Truth & Trust`, `AI & Agent Readiness`, `Maintainer & Bilingual Hygiene`) on an `S / A+ / A / B+ / B / C / D` scale with ranked highest-impact fix commands.
  - Exports terminal report cards (`--format text`), structured `--format json`, shareable GitHub PR comment Markdown (`--format markdown`), `< 6 KB` Camo-safe dual-theme `560×230` Score Card SVGs (`--svg-out`), offline score badges (`--badge-out`), and CI `--min-score` gates.
- **Safe Dry-Run-First Auto-Fixer (`scripts/fix_readme.py`, `readme-craft fix`)**:
  - Safely fixes deterministic mechanical README issues (`shields` migration to offline SVG, `prefers-reduced-motion` guard injection on animated SVGs, `sync` marker refresh, and optional truthful `llms.txt` scaffolding via `--with-llms-txt`), reporting Before→After score deltas without touching user prose.
- **Standalone Zero-Duplication Wheel/Sdist Packaging & Release Automation (`pyproject.toml`, `MANIFEST.in`, `.github/workflows/release.yml`)**:
  - Bundled `scripts/` (`readme_craft._scripts`) and `templates/` (`readme_craft._templates`) cleanly inside built wheels without duplicating files in Git, enabling non-editable installs (`pip install`, `pipx`, `uvx`).
  - Added multi-OS CI matrix (`ubuntu-latest` Python 3.10–3.13 + `windows-latest` & `macos-latest` Python 3.12), isolated non-editable wheel smoke testing, `sync-check` Action dogfooding, and PyPI OIDC Trusted Publishing release workflow.
- **Composite GitHub Action `score` Mode & Visual Proof (`action.yml`, `docs/assets/before-after-*.svg`)**:
  - Added `mode: "score"` and `min-score` inputs to `action.yml` (writing Markdown scorecards directly to `$GITHUB_STEP_SUMMARY`) while keeping Marketplace description strictly `< 125` chars.
  - Added bilingual dual-theme Before→After transformation showcase SVGs (`docs/assets/before-after-{dark,light}.svg` & `before-after-zh-{dark,light}.svg`) and dogfooded `<!-- readme-craft:badges:start/end -->` markers in both READMEs.
- **Community Governance**: Added `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.github/PULL_REQUEST_TEMPLATE.md`, and `.github/dependabot.yml`.

### Fixed
- **`readme_craft/cli.py`**: Registered dynamically loaded script modules in `sys.modules` before `exec_module()`, fixing Python `@dataclass` + `from __future__ import annotations` crashes when invoking `readme-craft lint` via the unified CLI.
- **`scripts/init_readme.py`**: Added `_find_templates_dir()` lookup so scaffolding works seamlessly from both Git/Skill checkouts and non-editable wheel installations.

## [1.3.0] - 2026-12-29

### Added
- **M0 — Ground-Truth Repo Scanner & Local Toolchain Doctor (`scripts/scan_repo.py`, `scripts/doctor.py`)**:
  - Added `readme-craft scan` (`scripts/scan_repo.py`) to extract strictly repo-evidenced metadata (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `LICENSE`, `git remote`, CI workflows, version, install channels, and optional safe `--probe-cli` `--help` inspection).
  - Added `readme-craft doctor` (`scripts/doctor.py`) to audit Python, `git`, `gh`, `ffmpeg`, `vhs`, `archify`, headless Chrome/Chromium/Edge/`rsvg-convert`/`resvg`/`inkscape` PNG rasterizers, and API key readiness (`--json` supported).
  - Upgraded `readme-craft init` (`scripts/init_readme.py`) with `--interactive` guided wizard pre-filled from `scan_repo.py`.
- **M1 — Frameless Brand Marks, 4-Asset Brand Kit, PNG Social Preview & Banner Engine (`scripts/make_icon.py`, `scripts/make_banner.py`)**:
  - Added `--icon-mode {brand-mark,mono-geek,app-icon}` to `make_icon.py` separating frameless README Brand Marks (`fill="none"`) from OS-dock Squircle App Icons, plus `--kit-dir` (4-asset export: `brand-mark-{light,dark,mono}.svg`, `app-icon-{light,dark}.svg`, `lockup-{light,dark}.svg`, `social-preview.svg`), `1280×640` PNG rasterization (`--rasterize-png` / `--social-preview-png` / `--png-scale`), and upgraded `128/32/16px` + `brightness(0)` B&W silhouette QA in `--gallery-html`.
  - Added `readme-craft banner` (`scripts/make_banner.py`) generating `< 10 KB` dual-theme Hero Cover Banners (`editorial-glass`, `blueprint-grid`, `minimal-mono`, `signal-wave`; `--lang en|zh`), transparent `4:1` Lockups, CSS-animated Install Pills (`prefers-reduced-motion` compliant), uniform `270×94` Sponsor Cards (including `--placeholder` dashed CTA), and 2× Retina `--html-to-png` snapshots.
- **M2 — 7th Template (`portal-minimal`) & 14 New Drop-In Blocks (`templates/`)**:
  - Added bilingual `templates/portal-minimal/` (`README.md` + `README.zh-CN.md`, paired with Archify `editorial` preset) for mature projects delegating full docs to a dedicated website.
  - Added 14 new blocks in `templates/blocks/`: `ai-model-zoo-citation.md`, `bento-grid-dual-theme.md`, `cloud-deploy-bar.md`, `cross-platform-install-repology.md`, `direct-download-table.md`, `ecosystem-family-table.md`, `folded-news-timeline.md`, `honest-comparison-matrix.md`, `kpi-stat-strip.md`, `mcp-install-bar.md`, `selfhosted-demo-router.md`, `sponsor-grid.md`, `supply-chain-trust.md`, and `sync-readme.yml`.
- **M3 — Marker-Driven Sync, `.all-contributorsrc` Types & Animated WebP/MP4 (`scripts/sync_readme.py`, `scripts/make_contributors.py`, `scripts/make_gif.py`)**:
  - Added `readme-craft sync` (`scripts/sync_readme.py`) to refresh `<!-- readme-craft:<section>:start/end -->` blocks (`toc`, `badges`, `install`, `contributors`, `star-history`) with `--only`, `--dry-run`, `--check`, and `--json`, paired with PR-safe `templates/blocks/sync-readme.yml`.
  - Upgraded `make_contributors.py` with `--merge-extra` (supports `.all-contributorsrc` and custom JSON), `--show-types` clean-room SVG contribution pills, and `--emit-markdown` GFM table emitter.
  - Upgraded `make_gif.py` with `--format {gif,webp,mp4}` for animated `libwebp` and GitHub-native H.264 MP4 output.
- **M4 — Linter Rules, Project Config & Inline Suppressions (`scripts/lint_readme.py`, `readme_craft/cli.py`)**:
  - Expanded `readme-craft` CLI to all 12 subcommands (`scan`, `init`, `badges`, `icon`, `banner`, `gif`, `contributors`, `star-history`, `archify`, `sync`, `lint`, `doctor`).
  - Added `.readme-craft.json` & `[tool.readme-craft]` (`pyproject.toml`) config loading plus inline `<!-- readme-craft-disable[-next-line] ... -->` / `<!-- readme-craft-enable ... -->` suppressions.
  - Added new lint checks: `badge/shields-base64`, `badge/flaky-external`, `link/custom-uri-stripped`, `link/deprecated-redirect`, `prose/hardcoded-stars`, `html/unclosed-tag`, `trust/unpinned-attestation`, and `svg/missing-reduced-motion`.
- **M5 — Docs, 70-Repo Corpus & Brand Guide**:
  - Added `docs/BRAND_AND_LOGO_GUIDE.md` codifying the 4 Big-Tech & DevTools Logo consensus rules and CLI recipes.
  - Expanded `docs/README_PATTERNS_CORPUS.md` from 18 to **70 repositories** across 5 empirical cohorts mapped to all 7 templates and drop-in blocks.
  - Updated `docs/UPSTREAM_ECOSYSTEM.md` with clean-room routing (`freeze`, `agg` [GPL-3.0 external CLI only], `lychee`, `lingo.dev`, `satori`, `upstar.dev`/`trendshift.io`) and explicit warning against external serverless hero generators (`capsule-render`, `readme-typing-svg`).
  - Updated `docs/SVG_PLAYBOOK.md`, `docs/WORKFLOW.md`, `SKILL.md`, and `llms.txt`.

### Fixed
- **`scripts/init_readme.py`**: Stopped fabricating the `"Dependencies: Zero (stdlib)"` badge on `flagship-visual` and `cli-launchpad` templates when `meta["zero_deps"]` is `False`; the badge is now strictly gated on verified `scan_repo.scan_repository()` results.
- **`scripts/archify_bridge.py` & `scripts/lint_readme.py`**: Fixed `check_spec_freshness()` to scan both `.archify/*.json` and `docs/archify/*.json` (previously only `docs/archify/` was checked, missing repositories storing Archify specs in `.archify/`).

## [1.2.0] - 2026-12-29

### Added
- **AI Icon Generation (GPT Image & Nano Banana 3) + Hybrid AI-Artwork & SVG Fusion (`scripts/make_icon.py`)**:
  - Zero-dependency stdlib REST clients for OpenAI **GPT Image** (`--backend gpt-image`, default `gpt-image-1`, custom `--model`/`--base-url`) and Google Gemini **Nano Banana 3** (`--backend nano-banana`, default `gemini-nano-banana-3`, sampling params strictly omitted per API contract).
  - Art-directed 32×32-legible prompt composer across 4 styles (`ip-mascot`, `luminous-2.5d`, `minimal-emblem`, `clay-pixel`) with `--emit-prompt` for zero-API-key handoff to AI agents.
  - Hybrid **AI + SVG Fusion** (`--from-image <png|webp|jpg>` or auto-composed after AI generation): embeds base64 raster artwork inside Camo-safe Light/Dark Squircle SVG frames (`framed`, `full-bleed`, `badge-overlay`), crisp vector-typography Hero Lockups, 1280×640 Social Previews, and 32px comparison galleries.
- **Archify v3.4+ deep integration (`scripts/archify_bridge.py`)**:
  - Added `story` subcommand (`--mode svg|video|stage|gif`) to export multi-view choreographed Archify Stories as dual-theme Camo-safe SVGs, 1080p60 MP4/WebM videos, interactive Stage HTML, or palette-optimized GIFs.
  - Added `--template` auto-mapping across all 6 README templates and Archify's 8 built-in visual presets (`signal-flow`, `classic`, `blueprint`, `sketch`, `pastel`, `editorial`, `playbook`, `notebook`).
  - Added `brands` pass-through for Archify's 107 offline vector brand marks, `draft` for source-evidenced repository diagram authoring, and `check-freshness` to prevent `docs/archify/*.json` vs. exported SVG drift.
- **GIF optimizer & Clawd-inspired Studio Narrative Stage (`scripts/make_gif.py`, `readme-craft gif`)**:
  - Two-pass FFmpeg `palettegen=stats_mode=diff` + `paletteuse=dither=bayer:diff_mode=rectangle` converter with 3 GitHub presets (`hero` 1040px/15fps, `feature` 800px/12fps, `micro` 480px/10fps) and 3 MB soft / 10 MB hard budget enforcement.
  - Zero-dependency 1040×500 Studio Narrative Stage generator (`--stage-svg` / `--stage-html`) across 3 themes (`studio-dark`, `midnight-violet`, `light-editorial`) with right-aligned live act pill, macOS window chrome, synchronized callout cards, and `prefers-reduced-motion` support.
- **5 rich Demo/GIF templates (`templates/demos/`)**:
  - `studio-hero-stage.json`, `vhs-studio-hero.tape`, `vhs-before-after.tape`, `vhs-micro-feature.tape`, and `archify-story-walkthrough.json`.
- **Expanded README template library (4 → 6 bilingual templates) & 5 high-conversion blocks**:
  - Added `templates/ai-product-showcase/` (distilled from Dify, Browser-Use, LobeHub, Clawd-on-Desk) and `templates/cli-launchpad/` (distilled from `uv`, Atuin, Starship, VHS, Claude Code).
  - Added `templates/blocks/{story-walkthrough,gif-matrix-grid,benchmark-proof,multi-path-quickstart,citation-bibtex}.md`.
  - Updated `scripts/init_readme.py` to support all 6 templates, generate dual-surface `icon-light.svg` + `icon-dark.svg`, and report the paired Archify preset.
- **New engineering playbooks & linter upgrades**:
  - Added `docs/DEMO_GIF_PLAYBOOK.md` and `docs/README_PATTERNS_CORPUS.md` (18 high-star repo teardowns).
  - Upgraded `scripts/lint_readme.py` with hard `> 10 MB` GIF errors (`media/gif-too-large`), `> 3 MB` soft GIF warnings, `docs/assets/` total media budget checks (`media/total-budget`), and automatic Archify spec freshness detection (`archify/spec-stale`).

### Fixed
- Redesigned `flow` preset geometry in `scripts/make_icon.py` (symmetrical 2-to-1 merge bus with zero dangling segments) and snapped `orbit` satellite coordinates directly onto the rotated ellipse path.

## [1.1.0] - 2026-12-29

### Added
- **Shields.io migration & 20 built-in icons (`scripts/make_badges.py`)**:
  - `--migrate <README.md>` parses static `img.shields.io/badge/...` & `/static/v1` URLs, generates local crisp `flat-square` SVGs, and rewrites links in place (supports `--dry-run`).
  - 20 clean-room built-in 24×24 geometric dev icons (`--list-icons`, `--icon terminal|shield|...`).
- **Upgraded dual-surface icon & Social Preview suite (`scripts/make_icon.py`)**:
  - Added 4 new presets (`readme`, `dotgrid`, `prism`, `orbit`) for 9 total presets, plus paired Light/Dark surface palettes (`--surface dark|light|both`, `--palette cyan|emerald|amber|violet|rose`) with surface-scoped SVG IDs.
  - Added `--gallery-html` (self-contained Light + Dark 128px/64px/32px silhouette comparison sheet).
  - Added `--social-preview` (1280×640 GitHub Social Preview banner SVG).
- **Self-hosted hand-drawn Star History generator (`scripts/make_star_history.py`)**:
  - Zero-dependency Python stdlib generator producing dual-theme sketchy XKCD-style `star-history-light.svg` & `star-history-dark.svg` via sampled GitHub Stargazers API or offline JSON, plus `templates/blocks/update-star-history.yml`.
- **Smart repository scaffolder (`scripts/init_readme.py`)**:
  - Auto-detects `git remote`, `LICENSE`, `pyproject.toml`/`package.json`/`Cargo.toml`/`go.mod`, and `.github/workflows/*.yml`, scaffolding templated READMEs, vector icon, badges, and optional `llms.txt`.
- **Unified zero-dependency CLI (`pyproject.toml`, `readme_craft/cli.py`) & Composite GitHub Action (`action.yml`)**:
  - `readme-craft {init,badges,icon,contributors,star-history,archify,lint}` CLI entry point.
  - `uses: YOIMIYA66/readme-craft@v1` Composite Action with native GitHub PR annotations.
- **Linter upgrades (`scripts/lint_readme.py`)**:
  - Added `--format github` (`::error` / `::warning` workflow annotations with 1-based line numbers).
  - Added stdlib PNG/GIF/JPEG header dimension inspection (`media/image-oversized-dims`), hero badge cap (`badge/hero-too-many`), unlabeled code-fence check (`code/missing-fence-lang`), and bilingual code-block parity (`i18n/codeblock-drift`).
- **Upstream ecosystem attribution & visuals**:
  - Added `docs/UPSTREAM_ECOSYSTEM.md` (routing & clean-room attribution for `archify`, `ip-as-logo-skill`, `generate-icons`, `logo-generator-skill`, `simple-icons`, `lucide`, `clawd-on-desk`, `star-history`, and `vhs`).
  - Added `CONTRIBUTING.md`, `CHANGELOG.md`, GitHub Issue templates, 4-template visual overview SVGs, animated terminal demo SVG, and 1280×640 Social Preview assets.

## [1.0.0] - 2026-12-29

### Added
- Initial release with 4 bilingual templates (`flagship-visual`, `expressive-emoji`, `minimal-craft`, `guide-runbook`), 10 optional blocks, root cross-CLI `SKILL.md`, 3 engineering playbooks, and 5 zero-dependency Python 3 scripts (`make_badges.py`, `make_icon.py`, `make_contributors.py`, `archify_bridge.py`, `lint_readme.py`).
