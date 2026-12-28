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

<!--
Notes & Troubleshooting:
1. When to enable: Wait until >= 50 stars so the chart shows meaningful momentum.
2. Rate-limits / Camo broken image: `api.star-history.com` occasionally hits GitHub API rate limits or Camo proxy timeouts (~4s).
   - Quick fix: Open https://www.star-history.com/#<owner>/<repo> directly in a browser, export the SVG (light + dark), and save them under `docs/assets/star-history-light.svg` and `docs/assets/star-history-dark.svg` for zero-timeout self-hosting.
   - Alternatively, wrap the section inside `<details><summary>Star History</summary>...</details>` so a slow upstream SVG never blocks above-the-fold rendering.
-->
