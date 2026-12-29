# Upstream Ecosystem, Routing & Attribution

`readme-craft` deliberately avoids reinventing specialized upstream tools. Instead, it acts as a cohesive README engineering layer that **delegates to best-in-class upstream Skills and CLIs when they shine**, and provides **zero-dependency Python 3 fallback scripts** for deterministic offline generation and strict CI gating.

---

## 1. When to Delegate Upstream vs. Use Built-In Scripts

| Asset / Need | Recommended Upstream | License (SPDX) | Built-In `readme-craft` Alternative / Integration |
| :--- | :--- | :---: | :--- |
| **Architecture, workflow, sequence, dataflow, lifecycle, ERD, tree, class, timeline & waterfall diagrams + Stories + 107 Brand Marks** | **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** (`export-svg`, `story svg/video/stage`, `brands`, `draft`) | `Apache-2.0` | Wrapped via `scripts/archify_bridge.py` (`readme-craft archify`: 7-template preset mapping, Story-to-GIF bridge, Camo audit, `.archify/` + `docs/archify/` freshness check) |
| **Code & terminal screenshots (SVG / PNG / WebP)** | **[`charmbracelet/freeze`](https://github.com/charmbracelet/freeze)** | `MIT` | Delegate static syntax-highlighted code/command snapshots to `freeze`; use `readme-craft gif --stage-svg` for animated multi-act narrative stages |
| **Reproducible terminal GIF recordings (`.tape`)** | **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** | `MIT` | 5 studio `.tape` & stage recipes in `templates/demos/` + `scripts/make_gif.py` (`readme-craft gif` for GIF/WebP/MP4 optimization) |
| **Asciinema `.cast` to GIF conversion** | **[`asciinema/agg`](https://github.com/asciinema/agg)** *(external CLI delegation ONLY — never vendor code)* | **`GPL-3.0`** | Invoke user-installed `agg` CLI externally to render `.cast` → `.gif`, then optimize size with `readme-craft gif --input out.gif --profile hero` |
| **High-speed CI link checker** | **[`lycheeverse/lychee`](https://github.com/lycheeverse/lychee)** | `Apache-2.0` | `readme-craft lint --check-links` covers quick L3 README probes; delegate full multi-doc/site link audits in CI to `lychee` |
| **Automated multi-language README i18n** | **[`lingodotdev/lingo.dev`](https://github.com/lingodotdev/lingo.dev)** | `Apache-2.0` | Pair `lingo.dev` for 3+ language translation pipelines; `readme-craft lint` verifies EN/ZH backlink, heading, and code-block parity |
| **Optional Node JSX → font-outlined SVG generator** | **[`vercel/satori`](https://github.com/vercel/satori)** | `MPL-2.0` | Built-in zero-dependency `scripts/make_banner.py` (`readme-craft banner`) covers `< 10 KB` Cover Banners, Lockups, Install Pills & Sponsor Cards offline; delegate custom React/JSX web-font graphics to `satori` |
| **IP Mascot & luminous 2.5D App Icon PNGs** | **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** | `MIT` | Built-in `scripts/make_icon.py` (`readme-craft icon` with `--backend gpt-image\|nano-banana`, `--emit-prompt`, `--from-image` SVG fusion, 4-asset `--kit-dir`, and `16px` silhouette `--gallery-html`) |
| **Full design-system-matched UI icon packs** | **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | `MIT` | Delegate multi-icon React/Vue/Svelte component icon packs directly to `generate-icons` |
| **Multi-variant geometric SVG logo exploration** | Inspired by **[`op7418/logo-generator-skill`](https://github.com/op7418/logo-generator-skill)** *(reference only; no upstream license file)* | Unlicensed (reference only) | 100% clean-room `scripts/make_icon.py` (9 presets, frameless `brand-mark` / `mono-geek` / `app-icon`, `--gallery-html`, `--kit-dir`, `--rasterize-png`) |
| **Standard brand & UI 24×24 vector icons** | **[`simple-icons/simple-icons`](https://github.com/simple-icons/simple-icons)** & **[`lucide-icons/lucide`](https://github.com/lucide-icons/lucide)** | `CC0-1.0` / `ISC` | `scripts/make_badges.py` ships 20 clean-room built-in dev icons and accepts any local `.svg` via `--icon path/to/icon.svg` |
| **Self-hosted Maintainers & Contributors SVG walls** | Concept inspired by **[`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)** *(reference only)* | `AGPL-3.0` (reference only) | Clean-room MIT `scripts/make_contributors.py` (`--merge-extra .all-contributorsrc`, `--show-types`, `--emit-markdown`, incremental cache) |
| **Hand-drawn XKCD-style Star History charts** | **[`star-history/star-history`](https://github.com/star-history/star-history)** | `MIT` | Both live `<picture>` embed (`templates/blocks/star-history.md`) and 100% offline self-hosted `scripts/make_star_history.py` |
| **Optional Tier-3 Momentum & Trending Rank Cards** | **[`upstar.dev`](https://upstar.dev)** & **[`trendshift.io`](https://trendshift.io)** | SaaS (external badge) | Optional Tier-3 social-proof embed only; **Camo availability caveat:** external SaaS SVGs can intermittently time out on GitHub Camo — never place them in critical hero positions |

---

## 2. Avoid External Serverless Hero Generators in Production READMEs

> [!WARNING]
> **Do NOT use external serverless hero/typing SVG endpoints** such as `kyechan99/capsule-render` (`capsule-render.vercel.app`) or `DenverCoder1/readme-typing-svg` (`readme-typing-svg.demolab.com`) in production repository READMEs.

Why:
- GitHub proxies every external `<img>` through `camo.githubusercontent.com` with strict upstream timeouts. Cold starts, free-tier throttling, or regional hiccups on third-party serverless hosts return **`502` / `504` errors**, replacing your hero header with a broken-image icon.
- `scripts/lint_readme.py` actively flags flaky external widget hosts (`badge/flaky-external`).

**Use self-hosted `readme-craft banner` instead:**
```bash
# Generates < 10 KB zero-timeout dual-theme Cover Banners (en or zh)
readme-craft banner --mode cover --style editorial-glass --theme both \
  --title "YourProject" --subtitle "Deterministic workflows" --out docs/assets/cover-en

# Generates a self-hosted CSS-animated Install Pill (with prefers-reduced-motion)
readme-craft banner --mode install-pill --theme both \
  --command "uv tool install your-cli" --out docs/assets/install-pill
```

---

## 3. Clean-Room & License Hygiene Policy

`readme-craft` is licensed under the **MIT License**. To keep downstream repositories legally safe:

- **Never copy or vendor code, prompts, or SVG paths** from `GPL-3.0` (`asciinema/agg`), `AGPL-3.0` (`rullerzhou-afk/clawd-on-desk`), or unlicensed repositories. Interoperate with `GPL-3.0` tools strictly via external CLI delegation.
- Built-in icons in `scripts/make_badges.py`, geometric presets in `scripts/make_icon.py`, and banner layouts in `scripts/make_banner.py` are authored clean-room from scratch.
- Third-party brand marks belong in user repositories via official vendor assets, Archify's offline brand registry (`readme-craft archify brands`), or `CC0-1.0` `simple-icons` SVGs passed to `--icon <file.svg>`.
