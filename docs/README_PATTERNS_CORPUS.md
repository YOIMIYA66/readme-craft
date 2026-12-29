# High-Conversion GitHub README Patterns Corpus (70-Repo Empirical Synthesis)

This reference synthesizes structural, visual, typography, and onboarding patterns across **70 high-star and breakout open-source GitHub repositories** organized into **5 empirical cohorts**. Every template, optional block, and lint rule in `readme-craft` traces back to patterns verified in this corpus rather than subjective guesswork.

---

## 1. The 5-Cohort 70-Repository Corpus

### Cohort 1: Classic All-Time & Visual Craft Flagships (18 Repos)

| # | Repository | Archetype | Hero & Visual Signature | Key Takeaway |
|---:|---|---|---|---|
| 1 | `n8n-io/n8n` | Workflow Automation | Branded wordmark + 1-line Docker/npx + workflow canvas screenshot | Lead with an unambiguous canvas screenshot before node internals |
| 2 | `langgenius/dify` | AI App Platform | Centered logo + multilingual bar + Docker Compose 3-command start | Above-the-fold i18n switcher + fast local compose drives global adoption |
| 3 | `open-webui/open-webui` | AI Web UI | Clean centered logo + sponsor/install rail + crisp UI screenshot | Keep `docker run` immediate; fold secondary deploy matrices |
| 4 | `lobehub/lobe-chat` | AI Workspace | Dual-theme `<picture>` banner + cloud deploy bar + feature cards | Pair one-click cloud deploy buttons with dark/light product cards |
| 5 | `browser-use/browser-use` | AI Agent SDK | Minimal header + `pip install` + 6-line Python snippet + agent GIF | Place a copy-paste working snippet right beside visual action proof |
| 6 | `anthropics/claude-code` | AI Coding CLI | Zero-logo editorial header + direct native/npm install + docs links | Enterprise developers trust austere clarity and explicit security docs |
| 7 | `astral-sh/uv` | High-Perf CLI | Zero-badge editorial header + above-the-fold benchmark chart | One honest, reproducible benchmark SVG beats 10 marketing bullets |
| 8 | `starship/starship` | Shell Prompt | Centered stylized logo + multilingual bar + framed prompt GIF | Show exact rendered terminal output immediately; fold OS package lists |
| 9 | `atuinsh/atuin` | Shell TUI | Brand lockup + install script + focused Ctrl-R TUI search GIF | Interactive TUIs convert on short keystroke-to-result recordings |
| 10 | `sxyazi/yazi` | Terminal File Mgr | Centered icon + anchor rail + high-contrast async preview demo | Visual responsiveness and multi-column comparison sell TUI utilities |
| 11 | `jesseduffield/lazygit` | Git TUI | Clean logo + Sponsor/Highlights split + focused per-action GIFs | Split complex keybindings into short task GIFs instead of one 60s clip |
| 12 | `charmbracelet/gum` | Demo-as-Code CLI | Playful header + per-subcommand `< 350 KB` micro-GIFs | Every CLI subcommand becomes self-explanatory via VHS micro-GIFs |
| 13 | `charmbracelet/vhs` | Terminal Recorder | Styled typography + `.tape` code paired directly with output GIF | Show declarative input right next to rendered output for reproducibility |
| 14 | `rullerzhou-afk/clawd-on-desk` | Desktop Pet / App | `1040×500` framed narrative Hero GIF + 3/4-col mini-GIF grids + SVG avatar wall | Framed studio stage (action + reaction card) + micro-GIF matrix delivers app polish |
| 15 | `tauri-apps/tauri` | Desktop Framework | Dual-theme `<picture>` logo + bundle/memory comparisons + sponsors | Quantified bundle/RAM proof wins cross-platform engineers |
| 16 | `excalidraw/excalidraw` | Collaborative App | Hand-drawn brand banner + live web app CTA + self-host quickstart | Match the README's visual voice (`sketch`/`pastel`) to the product |
| 17 | `zed-industries/zed` | High-Craft Editor | Ultra-clean typography, zero badge clutter, direct download/build | High-craft desktop tools stay understated with zero vanity counters |
| 18 | `shadcn-ui/ui` | Portal Launchpad | Minimalist dark/light `<picture>` hero + interactive docs pointer | Treat README as a focused launchpad when docs live on a dedicated portal |

### Cohort 2: Late-2026 Viral & AI Breakouts (12 Repos)

| # | Repository | Archetype | Breakout Pattern Observed |
|---:|---|---|---|
| 19 | `KettuAI/Kettu` | AI Platform | Dual-theme bento feature grid + instant self-hosted demo router |
| 20 | `KettuAI/freefall` | AI Utility | Ultra-fast 1-command install pill + concise KPI stat strip above the fold |
| 21 | `sculta` | Creative AI Tool | Visual before/after split media + direct desktop download table |
| 22 | `Arke` | Agent Infrastructure | Explicit supply-chain trust section + MCP one-click install bar |
| 23 | `FreeHand` | Canvas / Drawing AI | Interactive workflow GIF matrix + lightweight local SVG cover |
| 24 | `Game-Anything` | Generative Media | Model zoo checkpoint table + collapsible BibTeX & paper links |
| 25 | `alma` | Community AI App | Uniform `270×94` sponsor cards + dashed-border "Become a Sponsor" CTA card |
| 26 | `DeskDive` | Desktop AI Utility | macOS/Windows direct binary download matrix + folded release news |
| 27 | `21ar/open-ui` | UI Generation | `1.3 KB` crisp vector hero cover banner (`1200×300`) + instant preview |
| 28 | `modelcontextprotocol/servers` | MCP Ecosystem | Ecosystem family table + copyable MCP client config blocks |
| 29 | `cline/cline` | AI Coding Agent | Side-by-side IDE workflow visuals + explicit permission/safety boundaries |
| 30 | `continuedev/continue` | Open AI IDE Ext | Multi-path quickstart (VS Code / JetBrains / CLI) + honest comparison matrix |

### Cohort 3: Non-AI 2026 Breakouts & Systems / TUI / Self-Hosted Craft Leaders (16 Repos)

| # | Repository | Archetype | Craft Pattern Observed |
|---:|---|---|---|
| 31 | `photocraft` | Media / Imaging CLI | Crisp visual pipeline comparison + cross-platform Repology install matrix |
| 32 | `Argus` | Observability / Ops | Self-hosted demo router (Live Demo / Docker / Docs) + architecture diagram |
| 33 | `OpenLogi` | Supply / Logistics OSS | Clean bilingual parity + folded news timeline (`<details>`) |
| 34 | `tailremote` | Networking Utility | Zero-fluff quickstart + explicit network/credential trust boundary |
| 35 | `openship` | E-commerce Infra | One-click cloud deploy bar + modular ecosystem family table |
| 36 | `FineTune` | Audio / System App | Native macOS direct download table + minimal dual-theme hero |
| 37 | `netwatch` | Network TUI | Framed VHS terminal demo + `<kbd>` keybinding table |
| 38 | `tuicr` | Code Review TUI | Compact `cli-launchpad` layout + single-command `cargo`/`brew` install |
| 39 | `immich-app/immich` | Self-Hosted Photos | Self-hosted demo router + vibrant community/sponsor recognition |
| 40 | `ghostty-org/ghostty` | Terminal Emulator | Austere portal-style README pointing straight to docs & build guide |
| 41 | `sharkdp/bat` | Systems CLI | Side-by-side visual screenshot (`cat` vs `bat`) + collapsed OS package matrix |
| 42 | `usebruno/bruno` | Local-First API Client | Honest comparison matrix (Bruno vs Postman/Insomnia) + direct downloads |
| 43 | `glanceapp/glance` | Self-Hosted Dashboard | Full-width dual-theme UI preview + single YAML config snippet |
| 44 | `eza-community/eza` | Modern CLI | Compact feature highlights + Repology packaging status badge |
| 45 | `ajeetdsouza/zoxide` | Shell Utility | 3-line install + instant shell hook snippet + folded shell matrix |
| 46 | `ajeetdsouza/viddy` | Modern `watch` TUI | Focused keystroke demo GIF + crisp flag reference table |

### Cohort 4: Chinese Big-Tech & Open-Source Flagships (11 Repos)

| # | Repository | Organization | Bilingual & Structural Pattern Observed |
|---:|---|---|---|
| 47 | `Tencent/WeKnora` | Tencent | Localized EN/ZH dual-theme cover banners (`cover-en` / `cover-zh`) + folded news + WeChat QR cards |
| 48 | `PaddlePaddle/PaddleOCR` | Baidu | Folded news timeline + model zoo benchmark tables + citation block |
| 49 | `QwenLM/Qwen3` | Alibaba Qwen | Model Zoo checkpoint matrix + quantized inference quickstart + BibTeX |
| 50 | `deepseek-ai/DeepSeek-R1` | DeepSeek | Benchmark proof strip + clean Model Zoo download table + concise paper citation |
| 51 | `bytedance/deer-flow` | ByteDance | Multi-agent architecture diagram + multi-path quickstart + video/GIF demo |
| 52 | `web-infra-dev/rspack` | ByteDance Web Infra | Quantified bundler speed benchmark + ecosystem family table + sponsor grid |
| 53 | `ant-design/ant-design` | Ant Group | Clean centered brand mark + ecosystem links + sponsor/contributor recognition |
| 54 | `alibaba/higress` | Alibaba | Dual-theme gateway architecture SVG + community QR cards + folded changelog |
| 55 | `Tencent/ncnn` | Tencent | Ultra-focused build matrix + platform benchmark table + zero fluff |
| 56 | `mindspore-ai/mindspore` | Huawei | Bilingual parity + ecosystem family table + clear contribution/license split |
| 57 | `baidu/amis` | Baidu | Low-code live demo router + JSON-to-UI before/after preview |

### Cohort 5: Global Big-Tech & Elite DevTools Brands (13 Repos)

| # | Repository | Organization | Brand & Structural Pattern Observed |
|---:|---|---|---|
| 58 | `facebook/react` | Meta | Ultra-lean `portal-minimal` README (~60 lines) delegating docs to `react.dev` |
| 59 | `vercel/next.js` | Vercel | Frameless monochrome brand mark + 3-link portal jump bar + zero badge clutter |
| 60 | `vercel/ai` | Vercel | Crisp monochrome header + 10-line streaming code snippet + template links |
| 61 | `openai/codex` | OpenAI | Zero-logo H1 + direct `npm`/`brew` install + explicit sandbox/approval docs |
| 62 | `google-gemini/gemini-cli` | Google | Frameless vector mark + instant `npx` quickstart + auth/security guide |
| 63 | `microsoft/playwright` | Microsoft | Clean lockup + cross-browser capability matrix + copyable test snippet |
| 64 | `microsoft/markitdown` | Microsoft | Minimalist CLI/Python dual quickstart + optional dependency extras table |
| 65 | `supabase/supabase` | Supabase | Two-tone geometric brand mark + self-hosting quickstart + ecosystem links |
| 66 | `astral-sh/ruff` | Astral | Zero-badge editorial header + quantified linter benchmark SVG + editor plugins |
| 67 | `biomejs/biome` | Biome | Transparent `4:1` horizontal lockup + benchmark proof + sponsor grid |
| 68 | `charmbracelet/bubbletea` | Charm | Expressive vector header + ecosystem family table + real-world TUI showcase |
| 69 | `raycast/extensions` | Raycast | Squircle app-icon tile (appropriate for OS launcher store) + contributor guide |
| 70 | `stripe/stripe-cli` | Stripe | Zero-logo editorial H1 + Homebrew/Scoop/Docker install + webhook quickstart |

---

## 2. Eight High-Conversion Patterns Distilled (70-Repo Consensus)

1. **Frameless Brand Mark or Zero-Logo H1** *(Cohorts 4 & 5)*: Use a transparent frameless vector mark (`brand-mark-{light,dark}.svg`), a `4:1` lockup (`Biome`), or a zero-logo H1 (`claude-code`, `codex`, `uv`, `stripe-cli`)—never a dark squircle box pasted onto a white README. See [BRAND_AND_LOGO_GUIDE.md](BRAND_AND_LOGO_GUIDE.md).
2. **Portal-Minimal Launchpad for Mature Docs** *(Cohort 5: `react`, `next.js`, `shadcn-ui`, `ghostty`)*: When a dedicated documentation site exists, keep the README under ~80 lines with a crisp hero, 3–4 portal links, quickstart, and contribution pointers.
3. **Localized Dual-Theme Cover Banner (`< 10 KB`)** *(Cohorts 2 & 4: `21ar/open-ui`, `Tencent/WeKnora`)*: Generate lightweight vector covers (`readme-craft banner --mode cover --lang en|zh`) instead of hotlinking serverless `capsule-render` URLs that time out on GitHub Camo.
4. **Studio Narrative Stage & Per-Feature Micro-GIF Matrix** *(Cohorts 1 & 2: `clawd-on-desk`, `gum`, `vhs`, `lazygit`)*: Pair one `1040×500` framed hero demo with `< 450 KB` micro-GIFs or animated WebP clips.
5. **Above-the-Fold Quantified Benchmarks & KPI Strips** *(Cohorts 1, 2, 4, 5: `uv`, `ruff`, `rspack`, `DeepSeek-R1`, `freefall`)*: Prove speed, memory, or accuracy with measured numbers and disclosed methodology.
6. **Folded News Timelines & `<details>` Install Matrices** *(Cohorts 1, 3, 4: `PaddleOCR`, `WeKnora`, `starship`, `bat`)*: Keep the latest 3 releases visible and fold older changelog items and secondary OS package managers into `<details>`.
7. **Supply-Chain Trust & Pinned Attestations** *(Cohorts 2, 3, 5: `Arke`, `tailremote`, `claude-code`, `codex`)*: Document checksums, SBOMs, permissions, and pinned `gh attestation verify --repo ... --signer-workflow ...` commands.
8. **Marker-Driven Auto-Sync (`sync-readme.yml`)** *(All Cohorts)*: Keep TOC, badge rows, install snippets, contributors walls, and Star History charts synchronized via `<!-- readme-craft:<section>:start/end -->` markers and PR-safe weekly GitHub Actions.

---

## 3. Mapping Corpus Patterns to `readme-craft`'s 7 Templates & Drop-In Blocks

### 3.1 The 7 Templates & Paired Archify Presets

| Template (`templates/<name>/`) | Paired Archify Preset | Best Corpus Peers | Signature Elements |
|---|---|---|---|
| **`flagship-visual`** | `signal-flow` | `tauri`, `n8n`, `dify`, `WeKnora`, `higress` | Frameless mark or cover banner, 4–6 self-hosted badges, hero demo, Archify `<picture>` diagram, honest comparison, safety-first AI prompt, `<details>` reference |
| **`ai-product-showcase`** | `classic` | `browser-use`, `open-webui`, `lobe-chat`, `Kettu`, `deer-flow`, `Qwen3` | Clean CTA hero, Studio Narrative Stage, benchmark/KPI strip, dual-theme bento cards, 3-path quickstart, micro-GIF matrix, Model Zoo / BibTeX |
| **`cli-launchpad`** | `blueprint` | `uv`, `ruff`, `starship`, `atuin`, `bat`, `tuicr`, `netwatch` | Lean 0–4 badge header, jump bar, VHS/Studio terminal demo, `waterfall` benchmark proof, OS one-liners + `<details>` Repology/package matrix |
| **`expressive-emoji`** | `sketch` | `clawd-on-desk`, `lazygit`, `excalidraw`, `bubbletea`, `alma` | Emoji section anchors, multi-GIF showcase `<table>`, direct binary download table, uniform sponsor cards, self-hosted contributors wall |
| **`minimal-craft`** | `editorial` | `claude-code`, `codex`, `stripe-cli`, `markitdown`, `zed` | Left-aligned zero-logo H1, 0–3 badges, 1 crisp code/benchmark proof, OS-grouped 1-line installs, 30s working example (~80–120 lines) |
| **`portal-minimal`** | `editorial` | `react`, `next.js`, `shadcn-ui`, `ghostty`, `biome` | Ultra-clean ~60–90 line launchpad pointing to live docs/playground, frameless mark or `4:1` lockup, minimal quickstart, community/contributing links |
| **`guide-runbook`** | `playbook` | Config kits, ops playbooks, `modelcontextprotocol/servers` | Decision table, `> [!IMPORTANT]` safety boundary, Archify decision flowchart, numbered runbook steps, error-code FAQ |

### 3.2 Drop-In Blocks Index (`templates/blocks/` — 25 Markdown Blocks + 3 Workflows + 2 Starter Helpers)

| Category | Block Files in `templates/blocks/` | Corpus Inspiration |
|---|---|---|
| **Hero, Metrics & Proof** | `kpi-stat-strip.md`, `benchmark-proof.md`, `bento-grid-dual-theme.md`, `honest-comparison-matrix.md`, `story-walkthrough.md`, `gif-matrix-grid.md`, `gif-showcase-grid.md` | `freefall`, `uv`, `Kettu`, `bruno`, `clawd-on-desk`, `gum` |
| **Install & Deployment** | `multi-path-quickstart.md`, `cross-platform-install-repology.md`, `direct-download-table.md`, `cloud-deploy-bar.md`, `selfhosted-demo-router.md`, `mcp-install-bar.md` | `dify`, `photocraft`, `DeskDive`, `lobe-chat`, `immich`, `Arke` |
| **AI, Research & Ecosystem** | `ai-install-prompts.md`, `ai-model-zoo-citation.md`, `citation-bibtex.md`, `llms-txt.md`, `ecosystem-family-table.md`, `folded-news-timeline.md` | `Qwen3`, `DeepSeek-R1`, `PaddleOCR`, `WeKnora`, `rspack` |
| **Trust, Community & Automation** | `supply-chain-trust.md`, `trust-and-license-split.md`, `sponsor-grid.md`, `contributors-maintainers.md`, `star-history.md`, `community-qr-cards.md`, `sync-readme.yml`, `update-contributors.yml`, `update-star-history.yml` | `Arke`, `alma`, `clawd-on-desk`, `WeKnora`, `biome` |
| **Starter Configs** | `badges.example.json`, `demo.tape` | `vhs`, `make_badges.py` |

### Quick Pairing Workflow

```bash
# 1. Inspect ground-truth repo metadata and local toolchain readiness
readme-craft scan . --json
readme-craft doctor

# 2. Scaffold with the matched template (dry-run or --interactive)
readme-craft init --target . --template portal-minimal --bilingual --dry-run

# 3. Export the paired Archify preset and verify everything in strict mode
readme-craft archify architecture .archify/system.json docs/assets/architecture --template portal-minimal --theme both
readme-craft lint . --strict
```
