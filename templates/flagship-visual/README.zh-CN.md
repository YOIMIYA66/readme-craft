<!-- 模板：flagship-visual（简体中文）| 适用于开发者工具、CLI、SDK 与旗舰级开源项目 -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位资源路径。 -->

<div align="center">

<!-- 使用命令生成 128x128 矢量图标：python scripts/make_icon.py --preset flow --palette cyan --out docs/assets/icon.svg -->
<a href="https://github.com/<owner>/<repo>">
  <img src="docs/assets/icon.svg" width="80" height="80" alt="<project-name> 图标" />
</a>

<!-- 可选双主题宽幅头图（1200×300）：取消注释即可替换上方方形图标为宽幅品牌头图
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-banner-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-banner-light.png" />
  <img src="docs/assets/hero-banner-light.png" width="100%" alt="<project-name> 品牌头图" />
</picture>
-->

# <project-name>

**一句话核心价值：说明 `<project-name>` 解决什么问题、面向谁，以及可量化的收益。**

<!-- 自托管 flat-square 徽章（零外部超时）+ GitHub 原生 CI 徽章 + 可选 flat.badgen.net 发布徽章 -->
<!-- 批量生成本地徽章：python scripts/make_badges.py --manifest badges.json --out-dir docs/assets/badges -->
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

<!-- 语言切换与单行锚点导航 -->
<p>
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<p>
  <a href="#为什么选择-project-name">核心优势</a> ·
  <a href="#最新动态">最新动态</a> ·
  <a href="#架构与工作流">架构流程</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#安全边界与保障">安全保障</a> ·
  <a href="#命令与配置参考">参考手册</a>
</p>

<br />

<!-- 10–15 秒终端或产品演示 GIF（可使用 VHS 生成：vhs demo.tape） -->
<img src="docs/assets/demo.gif" width="820" alt="<project-name> 15 秒功能演示" />

</div>

---

<!-- 可选：AI 编程助手发现提示（建议配合仓库根目录 llms.txt 使用） -->
> [!NOTE]
> 正在使用 AI 编程助手？可引导其阅读 [`llms.txt`](llms.txt) 获取精简的架构与接口上下文。

## 为什么选择 `<project-name>`

<!-- 用 2–3 句精炼文字点明痛点，再用对比表一目了然地呈现差异。 -->

传统方案往往需要拼接脆弱的胶水脚本、等待外部网络请求，或排查难以复现的状态漂移。`<project-name>` 将繁琐流程收敛为单一的确定性本地管线，毫秒级完成执行。

| 痛点 | 传统方案 | 使用 `<project-name>` |
| :--- | :--- | :--- |
| **安装与环境** | 运行时臃肿，传递依赖冲突频发 | 单一二进制 / 零运行时依赖 |
| **稳定性** | 依赖外部在线服务，参数行为不透明 | 离线优先，结果确定可复现 |
| **安全性** | 默认直接写入，副作用难以预测 | 默认支持只读 `--dry-run` 预检 |
| **可观测性** | 日志分散，缺少结构化输出 | 清晰的退出码、差异预览与 JSON 输出 |

## 最新动态

### v1.4.0 <sub>· 2026-04-15 · [发布说明](https://github.com/<owner>/<repo>/releases/tag/v1.4.0)</sub>

- **增量依赖图缓存** — 大型 Monorepo 场景下热重构建耗时降低 68%。
- **确定性 JSON 与 SARIF 输出** — 原生输出可供 CI 注解消费的结构化诊断结果。
- **签名构建溯源** — 每次发布均附带 `SHA256SUMS` 与 Sigstore 溯源证明包。

<details>
<summary><strong>历史版本（v1.3.0 – v1.0.0）</strong></summary>

- **v1.3.0** *（2026-02-10）* — 新增交互式 `--dry-run` 差异预览与 Windows ARM64 预编译二进制。
- **v1.2.0** *（2025-11-18）* — 支持零配置工作区自动探测与 `config.toml` Schema 校验。
- **v1.0.0** *（2025-08-01）* — 首个稳定版本发布，提供跨平台单一二进制分发。

</details>

## 架构与工作流

<!-- 双主题 Archify SVG 架构图：GitHub 会按用户深浅主题自动切换 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-light.svg" />
  <img src="docs/assets/workflow-light.svg" width="100%" alt="<project-name> 架构与数据流图" />
</picture>

## 快速开始

### 安装

```bash
# macOS / Linux (Homebrew)
brew install <owner>/tap/<project-name>

# Python / uv
uv tool install <project-name>

# Windows (Scoop)
scoop install <project-name>
```

### 首次运行

```bash
# 仅预检变更计划，不修改任何本地文件
<project-name> init --dry-run

# 应用配置并执行校验
<project-name> run --verify
```

预期输出：

```text
[ok] preflight check passed (0 mutations)
[ok] generated artifacts in 42ms -> ./dist/
```

### 一键复制 AI 助手安装提示词

<!-- 安全优先提示词：先检查环境，涉及目录外写入或提权命令前必须显式确认 -->
<details>
<summary>点击展开：适用于 Claude Code、Codex、Cursor 或 Antigravity 的安装提示词</summary>

```text
请先检查我当前的操作系统与工作区环境，然后从 https://github.com/<owner>/<repo> 安装 `<project-name>`。
请优先采用最小权限的用户级安装方式（如 Homebrew、uv、pipx 或用户目录二进制，避免无必要的全局 sudo）。
在执行任何会修改仓库外部文件或系统设置的命令前，请先列出完整命令并等待我确认。
安装完成后，仅运行只读命令 `<project-name> --version` 与 `<project-name> --help` 验证结果。
```

</details>

## 安全边界与保障

<!-- 清晰的安全与信任边界有助于企业和安全敏感团队放心采用 -->

| 保障项 | 边界与行为说明 | 验证方式 |
| :--- | :--- | :--- |
| **本地优先执行** | 不采集遥测数据，无后台静默联网 | 检查源码网络调用模块 |
| **非破坏性默认** | 支持 `--dry-run` 预演所有文件写入 | 单元测试与 CLI 预检测试 |
| **最小权限原则** | 普通用户权限即可运行，不越界读写 `--out` 之外路径 | 路径越界与沙箱测试 |
| **产物可复现** | 跨平台生成字节级一致的输出文件 | 跨系统 CI 矩阵验证 |

## 命令与配置参考

<!-- 将冗长的参数表和配置说明折叠，保持主页阅读节奏清爽 -->

<details>
<summary><strong>CLI 命令与参数</strong></summary>

| 命令 | 参数 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `init` | `--dry-run` | `false` | 仅预览生成计划，不写入磁盘 |
| `run` | `--config <path>` | `./config.toml` | 指定配置文件路径 |
| `run` | `--format <type>` | `text` | 输出格式（`text`、`json`、`markdown`） |
| `verify` | `--strict` | `false` | 将警告视为错误并返回非零退出码 |

</details>

<details>
<summary><strong>配置文件示例（<code>config.toml</code>）</strong></summary>

```toml
[project]
name = "<project-name>"
output_dir = "dist"

[safety]
dry_run = false
strict = true
```

</details>

<!-- 可选扩展区块（见 templates/blocks/）：
  - 维护者与贡献者 SVG 头像墙（templates/blocks/contributors-maintainers.md）
  - 超过 50 Star 后启用 Star History 曲线图（templates/blocks/star-history.md）
-->

## 开源协议

代码基于 [MIT License](LICENSE) 开源。欢迎阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 参与贡献。
