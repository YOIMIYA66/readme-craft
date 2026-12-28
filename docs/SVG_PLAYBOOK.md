# GitHub README SVG & Visual Media Engineering Playbook

GitHub renders repository READMEs inside a strict security sandbox. An SVG that looks flawless in a local browser tab can render with missing avatars, broken fonts, or blank frames once pushed to GitHub. This playbook documents GitHub's Camo/CSP constraints, the Archify-first diagram pipeline, dual-theme and 4-way responsive `<picture>` patterns, media format trade-offs, and runnable asset recipes.

---

## 1. GitHub Camo & CSP Hard Rules

When a README embeds an SVG via `<img>` or `<picture><source>`, GitHub proxies the asset through `camo.githubusercontent.com` and enforces a strict Content Security Policy (CSP) on image contexts:

| What Fails on GitHub | Why It Breaks | Exact Fix |
|---|---|---|
| `<image href="https://...">` inside SVG | Image-context CSP blocks **all** external network sub-requests from inside an `<img>`-rendered SVG (e.g., remote GitHub avatars vanish silently) | Embed assets inline as `data:image/png;base64,...` / `data:image/jpeg;base64,...` / `data:image/svg+xml;base64,...` |
| `<script>` or `onload=` / `onclick=` inside SVG | Stripped or blocked by GitHub sanitizer + image CSP | Use pure declarative SVG / CSS `@keyframes` animations (`stroke-dashoffset`, `opacity`, `transform`) — zero JS |
| `@import url("https://fonts.googleapis.com/...")` | External stylesheets and remote `@font-face` fonts cannot load in `<img>` SVG context; fallback font metrics then overflow boxes | Use native system font stacks (`-apple-system, BlinkMacSystemFont, 'Segoe UI', Verdana, Helvetica, Arial, sans-serif`) + explicit `viewBox` and `textLength` |
| `<foreignObject>` HTML/CSS blocks inside SVG | Inconsistent rendering across browsers, Camo proxying, and OS font engines; often clipped or dropped in Safari/WebKit | Author pure vector `<rect>`, `<path>`, `<circle>`, and `<text>` primitives |
| Unsized SVGs missing `viewBox` | Breaks responsive scaling inside `<picture>` and GitHub Markdown columns | Always set explicit `viewBox="0 0 W H"` alongside `width` and `height` |

---

## 2. Archify-First Diagram Pipeline

Static architecture, workflow, sequence, dataflow, lifecycle, and ERD visuals should be generated through **Archify** rather than hand-coded raw SVG coordinates or bloated screen-recorded GIFs.

### Why Archify-First?

- **Camo-Safe by Construction**: Pure vector geometry, system fonts, and inline styles—zero external requests or `<foreignObject>` hacks.
- **Dual-Theme Native**: Emits calibrated `-light.svg` and `-dark.svg` variants tuned for GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`).
- **Tiny File Footprint**: A crisp dual-theme static or `--animate-flow` SVG typically weighs **tens of KB**, compared to **2–5 MB** for an equivalent terminal/diagram GIF—loading instantaneously over Camo.

### Workflow via `scripts/archify_bridge.py`

1. **Author or verify the diagram spec (`spec.json`)** grounded in real codebase symbols and boundaries.
2. **Export dual-theme SVGs** using the Archify bridge:

```bash
# Static dual-theme SVG pair (<stem>-light.svg and <stem>-dark.svg)
python scripts/archify_bridge.py architecture spec.json docs/assets/architecture --theme both

# Lightweight animated-flow dual-theme SVG pair (CSS motion, no JS)
python scripts/archify_bridge.py dataflow spec.json docs/assets/pipeline --theme both --animate-flow
```

Underlying Archify CLI equivalents when invoking Archify directly:

```bash
archify export-svg <type> <spec.json> <stem> --theme both [--animate-flow]
archify story svg <story-spec> <stem> --theme both
archify story video <story-spec> <output.mp4>
```

Use `archify_bridge.py` inside `readme-craft` workflows so exported SVGs land in `docs/assets/` with normalized naming and ready-to-paste `<picture>` snippets.

---

## 3. Dual-Theme & 4-Way Responsive `<picture>` Patterns

GitHub supports `<picture>` with `prefers-color-scheme` media queries and viewport width media queries, letting a single README adapt cleanly to Dark/Light themes and Desktop/Mobile screens.

### Standard 2-Way Dual-Theme `<picture>`

Use this for Hero lockups, Archify diagrams, and themed contributor walls:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/architecture-light.svg" />
  <img src="docs/assets/architecture-light.svg" alt="System architecture diagram" width="100%" />
</picture>
```

Rules:
- Always keep the fallback `<img src="...">` pointing to the `-light.svg` asset so legacy viewers and raw Markdown renderers still display an image.
- Always provide a descriptive `alt` attribute for accessibility and link-checkers.

### 4-Way Responsive `<picture>` (Desktop + Mobile × Dark + Light)

For wide hero diagrams or multi-column architecture graphics that become unreadable when shrunk onto a phone screen, adopt the 4-way `<picture>` pattern popularized by high-star open-source repositories:

```html
<picture>
  <!-- Mobile portrait (<= 600px) -->
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/hero-mobile-dark.svg" />
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="docs/assets/hero-mobile-light.svg" />
  <!-- Desktop / wide viewport -->
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-light.svg" />
  <img src="docs/assets/hero-light.svg" alt="Project architecture overview" width="100%" />
</picture>
```

Order matters: place the `(max-width: 600px)` sources **first** so browsers evaluate mobile rules before falling through to desktop `prefers-color-scheme` rules.

---

## 4. Media Format Decision Matrix

Choose the lightest format that faithfully communicates the concept:

| Format | Best For | Target Budget | Pros | Avoid When |
|---|---|---|---|---|
| **Static Dual-Theme SVG** | System architecture, ERDs, class/tree maps, icons, badges | **10–150 KB** | Infinite HiDPI sharpness, Dark/Light native, instant Camo load | Showing real-time CLI typing or complex UI interactions |
| **Animated Flow SVG (`--animate-flow`)** | Request pipelines, dataflow, state transitions, agent tool loops | **20–250 KB** | Vector sharp, smooth 60fps CSS motion, 10–50x smaller than GIF | Multi-step terminal typing or raster UI demos |
| **VHS Terminal GIF** | Short CLI workflows, TUI demos, install-to-result walkthroughs | **<= 3–5 MB** (12–15 fps, 10–15 s) | Auto-plays inline without clicking; deterministic via `.tape` script | Exceeds 5 MB, runs > 15 s, or requires crisp tiny text |
| **GitHub Native Drag-and-Drop MP4** | Full UI walkthroughs, Archify `story video`, multi-minute demos | **> 5 MB** (up to GitHub upload limit) | Crisp 1080p H.264 playback, scrubbable timeline, zero repo bloat | Must auto-play silently as a looping hero banner |
| **Retina PNG Screenshots (`@2x`)** | Real app UI, IDE panels, web dashboards | **100–600 KB** | Pixel-accurate real product proof; pair light/dark via `<picture>` | Purely conceptual box-and-arrow diagrams (use SVG) |

> [!TIP]
> Never commit multi-megabyte MP4s directly into `git` history. Drag-and-drop the MP4 into a GitHub Issue, PR comment, or README editor to get a hosted `https://github.com/user-attachments/assets/...` video embed without bloating `git clone`.

---

## 5. Self-Hosted Avatar Walls (`maintainers.svg` & `contributors.svg`)

External contributor widgets (such as third-party SVG generators that hotlink avatars or hit rate limits) routinely break under GitHub Camo timeouts or CSP blocks. Instead, commit self-hosted SVG walls generated by `scripts/make_contributors.py`:

- **Circular `<clipPath>` Masks**: Each avatar is masked by an explicit `<clipPath><circle .../></clipPath>` with a subtle theme-aware ring stroke.
- **Compact Base64 Avatars**: Avatars are fetched at compact sizes (`?s=70` in `grid` mode and `?s=96` in `maintainers` mode — generally `?s=64` to `?s=96` rather than full `460px` originals) and embedded as `data:image/...;base64,...` URIs so GitHub Camo never makes external sub-requests and total SVG size stays lean.
- **Incremental Cache Reuse**: On re-runs, `make_contributors.py` parses existing `data-login="..."` groups from the target SVG and reuses cached data URIs—only fetching newly added contributors (pass `--refresh` to force re-download).
- **Theme Strategy (`universal` vs `both`)**:
  - `universal` (default): Uses neutral mid-tone typography (`#6e7781` primary, `#7d8590` secondary, `#8b949e` ring) that stays legible on both GitHub Light (`#ffffff`) and Dark (`#0d1117`) with a single SVG file.
  - `both`: Generates `-light.svg` and `-dark.svg` pairs for `<picture>` rendering when maximum contrast is desired.
- **Weekly GitHub Actions Automation**: Schedule a weekly workflow (e.g., `cron: '0 3 * * 1'`) that runs `make_contributors.py --repo <owner/name>` and opens a clean PR or commits updates only when the contributor list changes.

---

## 6. Quick-Start Recipes

All scripts below are zero-dependency Python 3 utilities under `scripts/`:

### 6.1 Project Icon & Dual-Theme Hero Lockup

```bash
# Icon only (128x128 Squircle SVG)
python scripts/make_icon.py \
  --preset flow \
  --palette cyan \
  --label "MyProject" \
  --out docs/assets/icon.svg

# Icon + Dual-Theme Horizontal Hero Lockup (<picture> snippet printed to stdout)
python scripts/make_icon.py \
  --preset terminal \
  --palette blue \
  --label "MyCLI" \
  --title "MyCLI" \
  --subtitle "Deterministic builds in one command" \
  --out docs/assets/icon.svg \
  --lockup-stem docs/assets/hero
```

Available `--preset` options (9): `readme`, `flow`, `shield`, `terminal`, `spark`, `monogram` (pair with `--text ABC`), `dotgrid`, `prism`, `orbit`.
Available `--surface` options: `dark`, `light`, `both`.
Available `--palette` options: `cyan`, `blue`, `emerald`, `violet`, `amber`, `rose`.
AI & Hybrid fusion options: `--backend {svg,gpt-image,nano-banana}`, `--ai-style {ip-mascot,luminous-2.5d,minimal-emblem,clay-pixel}`, `--emit-prompt`, `--from-image <png|webp|jpg>`, `--compose-mode {framed,full-bleed,badge-overlay}`.

### 6.2 Offline `flat-square` SVG Badges

```bash
# Single badge
python scripts/make_badges.py \
  --label "License" \
  --message "MIT" \
  --color blue \
  --href "LICENSE" \
  --out docs/assets/badges/license.svg

# Batch manifest mode (recommended)
python scripts/make_badges.py \
  --manifest docs/assets/badges.manifest.json \
  --out-dir docs/assets/badges \
  --emit markdown
```

### 6.3 Archify Dual-Theme Diagrams

```bash
# Static dual-theme architecture diagram
python scripts/archify_bridge.py architecture docs/specs/arch.json docs/assets/architecture --theme both

# Lightweight animated dataflow diagram
python scripts/archify_bridge.py dataflow docs/specs/flow.json docs/assets/dataflow --theme both --animate-flow
```

### 6.4 Maintainers & Contributors SVG Walls

```bash
# Featured maintainers card wall (3 columns, universal theme)
python scripts/make_contributors.py \
  --input docs/assets/maintainers.json \
  --mode maintainers \
  --columns 3 \
  --title "Core Maintainers" \
  --out docs/assets/maintainers.svg

# Live GitHub contributors grid (10 columns, bots excluded, dual-theme)
python scripts/make_contributors.py \
  --repo owner/repo \
  --mode grid \
  --columns 10 \
  --limit 60 \
  --theme both \
  --out docs/assets/contributors

# Offline deterministic monogram fallback (for air-gapped CI or testing)
python scripts/make_contributors.py \
  --input docs/assets/contributors.json \
  --offline-placeholder \
  --out docs/assets/contributors.svg
```
