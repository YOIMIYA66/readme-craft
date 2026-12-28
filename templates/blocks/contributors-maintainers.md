<!-- Optional Block: Maintainers & Contributors Wall -->
<!-- Choose either Self-Hosted SVG (zero runtime dependency, Camo-safe) or Zero-Setup contrib.rocks. -->

## Maintainers & Contributors

### Option A: Self-Hosted SVG Wall (Recommended)

Generate self-hosted, base64-embedded SVGs locally or via GitHub Actions (see `templates/blocks/update-contributors.yml`):

```bash
# 1. Maintainers card grid (from maintainers.json)
python scripts/make_contributors.py --input maintainers.json --mode maintainers --out docs/assets/maintainers.svg

# 2. Contributors wall (automatically excludes [bot] accounts)
python scripts/make_contributors.py --repo <owner>/<repo> --mode grid --theme both --out docs/assets/contributors.svg
```

Embed in `README.md`:

```html
<p align="center">
  <img src="docs/assets/maintainers.svg" width="660" alt="Maintainers" />
</p>

<a href="https://github.com/<owner>/<repo>/graphs/contributors">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/contributors-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/contributors-light.svg" />
    <img src="docs/assets/contributors-light.svg" width="100%" alt="Contributors" />
  </picture>
</a>
```

### Option B: Zero-Setup One-Liner (`contrib.rocks`)

```html
<a href="https://github.com/<owner>/<repo>/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=<owner>/<repo>" alt="Contributors" />
</a>
```

<!-- Comparison: When to use which -->
| Approach | Runtime Reliability | Bot Filtering & Roles | Setup Effort |
| :--- | :--- | :--- | :--- |
| **Self-Hosted (`make_contributors.py`)** | 100% immune to third-party outages & Camo timeouts | Built-in `[bot]` exclusion, custom `--exclude`, maintainer roles, light/dark themes | Run script or add weekly Action |
| **External (`contrib.rocks`)** | Depends on external service + GitHub Camo cache | Standard GitHub contributor list only | Single `<img>` line, zero CI |
