<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
  <img src="docs/assets/icon-light.svg" alt="readme-craft logo" width="84" height="84" />
</picture>

# readme-craft

**高转化、零超时的 GitHub README 工程化套件 — 深度集成 Archify 双主题图与 Story 动图、6 套双语模板、舞台级动图/GIF 优化器、一键迁移 `shields.io`、Composite GitHub Action 与零依赖 Python 3 CLI。**

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
  <img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="零第三方依赖" height="20" />
  <a href="#内置-6-套双语模板"><img src="docs/assets/badges/templates-6-styles.svg" alt="6 套双语模板" height="20" /></a>
  <a href="docs/SVG_PLAYBOOK.md"><img src="docs/assets/badges/diagrams-archify.svg" alt="Archify 上游流程图" height="20" /></a>
  <a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="跨 CLI Agent Skill" height="20" /></a>
</p>

[English](README.md) · **简体中文** · [工作流指南](docs/WORKFLOW.md) · [动图与 GIF 手册](docs/DEMO_GIF_PLAYBOOK.md) · [18 仓库模式库](docs/README_PATTERNS_CORPUS.md) · [SVG 手册](docs/SVG_PLAYBOOK.md) · [徽章策略](docs/BADGE_STRATEGY.md) · [Agent Skill](SKILL.md)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/terminal-demo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/terminal-demo-light.svg" />
  <img src="docs/assets/terminal-demo-light.svg" alt="readme-craft Studio 舞台动图演示：一键初始化模板、导出 Archify 双主题图、生成动图并通过严格体检" width="96%" />
</picture>

</div>

> **给 AI 智能体与检索工具：** 请先阅读 [llms.txt](llms.txt) 获取模板、动图配方、CLI 工具与门禁规则索引，或直接加载 [SKILL.md](SKILL.md)。

---

## 为什么做 `readme-craft`？

市面上大多数 README 模板库只停留在简陋的静态占位符。真实开源项目的 README 往往会在同一批工程细节上翻车：`img.shields.io` 徽章经过 GitHub `camo.githubusercontent.com` 代理频频超时裂图；架构图在深色模式下刺眼发白且很快与源码脱节；演示 GIF 素颜裸录还动辄超过 10 MB；SVG 里的外链 `<image>` 被 GitHub CSP 静默拦截；中英文 README 更新几轮后彻底漂移。

`readme-craft` 横向拆解了 **18 个顶流高星开源仓库**（`n8n`、`dify`、`open-webui`、`browser-use`、`uv`、`lobe-chat`、`starship`、`atuin`、`vhs`、`gum`、`clawd-on-desk`、`claude-code` 等，详见 [docs/README_PATTERNS_CORPUS.md](docs/README_PATTERNS_CORPUS.md)），沉淀为 **1 个跨 CLI Agent Skill**、**1 个 4 行接入的 Composite GitHub Action** 与 **8 个零依赖 Python 3 脚本**。

| 常见痛点 | 传统 README 模板 | `readme-craft` 方案 |
| :--- | :--- | :--- |
| **徽章经 Camo 加载超时** | 硬编码 `img.shields.io/badge/...` 外链 | **三层策略 + 一键 `--migrate`**：老仓库静态 `shields.io` 一键离线本地化（`make_badges.py`）+ 20 枚内置几何图标 + GitHub 原生 CI + `flat.badgen.net` |
| **演示 GIF 太素或体积爆炸** | 只有一个素版 `.tape` 或模糊的 15 MB 裸录屏 | **5 套高颜值 Demo/GIF 配方 + `make_gif.py`**：受 `clawd-on-desk` 启发的 1040×500 Studio 舞台（15 KB Camo 安全动图 SVG）、FFmpeg 两遍调色板 GIF 压缩、3 套精品 VHS 配方与 Archify Story |
| **架构图深色刺眼且易腐烂** | 手搓静态图或白底 Mermaid | **深度桥接 Archify v3.4+（`archify_bridge.py`）**：支持 10 种图、模板×预设自动联动、`story` 导出 SVG/MP4/GIF、107 枚离线品牌标、源码证据 `draft` 与 `check-freshness` 防漂移门禁 |
| **Logo、图标与社交封面图** | 手写 SVG 坐标或依赖付费工具 | **矢量 + AI 混合引擎（`make_icon.py`）**：9 款离线亮/暗 SVG 预设、原生接入 **GPT Image** 与 **Nano Banana 3** API，并支持 **「AI 生图 + SVG 融合」**（`--from-image` 输出亮暗画框图标、锐利矢量文字横幅与 1280×640 社交封面图） |
| **贡献者墙与 Star 曲线** | 第三方服务易限流或头像失效 | **100% 自托管 `make_contributors.py` 与 `make_star_history.py`**（Base64 圆形 `<clipPath>` 头像墙 + 手绘风亮暗双主题星标曲线 + 每周自动刷新 Action） |
| **断链、PR 门禁与脱敏** | 全靠肉眼检查 | **`lint_readme.py --strict --format github` + `action.yml`**：PR 行内标红，覆盖断链、锚点、`<picture>`、shields 回归、Camo CSP、GIF/媒体体积预算、Archify 规格新鲜度与本机路径泄露 |

---

## 端到端工程工作流

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-zh-light.svg" />
    <img src="docs/assets/workflow-zh-light.svg" alt="readme-craft 端到端 README 工程工作流" width="100%" />
  </picture>
</p>
<p align="center"><sub>事实盘点 → 模板、舞台动图与 Archify 亮暗双主题 SVG → 严格体检与脱敏门禁（自动适配 GitHub 深/浅色模式）。</sub></p>

完整 6 步工作流与高星仓库结构解剖见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。

---

## 内置 6 套双语模板

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/templates-overview-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/templates-overview-light.svg" />
    <img src="docs/assets/templates-overview-light.svg" alt="6 套内置双语 README 模板视觉结构总览" width="100%" />
  </picture>
</p>

每套模板均提供 **英文（`README.md`）** 与 **简体中文（`README.zh-CN.md`）** 双语版本，并自动联动匹配的 Archify 视觉预设：

| 模板 | 联动 Archify 预设 | 风格特征与样本出处 | 适用项目 | 文件 |
| :--- | :---: | :--- | :--- | :--- |
| **`flagship-visual`**（视觉旗舰） | `signal-flow` | 居中亮/暗双背景 Logo、自托管徽章、首屏演示、Archify 双主题图、对比表、安全优先 AI 提示词 | 旗舰 CLI、SDK、AI 工具、系统软件 | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`ai-product-showcase`**（AI 产品旗舰） | `classic` | 极简 CTA 首屏、Studio 舞台动图、基准成绩条、锚点速跳栏、场景化双主题功能卡、三路径上手、微 GIF 矩阵、BibTeX（`dify`/`browser-use`/`lobe-chat`/`clawd-on-desk`） | AI 平台、Agent 基建、工作流与视觉应用 | [EN](templates/ai-product-showcase/README.md) · [中文](templates/ai-product-showcase/README.zh-CN.md) |
| **`cli-launchpad`**（性能 CLI 启动台） | `blueprint` | 双主题 Logo、VHS/视频首屏、`waterfall` 性能对比、多系统一行安装 + `<details>` 包管理器矩阵、`<kbd>` 微 GIF（`uv`/`atuin`/`starship`/`vhs`/`claude-code`） | 高性能 CLI、Shell、TUI、Rust/Go 工具 | [EN](templates/cli-launchpad/README.md) · [中文](templates/cli-launchpad/README.zh-CN.md) |
| **`expressive-emoji`**（Emoji 亲和） | `sketch` | 轻快 Emoji 锚点、多格 GIF 预览墙 `<table>`、二进制直装表 + 折叠源码构建、社区与贡献者墙 | 社区应用、桌面宠物/工具、插件 | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`**（极简硬核） | `editorial` | 左对齐标题、0–3 核心徽章、单张视觉证明、按 OS 分组一行安装、30 秒跑通示例，严控 ~90 行 | 底层库、轻量 CLI、基础设施工具 | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`**（教程排障） | `playbook` | 方案对比速选表、`> [!IMPORTANT]` 安全边界框、Archify 排障决策图、错误码 FAQ、折叠 AI 助手提示词 | 安装指南、排障手册、配置模板库 | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### 5 套高颜值 Demo / GIF 配方（`templates/demos/`）与可选积木（`templates/blocks/`）

- **5 套 Studio Demo / GIF 配方**（详见 [docs/DEMO_GIF_PLAYBOOK.md](docs/DEMO_GIF_PLAYBOOK.md)）：
  - [`studio-hero-stage.json`](templates/demos/studio-hero-stage.json) — 4 幕 Clawd 风格 1040×500 舞台配置（`make_gif.py --stage-spec`，内置 `studio-dark` / `midnight-violet` / `light-editorial` 三套主题）。
  - [`vhs-studio-hero.tape`](templates/demos/vhs-studio-hero.tape)、[`vhs-before-after.tape`](templates/demos/vhs-before-after.tape)、[`vhs-micro-feature.tape`](templates/demos/vhs-micro-feature.tape) — 带渐变画框与圆角阴影的 Catppuccin VHS 录屏配方（旗舰首屏、前后速度对比、`< 400 KB` 5 秒微 GIF）。
  - [`archify-story-walkthrough.json`](templates/demos/archify-story-walkthrough.json) — 开箱即用的 Archify 多视角 Story 编排模板，一键输出双主题动图 SVG、1080p60 MP4 或调色板优化 GIF。
- **高转化可选积木（`templates/blocks/`）**：
  - **[Story 演进动图](templates/blocks/story-walkthrough.md)**、**[微 GIF 状态矩阵表](templates/blocks/gif-matrix-grid.md)**、**[量化性能/基准证明](templates/blocks/benchmark-proof.md)**、**[三路径快速上手](templates/blocks/multi-path-quickstart.md)**、**[BibTeX 引用块](templates/blocks/citation-bibtex.md)**。
  - **[Star History 手绘曲线](templates/blocks/star-history.md)**（+ [Action](templates/blocks/update-star-history.yml)）、**[Contributors 头像墙](templates/blocks/contributors-maintainers.md)**（+ [Action](templates/blocks/update-contributors.yml)）、**[一键复制给 AI 的提示词](templates/blocks/ai-install-prompts.md)**、**[`llms.txt`](templates/blocks/llms-txt.md)**、**[社区二维码卡](templates/blocks/community-qr-cards.md)** 与 **[双许可声明](templates/blocks/trust-and-license-split.md)**。

---

## 开箱即用的零依赖 CLI 与 GitHub Action

全部脚本仅依赖 **Python 3.10+ 标准库**（`dependencies = []`）。既可单文件拷走直跑，也可 `pip install -e .` 启用统一 `readme-craft` 命令，或 4 行接入 GitHub Actions：

```bash
# 0. 可选：安装统一命令行入口（零第三方依赖）
pip install -e .

# 1. 自动识别 git / LICENSE / 语言版本 / CI，一键生成模板 + 亮/暗双背景图标 + 本地徽章
readme-craft init --target . --template ai-product-showcase --bilingual --dry-run

# 2. 老仓库一键迁移：把 README.md 中静态 img.shields.io/badge/... 无损转为本地 SVG
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run

# 3. 生成亮/暗双背景图标（9 款离线 SVG、GPT Image、Nano Banana 3，或 AI 生图 + SVG 融合）
readme-craft icon --preset readme --palette cyan --surface both --label "MyTool" \
  --out docs/assets/icon --gallery-html .tmp/gallery.html --social-preview docs/assets/social-preview.svg
readme-craft icon --backend nano-banana --ai-style luminous-2.5d --subject "origami crane" \
  --surface both --compose-mode framed --out docs/assets/icon --dry-run
readme-craft icon --from-image docs/assets/icon-art.png --surface both --compose-mode badge-overlay \
  --label "MyTool" --out docs/assets/icon --lockup-stem docs/assets/hero

# 4. 生成 Clawd 风格 1040x500 Studio 舞台动图 SVG，或把 MP4 压成调色板优化 GIF
readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo-dark.svg
readme-craft gif --input recording.mp4 --out docs/assets/demo.gif --profile hero --dry-run

# 5. 深度桥接 Archify：模板预设自动联动、Story 导出 SVG/MP4/GIF、107 品牌标与新鲜度检查
readme-craft archify workflow .archify/flow.json docs/assets/workflow --template flagship-visual --animate-flow
readme-craft archify story templates/demos/archify-story-walkthrough.json docs/assets/walkthrough --mode gif --dry-run
readme-craft archify brands "github" --json
readme-craft archify check-freshness . --strict

# 6. 自托管生成 Contributors 头像墙与手绘风亮暗 Star History 趋势图
readme-craft contributors --repo <owner>/<repo> --out docs/assets/contributors.svg
readme-craft star-history --repo <owner>/<repo> --theme both --out docs/assets/star-history

# 7. 执行严格 README 体检门禁（含媒体体积预算、Archify 规格新鲜度与 PR 行内注释）
readme-craft lint . --strict --format github
```

### 4 行接入 GitHub Actions（`action.yml`）

```yaml
- uses: actions/checkout@v4
- uses: YOIMIYA66/readme-craft@v1
  with:
    strict: "true"
    format: "github"
```

---

## 快速上手与跨 CLI Agent Skill

直接将本仓库克隆到 Agent 的 Skill 目录，即可让 `SKILL.md`、`scripts/`、`templates/` 与 `docs/` 完整自包含（兼容 **Antigravity、Claude Code、Codex CLI、Cursor 与 OpenCode**）：

```bash
# 通用路径（~/.agents/skills）
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft

# Antigravity 全局 Skill 路径（~/.gemini/config/skills）
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft
```

### 一键复制给 AI 辅助接入与体检

```text
请帮我在本机接入 YOIMIYA66/readme-craft 并只读体检当前仓库的 README：

1. 检查前置环境：`python --version`（需 3.10+）以及本机是否已安装上游 `archify` Skill。
2. 将 `https://github.com/YOIMIYA66/readme-craft.git` 直接克隆到我的 Agent Skill 目录（`~/.agents/skills/readme-craft`，Antigravity 为 `~/.gemini/config/skills/readme-craft`；如路径不明确请先询问我）。
3. 先执行只读验证：在 `readme-craft` 内运行 `python -m unittest discover -s tests -v`，再在当前仓库运行 `python <readme-craft>/scripts/lint_readme.py .`。
4. 汇报体检问题、推荐 6 套模板之一 + 匹配的 Archify 预设 + 动图/GIF 策略（以及是否用 `--migrate` 本地化旧版 shields.io 徽章），经我确认后再修改文件或执行任何 Git 推送。
```

---

## 上游生态与致谢（不重复造轮子）

本项目明确区分“上游委托”与“零依赖内置脚本”，严格遵守洁净室 MIT 许可边界（完整路由表见 [docs/UPSTREAM_ECOSYSTEM.md](docs/UPSTREAM_ECOSYSTEM.md)）：

| 上游参考项目 | 在工作流中的定位 | 协议 |
| :--- | :--- | :---: |
| **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** | 架构图与 Story 动图主引擎（`export-svg`、`story svg/video/stage`、107 离线 `brands`、源码证据 `draft`、`code-analysis drift`） | Apache-2.0 |
| **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** | 推荐上游：AI 生成 IP 吉祥物与轻拟物 2.5D App Icon（启发了我们的 32×32 剪影清晰度检查） | MIT |
| **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | 推荐上游：扫描仓库 CSS Design Token 自动绘制整套定制 UI 图标库 | MIT |
| **[`op7418/logo-generator-skill`](https://github.com/op7418/logo-generator-skill)** | 启发了多方案几何 Logo 同屏对比画廊思路*（`make_icon.py` 为纯洁净室重写）* | 仅参考 |
| **[`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)** | 启发了 1040×500 舞台动图构图、微 GIF 状态矩阵、自托管头像墙与仓库媒体预算门禁*（纯洁净室 MIT 重写）* | 仅参考 |
| **[`star-history/star-history`](https://github.com/star-history/star-history)** | 标志性的 XKCD 手绘风星标曲线（同时支持在线 `<picture>` 与离线自托管 `make_star_history.py`） | MIT |
| **[`simple-icons`](https://github.com/simple-icons/simple-icons)** · **[`lucide`](https://github.com/lucide-icons/lucide)** · **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** | 传入 `--icon <file.svg>` 的标准品牌/UI 图标库，以及可复现终端 GIF `.tape` 录制 | CC0 / ISC / MIT |

---

## 命令速查（按需展开）

<details>
<summary><strong>全部 8 个脚本与统一 CLI 子命令一览</strong></summary>

| 子命令 / 脚本 | 常用参数 | 用途 |
| :--- | :--- | :--- |
| `init` / `scripts/init_readme.py` | `--target`, `--template`（6 款）, `--bilingual`, `--icon-preset`, `--palette`, `--with-llms-txt`, `--force`, `--dry-run` | 自动探测仓库元数据，一键初始化模板、亮/暗双背景图标与本地徽章 |
| `badges` / `scripts/make_badges.py` | `--manifest`, `--migrate <README>`, `--list-icons`, `--label`, `--message`, `--color`, `--style`, `--icon`, `--emit`, `--dry-run` | 离线 crisp SVG 徽章、20 枚内置图标与 `shields.io` 一键迁移 |
| `icon` / `scripts/make_icon.py` | `--backend {svg,gpt-image,nano-banana}`, `--ai-style`, `--subject`, `--emit-prompt`, `--from-image`, `--compose-mode {framed,full-bleed,badge-overlay}`, `--preset`（9 款）, `--surface {dark,light,both}`, `--gallery-html`, `--social-preview` | 亮/暗离线矢量图标、GPT Image / Nano Banana 3 直连生图、以及 AI 原画 + SVG 融合（画框图标、双主题横幅、32px 对比画廊与社交封面） |
| `gif` / `scripts/make_gif.py` | `--input`, `--out`, `--profile {hero,feature,micro}`, `--stage-spec`, `--stage-theme`, `--stage-svg`, `--stage-html`, `--dry-run` | FFmpeg 两遍调色板 GIF 压缩器与零依赖 1040×500 Studio 舞台动图生成器 |
| `contributors` / `scripts/make_contributors.py` | `--repo` / `--input`, `--mode {grid,maintainers}`, `--columns`, `--limit`, `--theme {universal,light,dark,both}`, `--refresh`, `--dry-run` | 自托管圆形 Base64 头像墙（支持增量缓存与 `[bot]` 自动过滤） |
| `star-history` / `scripts/make_star_history.py` | `--repo` / `--input`, `--theme {both,light,dark}`, `--accent`, `--max-samples`, `--out`, `--dry-run` | 零超时自托管手绘风亮暗双主题 Star History SVG |
| `archify` / `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--template`, `--preset`, `story --mode {svg,video,stage,gif}`, `brands`, `draft`, `check-freshness` | 深度桥接 Archify v3.4+：10 图型、模板预设联动、Story SVG/MP4/GIF、107 品牌标与新鲜度校验 |
| `lint` / `scripts/lint_readme.py` | `[repo_root]`, `--files`, `--strict`, `--format {text,json,github}`, `--max-gif-mb`, `--max-total-media-mb`, `--no-archify-freshness`, `--check-links` | L1/L2/L3 质量、Camo 安全、徽章回归、GIF/媒体预算、Archify 规格新鲜度与脱敏门禁 |

</details>

---

## 本地自检与贡献

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
```

变更日志见 [CHANGELOG.md](CHANGELOG.md)，贡献规范见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 开源协议

[MIT](LICENSE) © 2026 YOIMIYA66
