<!-- Optional Block: Quantified Benchmark Proof (Headline Metric + Archify Waterfall + Table + Reproducible Methodology) -->
<!-- Replace placeholder numbers only with measured, reproducible results from your own benchmark suite. -->

## Benchmark Proof

> [!TIP]
> **29.7x faster cold runs** and **122.5x faster warm cache hits** compared to the legacy baseline on a 1,000-file repository, using **10.8x less peak memory**.

<!-- Dual-theme Archify waterfall chart (generate with archify export-svg --theme both) -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmark-waterfall-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/benchmark-waterfall-light.svg" />
  <img src="docs/assets/benchmark-waterfall-light.svg" width="100%" alt="<project-name> latency waterfall benchmark" />
</picture>

| Workload | Baseline | `<project-name>` | Speedup / Delta |
| :--- | :---: | :---: | :---: |
| **Cold Run (empty cache)** | 18.4 s | **0.62 s** | **29.7x faster** |
| **Warm Run (cached graph)** | 4.9 s | **0.04 s** | **122.5x faster** |
| **Peak Memory (RSS)** | 412 MB | **38 MB** | **-90.8% RAM** |
| **Task Accuracy / Pass Rate** | 71.4% | **94.2%** | **+22.8 pts** |

<details>
<summary><strong>Reproducible Benchmark Methodology</strong></summary>

- **Hardware:** 8-core CPU, 16 GB RAM, NVMe SSD (macOS / Linux runner)
- **Dataset:** Public 1,000-file synthetic monorepo (`benchmarks/fixtures/monorepo-1k`)
- **Runs:** Median of 10 runs after 2 warm-up iterations using `hyperfine`

```bash
hyperfine --warmup 2 --runs 10 \
  "legacy-tool run --all" \
  "<project-name> run --all"
```

</details>
