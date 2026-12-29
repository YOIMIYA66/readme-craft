## Summary

<!-- Briefly describe what this PR changes and why. -->

## Verification Checklist

- [ ] `python -m unittest discover -s tests -v` passes
- [ ] `python scripts/lint_readme.py . --strict` passes
- [ ] Bilingual parity maintained (`README.md` / `README.zh-CN.md` or templates, if applicable)
- [ ] Zero new third-party runtime dependencies (`dependencies = []`)
- [ ] Pre-publish sanitization verified (no local paths, personal emails, tokens, or secrets in diff)
- [ ] Clean-room MIT licensing preserved
