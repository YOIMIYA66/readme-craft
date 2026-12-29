<!-- Optional Block: One-Click MCP & Agent Install Bar (100% GFM-safe HTTPS redirectors) -->
<!-- Replace {{SERVER_NAME}}, {{BASE64_JSON}}, {{URL_ENCODED_JSON}}, and <owner>/<repo> before publishing. -->

## One-Click MCP Install

<p>
  <a href="https://cursor.com/install-mcp?name={{SERVER_NAME}}&config={{BASE64_JSON}}">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://cursor.com/deeplink/mcp-install-light.svg" />
      <source media="(prefers-color-scheme: light)" srcset="https://cursor.com/deeplink/mcp-install-dark.svg" />
      <img src="https://cursor.com/deeplink/mcp-install-dark.svg" height="32" alt="Install MCP server in Cursor" />
    </picture>
  </a>
  <a href="https://insiders.vscode.dev/redirect/mcp/install?name={{SERVER_NAME}}&config={{URL_ENCODED_JSON}}">
    <!-- Tip: replace with a self-hosted SVG via `readme-craft badges`, or keep `readme-craft:allow-shields` -->
    <img src="https://img.shields.io/badge/VS_Code-Install_MCP-0098FF?style=flat-square&logo=visualstudiocode&logoColor=white" height="32" alt="Install MCP server in VS Code" /> <!-- readme-craft:allow-shields -->
  </a>
  <a href="https://insiders.vscode.dev/redirect/mcp/install?name={{SERVER_NAME}}&config={{URL_ENCODED_JSON}}&quality=insiders">
    <img src="https://img.shields.io/badge/VS_Code_Insiders-Install_MCP-24BFA5?style=flat-square&logo=visualstudiocode&logoColor=white" height="32" alt="Install MCP server in VS Code Insiders" /> <!-- readme-craft:allow-shields -->
  </a>
  <a href="https://lmstudio.ai/install-mcp?name={{SERVER_NAME}}&config={{BASE64_JSON}}">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://files.lmstudio.ai/deeplink/mcp-install-light.svg" />
      <source media="(prefers-color-scheme: light)" srcset="https://files.lmstudio.ai/deeplink/mcp-install-dark.svg" />
      <img src="https://files.lmstudio.ai/deeplink/mcp-install-dark.svg" height="32" alt="Install MCP server in LM Studio" />
    </picture>
  </a>
</p>

<details>
<summary><strong>CLI one-liners, <code>mcpServers</code> JSON (Antigravity / Windsurf / Claude Desktop), and Goose</strong></summary>

### CLI One-Liners

```bash
# Claude Code
claude mcp add {{SERVER_NAME}} -- npx -y @<owner>/<repo>

# Codex CLI
codex mcp add {{SERVER_NAME}} -- npx -y @<owner>/<repo>

# Coding Agent Skill (Claude Code, Codex, Cursor, Antigravity)
npx skills add <owner>/<repo>
```

### Standard `mcpServers` JSON (Antigravity, Windsurf, Claude Desktop)

```json
{
  "mcpServers": {
    "{{SERVER_NAME}}": {
      "command": "npx",
      "args": ["-y", "@<owner>/<repo>"]
    }
  }
}
```

### Goose Extension URI

> [!NOTE]
> GitHub strips non-HTTP custom URI schemes from Markdown links, so copy and open this URI directly in your browser or terminal:

`goose://extension?cmd=npx&arg=-y&arg=%40<owner>%2F<repo>&id={{SERVER_NAME}}&name={{SERVER_NAME}}`

</details>
