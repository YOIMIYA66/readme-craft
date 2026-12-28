# The 6-Step High-Conversion README Engineering Workflow

A repository's `README.md` is its landing page, onboarding runbook, and trust contract rolled into one document. High-conversion open-source READMEs are engineered—not improvised—around how developers and AI agents scan repositories in under 30 seconds.

This playbook defines the anatomy of high-star GitHub READMEs, how to pick the right template, and the 6-step end-to-end engineering workflow used by `readme-craft`.

---

## 1. Anatomy of High-Star GitHub READMEs

Across top-performing developer tools, SDKs, CLIs, and agent frameworks, seven structural invariants consistently separate high-conversion READMEs from walls of prose:

1. **The 30-Second Above-the-Fold Rule**: Within the first viewport (no scrolling), a visitor must see:
   - Project name + custom vector mark (or dual-theme `<picture>` hero lockup)
   - A 1-sentence value proposition stating **what it does**, **who it is for**, and **why it exists**
   - A compact row of 4–6 clean, `height="20"` `flat-square` badges (using the [3-Tier Badge Strategy](./BADGE_STRATEGY.md) so nothing times out)
   - Language switcher (`English | 简体中文`) and jump links (`Quickstart · Architecture · Docs`)
2. **Visual Proof Before Prose**: Show, don't just tell. Place a dual-theme architecture diagram, a lightweight animated flow SVG, or a crisp 10–15 second terminal recording immediately below the hero so readers grasp the mental model before reading installation flags.
3. **Copy-Paste Quickstart (Zero-Friction First Run)**: Provide a self-contained 3–5 line install + verify command block with expected output. Every prerequisite, runtime version, and environment variable must be explicit.
4. **Architecture Clarity**: Summarize system boundaries, data flow, or module responsibilities in a clean diagram paired with a concise component table rather than multi-paragraph narrative explanations.
5. **Progressive Disclosure via `<details>`**: Keep the main scroll path scannable. Collapse long configuration matrices, troubleshooting tables, changelog archives, or advanced flags inside `<details><summary>...</summary></details>` blocks so power users can expand them without bloating first-time onboarding.
6. **Security, Non-Goals & Trust Layer**: Explicitly state what the project **does not** do (non-goals), what permissions/network calls it requires, how secrets or untrusted inputs are handled, and what verification checks pass—building immediate engineering credibility.
7. **Agent-Native Onboarding**: Modern repositories are read by both humans and coding agents. Expose a clean machine-readable entry point (such as `llms.txt`, an explicit `AGENTS.md` or Skill pointer, or a copyable "Paste into your AI assistant" setup prompt) and keep commands deterministic and non-interactive where possible.

---

## 2. Choosing a Template

`readme-craft` ships six purpose-built templates under `templates/` (see [docs/README_PATTERNS_CORPUS.md](README_PATTERNS_CORPUS.md) for the 18-repo selection matrix). Pick one before drafting so section order, visual density, and badge count stay coherent:

| Template | Best For | Visual Density | Key Sections | Avoid When |
|---|---|---|---|---|
| **`flagship-visual`** | Flagship products, agent platforms, frameworks, developer tools seeking broad adoption | **High** — Hero lockup, dual-theme Archify SVG, GIF/MP4 demo, feature grid, contributors wall | Hero (`<picture>`), Value Prop, Visual Demo, Quickstart, Architecture, Feature Comparison, Roadmap/Contributors, License | Single-file utilities or tiny internal libraries where heavy graphics feel disproportionate |
| **`ai-product-showcase`** | AI platforms, agents, workflow builders, desktop/web visual apps | **High** — Clean CTA hero, Studio Narrative Stage, benchmark strip, scenario dual-theme cards, 3-path quickstart, micro-GIF matrix, BibTeX | Hero + Stage, Benchmarks, What You Can Build, Multi-Path Quickstart, States Grid, Architecture, Citation | Minimal single-command CLIs |
| **`cli-launchpad`** | Performance CLIs, shells, TUIs, Rust/Go developer tools | **Medium-High** — Dual-theme logo, Hero VHS/video, `waterfall` benchmark, OS one-liners + `<details>` install matrix, `<kbd>` micro-GIFs | Hero + VHS, Highlights, Benchmarks, OS Installation, Interactive Commands, Workflow, License | GUI-heavy SaaS web apps |
| **`expressive-emoji`** | Community-first CLIs, productivity apps, creative tools, fast-moving open-source projects | **Medium-High** — Scannable emoji section markers, clean badge bar, quick visual proof, `<details>` FAQ | Centered Header, Emoji-Anchored Highlights, 60s Install, Usage Recipes, FAQ (`<details>`), Community | Strict enterprise/compliance SDKs or academic specs requiring austere typography |
| **`minimal-craft`** | Core libraries, zero-dependency packages, UNIX-style CLIs, Rust/Go/Python crates | **Low** — Pure typography, 3–4 static badges, concise code block, API surface table | Title & One-Liner, Install, Minimal Usage Example, API / CLI Reference, Benchmarks/Constraints, License | Complex multi-service systems that genuinely need an architecture diagram to understand |
| **`guide-runbook`** | Awesome lists, engineering playbooks, starter kits, internal/external workflows, Skill packs | **Medium** — Decision matrices, numbered runbook steps, index tables, collapsible recipes | Overview & Audience, Decision Table, Step-by-Step Playbook, Directory Map, Verification Checklist, Contributing | Single-purpose library APIs where users just want `install` + `import` |

---

## 3. The 6-Step Engineering Workflow

### Step 1: Inventory & Scope Audit

Before writing a single line of Markdown, extract **verified ground truth** directly from the codebase:

- **Runtime & Packaging**: Check `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, or `Dockerfile` for exact supported versions, dependencies, and install commands.
- **CLI & API Surface**: Run `--help` on entry points or inspect public exports to verify real subcommands, flags, defaults, and exit codes.
- **Test & CI Truth**: Inspect `.github/workflows/*.yml` and run the test suite locally to confirm which checks actually run and pass.
- **Hard Rule — Zero Fabricated Metrics**: Never invent latency numbers, star counts, benchmark speedups, or "zero-dependency" claims without checking imports and tests. If benchmarks have not been run, omit benchmark claims or cite only measured results with hardware/methodology context.

### Step 2: Template & Optional Blocks Selection

Select one base template (`flagship-visual`, `ai-product-showcase`, `cli-launchpad`, `expressive-emoji`, `minimal-craft`, or `guide-runbook`) and decide explicitly which optional blocks under `templates/blocks/` earn their vertical space:

| Optional Block | Include When | Skip / Gate |
|---|---|---|
| **3-Tier Badge Bar** | Always (4–6 badges max on one row) | Drop vanity counters, duplicate OS badges, and unverified status indicators |
| **Archify Architecture / Flow SVG** | System has >= 3 interacting modules, stages, or protocols | Skip for single-function libraries |
| **Terminal GIF / Native MP4** | Interactive CLI, TUI, or UI workflow benefits from motion | Skip if a static code block or lightweight `--animate-flow` SVG suffices |
| **Copyable AI Setup Prompt** | Users frequently bootstrap or integrate the tool via coding agents | Collapse inside `<details>` if secondary to CLI quickstart |
| **`llms.txt` / Agent Entry** | Docs span multiple files (`docs/`, `skills/`, API references) | Skip for single-README micro-packages |
| **Star History Chart** | Repository has **>= 50 GitHub stars** (meaningful growth curve) | **Do not include** below 50 stars; empty flat lines hurt social proof |
| **Maintainers / Contributors SVG** | >= 2 maintainers or active external contributors | Use self-hosted SVG walls (`scripts/make_contributors.py`), never external `contrib.rocks` scripts |

### Step 3: Asset Generation

Generate all visual assets in dependency order and verify each output before embedding it in Markdown (see [SVG_PLAYBOOK.md](./SVG_PLAYBOOK.md) and [BADGE_STRATEGY.md](./BADGE_STRATEGY.md) for full details):

1. **Project Icon & Hero Lockup** (`scripts/make_icon.py`):
   Generate a crisp `128x128` pure-vector Squircle icon and optional `*-light.svg` + `*-dark.svg` horizontal Hero lockups.
2. **Timeout-Free Static Badges** (`scripts/make_badges.py`):
   Generate Tier-1 `flat-square` (`height="20"`) SVGs from a JSON manifest into `docs/assets/badges/` and pair them only with native GitHub workflow badges (Tier 2) and fast `flat.badgen.net` live counters (Tier 3).
3. **Archify Dual-Theme Diagrams** (`scripts/archify_bridge.py` / `archify`):
   Export Camo-safe dual-theme (`-light.svg` + `-dark.svg`) static or `--animate-flow` SVGs (typically tens of KB rather than multi-MB GIFs).
4. **Demo Media (Optional)**:
   Record terminal sessions with VHS (`<= 3–5 MB`, 12–15 fps, 10–15 s) or upload native MP4 drag-and-drop video directly in GitHub PRs/README editor for rich UI walkthroughs.
5. **Maintainers & Contributors SVG Walls** (`scripts/make_contributors.py`):
   Build self-hosted circular-clipped base64 avatar SVGs (`maintainers.svg` and/or `contributors.svg`) with bot filtering and incremental avatar caching.

### Step 4: Drafting & Bilingual Parity

Draft the primary `README.md` (and `README.zh-CN.md` when maintaining bilingual docs) with strict structural parity:

- **Top-to-Bottom Alignment**: Keep section order, heading hierarchy, badges, diagrams, and quickstart commands synchronized between `README.md` and `README.zh-CN.md`.
- **Natural Idiomatic Prose**: Translate meaning and technical precision rather than word-for-word literalism; keep CLI commands, flags, symbol names, and file paths identical across both files.
- **No Duplicated Heavy Assets**: Both `README.md` and `README.zh-CN.md` must reference the same shared assets in `docs/assets/` (avoid duplicating SVGs or GIFs per locale).
- **Relative Links**: Use repo-relative links (e.g., `docs/WORKFLOW.md`, `LICENSE`) that work cleanly on GitHub branch views and forks.

### Step 5: Automated Quality Gate

Run the repository quality linter in strict mode before considering the README ready:

```bash
python scripts/lint_readme.py --strict
```

The automated gate enforces:
- **Zero Broken References**: Every local image `src`, `<source srcset>`, and Markdown link resolves to an existing file in the repo.
- **Dual-Theme `<picture>` Pairing**: Every `-light.svg` / `-dark.svg` reference has its matching counterpart and fallback `<img>` inside a valid `<picture>` element.
- **Static `img.shields.io` Regression Guard**: Flags any `img.shields.io` URL used for static metadata (or un-allowlisted live badges) so timeout regressions cannot slip back in.
- **Media Size Budgets**: Enforces hard size ceilings on committed SVGs and GIFs (catching multi-MB accidental commits or bloated unresized avatars).
- **GitHub Camo & CSP Safety**: Scans committed SVGs for forbidden patterns: external `<image href="https://...">`, `<script>` tags, inline `on*` event handlers, and external `@import` CSS rules.
- **Pre-Publish Sanitization**: Rejects local machine user paths and leaked credential/API token prefixes across READMEs and referenced SVGs.

### Step 6: Visual Spot-Check & Release

Automated linting catches structural and CSP bugs, but layout balance still benefits from a final human/visual check:

1. **Dual-Theme Inspection**: Preview the rendered Markdown on GitHub (or in a dual-theme viewer) under **both GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`)** to confirm contrast, badge alignment, and transparent SVG margins.
2. **Mobile & Narrow Viewport Check**: Verify centered hero tables/headers, `<picture>` fallbacks, and code blocks do not clip awkwardly on narrow screens.
3. **Final Sanitization Audit**: Confirm `git diff` contains zero local machine paths, private identifiers, or stale placeholder text before committing and tagging a release.
