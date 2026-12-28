# Contributing to `readme-craft`

Contributions are welcome! Please follow these core engineering principles so `readme-craft` stays portable, fast, and legally clean.

## Core Principles

1. **Zero third-party runtime dependencies**: Every script under `scripts/` and `readme_craft/` must use Python 3.10+ standard library only so users can copy any single file or run `uvx`/`pip install` with zero dependency tree.
2. **Clean-room MIT licensing**: Never copy code, prompts, or SVG paths from GPL/AGPL repositories or repositories without an explicit OSI-approved license. Credit inspirations in `docs/UPSTREAM_ECOSYSTEM.md`.
3. **Camo & CSP safety**: Every generated or committed SVG must contain zero `<script>`, zero inline `on*=` event handlers, zero external `<image href="https://...">`, and zero external `@import` webfonts.
4. **Bilingual parity**: New templates under `templates/<style>/` should include both `README.md` (English) and `README.zh-CN.md` (Simplified Chinese).

## Local Verification

Run both commands before opening a pull request:

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
```

## Submitting Changes

- Use Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
- Verify `git diff` contains zero local machine paths, personal emails, or secrets.
- Include unit tests in `tests/test_toolkit.py` for any new CLI flags, generators, or lint rules.
