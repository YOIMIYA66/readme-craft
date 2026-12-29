<!-- Optional Block: Honest Footnoted Comparison Matrix (+ Optional Dual-Theme Visual Chart) -->
<!-- Keep comparisons factual and include rows where <project-name> is currently ❌ or Planned to earn reader trust. -->

## Honest Comparison

| Capability | `<project-name>` | Tool A | Tool B |
| :--- | :---: | :---: | :---: |
| **Single static binary (zero runtime deps)** | ✅ | ❌ | ✅ |
| **Offline-first local execution** | ✅ | partial¹ | ✅ |
| **Interactive diff &amp; dry-run review** | ✅ | ✅ | ❌ |
| **Built-in cloud sync &amp; team billing** | ❌ | ✅ | partial² |
| **Plugin marketplace / GUI extensions** | Planned | ✅ | ❌ |

<sub>¹ Tool A requires an active account token for initial workspace indexing. ² Tool B supports self-hosted sync only via an external S3 bucket.</sub>

<!-- Optional: pair a dual-theme visual benchmark/comparison chart with a folded accessible text breakdown -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/comparison-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/comparison-light.svg" />
  <img src="docs/assets/comparison-light.svg" width="100%" alt="<project-name> feature and latency comparison chart" />
</picture>

<details>
<summary><strong>Accessible text breakdown &amp; evaluation notes</strong></summary>

- **Choose `<project-name>`** if you want a fast, local-first single binary with deterministic dry-run previews and zero cloud lock-in.
- **Choose Tool A** if you need hosted team billing and an existing plugin marketplace today.
- **Choose Tool B** if your team already standardizes on its legacy config format and does not need interactive diffs.

</details>
