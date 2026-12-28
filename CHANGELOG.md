# Changelog

All notable changes to `readme-craft` are documented in this file.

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
