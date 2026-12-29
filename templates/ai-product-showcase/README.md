<!-- Template: ai-product-showcase (English) | Best for AI agents, workflows, studios, and flagship developer products -->
<!-- Replace <owner>/<repo>, <project-name>, and asset placeholders before publishing. -->

<div align="center">

<!-- Dual-surface icon: generate via scripts/make_icon.py --surface both or upstream icon skill -->
<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
    <img src="docs/assets/icon-light.svg" width="84" height="84" alt="<project-name> icon" />
  </picture>
</a>

# <project-name>

**Build, evaluate, and ship reliable AI agent workflows from local prototype to production in minutes.**

<!-- Inline CTA links -->
<p>
  <a href="https://<project-name>.dev"><strong>Cloud</strong></a> ·
  <a href="#quickstart"><strong>Quickstart</strong></a> ·
  <a href="https://docs.<project-name>.dev"><strong>Docs</strong></a>
</p>

<!-- Lean Tier-1/2/3 badges (<= 6): GitHub native CI + flat.badgen.net release + self-hosted local SVGs (zero timeouts) -->
<p>
  <a href="https://github.com/<owner>/<repo>/actions/workflows/ci.yml">
    <img src="https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg" alt="CI status" />
  </a>
  <a href="https://github.com/<owner>/<repo>/releases">
    <img src="https://flat.badgen.net/github/release/<owner>/<repo>" alt="Latest release" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="License: MIT" />
  </a>
  <img src="docs/assets/badges/platform-cross-platform.svg" alt="Platform: macOS / Linux / Windows" />
  <img src="docs/assets/badges/runtime-local-first.svg" alt="Local-first runtime" />
</p>

<!-- Bilingual switcher -->
<p>
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<!-- Single-line anchor navigation -->
<p>
  <a href="#benchmark-proof">Benchmarks</a> ·
  <a href="#model--artifact-matrix">Models</a> ·
  <a href="#what-you-can-build">Features</a> ·
  <a href="#quickstart">Quickstart</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#security--data-boundary">Security</a> ·
  <a href="#citation">Citation</a>
</p>

<br />

<!-- Studio Narrative Hero Demo: generate via python scripts/make_gif.py --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/hero.svg (or --input recording.mp4 --out docs/assets/hero.gif) -->
<img src="docs/assets/hero.gif" width="840" alt="<project-name> studio narrative walkthrough demo" />

</div>

---

## Benchmark Proof

> [!TIP]
> **94.2% end-to-end task completion** at **3.8x lower token latency** compared to single-loop ReAct baselines on the public 500-task agent evaluation suite. [Read full benchmark methodology ->](docs/benchmarks.md)

| Metric | Baseline Agent | `<project-name>` | Delta |
| :--- | :---: | :---: | :---: |
| **Task Success Rate** | 71.4% | **94.2%** | **+22.8 pts** |
| **Median Latency (p50)** | 14.8 s | **3.9 s** | **3.8x faster** |
| **Token Cost / Task** | \$0.18 | **\$0.05** | **-72% cost** |
| **Deterministic Replay** | Manual | **Built-in** | **100% reproducible** |

## Model & Artifact Matrix

| Model / Artifact | Total / Active Params | Context | Hugging Face | ModelScope |
| :--- | :---: | :---: | :---: | :---: |
| **`<project-name>-8B`** | 8B / 8B (Dense) | 128K | [HF Repo](https://huggingface.co/<owner>/<project-name>-8B) | [ModelScope](https://modelscope.cn/models/<owner>/<project-name>-8B) |
| **`<project-name>-32B-MoE`** | 32B / 4B (MoE) | 256K | [HF Repo](https://huggingface.co/<owner>/<project-name>-32B-MoE) | [ModelScope](https://modelscope.cn/models/<owner>/<project-name>-32B-MoE) |
| **`<project-name>-Eval-Suite`** | 500 tasks (JSONL) | — | [HF Dataset](https://huggingface.co/datasets/<owner>/<project-name>-eval) | [ModelScope](https://modelscope.cn/datasets/<owner>/<project-name>-eval) |

## What You Can Build

### 1. Visual Multi-Agent Orchestration

Compose branching research, coding, and verification graphs without hand-wiring retry loops or fragile prompt glue. Every node streams typed outputs and checkpoints state automatically so long-running workflows resume cleanly after any interruption.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/feature-1-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/feature-1-light.png" />
  <img src="docs/assets/feature-1-light.png" width="100%" alt="Visual multi-agent workflow canvas" />
</picture>

### 2. Grounded Knowledge & Tool Execution

Connect local repositories, SQL databases, and sandboxed MCP tools with fine-grained read/write permission boundaries. Built-in citation tracking links every generated claim directly back to the exact file span or API response that produced it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/feature-2-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/feature-2-light.png" />
  <img src="docs/assets/feature-2-light.png" width="100%" alt="Grounded knowledge retrieval and sandboxed tool inspector" />
</picture>

### 3. Production Observability & Guardrails

Inspect every prompt diff, tool call latency, and schema validation check from a single local trace viewer. Enforce budget caps, PII redaction, and human-in-the-loop approval gates before any external side effect executes.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/feature-3-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/feature-3-light.png" />
  <img src="docs/assets/feature-3-light.png" width="100%" alt="Trace timeline and guardrail policy dashboard" />
</picture>

## Quickstart

Choose the onboarding path that fits your workflow: **Cloud / Binary** for instant exploration, **CLI** for local pipelines, or **SDK / Source** for custom embedding.

### Path 1: Hosted Cloud or Prebuilt Binary

Launch the self-contained local studio with Docker or start immediately on hosted Cloud:

```bash
docker run -d --name <project-name> -p 3000:3000 \
  -v <project-name>-data:/data \
  ghcr.io/<owner>/<repo>:latest
```

### Path 2: CLI Workspace

Install the standalone CLI and scaffold a runnable agent workflow in your repository:

```bash
uv tool install <project-name>
<project-name> init --template starter
<project-name> run workflows/research.yaml --verify
```

### Path 3: SDK & Source Build

Embed `<project-name>` directly inside your Python application:

```python
from project_name import Agent, Workflow

workflow = Workflow.from_file("workflows/research.yaml")
result = workflow.run(query="Audit release readiness", dry_run=True)
print(result.summary)
```

<details>
<summary><strong>Build from source (contributors & custom builds)</strong></summary>

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>
uv sync --dev
uv run pytest
```

</details>

### One-Click AI Agent Install Prompt

<details>
<summary>Copy-paste prompt for Claude Code, Codex, Cursor, or Antigravity</summary>

```text
Inspect my current OS and workspace, then install `<project-name>` from https://github.com/<owner>/<repo> using the least-privileged user-scoped method (prefer `uv tool install`, Homebrew, or Docker without global sudo).
Before running any command that modifies files outside this repository or requires elevated permissions, display the exact command and wait for my confirmation.
After installation, verify with `<project-name> --version` and `<project-name> --help` (read-only).
```

</details>

## Themes & Runtime States

<!-- Compact 3-column mini-GIF matrix: keep each cell GIF <= 350 KB -->
<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/assets/state-planning.gif" width="100%" alt="Planning and routing state" /><br />
      <sub><strong>Plan & Route</strong> · DAG decomposition</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/state-executing.gif" width="100%" alt="Sandboxed tool execution state" /><br />
      <sub><strong>Execute</strong> · Sandboxed tool calls</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/state-verified.gif" width="100%" alt="Verified diff and trace replay state" /><br />
      <sub><strong>Verify</strong> · Replayable trace & diff</sub>
    </td>
  </tr>
</table>

## Architecture

<!-- Dual-theme Archify SVG diagram: GitHub selects dark or light automatically -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/architecture-light.svg" />
  <img src="docs/assets/architecture-light.svg" width="100%" alt="<project-name> system architecture" />
</picture>

## Security & Data Boundary

| Capability / Surface | Leaves Your Machine? | Destination | User Control |
| :--- | :---: | :--- | :--- |
| **Local Workspace & Trace Store** | No | Local disk (`./.state/`) | Fully offline; zero background telemetry |
| **Local Model Inference (Ollama / vLLM)** | No | `127.0.0.1` loopback | Default for air-gapped & private repos |
| **Hosted Cloud / External LLM APIs** | Yes (opt-in) | Configured provider endpoint | Explicit API key + per-tool approval gate |

## Community

<!-- Replace with self-hosted SVGs once >= 50 stars (see templates/blocks/star-history.md & contributors-maintainers.md) -->
<a href="https://github.com/<owner>/<repo>/stargazers">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/star-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/star-history-light.svg" />
    <img src="docs/assets/star-history-light.svg" width="100%" alt="Star History Chart" />
  </picture>
</a>

<a href="https://github.com/<owner>/<repo>/graphs/contributors">
  <img src="docs/assets/contributors.svg" width="100%" alt="Project contributors" />
</a>

## Citation

<details>
<summary><strong>Cite <code>&lt;project-name&gt;</code> in academic or technical work (BibTeX)</strong></summary>

```bibtex
@software{project_name_2026,
  author       = {<owner> and Contributors},
  title        = {<project-name>: Deterministic Multi-Agent Workflow Studio},
  year         = {2026},
  url          = {https://github.com/<owner>/<repo>},
  version      = {1.0.0}
}
```

</details>

## License

Code is licensed under the [MIT License](LICENSE). See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
