<!-- Template: portal-minimal (English) | Big-tech ultra-minimalist portal inspired by vercel/next.js, anthropics/claude-code, raycast/extensions, and zed-industries/zed -->
<!-- Replace <owner>/<repo>, <project-name>, and asset placeholders before publishing. -->

<div align="center">

<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
    <img src="docs/assets/icon-light.svg" width="72" height="72" alt="<project-name> mark" />
  </picture>
</a>

<h1><project-name></h1>

<p>A fast, deterministic <code>&lt;domain&gt;</code> runtime built for local engineering and automated CI pipelines.</p>

<p>
  <a href="https://github.com/<owner>/<repo>/actions/workflows/ci.yml">
    <img src="https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg" alt="CI status" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="License: MIT" />
  </a>
</p>

<p>
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

</div>

## Quickstart

```bash
# Install
curl -LsSf https://github.com/<owner>/<repo>/releases/latest/download/install.sh | sh

# Initialize and verify
<project-name> init && <project-name> run --verify
```

## Resources

- **[Documentation](https://docs.<project-name>.dev)** — Installation guides, CLI reference, configuration schema, and migration notes.
- **[Examples](examples/)** — Minimal starter templates, CI workflows, and production integration patterns.
- **[Security & Privacy](SECURITY.md)** — Vulnerability reporting, data boundaries, and release provenance verification.
- **[Contributing & License](CONTRIBUTING.md)** — Development setup, pull request guidelines, and the [MIT License](LICENSE).
