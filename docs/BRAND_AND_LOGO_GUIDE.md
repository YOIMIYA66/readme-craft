# Brand Identity, Logo & Banner Engineering Guide

High-converting developer tools do not decorate their READMEs with glossy 3D app-store badges or heavy drop-shadow boxes. Across an empirical audit of **17 flagship Big-Tech and DevTools repositories** (Linear, Vercel, Next.js, Supabase, Stripe, Raycast, Biome, Anthropic Claude Code, OpenAI Codex, Astral `uv`/`ruff`, Playwright, React, Cursor, Zed, Ghostty, Lazygit, Immich), four strict logo and hero-asset consensus rules emerge.

`readme-craft` codifies these four rules directly into `scripts/make_icon.py` (`readme-craft icon`) and `scripts/make_banner.py` (`readme-craft banner`).

---

## 1. The Four Big-Tech & DevTools Logo Consensus Rules

### Rule 1: Brand Mark vs. App Icon Separation (Plus When Zero-Logo H1 Wins)

Never paste a rounded-square OS App Icon tile (`rx="28"` with dark gradient box + outer glow) directly into a README header or documentation sidebar unless you are literally showcasing an OS desktop/mobile application.

| Asset Class | Geometry & Canvas | Where It Belongs | `readme-craft` Mode |
|---|---|---|---|
| **Frameless Brand Mark** *(README default)* | Transparent background (`fill="none"`), zero container box, zero glow, pure geometric vectors | GitHub `README.md` headers, horizontal lockups, docs sidebars, favicons | `--icon-mode brand-mark` or `--icon-mode mono-geek` |
| **Squircle App Icon** | Rounded-square surface tile (`128×128`) with calibrated Light/Dark container fill | macOS/Windows/iOS docks, Raycast/VS Code extension stores (`raycast/extensions`), desktop launchers | `--icon-mode app-icon` |
| **Zero-Logo Editorial H1** | Plain `# project-name` typography + 1-sentence value prop + immediate install command | Low-level CLIs, SDKs, and austere infrastructure tools (`anthropics/claude-code`, `openai/codex`, `astral-sh/uv`, `stripe/stripe-cli`) | `minimal-craft` or `portal-minimal` template |

> [!TIP]
> **When Zero-Logo H1 is stronger:** If a decorative icon adds zero recognition value (e.g., an internal CLI, single-purpose crate, or enterprise SDK), skip the logo entirely and let crisp typography, a copyable install command, or a quantified benchmark take the top 200 pixels.

### Rule 2: 2–4 Geometric Primitives & Disciplined Palette

Iconic developer marks achieve instant memorability through **2–4 crisp geometric primitives** and intentional negative space rather than intricate illustrations:

- **Two-Tone Solid Planes** (e.g., Supabase): Two overlapping geometric planes with a clear highlight/shadow value step that remains legible without outlines.
- **Monochrome + 1 Accent** (e.g., Vercel, Linear, Cursor, Biome): High-contrast neutral ink (`#0F172A` on GitHub Light `#ffffff`; `#F8FAFC` on GitHub Dark `#0d1117`) paired with at most **one** calibrated accent hue (`cyan`, `blue`, `emerald`, `violet`, `amber`, or `rose`).
- **Avoid:** Multi-stop rainbow gradients, hairline `< 1.5px` strokes that vanish at small sizes, and text baked inside a `32×32` mark.

### Rule 3: The `16×16px` Monochrome Silhouette Iron Rule

A brand mark fails if it only looks good at `512×512px`. Every logo must pass the **`16×16px` monochrome silhouette check** (favicon, browser tab, terminal prompt, and monochrome print):

- Strip all color down to solid black (`#000000`) on white and solid white (`#FFFFFF`) on black (`filter: brightness(0)` / `brightness(0) invert(1)`).
- Inspect side-by-side at **`128px`, `32px`, and `16px`** on both GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`).
- Verify automatically using `scripts/make_icon.py --gallery-html`:

```bash
python scripts/make_icon.py \
  --icon-mode brand-mark \
  --preset readme \
  --palette cyan \
  --surface both \
  --gallery-html .tmp/icon-gallery.html
```

Open `.tmp/icon-gallery.html` in a browser to inspect all 9 presets across `128px / 32px / 16px` Light/Dark grids and `brightness(0)` black/white silhouette tiles before committing.

### Rule 4: The 4-Asset Cohesive Brand Kit + Hero Cover Banner

A production repository needs **four coordinated brand assets** (plus an optional Hero Cover Banner), all derived from the same geometric mark and palette:

| # | Asset | Canonical Files | Dimensions & Notes |
|---:|---|---|---|
| 1 | **Frameless Brand Mark** | `brand-mark-light.svg`, `brand-mark-dark.svg`, `brand-mark-mono.svg` | `128×128` viewBox, transparent canvas; `mono` uses `currentColor` for docs/CLI embedding |
| 2 | **Squircle App Icon** | `app-icon-light.svg`, `app-icon-dark.svg` | `128×128` rounded tile strictly for OS docks, desktop launchers, and extension marketplaces |
| 3 | **Transparent Horizontal Lockup** | `lockup-light.svg`, `lockup-dark.svg` | `4:1` wide wordmark (Biome pattern: frameless mark + crisp typography, zero card border) |
| 4 | **`1280×640` PNG Social Preview** | `social-preview.svg` + **`social-preview.png` (`< 1 MB`)** | **Important:** GitHub *Settings → General → Social preview* **rejects `.svg` uploads** and requires a raster PNG/JPEG (`1280×640`, `< 1 MB`). Always rasterize with `--rasterize-png` or `--social-preview-png` |
| + | **Hero Cover Banner** *(optional)* | `cover-en-{light,dark}.svg`, `cover-zh-{light,dark}.svg` | `1200×300` or `1280×320` lightweight `< 10 KB` dual-theme vector banner (`21ar/open-ui` `1.3 KB` pattern; `Tencent/WeKnora` localized EN/ZH pattern) |

---

## 2. Ready-to-Run CLI Recipes (`readme-craft icon` & `readme-craft banner`)

All commands work via the unified `readme-craft` CLI or directly via `python scripts/...`.

### 2.1 Export the Complete 4-Asset Brand Kit + Rasterized `1280×640` PNG Social Preview

```bash
# Generates brand-mark-{light,dark,mono}.svg, app-icon-{light,dark}.svg,
# lockup-{light,dark}.svg, social-preview.svg, and social-preview.png (1280x640)
readme-craft icon \
  --preset readme \
  --palette cyan \
  --title "YourProject" \
  --subtitle "Fast, deterministic engineering toolkit" \
  --pills "Zero Deps,Dual Theme,MIT" \
  --kit-dir docs/assets \
  --rasterize-png
```

Need only the rasterized Social Preview PNG from an existing run?

```bash
readme-craft icon \
  --preset flow \
  --palette violet \
  --title "YourProject" \
  --subtitle "Ship clean READMEs without Camo timeouts" \
  --social-preview docs/assets/social-preview.svg \
  --social-preview-png docs/assets/social-preview.png \
  --png-scale 1
```

> [!NOTE]
> PNG rasterization uses local headless Chrome/Chromium/Edge, `rsvg-convert`, `resvg`, or `inkscape` (zero pip dependencies). Run `readme-craft doctor` to check which rasterizer is available on your machine.

### 2.2 Frameless Brand Mark vs. Monochrome Geek Mark vs. App Icon

```bash
# Default README Brand Mark (frameless, dual-theme <picture> pair)
readme-craft icon --icon-mode brand-mark --preset prism --palette blue \
  --surface both --label "YourProject" --out docs/assets/brand-mark

# Monochrome currentColor mark (Vercel / Linear / Cursor aesthetic)
readme-craft icon --icon-mode mono-geek --preset orbit --surface mono \
  --label "YourProject" --out docs/assets/brand-mark-mono.svg

# Squircle App Icon tile (OS dock / Raycast / VS Code extension store)
readme-craft icon --icon-mode app-icon --preset spark --palette emerald \
  --surface both --label "YourProject" --out docs/assets/app-icon
```

### 2.3 Localized Dual-Theme Hero Cover Banner (`1200×300` / `< 10 KB`)

```bash
# English Cover Banner (editorial-glass | blueprint-grid | minimal-mono | signal-wave)
readme-craft banner \
  --mode cover \
  --style editorial-glass \
  --theme both \
  --palette cyan \
  --preset readme \
  --lang en \
  --title "YourProject" \
  --subtitle "Deterministic developer workflows in one command" \
  --pills "Zero Deps,Dual Theme,MIT" \
  --out docs/assets/cover-en

# Chinese Cover Banner (calibrated CJK font stack & width metrics)
readme-craft banner \
  --mode cover \
  --style editorial-glass \
  --theme both \
  --palette cyan \
  --preset readme \
  --lang zh \
  --title "YourProject" \
  --subtitle "零依赖、确定性的开发者工作流工具套件" \
  --pills "零依赖,双主题,MIT" \
  --out docs/assets/cover-zh
```

### 2.4 Transparent `4:1` Lockup, Animated Install Pill & Sponsor Cards

```bash
# Frameless horizontal wordmark lockup (Biome 4:1 pattern)
readme-craft banner --mode lockup --theme both --palette blue --preset terminal \
  --title "YourCLI" --subtitle "Blazing-fast local runner" --out docs/assets/lockup

# Animated CSS terminal Install Pill (with prefers-reduced-motion guard)
readme-craft banner --mode install-pill --theme both --palette cyan \
  --command "uv tool install your-cli" --out docs/assets/install-pill

# Uniform 270x94 Sponsor Card (or Alma-style --placeholder CTA card)
readme-craft banner --mode sponsor-card --theme both --palette violet \
  --title "Acme Cloud" --subtitle "Managed edge compute" --pill "Gold Sponsor" \
  --monogram "AC" --href "https://example.com" --out docs/assets/sponsor-acme

readme-craft banner --mode sponsor-card --theme both --placeholder \
  --title "Become a Sponsor" --subtitle "Support open-source maintenance" \
  --out docs/assets/sponsor-placeholder
```

### 2.5 AI-Assisted Mascot / 2.5D Icon + Hybrid SVG Fusion

When building an expressive consumer or AI product where a custom mascot or 2.5D illustration fits better than pure geometry, use `make_icon.py`'s direct AI backends (`gpt-image`, `nano-banana`) or zero-API-key `--emit-prompt` handoff + `--from-image` SVG fusion:

```bash
# Emit a 32px-legible prompt for your host image generator (no API key needed)
readme-craft icon --emit-prompt --ai-style ip-mascot \
  --subject "minimalist origami owl holding a blueprint" --palette cyan

# Fuse generated PNG into Light/Dark SVG frames, crisp vector lockup & 16px QA gallery
readme-craft icon --from-image docs/assets/icon-art.png --surface both \
  --compose-mode framed --palette cyan --label "YourProject" \
  --title "YourProject" --subtitle "AI-native workspace" \
  --out docs/assets/icon --lockup-stem docs/assets/hero \
  --gallery-html .tmp/icon-gallery.html
```

---

## 3. Pre-Commit Brand QA Checklist

1. **Zero dark box on white README**: Confirm `brand-mark-light.svg` has `fill="none"` background (no dark squircle rectangle floating on `#ffffff`).
2. **16×16px silhouette pass**: Inspect `.tmp/icon-gallery.html` at `16px` in both Light/Dark and `brightness(0)` monochrome views.
3. **GitHub Social Preview is PNG**: Confirm `docs/assets/social-preview.png` is `1280×640` and `< 1 MB` before uploading in GitHub Repository Settings.
4. **Camo & CSP clean**: Run `readme-craft lint . --strict` to verify `<picture>` dark/light pairing, `prefers-reduced-motion` on animated banners, and zero external `<image>` or `@import` URLs.
