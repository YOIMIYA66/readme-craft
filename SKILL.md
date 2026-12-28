---
name: readme-craft
description: "Author, overhaul, or audit GitHub READMEs (README.md / README.zh-CN.md) using 4 proven templates (flagship-visual, expressive-emoji, minimal-craft, guide-runbook), upstream Archify dual-theme SVG diagrams, upstream icon skills (ip-as-logo-skill / generate-icons), timeout-free self-hosted SVG badges & shields.io migration, self-hosted contributor & Star History SVG walls, safety-first AI install prompts, and strict CI linting."
license: MIT
metadata:
  version: "1.1.0"
  upstream: "archify, ip-as-logo-skill, generate-icons"
---

# README Craft

Build high-conversion, Camo-safe, Agent-Native GitHub `README.md` (and bilingual `README.zh-CN.md`) documentation using verified codebase facts, specialized upstream Skills, self-hosted static SVG assets, and automated quality gates.

Resolve `<skill-dir>` to the directory containing this loaded `SKILL.md` (which holds `scripts/`, `templates/`, and `docs/`).

## 1. Audit real repository facts first

Inspect the repository before writing a single marketing claim:
- Read `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod`, entry points, CLI `--help`, tests, and `LICENSE`.
- Verify every claimed command, flag, benchmark, dependency count, and supported platform at source.
- For greenfield repos, preview detected metadata and scaffolded files with:
  ```bash
  python <skill-dir>/scripts/init_readme.py --target . --template flagship-visual --bilingual --dry-run
  ```

**Completion criterion:** You hold a verified inventory of project name, 1-sentence value proposition, install commands, real quickstart output, security/non-goal boundaries, and target audience.

## 2. Select template and optional blocks

Pick **one** primary template from `<skill-dir>/templates/` (read only the chosen template):

| Template | Use when | Style signature |
|---|---|---|
| `flagship-visual` | Flagship CLI, SDK, AI agent tool, or system utility | Centered 80px SVG icon, self-hosted badges, hero demo, dual-theme Archify `<picture>` diagram, comparison table, safety-first AI prompt, `<details>` reference |
| `expressive-emoji` | Community app, desktop tool, plugin, or curated gallery | Friendly Emoji anchors, multi-GIF preview `<table>`, easy binary install + collapsible source build, ecosystem bar, community & contributors wall |
| `minimal-craft` | Core library, focused CLI, or infra tool targeting power users | Left-aligned title, 0–3 essential badges, 1 benchmark/demo visual, OS-grouped 1-line installs, 30s working example, ~80–120 lines total |
| `guide-runbook` | Installation tutorial, OS/tool troubleshooting, or config kit | Option comparison table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, step-by-step commands, error-code FAQ, collapsible AI assistant prompt |

Add optional blocks from `<skill-dir>/templates/blocks/` **only** when they fit:
- **One-click AI install prompt (`ai-install-prompts.md`)**: Tier A (standard CLI) / Tier B (elevated system changes with read-only preflight + rollback) / Tier C (collapsible troubleshooting).
- **`llms.txt` (`llms-txt.md`)**: Compact token-light repo map for AI agents and crawlers.
- **Maintainers / Contributors SVG wall (`contributors-maintainers.md`)**: Self-hosted circular base64 avatars via `scripts/make_contributors.py` + optional weekly `update-contributors.yml`.
- **Star History (`star-history.md`)**: Enable once the repo has meaningful star growth (recommended `>= 50` stars); choose live `api.star-history.com` `<picture>` OR 100% self-hosted `scripts/make_star_history.py` + `update-star-history.yml`.
- **Multi-GIF grid (`gif-showcase-grid.md`)**, **Community QR cards (`community-qr-cards.md`)**, **Code-vs-Artwork split license (`trust-and-license-split.md`)**.

**Completion criterion:** Chosen template and exact optional blocks are decided without bloat.

## 3. Generate timeout-free & Camo-safe visual assets (delegate upstream where appropriate)

Read `<skill-dir>/docs/UPSTREAM_ECOSYSTEM.md`, `<skill-dir>/docs/BADGE_STRATEGY.md`, or `<skill-dir>/docs/SVG_PLAYBOOK.md` only when deeper details are needed:

1. **Diagrams (bind `archify` upstream):**
   - For architecture, workflow, sequence, dataflow, lifecycle, or ERD diagrams, invoke `archify` to author & `finalize` the JSON spec, then export Camo-safe dual-theme SVGs:
     ```bash
     python <skill-dir>/scripts/archify_bridge.py <type> <spec.json> docs/assets/<name> \
       --theme both --animate-flow --alt "<Descriptive alt text>"
     ```
   - Use Mermaid only when explicitly requested or when zero-asset inline Markdown is strictly required.
2. **Logos & Icons (route by need — do not reinvent specialized upstreams):**
   - **Expressive Mascot or luminous 2.5D App Icon PNG** (image-model available): delegate to upstream `s1dashu/ip-as-logo-skill`.
   - **Full custom UI icon pack matching repo CSS tokens**: delegate to upstream `sergiobanhos/generate-icons`.
   - **Instant offline dual-surface (Light + Dark) geometric vector icon, Hero lockup, 32px comparison gallery, or 1280×640 Social Preview**:
     ```bash
     python <skill-dir>/scripts/make_icon.py --preset readme --palette cyan --surface both --label "<Project>" \
       --out docs/assets/icon --gallery-html .tmp/icon-gallery.html --social-preview docs/assets/social-preview.svg
     ```
3. **Badges (3-tier timeout-free policy & one-command migration):**
   - **Migrate legacy static `img.shields.io/badge/...` links** in an existing README automatically:
     ```bash
     python <skill-dir>/scripts/make_badges.py --migrate README.md --out-dir docs/assets/badges --dry-run
     ```
   - **Generate Tier-1 static badges** (with 20 clean-room built-in icons via `--list-icons` or any local Simple Icons / Lucide `.svg`):
     ```bash
     python <skill-dir>/scripts/make_badges.py --manifest badges.json --out-dir docs/assets/badges --emit html
     ```
   - **Tier-2 CI**: GitHub-native workflow badge (`.../actions/workflows/<ci>.yml/badge.svg?branch=main`).
   - **Tier-3 Live counters**: `https://flat.badgen.net/...` (allowlist `shields.io` only for live registries without a faster alternative).
4. **Demo media (Animated SVG / VHS GIF / Native MP4):**
   - Prefer lightweight pure-CSS animated SVG (`< 50 KB`) or Charmbracelet VHS (`templates/blocks/demo.tape`, 10–15s, 12–15 fps, `<= 3–5 MB`). Use GitHub native drag-and-drop MP4 for complex UI captures `> 5 MB`.
5. **Self-hosted Contributors & Star History SVGs (optional):**
   ```bash
   python <skill-dir>/scripts/make_contributors.py --repo <owner>/<repo> --out docs/assets/contributors.svg
   python <skill-dir>/scripts/make_star_history.py --repo <owner>/<repo> --theme both --out docs/assets/star-history
   ```

**Completion criterion:** All referenced visual assets exist locally, are Camo-safe (no `<script>`, `on*=`, external `http` `<image>`, or external `@import`), and fit size budgets.

## 4. Draft README (and bilingual twin when requested)

- Put the value proposition, visual proof, and fastest install path **above the fold**.
- Collapse dense CLI tables, secondary installs, or verbose configs into `<details><summary>...</summary>`.
- State explicit **security boundaries, rollback paths, and non-goals** for tools touching local systems, credentials, or networks.
- Keep reciprocal top-bar language links and aligned headings/code blocks across `README.md` and `README.zh-CN.md`.

**Completion criterion:** Draft is scannable, accurate against codebase evidence, and bilingually aligned if multilingual.

## 5. Run strict automated verification & sanitization gate

```bash
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict
# GitHub Actions PR annotations mode:
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --format github
# Optional online link probe (L3) before public release:
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --check-links
```

Fix every error and warning: missing local files or `#anchor` links, incomplete `<picture>` dark/light pairs, static `img.shields.io` regressions, oversized GIFs/SVGs/raster dimensions, CSP-unsafe SVGs, unlabeled code fences, >8 hero badges, bilingual drift, and local path or secret prefix leaks.

**Completion criterion:** `lint_readme.py --strict` exits `0` with `0 error(s), 0 warning(s)`.

## 6. Deliver concisely

Report generated/updated files, the `lint_readme.py` verification result, and any assets not visually inspected in a browser. Do not push or create public GitHub repositories without explicit user confirmation.
