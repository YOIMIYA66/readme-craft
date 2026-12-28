<div align="center">

<img src="docs/assets/icon.svg" alt="readme-craft logo" width="80" height="80" />

# readme-craft

**高转化、零超时的 GitHub README 工程化套件 — 绑定 Archify 亮暗双主题流程图、4 套双语模板、可选开源积木、跨 CLI Agent Skill 与零依赖 Python 3 生成工具箱。**

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
  <img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="零第三方依赖" height="20" />
  <a href="#内置-4-套双语模板"><img src="docs/assets/badges/templates-4-styles.svg" alt="4 套双语模板" height="20" /></a>
  <a href="docs/SVG_PLAYBOOK.md"><img src="docs/assets/badges/diagrams-archify.svg" alt="Archify 上游流程图" height="20" /></a>
  <a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="跨 CLI Agent Skill" height="20" /></a>
</p>

[English](README.md) · **简体中文** · [工作流指南](docs/WORKFLOW.md) · [SVG 实战手册](docs/SVG_PLAYBOOK.md) · [徽章防超时策略](docs/BADGE_STRATEGY.md) · [Agent Skill](SKILL.md)

</div>

> **给 AI 智能体与检索工具：** 请先阅读 [llms.txt](llms.txt) 获取模板、可选积木、生成器脚本与门禁规则的轻量索引，或直接加载 [SKILL.md](SKILL.md)。

---

## 为什么做 `readme-craft`？

市面上大多数 README 模板库只停留在静态 Markdown 占位符。但真实开源项目的 README 往往会在同一批工程细节上翻车：`img.shields.io` 徽章经过 GitHub `camo.githubusercontent.com` 代理频频超时裂图；架构图在深色模式下刺眼发白；SVG 里的外链 `<image>` 被 GitHub CSP 静默拦截；演示 GIF 动辄 15 MB 加载极慢；中英文 README 更新几轮后彻底漂移。

`readme-craft` 提炼自 GitHub 10 万+ Star 热门项目（`uv`、`browser-use`、`dify`、`claude-code`、`codex`、`clawd-on-desk` 等）与真实开源实践，将整套流程沉淀为 **1 个跨 CLI Agent Skill** 与 **5 个零依赖 Python 3 开箱即用脚本**。

| 常见痛点 | 传统 README 模板 | `readme-craft` 方案 |
| :--- | :--- | :--- |
| **徽章经 Camo 加载超时** | 大量硬编码 `img.shields.io/badge/...` 外链 | **三层防超时策略**：静态徽章离线自托管（`make_badges.py`）+ GitHub 原生 CI 徽章 + `flat.badgen.net` 动态计数 |
| **深色模式架构图刺眼** | 裸 Mermaid 或白底 PNG | **绑定 Archify 上游（`archify_bridge.py`）**：一键导出亮暗双主题 `--animate-flow` 动效 SVG + 响应式 `<picture>` |
| **贡献者墙与 Star 曲线** | 依赖易限流的第三方服务或外链头像失效 | **自托管 `make_contributors.py`**（圆形 `<clipPath>` Base64 内联头像 + 增量缓存）+ 可选 XKCD 手绘风 Star History |
| **AI 时代的新手上手** | 只有纯手工终端命令 | **三档安全优先「一键复制给 AI」提示词** + 配套 `llms.txt` |
| **断链、回归与脱敏** | 全靠肉眼检查 | **`lint_readme.py --strict`**：自动拦截断链、错锚点、`<picture>` 缺暗色、静态 shields 回归、Camo CSP 违规、双语漂移与本机路径泄露 |

---

## 端到端工程工作流

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-zh-light.svg" />
    <img src="docs/assets/workflow-zh-light.svg" alt="readme-craft 端到端 README 工程工作流" width="100%" />
  </picture>
</p>
<p align="center"><sub>事实盘点 → 模板与 Archify 亮暗双主题 SVG 资产生成 → 严格体检与脱敏门禁（自动适配 GitHub 深/浅色模式）。</sub></p>

完整 6 步工作流与高星仓库结构解剖见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。

---

## 内置 4 套双语模板

每套模板均同时提供 **英文（`README.md`）** 与 **简体中文（`README.zh-CN.md`）** 版本：

| 模板 | 风格特征 | 适用项目 | 文件 |
| :--- | :--- | :--- | :--- |
| **`flagship-visual`**（视觉旗舰） | 居中 80px 矢量 Logo、自托管徽章、15s 演示 GIF、Archify 双主题流程图、痛点对比表、安全优先 AI 提示词、`<details>` 折叠参考 | 旗舰 CLI、SDK、AI Agent 工具、系统软件 | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`expressive-emoji`**（Emoji 亲和） | 轻快 Emoji 视觉锚点、多格 GIF 预览墙 `<table>`、二进制直装表 + 折叠源码构建、生态栏、社区与贡献者墙 | 社区应用、桌面小工具、插件、合集/画廊 | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`**（极简硬核） | 左对齐纯文本标题、0–3 个核心徽章、单张高信噪比视觉证明、按 OS 分组一行安装、30 秒跑通示例，严控 ~90 行 | 底层库、轻量 CLI、基础设施工具 | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`**（教程排障） | 方案对比速选表、`> [!IMPORTANT]` 安全边界框、Archify 排障决策图、错误码 FAQ、折叠本地 AI 助手提示词 | 安装指南、系统/IDE 排障手册、配置模板库 | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### 按需拼装的可选积木（`templates/blocks/`）

所有进阶细节均拆分为独立积木，按项目阶段按需引入：

- **[Star History 手绘趋势图](templates/blocks/star-history.md)** — 官方 XKCD 手绘风格星标曲线（`star-history.com`），内置亮暗 `<picture>` 切换与防限流说明（建议项目达 `50+` Stars 后开启）。
- **[Maintainers / Contributors SVG 头像墙](templates/blocks/contributors-maintainers.md)** — 通过 `make_contributors.py` 生成零外部依赖的自托管圆形头像墙（同步提供 `contrib.rocks` 备选与每周定时刷新 [GitHub Action](templates/blocks/update-contributors.yml)）。
- **[一键复制给 AI 的提示词](templates/blocks/ai-install-prompts.md)** — 分三档安全护栏：普通 CLI（A 档）、涉系统权限/防火墙（B 档：只读预检 + 确认门禁 + 回滚校验）、教程排障折叠块（C 档）。
- **[`llms.txt` 仓库导航地图](templates/blocks/llms-txt.md)** — 给 AI Agent / 爬虫直读的极简项目索引与 2 行 README 入口。
- **[多格 GIF 预览墙](templates/blocks/gif-showcase-grid.md)** 与 **[VHS `.tape` 录制脚本](templates/blocks/demo.tape)** — 响应式多状态展示与可复现终端 GIF 录制。
- **[社区二维码双栏卡](templates/blocks/community-qr-cards.md)** 与 **[代码/素材双许可声明](templates/blocks/trust-and-license-split.md)** — Discord/微信群卡片、代码与美术素材分离授权、反假冒代币声明。

---

## 开箱即用的零依赖 SVG 与体检脚本

全部脚本仅依赖 **Python 3.10+ 标准库**（无需 `pip install`）。可直接单文件拷进你的仓库，或在克隆本仓库后直接调用：

```bash
# 1. 一键生成 128x128 矢量 Squircle Logo（加 --lockup-stem 可同步生成亮暗横幅）
python scripts/make_icon.py --preset flow --palette cyan --label "MyTool" --out docs/assets/icon.svg

# 2. 按 JSON 清单批量离线生成零超时 flat-square SVG 徽章，并输出 HTML 片段
python scripts/make_badges.py --manifest templates/blocks/badges.example.json --out-dir docs/assets/badges --emit html

# 3. 调用上游 Archify 导出亮暗双主题动效 SVG、校验 Camo 安全并输出 <picture> 代码
python scripts/archify_bridge.py workflow .archify/flow.json docs/assets/workflow \
  --theme both --animate-flow --alt "系统工作流"

# 4. 自托管生成 Maintainers / Contributors 圆形头像墙 SVG（内置增量头像缓存）
python scripts/make_contributors.py --repo <owner>/<repo> --out docs/assets/contributors.svg

# 5. 执行严格 README 体检门禁（断链、锚点、<picture>、shields 回归、Camo CSP、双语对齐与脱敏）
python scripts/lint_readme.py . --strict
```

SVG 避坑经验（GitHub Camo/CSP 红线、Base64 内联、中英文宽度对齐、桌面/移动端四元组 `<picture>`）详见 [docs/SVG_PLAYBOOK.md](docs/SVG_PLAYBOOK.md)；三层徽章规范详见 [docs/BADGE_STRATEGY.md](docs/BADGE_STRATEGY.md)。

---

## 快速上手与 Skill 注册

### 注册跨 CLI Agent Skill

直接将本仓库克隆到 Agent 的 Skill 目录，即可让 `SKILL.md`、`scripts/`、`templates/` 与 `docs/` 开箱即用（兼容 **Antigravity、Claude Code、Codex CLI、Cursor 与 OpenCode**）：

```bash
# 通用路径（~/.agents/skills）
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft

# Antigravity 全局 Skill 路径（~/.gemini/config/skills）
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft
```

推荐同时安装上游 **[archify](https://github.com/tt-a1i/archify)** Skill，以便在编写 README 时自动产出经过校验的亮暗双主题矢量流程图。

### 一键复制给 AI 辅助接入与体检

复制以下提示词发送给 **Antigravity / Claude Code / Codex CLI / Cursor**，自动完成 Skill 注册并对当前仓库执行只读 README 体检：

```text
请帮我在本机接入 YOIMIYA66/readme-craft 并只读体检当前仓库的 README：

1. 检查前置环境：`python --version`（需 3.10+）以及本机是否已安装 `archify` Skill。
2. 将 `https://github.com/YOIMIYA66/readme-craft.git` 直接克隆到我的 Agent Skill 目录（`~/.agents/skills/readme-craft`，Antigravity 为 `~/.gemini/config/skills/readme-craft`；如路径不明确请先询问我），使 `SKILL.md`、`scripts/` 与 `templates/` 保持完整自包含。
3. 先执行只读验证：在 `readme-craft` 内运行 `python -m unittest discover -s tests -v`，再在当前仓库运行 `python <readme-craft>/scripts/lint_readme.py .`。
4. 汇报体检问题、推荐 4 套模板之一（`flagship-visual` / `expressive-emoji` / `minimal-craft` / `guide-runbook`）及适配的可选积木，经我确认后再修改 README 或执行任何 Git 推送。
```

---

## 命令速查（按需展开）

<details>
<summary><strong>全部 5 个脚本的核心参数一览</strong></summary>

| 脚本 | 常用参数 | 用途 |
| :--- | :--- | :--- |
| `scripts/make_badges.py` | `--manifest`, `--label`, `--message`, `--color`, `--style {flat-square,flat,pill}`, `--icon`, `--emit {markdown,html,none}`, `--dry-run` | 离线生成 crisp SVG 徽章，支持中英/Emoji 精确测宽与本地 SVG 图标 Base64 内嵌 |
| `scripts/make_icon.py` | `--preset {flow,shield,terminal,spark,monogram}`, `--palette {cyan,blue,emerald,violet,amber,rose}`, `--lockup-stem`, `--title`, `--subtitle`, `--dry-run` | 生成 128×128 矢量 Squircle Logo 与亮暗双主题横向 Hero Lockup |
| `scripts/make_contributors.py` | `--repo` / `--input`, `--mode {grid,maintainers}`, `--columns`, `--limit`, `--theme {universal,light,dark,both}`, `--refresh`, `--offline-placeholder`, `--dry-run` | 自托管圆形 Base64 头像墙，支持增量复用缓存与 `[bot]` 自动过滤 |
| `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--theme {both,light,dark}`, `--animate-flow`, `--mobile-stem`, `--alt`, `--caption`, `--dry-run`, `--json` | 桥接上游 `archify export-svg`，自动校验 Camo 安全并输出 `<picture>` 代码块 |
| `scripts/lint_readme.py` | `[repo_root]`, `--files`, `--strict`, `--allow-static-shields`, `--max-gif-mb`, `--max-svg-kb`, `--check-links`, `--json` | L1/L2/L3 README 质量、Camo 安全、徽章回归、双语一致与脱敏门禁 |

</details>

---

## 本地自检

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
```

## 开源协议

[MIT](LICENSE) © 2026 YOIMIYA66
