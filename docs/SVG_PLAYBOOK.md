# GitHub README SVG & Visual Media Engineering Playbook

GitHub renders repository READMEs inside a strict security sandbox. An SVG that looks flawless in a local browser tab can render with missing avatars, broken fonts, or blank frames once pushed to GitHub. This playbook documents GitHub's Camo/CSP constraints, the Archify-first diagram pipeline, frameless Brand Marks vs. App Icons, self-hosted Cover Banners & PNG Social Previews, animated WebP/MP4/GIF trade-offs, and runnable `readme-craft` recipes.

---

## 1. GitHub Camo & CSP Hard Rules

When a README embeds an SVG via `<img>` or `<picture><source>`, GitHub proxies the asset through `camo.githubusercontent.com` and enforces a strict Content Security Policy (CSP) on image contexts:

| What Fails on GitHub | Why It Breaks | Exact Fix |
|---|---|---|
| `<image href="https://...">` inside SVG | Image-context CSP blocks **all** external network sub-requests from inside an `<img>`-rendered SVG (e.g., remote GitHub avatars vanish silently) | Embed assets inline as `data:image/png;base64,...` / `data:image/jpeg;base64,...` / `data:image/svg+xml;base64,...` |
| `<script>` or `onload=` / `onclick=` inside SVG | Stripped or blocked by GitHub sanitizer + image CSP | Use pure declarative SVG / CSS `@keyframes` animations (`stroke-dashoffset`, `opacity`, `transform`) with `@media (prefers-reduced-motion: reduce)` — zero JS |
| `@import url("https://fonts.googleapis.com/...")` | External stylesheets and remote `@font-face` fonts cannot load in `<img>` SVG context; fallback font metrics then overflow boxes | Use native system font stacks (`-apple-system, BlinkMacSystemFont, 'Segoe UI', Verdana, Helvetica, Arial, sans-serif`) + explicit `viewBox` and `textLength` |
| `<foreignObject>` HTML/CSS blocks inside SVG | Inconsistent rendering across browsers, Camo proxying, and OS font engines; often clipped or dropped in Safari/WebKit | Author pure vector `<rect>`, `<path>`, `<circle>`, and `<text>` primitives |
| Unsized SVGs missing `viewBox` | Breaks responsive scaling inside `<picture>` and GitHub Markdown columns | Always set explicit `viewBox="0 0 W H"` alongside `width` and `height` |
| `.svg` uploaded to GitHub Social Preview Settings | GitHub *Settings → General → Social preview* rejects `.svg` uploads outright | Rasterize `social-preview.svg` to a **`1280×640` PNG (`< 1 MB`)** via `readme-craft icon --rasterize-png` or `--social-preview-png` |

---

## 2. Archify-First Diagram Pipeline

Static architecture, workflow, sequence, dataflow, lifecycle, ERD, tree, class, timeline, and waterfall visuals should be generated through **Archify** rather than hand-coded raw SVG coordinates or bloated screen-recorded GIFs.

### Workflow via `scripts/archify_bridge.py` (`readme-craft archify`)

1. **Ground the spec in real code** (store specs in `.archify/*.json` or `docs/archify/*.json`):
   ```bash
   readme-craft archify draft architecture --repo-root . --brief "Explain primary request and persistence flow"
   ```
2. **Export dual-theme SVGs** with auto template-to-preset mapping across all 7 templates (`flagship-visual`, `ai-product-showcase`, `cli-launchpad`, `expressive-emoji`, `minimal-craft`, `portal-minimal`, `guide-runbook`):
   ```bash
   # Static dual-theme SVG pair (<stem>-light.svg and <stem>-dark.svg)
   readme-craft archify architecture .archify/system.json docs/assets/architecture --template flagship-visual --theme both

   # Lightweight animated-flow dual-theme SVG pair (CSS motion, no JS)
   readme-craft archify dataflow .archify/pipeline.json docs/assets/pipeline --template cli-launchpad --theme both --animate-flow
   ```
3. **Check freshness in CI** (scans both `.archify/` and `docs/archify/`):
   ```bash
   readme-craft archify check-freshness . --strict
   ```

---

## 3. Dual-Theme & 4-Way Responsive `<picture>` Patterns

GitHub supports `<picture>` with `prefers-color-scheme` and viewport width media queries, letting a single README adapt cleanly to Dark/Light themes and Desktop/Mobile screens.

### Standard 2-Way Dual-Theme `<picture>`

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/architecture-light.svg" />
  <img src="docs/assets/architecture-light.svg" alt="System architecture diagram" width="100%" />
</picture>
```

### 4-Way Responsive `<picture>` (Desktop + Mobile × Dark + Light)

Place `(max-width: 600px)` sources **first** so browsers evaluate mobile rules before falling through to desktop rules:

```html
<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/hero-mobile-dark.svg" />
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="docs/assets/hero-mobile-light.svg" />
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-light.svg" />
  <img src="docs/assets/hero-light.svg" alt="Project architecture overview" width="100%" />
</picture>
```

---

## 4. Media Format Decision Matrix

Choose the lightest format that faithfully communicates the concept:

| Format | Best For | Target Budget | Pros | Avoid When |
|---|---|---|---|---|
| **Static Dual-Theme SVG** | System architecture, ERDs, frameless Brand Marks, Cover Banners, badges | **1–150 KB** | Infinite HiDPI sharpness, Dark/Light native, instant Camo load | Showing real-time CLI typing or complex UI interactions |
| **Animated Flow SVG (`--animate-flow` / `--stage-svg`)** | Pipelines, dataflow, Studio Narrative Stages, CSS Install Pills | **5–250 KB** | Vector sharp, smooth CSS motion, `prefers-reduced-motion` safe | Multi-step terminal typing or raster UI demos |
| **Animated WebP (`make_gif.py --format webp`)** | High-color UI/TUI demos where 256-color GIF bands or bloats | **<= 1.5–3 MB** | 30–60% smaller than GIF with 24-bit color; supported across modern browsers | Legacy viewers needing GIF fallback |
| **Two-Pass Palette GIF (`make_gif.py --format gif`)** | Short VHS terminal workflows & micro-GIF matrix grids | **<= 3 MB** (`hero`) / **<= 450 KB** (`micro`) | Universal inline auto-play; deterministic via `.tape` script | Exceeds 3 MB (hard cap 10 MB) or runs > 15 s |
| **GitHub Native MP4 (`make_gif.py --format mp4`)** | Full 1080p UI walkthroughs, Archify `story video`, multi-minute demos | **Drag-and-drop upload** | Crisp H.264 playback, scrubbable timeline, zero repo bloat | Must auto-play silently as a looping hero banner |
| **Retina PNG Screenshots (`@2x` / `--html-to-png`)** | Real app UI, IDE panels, `1280×640` GitHub Social Preview (`< 1 MB`) | **100–600 KB** | Pixel-accurate real product proof; required by GitHub Social Preview | Purely conceptual box-and-arrow diagrams (use SVG) |

> [!TIP]
> Never commit multi-megabyte MP4s into `git` history. Encode an H.264 clip with `readme-craft gif --input raw.mov --format mp4 --out demo.mp4`, then drag-and-drop it into a GitHub Issue or README editor to get a hosted `user-attachments` embed.

---

## 5. Brand Marks, Cover Banners & Self-Hosted Avatar Walls

### 5.1 Brand Mark vs. App Icon Separation

Follow [BRAND_AND_LOGO_GUIDE.md](BRAND_AND_LOGO_GUIDE.md):
- Use **frameless Brand Marks** (`--icon-mode brand-mark` or `--icon-mode mono-geek`, `fill="none"` canvas) in README headers, horizontal lockups, and docs sidebars.
- Reserve **Squircle App Icons** (`--icon-mode app-icon`) for OS docks, desktop launchers, and extension stores.
- Always rasterize `social-preview.svg` to **`1280×640` PNG** (`--rasterize-png` / `--social-preview-png`) for GitHub Repository Settings.

### 5.2 Self-Hosted Avatar Walls & `.all-contributorsrc` Non-Code Recognition

`scripts/make_contributors.py` (`readme-craft contributors`) prevents Camo timeouts and recognizes both code and non-code contributors:
- **Circular `<clipPath>` + Compact Base64 Avatars**: Embeds `?s=70` / `?s=96` avatars inline so Camo makes zero external sub-requests.
- **Incremental Cache Reuse**: Reuses `data-login="..."` entries from existing SVGs (`--refresh` forces re-download).
- **Non-Code Contributions (`.all-contributorsrc`)**: Pass `--merge-extra .all-contributorsrc --show-types` to merge docs, design, bug, ideas, and review contributors with clean-room SVG micro-pills.
- **Marker-Sync Table Output**: Pass `--emit-markdown` to generate a GFM table compatible with `readme-craft sync`.

---

## 6. Quick-Start Recipes (All Zero-Dependency Python 3)

### 6.1 4-Asset Brand Kit + `1280×640` PNG Social Preview & 16px QA Gallery

```bash
# Export brand-mark-{light,dark,mono}.svg, app-icon-{light,dark}.svg,
# lockup-{light,dark}.svg, social-preview.svg, and social-preview.png
readme-craft icon \
  --preset readme --palette cyan \
  --title "MyProject" --subtitle "Deterministic builds in one command" \
  --pills "Zero Deps,Dual Theme,MIT" \
  --kit-dir docs/assets --rasterize-png \
  --gallery-html .tmp/icon-gallery.html
```

Options: `--icon-mode {brand-mark,mono-geek,app-icon}`, `--preset {readme,flow,shield,terminal,spark,monogram,dotgrid,prism,orbit}`, `--surface {dark,light,both,mono}`, `--palette {cyan,blue,emerald,violet,amber,rose}`, `--backend {svg,gpt-image,nano-banana}`, `--emit-prompt`, `--from-image <file>`, `--compose-mode {framed,full-bleed,badge-overlay}`.

### 6.2 Hero Cover Banners, Lockups, Install Pills, Sponsor Cards & 2× HTML-to-PNG (`make_banner.py`)

```bash
# Localized dual-theme Hero Cover Banner (< 10 KB, en or zh)
readme-craft banner --mode cover --style editorial-glass --theme both --palette cyan \
  --preset readme --lang en --title "MyProject" --subtitle "Fast local workflows" \
  --pills "Zero Deps,MIT" --out docs/assets/cover-en

# Frameless 4:1 Horizontal Lockup
readme-craft banner --mode lockup --theme both --palette blue --preset terminal \
  --title "MyCLI" --subtitle "Zero-config runner" --out docs/assets/lockup

# Animated CSS Install Pill (prefers-reduced-motion compliant)
readme-craft banner --mode install-pill --theme both --palette cyan \
  --command "uv tool install my-cli" --out docs/assets/install-pill

# Uniform 270x94 Sponsor Card (or --placeholder dashed CTA)
readme-craft banner --mode sponsor-card --theme both --palette violet \
  --title "Acme Cloud" --subtitle "Edge compute" --pill "Gold" --monogram "AC" \
  --out docs/assets/sponsor-acme

# Optional 2x Retina HTML-to-PNG snapshot via local headless Chrome/Chromium/Edge
readme-craft banner --html-to-png preview.html --width 1280 --height 640 --scale 2 \
  --out docs/assets/preview.png
```

### 6.3 Offline Badges, Media Conversion & Contributors Wall

```bash
# Offline flat-square badges or one-command shields.io migration
readme-craft badges --manifest docs/assets/badges.json --out-dir docs/assets/badges --emit html
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run

# Optimize recording to GIF, animated WebP, or GitHub-native H.264 MP4
readme-craft gif --input recording.mp4 --out docs/assets/demo.gif --profile hero
readme-craft gif --input recording.mp4 --format webp --out docs/assets/demo.webp --profile feature
readme-craft gif --input recording.mov --format mp4 --out .tmp/demo.mp4

# Contributors SVG wall merged with .all-contributorsrc non-code types
readme-craft contributors --repo owner/repo --merge-extra .all-contributorsrc \
  --show-types --theme both --out docs/assets/contributors
```
