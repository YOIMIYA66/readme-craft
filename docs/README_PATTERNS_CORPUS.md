# High-Conversion GitHub README Patterns Corpus (18-Repo Synthesis)

This reference synthesizes structural, visual, and onboarding patterns observed across **18 high-star open-source GitHub repositories** spanning six software categories. Instead of guessing layout or badge choices from aesthetics alone, `readme-craft` translates these proven conventions into repeatable templates, optional blocks, and lint rules.

---

## 1. Surveyed 18-Repository Corpus

| # | Repository | Category | Hero Pattern | Motion / Media Strategy | Key Takeaway |
|---:|---|---|---|---|---|
| 1 | **`n8n-io/n8n`** *(215k★)* | AI Platforms & Workflow Suites | Branded wordmark + concise value prop + 1-line Docker/npx launch | Static product UI screenshots + dual-theme product banners | Lead with an unambiguous workflow canvas screenshot before explaining node internals |
| 2 | **`langgenius/dify`** *(164k★)* | AI Platforms & Workflow Suites | Centered logo, multilingual language bar (`English · 简体中文 · 日本語 · ...`), lean CTA row | High-res visual UI showcase + architecture overview | Global adoption relies on visible above-the-fold i18n switcher + Docker Compose 3-command start |
| 3 | **`open-webui/open-webui`** *(162k★)* | AI Platforms & Workflow Suites | Clean centered logo, concise tagline, sponsor/install jump bar | Crisp web UI screenshot + quick Docker run block | Hide secondary deployment matrices behind clear sub-sections while keeping `docker run` immediate |
| 4 | **`lobehub/lobe-chat`** *(87k★)* | AI Platforms & Workflow Suites | Editorial dual-theme banner + feature-matrix badges + deploy buttons | Dual-theme `<picture>` UI cards + feature demo visuals | Pair one-click cloud deploy buttons with rich dark/light `<picture>` product cards |
| 5 | **`browser-use/browser-use`** *(125k★)* | AI Agents & Infrastructure | Minimal header + instant `pip install` + copy-paste Python agent snippet | Compact multi-step agent action GIF / video demo | Put the **6-line working code snippet** above the fold right next to a visual browser-action proof |
| 6 | **`anthropics/claude-code`** | AI Agents & Infrastructure | Zero-bloat editorial header + direct `npm` / native install command | Terminal demo / concise capability bullets + security/docs links | Enterprise/AI-native users trust austere clarity, explicit permissions, and direct CLI quickstarts |
| 7 | **`astral-sh/uv`** *(94k★)* | High-Performance CLIs & Shells | Zero-badge / ultra-lean editorial header + anchor jump links | **Quantified benchmark chart** (10–100x speedup comparison) above the fold | A single honest, reproducible benchmark SVG converts systems engineers faster than 10 feature bullets |
| 8 | **`starship/starship`** *(61k★)* | High-Performance CLIs & Shells | Centered stylized logo + multilingual bar + minimal status row | Crisp framed terminal prompt GIF showing real shell speed/context | Show the exact rendered prompt output immediately; collapse per-OS package managers cleanly |
| 9 | **`atuinsh/atuin`** *(33k★)* | High-Performance CLIs & Shells | Brand lockup + concise tagline + install script / package bar | Focused TUI search GIF demonstrating interactive Ctrl-R workflow | Interactive TUIs need a short, readable terminal GIF showing keystrokes -> instant fuzzy match |
| 10 | **`sxyazi/yazi`** | High-Performance CLIs & Shells | Centered icon + anchor bar + async I/O pitch | High-contrast TUI demo + multi-column feature comparison | Terminal file managers sell on visual responsiveness and zero-jank preview rendering |
| 11 | **`jesseduffield/lazygit`** | High-Performance CLIs & Shells | Clean logo + sponsor/install links + Sponsor/Highlights split | Annotated TUI workflow GIFs (rebase, stage hunk, bisect) | Split complex keybinding power into short, focused feature GIFs rather than one 60s monolith |
| 12 | **`charmbracelet/gum`** *(25k★)* | Terminal Showcase & Demo-as-Code | Playful expressive mascot/header + subcommand index | **Per-subcommand micro-GIFs** (`choose`, `filter`, `spin`, `confirm`) | Every CLI flag/subcommand becomes self-explanatory with a `< 350 KB` Demo-as-Code micro-GIF |
| 13 | **`charmbracelet/vhs`** *(22k★)* | Terminal Showcase & Demo-as-Code | Styled typography + `.tape` syntax preview | **Self-hosting demo**: `.tape` code paired directly with its generated GIF | Show the declarative input right beside the rendered media output for instant reproducibility |
| 14 | **`rullerzhou-afk/clawd-on-desk`** | Desktop / Visual Apps | Custom studio lockup + lean top bar + showcase matrix | **`1040×500` framed narrative Hero GIF (`1.6 MB`)** + 3-col / 4-col mini-GIF grids + circular SVG avatar wall | Studio-framed narrative stages with floating reaction cards + compact micro-GIF grids deliver app polish |
| 15 | **`tauri-apps/tauri`** | Desktop / Visual Apps | Centered dual-theme `<picture>` logo + anchor jump bar + sponsor bar | Architecture / bundle-size comparisons + clean ecosystem links | Dual-theme `<picture>` headers and crisp bundle/memory proof win cross-platform app developers |
| 16 | **`excalidraw/excalidraw`** | Desktop / Visual Apps | Hand-drawn brand banner + live web app CTA (`excalidraw.com`) | Clean product canvas visual + self-host / embed quickstart | Match the README's visual voice (`sketch`/`pastel` feel) to the product's actual aesthetic |
| 17 | **`zed-industries/zed`** | Minimalist Launchpads | Ultra-clean typography, zero badge clutter, direct download/build paths | Focused product visual + contributor/community links | High-craft desktop tools stay understated: crisp copy, zero vanity counters, fast links to docs |
| 18 | **`shadcn-ui/ui`** | Minimalist Launchpads | Minimalist dark/light `<picture>` hero + Documentation/CLI entry | Clean UI component preview + `npx` initialization command | Treat the README as a focused launchpad pointing to interactive docs rather than duplicating them |

---

## 2. Six High-Conversion Patterns Distilled

### Pattern 1: Zero-Badge Editorial Hero + Anchor Jump Bar

- **Seen in:** `astral-sh/uv`, `anthropics/claude-code`, `zed-industries/zed`, `shadcn-ui/ui`
- **Why it converts:** Eliminates vertical badge clutter and external `img.shields.io` Camo latency. Visitors reach the value proposition, primary visual, and install block in the first 300 pixels.
- **How to apply in `readme-craft`:**
  - Keep top hero badges between **0 and 6** (`<= 8` enforced by `lint_readme.py`).
  - Use a single centered or left-aligned navigation rail: `[Quickstart](#quickstart) · [Architecture](#architecture) · [Docs](docs/) · [中文](README.zh-CN.md)`.
  - Pair with `minimal-craft` or `cli-launchpad` templates.

### Pattern 2: Studio-Framed Narrative Hero GIF + Mini-GIF Matrix

- **Seen in:** `rullerzhou-afk/clawd-on-desk`, `atuinsh/atuin`, `jesseduffield/lazygit`
- **Why it converts:** Unframed terminal captures look ragged on light themes and fail to explain *why* an action matters. A `1040×500` framed studio stage pairs **action** (command/UI) with **reaction** (floating metric/status card), while a 3- or 4-column `<table>` grid showcases secondary themes or modes side by side.
- **How to apply in `readme-craft`:**
  - Generate the Hero narrative as a ~18 KB Camo-safe SVG (`scripts/make_gif.py --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo.svg`) or framed VHS GIF (`templates/demos/vhs-studio-hero.tape`).
  - Use `templates/blocks/gif-showcase-grid.md` with `micro` profile clips (`<= 350 KB` each).

### Pattern 3: Above-the-Fold Quantified Benchmark Proof

- **Seen in:** `astral-sh/uv`, `tauri-apps/tauri`, `sxyazi/yazi`
- **Why it converts:** Claims like *"blazingly fast"* or *"lightweight"* are discounted immediately unless backed by measured numbers (`cold cache: 0.4s vs 12.8s`, `bundle size: 2.8 MB vs 95 MB`) with hardware/methodology disclosed.
- **How to apply in `readme-craft`:**
  - Render benchmark comparisons as **dual-theme static SVGs** (or Archify `waterfall`/`timeline` charts) via `<picture>` so numbers stay razor-sharp on Retina displays and legible in Dark Mode.
  - Always include dataset size, command, and environment notes in a `<sub>` caption or `<details>` block.

### Pattern 4: Multi-Path Quickstart + `<details>` Install Matrix

- **Seen in:** `starship/starship`, `langgenius/dify`, `open-webui/open-webui`, `n8n-io/n8n`
- **Why it converts:** Showing 12 OS package managers inline pushes the actual usage example off-screen. High-conversion READMEs show **1 primary path** (`uv tool install`, `npx`, `brew`, or `docker compose up`) inline, and collapse Homebrew/Scoop/Winget/Nix/Cargo/source builds inside `<details><summary>Other installation methods</summary>`.
- **How to apply in `readme-craft`:**
  - Keep Quickstart to **3–5 copy-pasteable lines** with expected output.
  - Collapse OS-specific package managers, environment variables, and full CLI flag tables inside `<details>` blocks.

### Pattern 5: Demo-as-Code Micro-GIFs (`vhs` `.tape` per Feature)

- **Seen in:** `charmbracelet/gum`, `charmbracelet/vhs`, `jesseduffield/lazygit`
- **Why it converts:** Declarative `.tape` scripts keep terminal demos synchronized with CLI releases in CI and prevent multi-minute rambling recordings.
- **How to apply in `readme-craft`:**
  - Start from `templates/demos/vhs-micro-feature.tape` or `templates/demos/vhs-before-after.tape`.
  - Pass recordings through `python scripts/make_gif.py --input ... --profile micro` so every grid tile stays `<= 350–450 KB`.

### Pattern 6: Dual-Theme `<picture>` Product Cards & Diagrams

- **Seen in:** `lobehub/lobe-chat`, `tauri-apps/tauri`, `shadcn-ui/ui`
- **Why it converts:** Hardcoded white-background screenshots look blinding in GitHub Dark (`#0d1117`), while dark-only transparent SVGs become invisible on GitHub Light (`#ffffff`).
- **How to apply in `readme-craft`:**
  - Export every diagram and hero banner with `--theme both` (`-light.svg` + `-dark.svg`) via `scripts/archify_bridge.py` or `scripts/make_icon.py --surface both`.
  - Wrap pairs in `<picture>` with `<source media="(prefers-color-scheme: dark)">` and a `-light` fallback `<img>` (verified automatically by `lint_readme.py`).

---

## 3. Anti-Patterns Observed & Avoided

| Anti-Pattern | Failure Mode in Real Repositories | How `readme-craft` Prevents It |
|---|---|---|
| **Badge Walls (`> 8` Hero Badges)** | Clutters the first 200 px, wraps awkwardly on mobile, buries the value proposition, and makes every repo look like a generic template | `lint_readme.py` enforces `badge/hero-too-many` warning/error whenever `> 8` badges appear in the top 40 lines |
| **Static `img.shields.io` URLs** | Proxied through `camo.githubusercontent.com`; cold starts and rate limits turn static `MIT` / `Python 3.10+` badges into broken-image icons | `make_badges.py --migrate` converts static shields to zero-latency local `flat-square` SVGs; `lint_readme.py` flags regressions (`badge/static-shields`) |
| **Unframed Blurry `> 10 MB` GIFs** | Desktop screen recordings with jittering backgrounds stall page loads, exceed GitHub's 10 MB limit, and bloat `git clone` permanently | `make_gif.py` provides programmatic `1040×500` SVG stages (`~18 KB`), two-pass `stats_mode=diff` FFmpeg compression, and `lint_readme.py` enforces size caps |
| **Endless Uncollapsed OS Install Walls** | Forces readers to scroll past 60 lines of Scoop/AUR/APK/building-from-source instructions before seeing what the tool actually does | Templates put 1 primary install + 30s quickstart first and fold secondary OS matrices into `<details>` blocks |
| **Diagrams That Rot Away from Source Code** | Hand-drawn diagrams diverge from real module names, queues, and CLI flags within two releases, misleading contributors and agents | `archify_bridge.py --repo-root .` grounds Archify specs against real code boundaries; `lint_readme.py` audits SVG CSP safety and local references |

---

## 4. Template Selector Matrix

`readme-craft` maps repository archetypes to **6 purpose-built templates** and pairs each with an **Archify visual preset** so typography, diagram geometry, and motion stay stylistically coherent:

| Repo Archetype | Example Corpus Peers | `readme-craft` Template | Paired Archify Preset | Signature Structural Elements |
|---|---|---|---|---|
| **Flagship OSS Framework, SDK, or Multi-Module Tool** | `tauri`, `n8n`, `dify` | **`flagship-visual`** | `signal-flow` *(or `classic`)* | Centered dual-theme icon, 4–6 local badges, hero visual, Archify `<picture>` architecture diagram, comparison table, safety-first AI prompt, `<details>` reference |
| **AI Agent, LLM App, MCP Server, or Workflow Studio** | `browser-use`, `open-webui`, `lobe-chat` | **`ai-product-showcase`** | `classic` *(or `signal-flow` / `blueprint`)* | Studio-framed narrative hero (`1040×500`), agent tool-loop animated SVG, copy-paste 6-line SDK quickstart, security/permission boundary, `llms.txt` |
| **High-Performance CLI, Shell Tool, or TUI** | `uv`, `starship`, `atuin`, `gum`, `vhs` | **`cli-launchpad`** | `blueprint` *(or `editorial`)* | Ultra-lean 0–4 badge header, jump bar, VHS/studio terminal demo, above-the-fold benchmark proof, `<details>` OS package matrix |
| **Community App, Desktop Tool, Plugin, or Visual Gallery** | `clawd-on-desk`, `lazygit`, `excalidraw` | **`expressive-emoji`** | `sketch` *(or `pastel`)* | Friendly emoji section anchors, 3-col / 4-col micro-GIF showcase `<table>`, one-click binary install, self-hosted contributors SVG wall |
| **Core Library, UNIX Micro-CLI, or Austere Infra Crate** | `claude-code`, `zed`, `shadcn-ui` | **`minimal-craft`** | `editorial` | Left-aligned title, 0–3 badges, 1 crisp code/benchmark proof, OS-grouped 1-line installs, 30s working example (`~80–120` lines total) |
| **Tutorial, Runbook, Starter Kit, or Troubleshooting Pack** | Config kits, ops playbooks | **`guide-runbook`** | `playbook` | Option decision table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, numbered runbook steps, error-code FAQ |

### Quick Selection & Pairing Commands

```bash
# 1. Scaffold a README using the matched template (dry-run preview first)
python scripts/init_readme.py --target . --template ai-product-showcase --bilingual --dry-run

# 2. Export the matching Archify diagram preset (auto-mapped via --template or explicit --preset)
python scripts/archify_bridge.py dataflow docs/archify/agent-loop.json docs/assets/agent-loop \
  --template ai-product-showcase \
  --theme both \
  --animate-flow \
  --repo-root .

# 3. Verify links, <picture> pairs, badge hygiene, Archify spec freshness, and media budgets
python scripts/lint_readme.py . --strict
```
