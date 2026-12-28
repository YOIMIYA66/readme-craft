<!-- Optional Block: llms.txt Starter + 2-Line README Callout -->
<!-- Place `llms.txt` at the repository root so AI agents and doc crawlers discover high-signal context quickly. -->

## 1. Two-Line README Callout

Paste near the top of `README.md` (right below the Hero or divider):

```markdown
> [!NOTE]
> Using an AI coding agent? Point it to [`llms.txt`](llms.txt) for concise architecture, CLI flags, and verified commands.
```

---

## 2. Starter `llms.txt` Template

Save as `llms.txt` in your repository root:

```markdown
# <project-name>

> One-sentence summary of what <project-name> does, its core constraint (e.g. offline-first, zero dependencies), and target runtime.

## Quick Facts

- Repository: https://github.com/<owner>/<repo>
- License: MIT
- Primary entry point: `src/<pkg>/cli.py` (or `cmd/<app>/main.go`)
- Safe inspection command: `<project-name> --help` / `<project-name> init --dry-run`

## Core Docs

- [README](README.md): Overview, install commands, and quickstart
- [CLI Reference](docs/cli.md): All subcommands, flags, and exit codes
- [Architecture](docs/architecture.md): Module boundaries and data flow
- [Security & Trust Model](SECURITY.md): Permissions, network usage, and reporting

## Key Constraints for Agents

- Prefer `--dry-run` before mutating user files.
- Do not bypass validation or suppress errors in generated configurations.
- Verify all changes with `<test-command>` before concluding.
```
