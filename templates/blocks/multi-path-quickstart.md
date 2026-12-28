<!-- Optional Block: Multi-Path Quickstart (Cloud / Binary · CLI · SDK / Source in <details>) -->
<!-- Lets evaluators pick the lowest-friction entry point without scrolling past walls of build flags. -->

## Quickstart

### Path 1: Hosted Cloud or Prebuilt Container

Try `<project-name>` immediately on [Cloud](https://<project-name>.dev) or launch the self-contained container locally:

```bash
docker run -d --name <project-name> -p 3000:3000 \
  -v <project-name>-data:/data \
  ghcr.io/<owner>/<repo>:latest
```

### Path 2: Standalone CLI

Install the user-scoped CLI and run a non-destructive preflight in your workspace:

```bash
# macOS / Linux (Homebrew) or Python (uv)
brew install <owner>/tap/<project-name>
# uv tool install <project-name>

<project-name> init --dry-run
<project-name> run --verify
```

### Path 3: SDK & Source Build

Import `<project-name>` directly in your application code:

```python
from project_name import Client

client = Client()
report = client.run(target=".", dry_run=True)
print(report.status)
```

<details>
<summary><strong>Build from source (contributors & custom toolchains)</strong></summary>

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>
uv sync --dev
uv run pytest
```

</details>
