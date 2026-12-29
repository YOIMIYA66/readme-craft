# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.x     | Yes       |
| < 1.0   | No        |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

Instead, report them privately via [GitHub Security Advisories](https://github.com/YOIMIYA66/readme-craft/security/advisories/new). Include:

- A description of the vulnerability and its potential impact.
- Minimal reproduction steps, input files, or CLI commands.
- Affected `readme-craft` version and Python version.

You can expect an initial acknowledgement within 72 hours and a coordinated fix timeline once confirmed.

## Security Model & Attack Surface

- **Zero third-party runtime dependencies**: `readme-craft` runs exclusively on the Python 3.10+ standard library, keeping its supply-chain surface minimal.
- **Offline by default**: No network requests are made unless explicitly requested by the user (for example, `--check-links`, remote GitHub repository scoring, contributor/star-history API fetches, or opt-in AI image generation).
- **SVG & Camo safety**: Generated SVGs disallow `<script>`, inline `on*=` event handlers, external `<image href="https://...">`, and external `@import` webfonts.
