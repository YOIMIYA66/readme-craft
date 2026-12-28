# GitHub README Demo, GIF & Motion Media Engineering Playbook

Motion is the fastest way to prove a tool works in under 10 seconds—and the fastest way to bloat a repository or trigger GitHub Camo timeouts if recorded carelessly. This playbook defines `readme-craft`'s 4-tier motion format matrix, the anatomy of a studio-grade narrative Hero GIF, the Archify Story and Charmbracelet VHS pipelines, FFmpeg two-pass palette tuning, and CI size-budget governance.

---

## 1. The 4-Tier Motion Format Decision Matrix

Choose the lightest format that faithfully proves the workflow. Every tier trades off file footprint, HiDPI sharpness, dark/light adaptation, and playback behavior on GitHub:

| Tier & Format | Toolchain | Target Budget | Sharpness | Dark / Light Adaptation | Playback Behavior | Best Chosen When |
|---|---|---|---|---|---|---|
| **Tier 1: Camo-Safe Animated SVG** | `archify export-svg --animate-flow`, `archify story svg`, `make_gif.py --stage-svg` | **15–250 KB** (`<= 500 KB` hard cap) | Infinite vector crispness (4K/Retina) | **Native dual-theme** via `<picture>` (`-light.svg` + `-dark.svg`) | Auto-plays inline via pure CSS `@keyframes`; respects `prefers-reduced-motion` | Dataflows, agent tool loops, multi-act CLI/UI stage narratives, architectural walkthroughs |
| **Tier 2: Palette-Optimized GIF** | `scripts/make_gif.py` (`hero` / `feature` / `micro`), `charmbracelet/vhs` | **Hero `<= 3 MB`**; **Feature `<= 2 MB`**; **Micro `<= 350–450 KB`** (`10 MB` GitHub cap) | Fixed raster (1040 px / 800 px / 480 px) | **Single baked theme** (pick high-contrast studio dark or light) | Auto-plays silently inline everywhere with zero click required | Real terminal TUI interaction, typing cadence, cursor selection, 3-column feature grids |
| **Tier 3: GitHub Native `<video>` (MP4/WebM)** | GitHub drag-and-drop `user-attachments` or `archify story video` | **Repo weight: 0 B** (hosted externally; `<= 10 MB` free-tier upload) | Crisp **1080p60** H.264 / WebM | **Single baked theme** inside video stream | Click-to-play inline player with scrub bar & fullscreen controls | Desktop GUIs, rich browser automation, multi-minute walkthroughs, audio/high-frame-rate UI motion |
| **Tier 4: Static Dual-Theme `<picture>` Screenshots** | Retina `@2x` PNG/WebP + `<picture>` | **100–600 KB** per variant | Native `@2x` raster clarity | **Native dual-theme** (`prefers-color-scheme: dark/light`) | Instant static paint; zero CPU/battery drain | Complex dashboards, IDE panels, themes showcase cards, mobile + desktop comparisons |

> [!TIP]
> **Rule of thumb:** Start at **Tier 1 (Animated SVG)** for conceptual flows and scripted CLI stages (`~18–80 KB`). Step up to **Tier 2 (Palette-Optimized GIF)** only when real terminal/TUI raster capture is needed, and move anything over **5 MB** or **20 seconds** to **Tier 3 (GitHub Native MP4)**.

---

## 2. Anatomy of a Studio-Grade Hero GIF

Raw desktop screen recordings make poor GitHub Hero GIFs: window chrome jitter, cursor anti-aliasing, font subpixel shifts, and noisy desktop backgrounds force LZW compression to rewrite large pixel regions on every frame—easily producing **8–15 MB** blurry files for a 20-second clip.

Clean-room synthesis of top-converting visual READMEs—such as [`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)'s `1040×500`, `28.4 s`, `30 fps`, `1.6 MB` narrative hero—demonstrates how a **programmatic studio stage** achieves studio polish at a fraction of the byte size.

### Why Programmatic Vector/UI Stages Compress 5–10x Smaller

GIF uses lossless **LZW compression** combined with per-frame bounding-box transparency (`diff_mode=rectangle`). On a programmatic stage:
- **90%+ of pixels stay identical between frames**: The outer backdrop grid, window borders, titlebar, and footer remain stationary across acts, so consecutive frames encode only the small dirty rectangle around changing text or callout cards.
- **Flat solid regions compress cleanly**: Crisp vector fills and uniform dark surfaces eliminate camera sensor noise, subpixel font fringe, and wallpaper gradients that otherwise waste palette entries.
- **Constrained palette budget**: Using **128–192 colors** (`palettegen`) preserves sharp monospace text and accent pills without dithering grain.

### The 5 Structural Layers (`1040×500` Stage)

```text
+------------------------------------------------------------------------------+
| [1] Studio Backdrop Grid (radial ambient glows + 32px subtle coordinate grid) |
|  +----------------------------------+  +----------------------------------+  |
|  | [2a] Brand Mark + Name + Tagline |  | [2b] Live Act Pill + Ecosystem   |  |
|  +----------------------------------+  +----------------------------------+  |
|  +------------------------------------------------------------------------+  |
|  | [3] Framed macOS / App Window (traffic lights · title · live dot)      |  |
|  |  +------------------------------------------------------------------+  |  |
|  |  | [4a] Terminal / UI Command & Verified Output Lines               |  |  |
|  |  |                                    +---------------------------+ |  |  |
|  |  |                                    | [4b] Floating Metric /    | |  |  |
|  |  |                                    |      Reaction Callout     | |  |  |
|  |  |                                    +---------------------------+ |  |  |
|  |  +------------------------------------------------------------------+  |  |
|  |  | Prompt / Status Rail                          [ Act Pill (i/N) ] |  |  |
|  |  +------------------------------------------------------------------+  |  |
|  +------------------------------------------------------------------------+  |
| [5] Telemetry Footer (segmented chapter progress track · runtime · version)  |
+------------------------------------------------------------------------------+
```

1. **Layer 1 — Studio Backdrop Grid**: A `1040×500` rounded canvas with a subtle `32×32` vector grid and dual radial ambient glows anchoring the focal area without high-frequency noise.
2. **Layer 2 — Dual-Zone Top Identity + Live Act Pill Header**: Left side pairs the project icon, title, and 1-line subtitle; right side displays a live pulsing act badge (`badge · status`) and ecosystem compatibility line.
3. **Layer 3 — Framed macOS / App Window**: Crisp window chrome (3 traffic lights, window title, live indicator dot) housing a fixed inner console/UI viewport so text never shifts position.
4. **Layer 4 — Synchronized Dual-Channel Narrative + Floating Callout**: Left/main channel runs the concrete CLI command and `✓`-prefixed verification lines; lower-right overlays a floating metric/reaction card (`calloutTitle`, `calloutValue`, `calloutSub`) that reinforces the takeaway for skimmers.
5. **Layer 5 — Telemetry Footer**: A segmented chapter progress bar synchronized to each act alongside concise left/right metadata (runtime, dependencies, license, or release gate).

### The 4–6 Act Narrative Arc & Clean Loop Design

Structure hero demos around **4 to 6 acts** lasting **3.0–4.5 seconds per act** (`12–25 seconds` total loop):

| Act | Narrative Role | Concrete Example |
|---|---|---|
| **Act 1: Baseline** | Zero-friction entry or setup | `init` scaffolds README, icon, and 4 local SVG badges |
| **Act 2: Core Action** | Primary command or visual transform | `archify` exports dual-theme `-light.svg` / `-dark.svg` + `<picture>` |
| **Act 3: Escalation / Edge** | Scale, motion, or complex constraint solved | `story` renders `1040×500` stage (`18 KB` vs `4.8 MB` recording) |
| **Act 4: Quantified Payoff** | Concrete verified result (`0 errors`, latency, size) | `lint --strict` passes `2 README(s), 15 SVG(s) -> 0 errors` |

Loop hygiene rules:
- **Hold the payoff act** slightly longer (or keep metrics crisp) so readers scanning mid-loop still catch the result.
- **Keep cross-fades short** (`~10–14%` of slice duration) so text never looks ghosted in mid-transition.
- **Embed a static fallback**: `make_gif.py --stage-svg` emits `@media (prefers-reduced-motion: reduce)` freezing cleanly on Act 1.

### Zero-Dependency Generation (`make_gif.py`)

Generate either a **~15–25 KB Camo-safe Animated SVG** directly, or a **standalone `1040×500` HTML stage** ready for headless Chrome frame capture + FFmpeg GIF encoding:

```bash
# 1. Zero-dependency Camo-safe Animated SVG (~18 KB, no FFmpeg required)
python scripts/make_gif.py \
  --stage-spec templates/demos/studio-hero-stage.json \
  --stage-theme studio-dark \
  --stage-svg docs/assets/hero-demo.svg

# 2. Standalone 1040x500 HTML stage (for browser recording -> MP4/GIF)
python scripts/make_gif.py \
  --stage-spec templates/demos/studio-hero-stage.json \
  --stage-theme midnight-violet \
  --stage-html .tmp/hero-stage.html

# 3. Inspect all built-in GIF profiles & stage themes
python scripts/make_gif.py --list-profiles
```

Built-in stage themes in `scripts/make_gif.py`: `studio-dark`, `midnight-violet`, and `light-editorial`.

---

## 3. Archify Story -> Dual-Theme SVG / 1080p60 MP4 / GIF Pipeline

When demonstrating multi-step architectures, request flows, or codebase analyses rather than CLI typing, author a validated **Archify Story** (`story.json`) and export it into both vector and raster deliverables.

### Pipeline Overview

```text
validated diagram spec(s) ─▶ archify story (draft / attach / validate)
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        ▼                         ▼                         ▼
archify_bridge.py story       archify_bridge.py story   archify_bridge.py story
  --mode svg                    --mode video              --mode stage | --mode gif
(Dual-theme Camo-safe SVG)    (1080p60 MP4 / WebM)      (HTML stage or direct GIF)
        │                         │
        ▼                         ├──▶ Drag-and-drop to GitHub (<video> user-attachments)
<picture> in README.md            └──▶ make_gif.py --input story.mp4 --profile hero|feature|micro
```

### Exact Commands

```bash
# 1. Export Camo-safe dual-theme animated Story SVGs + <picture> snippet
python scripts/archify_bridge.py story templates/demos/archify-story-walkthrough.json docs/assets/architecture-tour \
  --mode svg \
  --theme both \
  --alt "Interactive 4-step architecture walkthrough"

# 2. Render 1080p60 MP4 video from the same validated Story spec
python scripts/archify_bridge.py story templates/demos/archify-story-walkthrough.json .tmp/architecture-tour \
  --mode video \
  --fps 60 \
  --video-format mp4

# 3a. Option A: Upload .tmp/architecture-tour.mp4 directly to GitHub README/Issue editor
#     to obtain a native https://github.com/user-attachments/assets/... <video> embed.

# 3b. Option B: Transcode MP4 -> palette-optimized Hero, Feature, or Micro GIF
python scripts/make_gif.py --input .tmp/architecture-tour.mp4 --out docs/assets/tour-hero.gif --profile hero
python scripts/make_gif.py --input .tmp/architecture-tour.mp4 --out docs/assets/tour-feature.gif --profile feature
python scripts/make_gif.py --input .tmp/architecture-tour.mp4 --out docs/assets/tour-micro.gif --profile micro

# 3c. Shortcut: Direct one-step Story -> palette-optimized GIF via archify_bridge.py
python scripts/archify_bridge.py story templates/demos/archify-story-walkthrough.json docs/assets/tour-hero \
  --mode gif \
  --gif-profile hero
```

> [!IMPORTANT]
> Always keep raw `.mp4` intermediates inside `.tmp/` (gitignored) rather than committing multi-megabyte videos into `git` history. Only commit the final budgeted `.gif` or `.svg`, or host the MP4 via GitHub's native attachment uploader.

---

## 4. FFmpeg Two-Pass Palette Optimization (`palettegen` + `paletteuse`)

Single-pass `ffmpeg -i input.mp4 out.gif` uses a generic 256-color RGB cube, producing color banding on dark UI gradients and huge frame payloads. `scripts/make_gif.py` implements **two-pass palette optimization** tuned specifically for developer UI and terminal captures.

### How the Flags Work

| Filter / Flag | Exact Role | Why It Matters for README GIFs |
|---|---|---|
| `flags=lanczos` | High-tap Lanczos resampling during `scale=W:-1` | Keeps crisp 1 px borders and sharp monospace glyphs when downscaling 1080p captures |
| `palettegen=stats_mode=diff` | Computes color histogram weighted toward **pixels that change between frames** | Prevents static dark backgrounds from starving accent colors, active cursors, and badges |
| `paletteuse=dither=bayer:bayer_scale=3` | Ordered Bayer cross-hatch dithering (scale `3` for `hero`/`feature`, `4` for `micro`) | Eliminates temporal "swarming ants" noise across static frames (unlike Floyd-Steinberg error diffusion) |
| `diff_mode=rectangle` | Restricts each frame update to the minimal changed bounding rectangle | Cuts LZW file size dramatically when only one terminal line or callout card updates |
| `gifsicle -O3 --lossy=60` | Optional automatic post-pass if `gifsicle` is installed and GIF exceeds soft target | Trims an additional ~15–30% off borderline hero or feature GIFs |

### Exact Two-Pass Commands

```bash
# Pass 1: Build diff-weighted palette
ffmpeg -y -i .tmp/capture.mp4 \
  -vf "fps=15,scale=1040:-1:flags=lanczos,palettegen=max_colors=192:stats_mode=diff" \
  .tmp/palette.png

# Pass 2: Apply Bayer-dithered rectangle-diff encoding
ffmpeg -y -i .tmp/capture.mp4 -i .tmp/palette.png \
  -lavfi "fps=15,scale=1040:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle" \
  -loop 0 docs/assets/demo.gif
```

### Tuned `make_gif.py` Presets

| Profile | Width | FPS | Max Colors | Bayer Scale | Soft Target | Hard Limit | Intended Placement |
|---|---:|---:|---:|---:|---:|---:|---|
| **`hero`** | `1040 px` | `15` | `192` | `3` | **`<= 3.0 MB`** | `10.0 MB` | Full-width above-the-fold Hero demo |
| **`feature`** | `800 px` | `12` | `160` | `3` | **`<= 2.0 MB`** | `10.0 MB` | Mid-README section feature walkthrough |
| **`micro`** | `480 px` | `10` | `128` | `4` | **`<= 450 KB`** *(target `<= 350 KB` in grids)* | `2.0 MB` | 3-column / 4-column feature showcase matrices |

Preview any conversion without executing FFmpeg via `--dry-run`:

```bash
python scripts/make_gif.py --input .tmp/capture.mp4 --out docs/assets/demo.gif --profile hero --dry-run
```

---

## 5. Charmbracelet VHS Demo-as-Code Recipes

Never record live terminal sessions by hand—manual typing creates variable pacing, typos, and unproducible assets when flags change. Store declarative `.tape` scripts in version control using [Charmbracelet VHS](https://github.com/charmbracelet/vhs).

### Studio Framing Rules (Avoiding Plain Unframed Captures)

Plain black-box terminal recordings blend awkwardly into GitHub Dark (`#0d1117`) and look harsh on GitHub Light (`#ffffff`). Always frame VHS tapes with studio breathing room:

- **`WindowBar Colorful`**: Adds native macOS-style traffic-light window chrome so the terminal reads as an intentional product frame on both light and dark GitHub themes.
- **`BorderRadius 10–12`** + **`Margin 16–24`** + **`MarginFill "#0f172a"`**: Wraps the window in a calibrated outer studio margin so edges never clip.
- **`Hide` / `Show` Setup Blocks**: Run clean `PS1` prompt overrides or `clear` inside `Hide ... Show` before the first visible frame.
- **Paced `Sleep` Intervals**: Hold `350ms–500ms` after prompt prep and `1.8s–3.2s` on command output so readers can absorb the result before the loop resets.

### Provided Tape Templates

| Template | Dimensions & FPS | Purpose |
|---|---|---|
| `templates/demos/vhs-studio-hero.tape` | `1040×540` @ `24 fps` | Studio-framed 3-act Hero narrative (`WindowBar Colorful`, `Margin 24`, `BorderRadius 12`, `JetBrains Mono`) |
| `templates/demos/vhs-before-after.tape` | `980×480` @ `20 fps` | Sequential legacy-vs-fast workflow comparison (`Margin 20`, `BorderRadius 12`) ideal for CLI speedup proof |
| `templates/demos/vhs-micro-feature.tape` | `760×360` @ `15 fps` | 5-second single-command feature clip (`Margin 16`, `BorderRadius 10`, target `<= 350–400 KB` after `make_gif.py --profile micro`) |
| `templates/blocks/demo.tape` | `1000×560` @ `15 fps` | Minimal starter template (`Require`, `Set Shell`, 3-step `--version` -> `--dry-run` -> `run --verify`) |

Example studio-framed VHS configuration snippet (matching `templates/demos/vhs-studio-hero.tape`):

```tape
Output docs/assets/demo.gif

Set Shell "bash"
Set Theme "Catppuccin Mocha"
Set WindowBar Colorful
Set BorderRadius 12
Set Margin 24
Set MarginFill "#0f172a"
Set FontFamily "JetBrains Mono"
Set FontSize 18
Set LineHeight 1.25
Set Width 1040
Set Height 540
Set Framerate 24
Set TypingSpeed 45ms
```

Record to `.tmp/studio-hero.mp4` (or render directly via `vhs`) and pass through `python scripts/make_gif.py --input .tmp/studio-hero.mp4 --out docs/assets/demo.gif --profile hero` to get two-pass `stats_mode=diff` palette optimization and an automatic size-budget audit.

---

## 6. Repository Media Size-Budget Governance

Every committed binary asset inflates `git clone` forever. Enforce strict soft and hard ceilings in CI so oversized recordings never land on `main`:

| Asset Class | Soft Target (Recommended) | Hard CI / Platform Ceiling | Enforcement Mechanism |
|---|---:|---:|---|
| **Hero Narrative GIF** | **`<= 3.0 MB`** | **`<= 10.0 MB`** (`media/gif-too-large` error `> 10 MB`; `media/gif-oversized` warn `> 3.0 MB` default) | `make_gif.py` budget check + `lint_readme.py --strict` |
| **Feature Section GIF** | **`<= 2.0 MB`** | **`<= 3.0 MB`** (`--max-gif-mb` default) | `make_gif.py --profile feature` |
| **Matrix-Grid Micro-GIF** | **`<= 350 KB`** *(grid of 3–4)* | **`<= 450 KB`** (`micro` profile soft cap) / `2.0 MB` hard | `make_gif.py --profile micro` |
| **Static or Animated SVG** | **`<= 250 KB`** | **`<= 500 KB`** (`archify_bridge.py` warning; `--max-svg-kb 500` in CI, `1024 KB` linter default) | `archify_bridge.py` + `lint_readme.py --max-svg-kb 500 --strict` |
| **Total `docs/assets/` Budget** | **`<= 15.0 MB`** | **`<= 25.0 MB`** (`--max-total-media-mb` default) | `lint_readme.py` `media/total-budget` check |
| **Raster Image Dimensions** | **`<= 2400 px`** | **`<= 4000 px`** (width or height) | `lint_readme.py` stdlib header inspection (`media/image-oversized-dims`) |

### CI Enforcement Command

Add strict media governance to `.github/workflows/ci.yml`:

```bash
# Enforce 3 MB GIF cap, 500 KB SVG cap, 25 MB total docs/assets cap, Camo CSP safety, and PR annotations
python scripts/lint_readme.py . \
  --max-gif-mb 3.0 \
  --max-svg-kb 500 \
  --max-total-media-mb 25.0 \
  --strict \
  --format github
```

When a GIF trips `media/gif-oversized` or `media/gif-too-large`, follow this 3-step remediation ladder:
1. **Replace diagram/UI stage GIFs with Tier-1 Animated SVG**: Re-render via `make_gif.py --stage-svg` or `archify_bridge.py story svg` (`~18–120 KB`, zero quality loss).
2. **Downscale & re-palette**: Pass the source capture through `make_gif.py --profile feature` (800 px, 12 fps) or `--profile micro` (480 px, 10 fps) and trim idle `Sleep` frames.
3. **Move long recordings to Tier-3 Native MP4**: Upload the 1080p MP4 via GitHub's native attachment uploader (`https://github.com/user-attachments/assets/...`) so repository clone size stays `0 B`.
