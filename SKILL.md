---
name: readme-craft
description: "Author, overhaul, score, auto-fix, or audit GitHub READMEs (README.md / README.zh-CN.md) using 7 proven templates (flagship-visual, ai-product-showcase, cli-launchpad, expressive-emoji, minimal-craft, portal-minimal, guide-runbook), 16 zero-dependency CLI tools (score, fix, scan, init, badges, icon, banner, gif, contributors, star-history, archify, sync, doctor, lint, setup-ci, mcp), stdio MCP server, frameless Brand Marks + 1280x640 PNG Social Previews, <10 KB dual-theme Cover Banners, upstream Archify SVG/Story diagrams, Studio Narrative Stages & WebP/GIF/MP4 demos, marker-driven sync, and strict CI linting."
license: MIT
metadata:
  version: "1.8.0"
  upstream: "archify, ip-as-logo-skill, generate-icons"
---

# README Craft

Build high-conversion, Camo-safe, Agent-Native GitHub `README.md` (and bilingual `README.zh-CN.md`) documentation using repo-evidenced facts, frameless Brand Marks & `< 10 KB` Cover Banners, upstream Archify dual-theme diagrams, Studio Narrative Stages, marker-driven syncing, and strict CI quality gates.

Resolve `<skill-dir>` to the directory containing this loaded `SKILL.md` (which holds `scripts/`, `templates/`, and `docs/`). All 16 tools run via `readme-craft <cmd>` or `python <skill-dir>/scripts/<script>.py`:
`score` · `fix` · `scan` · `doctor` · `init` · `badges` · `icon` · `banner` · `gif` · `contributors` · `star-history` · `archify` · `sync` · `lint` · `setup-ci` · `mcp` (zero-dependency stdio MCP server; see `<skill-dir>/docs/MCP_INTEGRATION.md`).

## 1. Scan real repository facts & local toolchain first

Extract verified codebase ground truth before writing a single marketing claim:
```bash
python <skill-dir>/scripts/scan_repo.py . --json
python <skill-dir>/scripts/doctor.py
```
- Verify project name, runtime/version, dependencies (`zero_deps`), install channels, CLI `--help` (`--probe-cli`), CI workflows, and `LICENSE` at source.
- Preview greenfield scaffolding (or launch `--interactive` wizard):
  ```bash
  python <skill-dir>/scripts/init_readme.py --target . --template flagship-visual --bilingual --dry-run
  ```

**Completion criterion:** You hold a verified inventory of project metadata, real install/quickstart commands, security/non-goal boundaries, and available local media/diagram tools.

## 2. Select template, Archify preset & optional blocks

Pick **one** primary template from `<skill-dir>/templates/` (read only the chosen template; consult `<skill-dir>/docs/README_PATTERNS_CORPUS.md` for the 70-repo selection matrix):

| Template | Paired Archify Preset | Use when | Style signature |
|---|---|---|---|
| `flagship-visual` | `signal-flow` | Flagship CLI, SDK, platform, or system utility | Frameless Brand Mark / Cover Banner, 4–6 local badges, hero demo, Archify `<picture>` diagram, comparison table, safety-first AI prompt, `<details>` reference |
| `ai-product-showcase` | `classic` | AI platforms, agents, workflow builders, visual desktop/web apps | Clean CTA hero, Studio Narrative Stage / Hero GIF, KPI/benchmark strip, bento cards, 3-path quickstart, micro-GIF matrix, Model Zoo / BibTeX |
| `cli-launchpad` | `blueprint` | Performance-first CLIs, shells, TUIs, Rust/Go developer tools | Dual-theme lockup, Hero VHS/WebP/video demo, `waterfall` benchmark proof, OS one-liners + `<details>` Repology/package matrix |
| `expressive-emoji` | `sketch` | Community app, desktop utility, plugin, or curated gallery | Emoji anchors, multi-GIF preview `<table>`, direct binary downloads, uniform sponsor cards, contributors wall |
| `minimal-craft` | `editorial` | Core library, focused CLI, or infra tool targeting power users | Left-aligned zero-logo H1, 0–3 badges, 1 crisp proof, OS-grouped 1-line installs, 30s example (~80–120 lines) |
| `portal-minimal` | `editorial` | Mature OSS project delegating full docs to a dedicated website | Ultra-lean ~60–90 line launchpad, frameless mark or `4:1` lockup, 3–4 portal links, 1-command start, contributing pointers |
| `guide-runbook` | `playbook` | Installation tutorial, OS/tool troubleshooting, or config kit | Option comparison table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, step-by-step runbook, error FAQ |

Add blocks from `<skill-dir>/templates/blocks/` **only** when they earn their space:
- **Hero, Metrics & Proof**: `kpi-stat-strip.md`, `benchmark-proof.md`, `bento-grid-dual-theme.md`, `honest-comparison-matrix.md`, `story-walkthrough.md`, `gif-matrix-grid.md`, `gif-showcase-grid.md`.
- **Install & Deploy**: `multi-path-quickstart.md`, `cross-platform-install-repology.md`, `direct-download-table.md`, `cloud-deploy-bar.md`, `selfhosted-demo-router.md`, `mcp-install-bar.md`.
- **AI, Research & Ecosystem**: `ai-install-prompts.md`, `ai-model-zoo-citation.md`, `citation-bibtex.md`, `llms-txt.md`, `ecosystem-family-table.md`, `folded-news-timeline.md`.
- **Trust, Community & Sync**: `supply-chain-trust.md`, `trust-and-license-split.md`, `sponsor-grid.md`, `contributors-maintainers.md`, `star-history.md` (`>= 50` stars), `community-qr-cards.md`, `sync-readme.yml`, `update-contributors.yml`, `update-star-history.yml`.

**Completion criterion:** Chosen template, paired Archify preset, and exact optional blocks are decided without bloat.

## 3. Generate Camo-safe visual assets (delegate upstream where appropriate)

Read `<skill-dir>/docs/BRAND_AND_LOGO_GUIDE.md`, `<skill-dir>/docs/UPSTREAM_ECOSYSTEM.md`, `<skill-dir>/docs/DEMO_GIF_PLAYBOOK.md`, `<skill-dir>/docs/BADGE_STRATEGY.md`, or `<skill-dir>/docs/SVG_PLAYBOOK.md` only when deeper details are needed:

1. **Logos, Brand Kits & PNG Social Preview (`scripts/make_icon.py`):**
   - **Default README Rule**: Use a **frameless Brand Mark** (`--icon-mode brand-mark` or `mono-geek`, `fill="none"`) or a **Zero-Logo H1** in READMEs; reserve `--icon-mode app-icon` (squircle tile) for OS docks and app stores.
   - **4-Asset Brand Kit + `1280×640` PNG Social Preview** (GitHub Settings rejects `.svg` uploads) + `128/32/16px` monochrome silhouette QA:
     ```bash
     python <skill-dir>/scripts/make_icon.py --preset readme --palette cyan \
       --title "<Project>" --subtitle "<Tagline>" --pills "Zero Deps,Dual Theme,MIT" \
       --kit-dir docs/assets --rasterize-png --gallery-html .tmp/icon-gallery.html
     ```
   - **AI Mascot / 2.5D Hybrid Fusion**: use `--backend gpt-image|nano-banana`, or zero-key `--emit-prompt` + `--from-image <png> --compose-mode framed`.
2. **Hero Cover Banners, Lockups, Install Pills & Sponsor Cards (`scripts/make_banner.py`):**
   - Never hotlink serverless hero generators (`capsule-render`, `readme-typing-svg`). Generate `< 10 KB` self-hosted dual-theme SVGs instead:
     ```bash
     python <skill-dir>/scripts/make_banner.py --mode cover --style editorial-glass --theme both \
       --lang en --preset readme --title "<Project>" --subtitle "<Tagline>" --out docs/assets/cover-en
     python <skill-dir>/scripts/make_banner.py --mode install-pill --theme both \
       --command "uv tool install <cli>" --out docs/assets/install-pill
     ```
   - Also supports `--mode lockup`, `--mode sponsor-card [--placeholder]`, and `--html-to-png` (2× Retina snapshots).
3. **Diagrams, Stories & 107 Brand Marks (`scripts/archify_bridge.py`):**
   ```bash
   python <skill-dir>/scripts/archify_bridge.py draft architecture --repo-root . --brief "Explain primary flow"
   python <skill-dir>/scripts/archify_bridge.py workflow .archify/<spec>.json docs/assets/<name> \
     --template flagship-visual --theme both --animate-flow --alt "<Descriptive alt text>"
   python <skill-dir>/scripts/archify_bridge.py story templates/demos/archify-story-walkthrough.json \
     docs/assets/walkthrough --mode svg --theme both --still --template ai-product-showcase
   ```
   - Use Mermaid only when explicitly requested or zero-asset inline Markdown is required.
4. **Studio Hero Stages, GIFs, Animated WebP & H.264 MP4 (`scripts/make_gif.py`):**
   ```bash
   python <skill-dir>/scripts/make_gif.py --stage-spec templates/demos/studio-hero-stage.json \
     --stage-theme studio-dark --stage-svg docs/assets/demo-dark.svg
   python <skill-dir>/scripts/make_gif.py --input recording.mp4 --format webp --out docs/assets/demo.webp --profile hero
   ```
5. **Badges, Contributors & Star History:**
   ```bash
   python <skill-dir>/scripts/make_badges.py --migrate README.md --out-dir docs/assets/badges --dry-run
   python <skill-dir>/scripts/make_contributors.py --repo <owner>/<repo> --merge-extra .all-contributorsrc --show-types --theme both --out docs/assets/contributors
   python <skill-dir>/scripts/make_star_history.py --repo <owner>/<repo> --theme both --out docs/assets/star-history
   ```

**Completion criterion:** All referenced visual assets exist locally, are Camo-safe, and fit SVG/GIF/WebP size budgets.

## 4. Draft README, sync markers & align bilingual twin

- Put value proposition, visual proof, and 1 primary install path **above the fold**; fold secondary OS matrices, old news, and dense CLI tables into `<details>`.
- Wrap auto-maintained sections (`toc`, `badges`, `install`, `contributors`, `star-history`) in `<!-- readme-craft:<section>:start -->` ... `<!-- readme-craft:<section>:end -->` markers and refresh with:
  ```bash
  python <skill-dir>/scripts/sync_readme.py . --dry-run
  python <skill-dir>/scripts/sync_readme.py .
  ```
- State explicit **security boundaries, pinned `gh attestation verify` commands, rollback paths, and non-goals** where applicable. Keep reciprocal links and heading/code-block parity across `README.md` and `README.zh-CN.md`.

**Completion criterion:** Draft is scannable, accurate against `scan_repo.py` evidence, marker-synced, and bilingually aligned if multilingual.

## 5. Run strict automated verification & sanitization gate

```bash
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict
python <skill-dir>/scripts/sync_readme.py <repo-root> --check
python <skill-dir>/scripts/score_readme.py <repo-root> --min-score 90
python <skill-dir>/scripts/archify_bridge.py check-freshness <repo-root> --strict
# Safe mechanical auto-fix (preview first):
python <skill-dir>/scripts/fix_readme.py <repo-root> --dry-run
# Optional PR annotations or online L3 link probe:
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --format github
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --check-links
```

Configure project overrides in `.readme-craft.json` or `[tool.readme-craft]` (`pyproject.toml`), or targeted `<!-- readme-craft-disable-next-line <rule> -->` comments. Fix all findings: missing files/anchors, broken `<picture>` pairs, static or base64 `shields.io`, flaky external widgets (`capsule-render`, `readme-typing-svg`), custom URI schemes stripped by GitHub, deprecated redirects, unpinned `gh attestation verify`, unbalanced `<details>`/`<picture>`, missing `prefers-reduced-motion` on animated SVGs, stale `.archify/` or `docs/archify/` specs, oversized media, bilingual drift, and local path or secret leaks.

**Completion criterion:** `lint_readme.py --strict` and `sync_readme.py --check` exit `0` with `0 error(s), 0 warning(s)`.

## 6. Deliver concisely

Report generated/updated files, `lint_readme.py` / `sync_readme.py` verification results, and any visual assets not inspected in a browser. Do not push or create public GitHub repositories without explicit user confirmation.
