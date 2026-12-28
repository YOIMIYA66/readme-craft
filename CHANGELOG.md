# Changelog

All notable changes to `readme-craft` are documented in this file.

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
