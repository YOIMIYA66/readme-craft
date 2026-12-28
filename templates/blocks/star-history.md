<!-- Optional Block: Star History (XKCD-style dual-theme chart) -->
<!-- Recommendation: Only enable once the repository has >= 50 stars and >= 2 weeks of growth; below that threshold the curve looks flat and adds vertical noise. -->

## Star History

### Option A: Date Axis (`type=date`, Default)

<a href="https://www.star-history.com/#<owner>/<repo>&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=<owner>/<repo>&type=date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=<owner>/<repo>&type=date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=<owner>/<repo>&type=date" width="100%" />
  </picture>
</a>

### Option B: Timeline Axis (`type=timeline`, Compare Milestones or Multiple Repos)

<a href="https://www.star-history.com/#<owner>/<repo>&Timeline">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=<owner>/<repo>&type=timeline&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=<owner>/<repo>&type=timeline" />
    <img alt="Star History Timeline Chart" src="https://api.star-history.com/svg?repos=<owner>/<repo>&type=timeline" width="100%" />
  </picture>
</a>

### Option C: 100% Self-Hosted Zero-Timeout Hand-Drawn SVG (Recommended for Reliability)

Eliminate external `api.star-history.com` rate limits and GitHub Camo timeouts completely by generating dual-theme sketchy SVGs via `scripts/make_star_history.py` (optionally refreshed weekly via `templates/blocks/update-star-history.yml`):

```bash
python scripts/make_star_history.py --repo <owner>/<repo> --theme both --out docs/assets/star-history
```

```html
<a href="https://github.com/<owner>/<repo>/stargazers">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/star-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/star-history-light.svg" />
    <img alt="Star History Chart" src="docs/assets/star-history-light.svg" width="100%" />
  </picture>
</a>
```

<!--
Notes & Troubleshooting:
1. When to enable: Wait until >= 50 stars so the chart shows meaningful momentum.
2. Rate-limits / Camo broken image: `api.star-history.com` occasionally hits GitHub API rate limits or Camo proxy timeouts (~4s).
   - Best fix: Use Option C (`scripts/make_star_history.py` + `templates/blocks/update-star-history.yml`) for zero-timeout self-hosted dual-theme SVGs.
   - Alternatively, wrap live embeds inside `<details><summary>Star History</summary>...</details>` so a slow upstream SVG never blocks above-the-fold rendering.
-->
