<!-- 模板：cli-launchpad（简体中文）| 适用于高性能 CLI、开发者运行时、Shell 工具与终端实用程序 -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位资源路径。 -->

<div align="center">

<!-- 双主题图标 / 标识 -->
<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
    <img src="docs/assets/icon-light.svg" width="80" height="80" alt="<project-name> 图标" />
  </picture>
</a>

# <project-name>

**极速、单一二进制的现代化 CLI，用一条确定性命令替代繁琐缓慢的多工具链。**

<!-- 精简徽章（<= 5 枚）：GitHub 原生 CI + flat.badgen.net 发布版本 + 本地自托管 SVG（零超时） -->
<p>
  <a href="https://github.com/<owner>/<repo>/actions/workflows/ci.yml">
    <img src="https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg" alt="CI 状态" />
  </a>
  <a href="https://github.com/<owner>/<repo>/releases">
    <img src="https://flat.badgen.net/github/release/<owner>/<repo>" alt="最新版本" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="开源协议：MIT" />
  </a>
  <img src="docs/assets/badges/platform-cross-platform.svg" alt="支持平台：macOS / Linux / Windows" />
  <img src="docs/assets/badges/dependencies-zero.svg" alt="零运行时依赖" />
</p>

<!-- 双语切换 -->
<p>
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<br />

<!-- 首屏 VHS 终端录屏（生成命令：vhs templates/demos/vhs-studio-hero.tape） -->
<!-- 提示：也可替换为 GitHub 拖拽上传的 MP4 <video> 资源以获得 60fps 清晰度。 -->
<img src="docs/assets/demo.gif" width="820" alt="<project-name> 终端操作演示" />

</div>

---

## 核心亮点

- **冷启动提速 10–100 倍**：内置并行依赖解析与全局内容寻址缓存（[查看性能基准](#性能基准)）。
- **单一静态二进制**：零运行时依赖，原生覆盖 macOS、Linux 与 Windows（[5 秒完成安装](#安装方式)）。
- **流畅交互式终端与快捷键**：支持即时模糊检索与非破坏性 `--dry-run` 预览（[查看交互式演示](#交互式命令演示)）。
- **开箱即用的 CI 集成**：原生输出结构化 JSON、SARIF 与确定性退出码（[查看工作流与架构](#工作流与架构)）。

## 使用场景与入口

| 使用形态 | 入口命令 | 适用场景 | 参考文档 |
| :--- | :--- | :--- | :--- |
| **CLI 命令行管线** | `<project-name> run --verify` | 本地确定性构建与 CI 自动化检查 | [CLI 命令参考](docs/cli.md) |
| **交互式终端 TUI** | `<project-name> run --watch` | 实时差异预览与模糊检索目标 | [交互式命令演示](#交互式命令演示) |
| **AI 编程助手 Skill** | `npx skills add <owner>/<repo>` | 接入智能体工作流与 MCP 工具调用 | [Agent 集成指南](docs/agents.md) |

## 性能基准

<!-- 双主题 Archify 瀑布图性能基准 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmark-waterfall-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/benchmark-waterfall-light.svg" />
  <img src="docs/assets/benchmark-waterfall-light.svg" width="100%" alt="<project-name> 冷启动与热缓存延迟基准对比" />
</picture>

| 测试场景（1,000 文件工作区） | 传统工具 | `<project-name>` | 加速比 |
| :--- | :---: | :---: | :---: |
| **冷启动（空缓存）** | 18.4 s | **0.62 s** | **29.7x** |
| **热运行（命中缓存）** | 4.9 s | **0.04 s** | **122.5x** |
| **峰值内存占用（RSS）** | 412 MB | **38 MB** | **降低 10.8x** |

## 安装方式

### macOS 与 Linux

```bash
curl -LsSf https://github.com/<owner>/<repo>/releases/latest/download/install.sh | sh
```

### Windows（PowerShell）

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://github.com/<owner>/<repo>/releases/latest/download/install.ps1 | iex"
```

### Homebrew、Python（`uv`）或 Cargo

```bash
# Homebrew
brew install <owner>/tap/<project-name>

# uv / pip
uv tool install <project-name>

# Cargo
cargo install --locked <project-name>
```

### AI 编程助手 Skill 安装

```bash
# 直接为 Claude Code、Codex、Cursor 或 Antigravity 安装 Skill
npx skills add <owner>/<repo>
```

<details>
<summary><strong>更多包管理器（Scoop、WinGet、Nix、Arch AUR）</strong></summary>

```bash
# Windows (Scoop)
scoop install <project-name>

# Windows (WinGet)
winget install --id <owner>.<project-name> -e

# Nix (flakes)
nix profile install github:<owner>/<repo>

# Arch Linux (AUR)
paru -S <project-name>
```

</details>

## 交互式命令演示

在任意代码仓库中快速上手：

```bash
<project-name> init --dry-run
<project-name> run --watch
<project-name> search "deploy"
```

| 快捷键 | 功能说明 |
| :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>R</kbd> | 打开交互式模糊历史检索与过滤 |
| <kbd>Tab</kbd> | 切换差异预览面板，确认后再写入 |
| <kbd>Enter</kbd> | 执行选中目标或确认当前操作 |
| <kbd>Esc</kbd> / <kbd>q</kbd> | 安全退出，不对工作区产生任何写入 |

<!-- 单命令微动图（生成命令：vhs templates/demos/vhs-micro-feature.tape，建议每个 < 400 KB） -->
<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/assets/cmd-init.gif" width="100%" alt="<project-name> init 微动图演示" /><br />
      <sub><code>&lt;project-name&gt; init --dry-run</code> · 零配置自动探测工作区</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/assets/cmd-watch.gif" width="100%" alt="<project-name> watch 微动图演示" /><br />
      <sub><code>&lt;project-name&gt; run --watch</code> · 50ms 级增量重构建</sub>
    </td>
  </tr>
</table>

## 工作流与架构

<!-- 双主题 Archify 工作流 / 架构 SVG 图 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
  <img src="docs/assets/workflow-light.svg" width="100%" alt="<project-name> 执行管线与缓存架构图" />
</picture>

## 遥测与隐私

- **默认零后台遥测**：除非显式调用远端同步或版本检查，`<project-name>` 全程离线运行。
- **源码与密钥不出本机**：诊断信息仅保存在本地，并遵循 `DO_NOT_TRACK=1` 与 `<PROJECT_NAME>_NO_TELEMETRY=1`。
- **可校验的发布产物**：每次 GitHub Release 均附带校验和与构建溯源证明（Provenance Attestation）。

## 参与贡献

欢迎提交缺陷报告、性能基准与 Pull Request。发起 PR 前请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 并确保本地测试套件全部通过。

## 开源协议

本项目基于 [MIT](LICENSE) 或 Apache-2.0 双协议开源，可任选其一使用。
