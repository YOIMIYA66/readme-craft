---
name: readme-craft
description: "Author, overhaul, or audit GitHub READMEs (README.md / README.zh-CN.md) using 4 proven templates (flagship-visual, expressive-emoji, minimal-craft, guide-runbook), upstream Archify dual-theme SVG diagrams, timeout-free self-hosted SVG badges, self-hosted contributor/maintainer SVG walls, VHS GIFs, safety-first AI install prompts, and strict automated linting."
license: MIT
metadata:
  version: "1.0.0"
  upstream: "archify"
---

# README Craft

Build high-conversion, Camo-safe, Agent-Native GitHub `README.md` (and bilingual `README.zh-CN.md`) documentation using verified codebase facts, upstream `archify` diagrams, self-hosted static SVG assets, and automated quality gates.

Resolve `<skill-dir>` to the directory containing this loaded `SKILL.md` (which holds `scripts/`, `templates/`, and `docs/`).

## 1. Audit real repository facts first

Inspect the repository before writing a single marketing claim:
- Read `package.json` / `pyproject.toml` / `Cargo.toml`, entry points, CLI `--help`, tests, and `LICENSE`.
- Verify every claimed command, flag, benchmark, dependency count, and supported platform at source.
- Check whether `README.md`, `README.zh-CN.md`, `docs/assets/`, or `llms.txt` already exist.

**Completion criterion:** You hold a verified inventory of project name, 1-sentence value proposition, install commands, real quickstart output, security/non-goal boundaries, and target audience.

## 2. Select template and optional blocks

Pick **one** primary template from `<skill-dir>/templates/` (read only the chosen template):

| Template | Use when | Style signature |
|---|---|---|
| `flagship-visual` | Flagship CLI, SDK, AI agent tool, or system utility | Centered 80px SVG icon, self-hosted badges, hero GIF, dual-theme Archify `<picture>` diagram, comparison table, safety-first AI prompt, `<details>` reference |
| `expressive-emoji` | Community app, desktop tool, plugin, or curated gallery | Friendly Emoji anchors, multi-GIF preview `<table>`, easy binary install + collapsible source build, ecosystem bar, community & contributors wall |
| `minimal-craft` | Core library, focused CLI, or infra tool targeting power users | Left-aligned title, 0–3 essential badges, 1 benchmark/demo visual, OS-grouped 1-line installs, 30s working example, ~80–120 lines total |
| `guide-runbook` | Installation tutorial, OS/tool troubleshooting, or config kit | Option comparison table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, step-by-step commands, error-code FAQ, collapsible AI assistant prompt |

Add optional blocks from `<skill-dir>/templates/blocks/` **only** when they fit the project:
- **One-click AI install prompt (`ai-install-prompts.md`)**: Match guardrail tier to risk (Tier A standard CLI / Tier B elevated system changes with read-only preflight + rollback / Tier C collapsible troubleshooting prompt).
- **`llms.txt` (`llms-txt.md`)**: Add when AI agents or crawlers benefit from a compact token-light repo map.
- **Maintainers / Contributors SVG wall (`contributors-maintainers.md`)**: Use `scripts/make_contributors.py` for zero-timeout self-hosted circular avatar walls (or `contrib.rocks` if zero-script is preferred).
- **Star History chart (`star-history.md`)**: Enable as an optional growth widget **once the repo has meaningful star history (recommended >= 50 stars)**; always wrap in `<picture>` dark/light tags.
- **Multi-GIF grid (`gif-showcase-grid.md`)**, **Community QR cards (`community-qr-cards.md`)**, **Code-vs-Artwork split license (`trust-and-license-split.md`)**.

**Completion criterion:** Chosen template and exact optional blocks are decided without bloat.

## 3. Generate timeout-free & Camo-safe visual assets

Read `<skill-dir>/docs/BADGE_STRATEGY.md` or `<skill-dir>/docs/SVG_PLAYBOOK.md` only when deeper edge-case guidance is needed:

1. **Diagrams (bind `archify` upstream):**
   - For any architecture, workflow, sequence, dataflow, or lifecycle diagram in the README, invoke the `archify` skill to author & `finalize` the JSON spec, then export dual-theme Camo-safe SVGs:
     ```bash
     python <skill-dir>/scripts/archify_bridge.py <type> <spec.json> docs/assets/<name> \
       --theme both --animate-flow --alt "<Descriptive alt text>"
     ```
   - Embed via `<picture>` (`prefers-color-scheme: dark` / `light` + fallback `<img>`). Add `--mobile-stem` for 4-way responsive mobile portrait SVGs on wide diagrams.
   - Use Mermaid only when explicitly requested or when zero-asset inline Markdown is strictly required.
2. **Badges (3-tier timeout-free policy):**
   - **Static metadata** (License, Platform, Python/Node version, Zero Deps, Skill): generate local `flat-square` SVGs via:
     ```bash
     python <skill-dir>/scripts/make_badges.py --manifest badges.json --out-dir docs/assets/badges --emit html
     ```
   - **CI status**: use GitHub-native workflow badges (`https://github.com/<owner>/<repo>/actions/workflows/<ci>.yml/badge.svg?branch=main`).
   - **Live counters** (Release, Stars, Forks): use `https://flat.badgen.net/...` (allowlist `shields.io` only for registries without a faster native/badgen equivalent, such as PyPI).
   - Keep Hero badges to 4–6 items on one clean row (`height="20"`).
3. **Project icon / Hero lockup (optional):**
   ```bash
   python <skill-dir>/scripts/make_icon.py --preset flow --palette cyan --label "<Project>" --out docs/assets/icon.svg
   ```
4. **Demo media (GIF / MP4):**
   - For CLI demos, prefer Charmbracelet VHS (`templates/blocks/demo.tape`) producing 10–15s GIFs at 12–15 fps (`<= 3–5 MB`).
   - For complex UI recordings or captures exceeding 5 MB, use GitHub's native MP4 drag-and-drop player instead of a heavy GIF.
5. **Maintainers / Contributors SVG (optional):**
   ```bash
   python <skill-dir>/scripts/make_contributors.py --repo <owner>/<repo> --out docs/assets/contributors.svg
   ```

**Completion criterion:** All referenced visual assets exist locally, are Camo-safe (no `<script>`, no external `http` `<image>`), and fit size budgets.

## 4. Draft README (and bilingual twin when requested)

- Put the value proposition, visual proof (GIF / screenshot / benchmark), and fastest install path **above the fold** (first screen).
- Collapse long CLI matrices, secondary install paths, or verbose configs into `<details><summary>...</summary>`.
- State explicit **security boundaries, rollback paths, and non-goals** for tools touching local systems, credentials, or networks.
- When maintaining both `README.md` and `README.zh-CN.md`, add reciprocal top-bar language links and keep core metrics, commands, and section structure aligned.

**Completion criterion:** Draft is scannable, accurate against codebase evidence, and has reciprocal bilingual links if multilingual.

## 5. Run strict automated verification & sanitization gate

Run the zero-dependency linter before finishing or committing:

```bash
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict
# Optional online link check (L3) before public release:
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --check-links
```

Fix every reported error and warning:
- Missing local files or broken `#anchor` links
- Incomplete `<picture>` dark/light pairs
- Regressed static `img.shields.io/badge/...` URLs
- Oversized GIFs (> 5 MB) or CSP-unsafe SVGs
- Bilingual section drift or missing backlinks
- Local absolute user paths or credential prefixes

**Completion criterion:** `lint_readme.py --strict` exits `0` with `0 error(s), 0 warning(s)`.

## 6. Deliver concisely

Report generated/updated files, the `lint_readme.py` verification result, and any assets not visually inspected in a browser. Do not push or create public GitHub repositories without explicit user confirmation.
