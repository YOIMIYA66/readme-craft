---
name: readme-craft
description: "Author, overhaul, or audit GitHub READMEs (README.md / README.zh-CN.md) using 6 proven templates (flagship-visual, ai-product-showcase, cli-launchpad, expressive-emoji, minimal-craft, guide-runbook), upstream Archify dual-theme SVG diagrams, Story walkthroughs & 107 brand marks, Studio Narrative Stage & palette-optimized GIF/VHS templates, upstream icon skills (ip-as-logo-skill / generate-icons), timeout-free self-hosted SVG badges & shields.io migration, self-hosted contributor & Star History SVG walls, safety-first AI install prompts, and strict CI linting."
license: MIT
metadata:
  version: "1.2.0"
  upstream: "archify, ip-as-logo-skill, generate-icons"
---

# README Craft

Build high-conversion, Camo-safe, Agent-Native GitHub `README.md` (and bilingual `README.zh-CN.md`) documentation using verified codebase facts, specialized upstream Skills, self-hosted static SVG assets, studio-framed motion demos, and automated quality gates.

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

## 2. Select template, Archify preset & optional blocks

Pick **one** primary template from `<skill-dir>/templates/` (read only the chosen template; reference `<skill-dir>/docs/README_PATTERNS_CORPUS.md` for 18-repo selection patterns):

| Template | Paired Archify Preset | Use when | Style signature |
|---|---|---|---|
| `flagship-visual` | `signal-flow` | Flagship CLI, SDK, AI agent tool, or system utility | Centered dual-surface icon, self-hosted badges, hero demo, Archify `<picture>` diagram, comparison table, safety-first AI prompt, `<details>` reference |
| `ai-product-showcase` | `classic` | AI platforms, agents, workflow builders, visual desktop/web apps | Clean CTA hero, Studio Narrative Stage / Hero GIF, benchmark proof strip, anchor jump bar, scenario-driven dual-theme feature cards, 3-path quickstart, micro-GIF matrix, BibTeX |
| `cli-launchpad` | `blueprint` | Performance-first CLIs, shells, TUIs, Rust/Go developer tools | Dual-theme logo, Hero VHS/video demo, `waterfall` benchmark proof, OS one-liners + `<details>` package-manager matrix, `<kbd>` shortcut micro-GIFs |
| `expressive-emoji` | `sketch` | Community app, desktop pet/utility, plugin, or curated gallery | Friendly Emoji anchors, multi-GIF preview `<table>`, binary download table + collapsible source build, ecosystem bar, community & contributors wall |
| `minimal-craft` | `editorial` | Core library, focused CLI, or infra tool targeting power users | Left-aligned title, 0–3 essential badges, 1 visual proof, OS-grouped 1-line installs, 30s working example, ~80–120 lines total |
| `guide-runbook` | `playbook` | Installation tutorial, OS/tool troubleshooting, or config kit | Option comparison table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, step-by-step commands, error-code FAQ, collapsible AI assistant prompt |

Add optional blocks from `<skill-dir>/templates/blocks/` **only** when they fit:
- **Motion & Proof**: `story-walkthrough.md`, `gif-matrix-grid.md`, `benchmark-proof.md`, `multi-path-quickstart.md`, `citation-bibtex.md`.
- **AI & Community**: `ai-install-prompts.md` (Tier A/B/C safety guardrails), `llms-txt.md`, `contributors-maintainers.md`, `star-history.md` (recommended `>= 50` stars), `community-qr-cards.md`, `trust-and-license-split.md`.

**Completion criterion:** Chosen template, paired Archify preset, and exact optional blocks are decided without bloat.

## 3. Generate timeout-free & Camo-safe visual assets (delegate upstream where appropriate)

Read `<skill-dir>/docs/UPSTREAM_ECOSYSTEM.md`, `<skill-dir>/docs/DEMO_GIF_PLAYBOOK.md`, `<skill-dir>/docs/BADGE_STRATEGY.md`, or `<skill-dir>/docs/SVG_PLAYBOOK.md` only when deeper details are needed:

1. **Diagrams, Stories, Brand Marks & Repo Evidence (bind `archify` upstream):**
   - **Repo-evidenced drafting** (prevent fabricated architecture diagrams):
     ```bash
     python <skill-dir>/scripts/archify_bridge.py draft architecture --repo-root . --brief "Explain primary request and persistence flow"
     ```
   - **Export any of the 10 Archify diagram types** (`architecture`, `workflow`, `sequence`, `dataflow`, `lifecycle`, `erd`, `tree`, `class`, `timeline`, `waterfall`) with auto template-to-preset mapping:
     ```bash
     python <skill-dir>/scripts/archify_bridge.py workflow <spec.json> docs/assets/<name> \
       --template flagship-visual --theme both --animate-flow --alt "<Descriptive alt text>"
     ```
   - **Multi-view animated Story walkthroughs** (export dual-theme Camo-safe SVG, 1080p60 MP4, interactive Stage HTML, or palette-optimized GIF):
     ```bash
     python <skill-dir>/scripts/archify_bridge.py story templates/demos/archify-story-walkthrough.json docs/assets/walkthrough \
       --mode svg --theme both --still --template ai-product-showcase
     python <skill-dir>/scripts/archify_bridge.py story templates/demos/archify-story-walkthrough.json docs/assets/walkthrough \
       --mode gif --gif-profile hero
     ```
   - **107 built-in offline brand vector marks** (never hotlink third-party brand logos in diagrams):
     ```bash
     python <skill-dir>/scripts/archify_bridge.py brands "github" --json
     ```
   - Use Mermaid only when explicitly requested or when zero-asset inline Markdown is strictly required.
2. **Studio Hero Demos, GIFs & VHS Recipes (`scripts/make_gif.py` + `templates/demos/`):**
   - **Zero-dependency Studio Narrative Stage** (1040×500 Clawd-inspired framed stage across `studio-dark`, `midnight-violet`, `light-editorial` -> 15–20 KB Camo-safe animated SVG or HTML stage):
     ```bash
     python <skill-dir>/scripts/make_gif.py --stage-spec templates/demos/studio-hero-stage.json \
       --stage-theme studio-dark --stage-svg docs/assets/demo-dark.svg
     ```
   - **Two-pass FFmpeg Palette-Optimized GIF** (`hero` 1040px/15fps `<= 3 MB`, `feature` 800px/12fps `<= 2 MB`, `micro` 480px/10fps `<= 450 KB`):
     ```bash
     python <skill-dir>/scripts/make_gif.py --input recording.mp4 --out docs/assets/demo.gif --profile hero
     ```
   - **Studio VHS Tapes**: choose from `templates/demos/vhs-studio-hero.tape`, `vhs-before-after.tape`, or `vhs-micro-feature.tape`.
3. **Logos & Icons (Pure SVG, Direct GPT Image / Nano Banana 3, or Hybrid AI + SVG Fusion):**
   - **Direct AI API + automatic Light/Dark SVG fusion** (zero third-party pip deps; keys via `OPENAI_API_KEY` or `GEMINI_API_KEY`):
     ```bash
     # OpenAI GPT Image + Light/Dark Squircle SVG frame + Lockup + Social Preview
     python <skill-dir>/scripts/make_icon.py --backend gpt-image --ai-style luminous-2.5d \
       --subject "origami fox holding a glowing terminal" --surface both --palette cyan \
       --compose-mode framed --raw-out docs/assets/icon-art.png --out docs/assets/icon \
       --lockup-stem docs/assets/hero --social-preview docs/assets/social-preview.svg

     # Google Gemini Nano Banana 3 (`gemini-nano-banana-3`) + SVG fusion
     python <skill-dir>/scripts/make_icon.py --backend nano-banana --ai-style ip-mascot \
       --subject "calm pixel crab with glowing visor" --surface both --palette cyan \
       --compose-mode badge-overlay --raw-out docs/assets/icon-art.png --out docs/assets/icon
     ```
   - **AI Coding Agent Co-Pilot mode (no API key needed — pair host `image-generator` / ChatGPT / Gemini + SVG fusion)**:
     1. Emit an art-directed 32px-legible brief: `python <skill-dir>/scripts/make_icon.py --emit-prompt --ai-style ip-mascot --subject "<concept>" --palette cyan`
     2. Generate the square PNG using your host agent's native image generator (or `s1dashu/ip-as-logo-skill`).
     3. Fuse the PNG into Camo-safe Light/Dark SVG icons (`framed` / `full-bleed` / `badge-overlay`), crisp vector-text Lockups, 32px comparison gallery & Social Preview:
        ```bash
        python <skill-dir>/scripts/make_icon.py --from-image docs/assets/icon-art.png --surface both \
          --compose-mode framed --palette cyan --label "<Project>" --out docs/assets/icon \
          --lockup-stem docs/assets/hero --gallery-html .tmp/icon-gallery.html
        ```
   - **Instant 100% offline vector icon (9 presets)**:
     ```bash
     python <skill-dir>/scripts/make_icon.py --preset readme --palette cyan --surface both --label "<Project>" \
       --out docs/assets/icon --gallery-html .tmp/icon-gallery.html --social-preview docs/assets/social-preview.svg
     ```
   - **Full custom UI icon pack matching repo CSS tokens**: delegate to upstream `sergiobanhos/generate-icons`.
4. **Badges (3-tier timeout-free policy & one-command migration):**
   - Migrate legacy static `img.shields.io/badge/...` links automatically:
     ```bash
     python <skill-dir>/scripts/make_badges.py --migrate README.md --out-dir docs/assets/badges --dry-run
     ```
   - Generate Tier-1 static badges (20 built-in icons via `--list-icons` or local `.svg`):
     ```bash
     python <skill-dir>/scripts/make_badges.py --manifest badges.json --out-dir docs/assets/badges --emit html
     ```
   - Tier-2 CI: GitHub-native workflow badge (`.../actions/workflows/<ci>.yml/badge.svg?branch=main`). Tier-3 live counters: `https://flat.badgen.net/...`.
5. **Self-hosted Contributors & Star History SVGs (optional):**
   ```bash
   python <skill-dir>/scripts/make_contributors.py --repo <owner>/<repo> --out docs/assets/contributors.svg
   python <skill-dir>/scripts/make_star_history.py --repo <owner>/<repo> --theme both --out docs/assets/star-history
   ```

**Completion criterion:** All referenced visual assets exist locally, are Camo-safe, and fit GIF/SVG size budgets.

## 4. Draft README (and bilingual twin when requested)

- Put the value proposition, visual proof, and fastest install path **above the fold**.
- Collapse dense CLI tables, secondary OS installs, or verbose configs into `<details><summary>...</summary>`.
- State explicit **security boundaries, rollback paths, and non-goals** for tools touching local systems, credentials, or networks.
- Keep reciprocal top-bar language links and aligned headings/code blocks across `README.md` and `README.zh-CN.md`.

**Completion criterion:** Draft is scannable, accurate against codebase evidence, and bilingually aligned if multilingual.

## 5. Run strict automated verification & sanitization gate

```bash
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict
# GitHub Actions PR annotations mode:
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --format github
# Check Archify spec freshness standalone:
python <skill-dir>/scripts/archify_bridge.py check-freshness <repo-root> --strict
# Optional online link probe (L3) before public release:
python <skill-dir>/scripts/lint_readme.py <repo-root> --strict --check-links
```

Fix every error and warning: missing local files or `#anchor` links, incomplete `<picture>` dark/light pairs, static `img.shields.io` regressions, oversized GIFs (`> 3 MB` warn / `> 10 MB` error) & total media budget (`> 25 MB`), stale Archify specs (`docs/archify/*.json` newer than exported SVGs), CSP-unsafe SVGs, unlabeled code fences, `> 8` hero badges, bilingual drift, and local path or secret prefix leaks.

**Completion criterion:** `lint_readme.py --strict` exits `0` with `0 error(s), 0 warning(s)`.

## 6. Deliver concisely

Report generated/updated files, the `lint_readme.py` verification result, and any assets not visually inspected in a browser. Do not push or create public GitHub repositories without explicit user confirmation.
