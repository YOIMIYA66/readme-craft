# Upstream Ecosystem, Routing & Attribution

`readme-craft` deliberately avoids reinventing specialized upstream tools. Instead, it acts as a cohesive README workflow layer that **delegates to best-in-class upstream Skills when they shine**, and provides **zero-dependency Python 3 fallback scripts** for deterministic offline generation and CI gating.

---

## 1. When to Delegate Upstream vs. Use Built-In Scripts

| Asset / Need | Recommended Upstream | License | Built-In `readme-craft` Alternative |
| :--- | :--- | :---: | :--- |
| **Architecture, workflow, sequence, dataflow, lifecycle, ERD, tree, class, timeline & waterfall diagrams + Stories + 107 Brand Marks** | **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** (`export-svg`, `story svg/video/stage`, `brands`, `draft`, `code-analysis drift`) | Apache-2.0 | Wrapped via `scripts/archify_bridge.py` (template→preset auto-mapping, Story-to-GIF bridge, Camo audit, freshness check & `<picture>` emitter) |
| **IP Mascot & luminous 2.5D App Icon PNGs** (GPT Image / Nano Banana 3 + SVG fusion) | **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** | MIT | Built-in `scripts/make_icon.py` (`--backend gpt-image\|nano-banana`, `--emit-prompt` agent handoff, and `--from-image` AI-artwork + Light/Dark SVG fusion with 32×32 `--gallery-html`) |
| **Full design-system-matched UI icon packs** (React / Vue / Svelte / SVG matching CSS tokens) | **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | MIT | `scripts/init_readme.py` borrows repo-metadata scanning; delegate multi-icon UI packs directly to `generate-icons` |
| **Multi-variant geometric SVG logo exploration** | Inspired by **[`op7418/logo-generator-skill`](https://github.com/op7418/logo-generator-skill)** *(reference only; no upstream license file)* | Unlicensed (reference only) | 100% clean-room `scripts/make_icon.py` (9 presets, Light+Dark `--surface`, `--gallery-html` variant picker & `--social-preview`) |
| **Standard brand & UI 24×24 vector icons** | **[`simple-icons/simple-icons`](https://github.com/simple-icons/simple-icons)** (brand marks) & **[`lucide-icons/lucide`](https://github.com/lucide-icons/lucide)** (UI icons) | CC0-1.0 / ISC | `scripts/make_badges.py` includes 20 clean-room built-in dev icons (`--icon terminal|shield|...`) and accepts any local `.svg` via `--icon path/to/icon.svg` |
| **Self-hosted Maintainers & Contributors SVG walls** | Concept inspired by **[`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)** *(AGPL-3.0 reference only)* | AGPL-3.0 (reference only) | Clean-room MIT `scripts/make_contributors.py` (circular `<clipPath>`, compact base64 avatars, incremental `data-login` cache) |
| **Hand-drawn XKCD-style Star History charts** | **[`star-history/star-history`](https://github.com/star-history/star-history)** (`api.star-history.com/svg`) | MIT | Both live `<picture>` embed (`templates/blocks/star-history.md`) AND 100% offline self-hosted `scripts/make_star_history.py` |
| **Reproducible terminal GIF recordings & Studio Hero Stages** | **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** · framed stage & media budget concept inspired by **`rullerzhou-afk/clawd-on-desk`** | MIT / Reference | 5 studio recipes in `templates/demos/` + `scripts/make_gif.py` (2-pass FFmpeg `palettegen` GIF optimizer & zero-dep 1040×500 Studio Narrative Stage SVG) |

---

## 2. How to Pair Upstream Icon Skills with `readme-craft`

1. **Need an expressive Mascot or contemporary 2.5D App Icon for a flagship app?**
   - Install [`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill), run its 3-direction × 2-variant workflow with a top-tier image model, save the winning square PNG as `docs/assets/icon.png` (resize to 256×256 for lean git weight), and embed `<img src="docs/assets/icon.png" width="96" alt="..." />`.
2. **Need an instant, zero-API, pure-vector geometric logo + 1280×640 Social Preview?**
   - Run `python scripts/make_icon.py --surface both --gallery-html .tmp/gallery.html --palette cyan` to compare all 9 presets at **128px, 64px, and 32px** on Light & Dark surfaces, then export your chosen mark + `--social-preview docs/assets/social-preview.svg`.
3. **Need a full custom UI icon set matching your Tailwind/CSS tokens?**
   - Install [`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons) to derive an `icon-style.json` from your repo's tokens.

---

## 3. Clean-Room & License Hygiene Policy

`readme-craft` is licensed under the **MIT License**. To keep downstream users legally safe:
- **Never copy code, prompts, or SVG paths** from GPL/AGPL repositories or repositories without an explicit OSI-approved license.
- Built-in icons in `scripts/make_badges.py` and geometric presets in `scripts/make_icon.py` are authored clean-room from scratch.
- Third-party brand marks belong in user repositories via official vendor assets or CC0-licensed `simple-icons` SVGs passed to `--icon <file.svg>`.
