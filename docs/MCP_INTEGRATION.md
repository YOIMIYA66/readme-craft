# MCP Server & Agent Skill Integration Guide

Connect **`readme-craft mcp`** (zero-dependency Python 3.10+ stdio JSON-RPC 2.0 MCP server) or the **`readme-craft` Agent Skill** to your AI coding client so agents can audit, score, lint, safely fix, and generate Camo-safe dual-theme README assets directly inside your workflow.

---

## Prerequisites & Verification

Install the zero-dependency CLI (requires only Python 3.10+ stdlib):

```bash
# From PyPI (installs the `readme-craft` CLI command):
pip install readme-craft-kit

# Smoke-test the MCP tool catalog (exits 0 with 8 JSON tool definitions):
readme-craft mcp --list-tools
```

> **Running from a local clone without `pip install`?** Replace `"command": "readme-craft", "args": ["mcp"]` in any snippet below with `"command": "python", "args": ["<path-to-readme-craft>/scripts/mcp_server.py"]`.

---

## Client Configuration

### Cursor

Add `.cursor/mcp.json` in your project root (or `~/.cursor/mcp.json` globally):

```json
{
  "mcpServers": {
    "readme-craft": {
      "command": "readme-craft",
      "args": ["mcp"]
    }
  }
}
```

> [!NOTE]
> **Safe HTTPS Redirect Note for GitHub READMEs:** Never embed raw `cursor://` or `vscode:` deep-link URLs in a public GitHub `README.md` — GitHub's Markdown sanitizer strips custom URI schemes and turns the link into dead text. If you add a one-click install button to a README, always use Cursor's HTTPS redirect (`https://cursor.com/install-mcp?...`) or provide a copyable JSON/CLI snippet. `readme-craft lint` flags stripped custom URI schemes automatically (`link/custom-uri-stripped`).

---

### Claude Code

Register the stdio MCP server in one command:

```bash
# Project-scoped (writes .mcp.json) or user-scoped (--scope user)
claude mcp add readme-craft -- readme-craft mcp

# Verify registration
claude mcp list
```

---

### Codex CLI

Add a `[mcp_servers.readme-craft]` block to `~/.codex/config.toml`:

```toml
[mcp_servers.readme-craft]
command = "readme-craft"
args = ["mcp"]
```

---

### VS Code

Add `.vscode/mcp.json` to your workspace:

```json
{
  "servers": {
    "readme-craft": {
      "type": "stdio",
      "command": "readme-craft",
      "args": ["mcp"]
    }
  }
}
```

---

### Antigravity

Install the bundled **Agent Skill** (`SKILL.md`, `scripts/`, `templates/`, `docs/`):

```bash
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft
```

To also expose the 8 structured tools over MCP in Antigravity, add `readme-craft` to your MCP server configuration (`~/.gemini/antigravity/mcp_config.json`):

```json
{
  "mcpServers": {
    "readme-craft": {
      "command": "readme-craft",
      "args": ["mcp"]
    }
  }
}
```

---

### Cross-CLI Agent Skill (`npx skills add`)

Prefer the lightweight `SKILL.md` workflow across **Antigravity, Claude Code, Codex CLI, Cursor, and OpenCode**? Install the skill directly via `skills` CLI or `git clone`:

```bash
# Cross-CLI Agent Skill installer
npx skills add YOIMIYA66/readme-craft

# Or universal manual clone (~/.agents/skills)
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft
```

Use **Agent Skill + MCP together** for the best experience: the Skill provides templates, visual craft guidelines, and decision trees, while the MCP server provides deterministic, zero-shell tool calls for scoring, linting, safe fixes, and SVG generation.

---

## Tool Catalog & Safety Boundaries

`readme-craft mcp` exposes **8 tools** designed around a strict read-only-first safety boundary. Six tools are non-mutating by default, and both `fix_readme` and `setup_ci` enforce `dry_run=true` unless a caller explicitly opts into writes:

| Tool | Default Mode | Disk Writes | Network Access | Purpose |
| :--- | :---: | :--- | :--- | :--- |
| **`scan_repo`** | **Read-only** | Never | None | Extract ground-truth manifests, license, runtime, CI workflows, and real install channels (`probe_cli=true` runs `--help` on detected local binaries). |
| **`score_readme`** | **Read-only** | Never | Local: none · Remote `owner/repo`: GitHub API + raw files | Compute 0–100 README Health & Conversion Score across 6 dimensions with ranked Top Fixes and optional Markdown scorecard. |
| **`compare_readmes`** | **Read-only** | Never | Local: none · Remote `owner/repo`: GitHub API + raw files | Compare two local paths or remote GitHub `owner/repo` targets head-to-head across all 6 dimensions with score delta, per-dimension winners, and optional Markdown table. |
| **`lint_readme`** | **Read-only** | Never | None (offline L1/L2 + Archify freshness) | Run strict link, anchor, `<picture>`, Camo/CSP SVG, badge timeout, bilingual parity, and pre-publish sanitization checks. |
| **`fix_readme`** | **Dry-run (`dry_run=true`)** | **Only when `dry_run=false` is explicitly passed** | None | Safely apply mechanical fixes (`shields`, `motion`, `sync`, `llms`) with Before→After score delta; never rewrites user prose. |
| **`setup_ci`** | **Dry-run (`dry_run=true`)** | **Only when `dry_run=false` is explicitly passed** | None | Scaffold `.github/workflows/readme-audit.yml` (sticky PR comments) and `.pre-commit-config.yaml` without clobbering existing configs unless `force=true`. |
| **`generate_banner`** | **Read-only (returns SVG strings)** | **Only when `out_stem` is explicitly passed** | None | Generate `< 10 KB` dual-theme Cover Banners, transparent Lockups, animated Install Pills, or Sponsor Cards + `<picture>` Markdown snippet. |
| **`generate_brand_mark`** | **Read-only (returns SVG strings)** | **Only when `out_stem` is explicitly passed** | None | Generate frameless Brand Marks, Mono-Geek icons, or squircle App Icons + `<picture>` Markdown snippet. |

---

## Quick Protocol Smoke Test

Verify raw JSON-RPC 2.0 stdio framing directly from any shell:

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05"}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n' \
  | readme-craft mcp
```

Expected output: two single-line JSON-RPC 2.0 responses (for `id: 1` and `id: 2`), zero response for `notifications/initialized`, and empty `stderr`.
