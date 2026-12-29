<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-zh-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-zh-light.svg" />
  <img src="docs/assets/cover-zh-light.svg" alt="readme-craft — 高转化、零超时的 GitHub README 工程化套件" width="100%" />
</picture>

<br />

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <!-- readme-craft:badges:start -->
<a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
<img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
<img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="Zero Dependencies (Stdlib Only)" height="20" />
<a href="docs/README_PATTERNS_CORPUS.md"><img src="docs/assets/badges/templates-7-styles.svg" alt="7 Bilingual Templates" height="20" /></a>
<a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="Cross-CLI Agent Skill" height="20" /></a>
  <!-- readme-craft:badges:end -->
</p>

[English](README.md) · **简体中文** · [在线交互 Studio](https://yoimiya66.github.io/readme-craft/) · [MCP 接入指南](docs/MCP_INTEGRATION.md) · [品牌与 Logo 指南](docs/BRAND_AND_LOGO_GUIDE.md) · [工作流指南](docs/WORKFLOW.md) · [动图与 GIF 手册](docs/DEMO_GIF_PLAYBOOK.md) · [70 仓库模式库](docs/README_PATTERNS_CORPUS.md) · [Agent Skill](SKILL.md)

<br />

<a href="#开箱即用的零依赖-cli-与-github-action">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/install-pill-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/install-pill-light.svg" />
    <img src="docs/assets/install-pill-light.svg" alt="$ pip install readme-craft-kit" width="462" />
  </picture>
</a>

<br /><br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/terminal-demo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/terminal-demo-light.svg" />
  <img src="docs/assets/terminal-demo-light.svg" alt="readme-craft Studio 舞台动图演示：自动扫仓、初始化模板、导出 Archify 双主题图并通过严格体检" width="96%" />
</picture>

</div>

> **给 AI 智能体与检索工具：** 请先阅读 [llms.txt](llms.txt) 获取模板、动图配方、CLI 工具与门禁规则索引，或直接加载 [SKILL.md](SKILL.md)。

---

## 为什么做 `readme-craft`？

市面上大多数 README 模板库只停留在简陋的静态占位符。真实开源项目的 README 往往会在同一批工程细节上翻车：`img.shields.io` 徽章经过 GitHub `camo.githubusercontent.com` 代理频频超时裂图；暗色 2.5D 方框图标贴在白色文档上格格不入；架构图在深色模式下刺眼发白且很快与源码脱节；演示 GIF 素颜裸录动辄超过 10 MB；SVG 里的外链 `<image>` 被 GitHub CSP 静默拦截；中英文 README 更新几轮后彻底漂移。

`readme-craft` 横向实测拆解了 **70 个真实开源旗舰与爆款仓库**——覆盖海外大厂与顶级 DevTools（`Linear`、`Vercel`、`Supabase`、`Stripe`、`Anthropic`、`OpenAI`、`Astral`、`Biome`、`Playwright`）、国内大厂旗舰（`Tencent/WeKnora`、`PaddleOCR`、`Qwen3`、`DeepSeek-R1`、`deer-flow`、`Rspack`）、2026 近期黑马（`Kettu`、`open-ui`、`Arke`、`FreeHand`）与非 AI 系统/TUI/自托管标杆（`photocraft`、`Argus`、`tailremote`、`immich`、`bat`、`yazi`、`glance`）——沉淀为 **1 个在线交互式 GitHub Pages Studio**、**1 个零依赖 stdio MCP Server**、**1 个跨 CLI Agent Skill**、**1 个 4 行接入的 Composite GitHub Action** 与 **16 个零依赖 Python 3 子命令**（详见 [docs/README_PATTERNS_CORPUS.md](docs/README_PATTERNS_CORPUS.md)）。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/before-after-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/before-after-zh-light.svg" />
    <img src="docs/assets/before-after-zh-light.svg" alt="README 改造前后实测对比：通过 readme-craft score 与 fix 从 54/100 D 级提升至 98/100 S 级" width="100%" />
  </picture>
</p>

| 常见痛点 | 传统 README 模板 | `readme-craft` 方案 |
| :--- | :--- | :--- |
| **缺乏量化评分与自动修复** | 全凭主观感觉，传统 linter 只报错不帮改 | **6 维度 0–100 体检 `score` + 安全自动修复 `fix`**：支持本地或远程 `owner/repo` 免克隆打分、导出双主题评分卡 SVG 与 PR 评论报告，一键修复机械缺陷并输出前后涨分对比 |
| **安装命令与徽章靠猜** | 手写占位符甚至编造虚假“零依赖”宣称 | **零幻觉 `scan` + 锚点 `sync` + `doctor`**：直接解析清单/Docker/CI 提取真实分发渠道，按 `<!-- readme-craft:*:start/end -->` 原位刷新目录与徽章，一键体检本机工具链 |
| **重黑框贴纸 & 社交图拒收 SVG** | 白色文档贴 2.5D 发光方框，或生成 GitHub 不支持上传的 SVG 社交图 | **大厂级品牌套件 + 封面引擎（`make_icon.py` & `make_banner.py`）**：无框 2–4 原语极简 Brand Mark（`16px` 黑白剪影验收）、`1200×300` 双语双主题封面图、`462×62` 动画安装条、`270×94` 赞助卡、GPT Image / Nano Banana 3 融合与 **`1280×640` PNG 社交封面直出** |
| **徽章经 Camo 加载超时** | 硬编码 `img.shields.io/badge/...` 外链 | **三层策略 + 一键 `--migrate`**：老仓库静态 `shields.io` 一键离线本地化（`make_badges.py`）+ 20 枚内置几何图标 + GitHub 原生 CI + `flat.badgen.net` |
| **演示 GIF 太素或体积爆炸** | 只有一个素版 `.tape` 或模糊的 15 MB 裸录屏 | **5 套高颜值 Demo 配方 + `make_gif.py`**：1040×500 Studio 舞台（15 KB Camo 安全动图 SVG）、FFmpeg `gif` / `webp` / `mp4` 压缩导出、3 套精品 VHS 配方与 Archify Story |
| **架构图深色刺眼且易腐烂** | 手搓静态图或白底 Mermaid | **深度桥接 Archify v3.4+（`archify_bridge.py`）**：支持 10 种图、模板×预设自动联动、`story` 导出 SVG/MP4/GIF、107 枚离线品牌标、源码证据 `draft` 与 `.archify/` + `docs/archify/` 新鲜度门禁 |
| **断链、信任校验与脱敏** | 全靠肉眼检查 | **`lint_readme.py --strict --format github` + `action.yml`**：PR 行内标红，覆盖断链、锚点、`<picture>`、WebP 尺寸、拦截裸 `cursor://`/`goose://`、校验 `gh attestation verify` 锁定 workflow、`prefers-reduced-motion`、双语漂移与路径泄露 |

---

## 端到端工程工作流

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-zh-light.svg" />
    <img src="docs/assets/workflow-zh-light.svg" alt="readme-craft 端到端 README 工程工作流" width="100%" />
  </picture>
</p>
<p align="center"><sub>扫仓盘点 → 品牌套件、双主题封面与 Archify SVG → 锚点刷新、严格体检与脱敏门禁（自动适配 GitHub 深/浅色模式）。</sub></p>

完整工程 SOP 见 [docs/WORKFLOW.md](docs/WORKFLOW.md)，大厂 Brand Mark 视觉规范见 [docs/BRAND_AND_LOGO_GUIDE.md](docs/BRAND_AND_LOGO_GUIDE.md)。

---

## 内置 7 套双语模板

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/templates-overview-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/templates-overview-light.svg" />
    <img src="docs/assets/templates-overview-light.svg" alt="内置双语 README 模板视觉结构总览" width="100%" />
  </picture>
</p>

每套模板均提供 **英文（`README.md`）** 与 **简体中文（`README.zh-CN.md`）** 双语版本，并自动联动匹配的 Archify 视觉预设：

| 模板 | 联动 Archify 预设 | 风格特征与样本出处 | 适用项目 | 文件 |
| :--- | :---: | :--- | :--- | :--- |
| **`flagship-visual`**（视觉旗舰） | `signal-flow` | 双主题 `1200×300` 封面图或无框品牌标、自托管徽章、折叠动态栏、Archify 双主题图、对比表、安全优先 AI 提示词 | 旗舰 CLI、SDK、AI 工具、系统软件 | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`ai-product-showcase`**（AI 产品旗舰） | `classic` | 极简 CTA 首屏、Studio 舞台动图、基准成绩条、模型矩阵（HF + ModelScope 双源）、安全与数据边界、三路径上手（`dify`/`WeKnora`/`Kettu`/`DeepSeek-R1`） | AI 平台、Agent 基建、模型发布、视觉应用 | [EN](templates/ai-product-showcase/README.md) · [中文](templates/ai-product-showcase/README.zh-CN.md) |
| **`cli-launchpad`**（性能 CLI 启动台） | `blueprint` | 无框标或零 Logo H1、首屏工作流路由表、VHS/视频首屏、多系统一行安装 + `<details>` 矩阵、`npx skills add`、遥测声明（`uv`/`playwright`/`claude-code`/`netwatch`） | 高性能 CLI、Shell、TUI、Rust/Go 工具 | [EN](templates/cli-launchpad/README.md) · [中文](templates/cli-launchpad/README.zh-CN.md) |
| **`portal-minimal`**（大厂极简门户） | `editorial` | 45–80 行超克制大厂首页：居中无框标、0–3 徽章、H2 零 Emoji、极速安装与官方文档站导流（`next.js`/`claude-code`/`raycast`/`zed`） | 成熟框架、大厂门户、自带文档站的 SDK | [EN](templates/portal-minimal/README.md) · [中文](templates/portal-minimal/README.zh-CN.md) |
| **`expressive-emoji`**（Emoji 亲和） | `sketch` | 轻快 Emoji 锚点、多格 GIF 预览墙 `<table>`、二进制直装表 + 折叠源码构建、社区与贡献者墙 | 社区应用、桌面宠物/工具、插件 | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`**（极简硬核） | `editorial` | 左对齐标题、0–3 核心徽章、单张视觉证明、按 OS 分组一行安装、30 秒跑通示例，严控 ~90 行 | 底层库、轻量 CLI、基础设施工具 | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`**（教程排障） | `playbook` | 方案对比速选表、`> [!IMPORTANT]` 安全边界框、Archify 排障决策图、错误码 FAQ、折叠 AI 助手提示词 | 安装指南、排障手册、配置模板库 | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### 5 套 Studio Demo 配方（`templates/demos/`）+ 25 个 2026 高转化积木（`templates/blocks/`）

- **5 套 Studio Demo / GIF 配方**（详见 [docs/DEMO_GIF_PLAYBOOK.md](docs/DEMO_GIF_PLAYBOOK.md)）：
  - [`studio-hero-stage.json`](templates/demos/studio-hero-stage.json) — 4 幕 1040×500 舞台配置（`make_gif.py --stage-spec`，内置 `studio-dark` / `midnight-violet` / `light-editorial` 三套主题）。
  - [`vhs-studio-hero.tape`](templates/demos/vhs-studio-hero.tape)、[`vhs-before-after.tape`](templates/demos/vhs-before-after.tape)、[`vhs-micro-feature.tape`](templates/demos/vhs-micro-feature.tape) — Catppuccin VHS 录屏配方（旗舰首屏、前后速度对比、`< 400 KB` 5 秒微 GIF）。
  - [`archify-story-walkthrough.json`](templates/demos/archify-story-walkthrough.json) — Archify 多视角 Story 编排模板，一键输出双主题动图 SVG、1080p60 MP4 或调色板优化 GIF。
- **2026 高转化可选积木（`templates/blocks/`）**：
  - **安装、部署与供应链信任**：[一键 MCP/IDE 安装条](templates/blocks/mcp-install-bar.md)、[一键云部署与在线体验条](templates/blocks/cloud-deploy-bar.md)、[供应链验证与数据边界](templates/blocks/supply-chain-trust.md)、[分层包管理器 + Repology](templates/blocks/cross-platform-install-repology.md)、[直链安装包表 + OS 权限预警](templates/blocks/direct-download-table.md)、[自托管 Live Demo 与部署路由](templates/blocks/selfhosted-demo-router.md)。
  - **视觉证明、Bento 与生态矩阵**：[4 列 KPI 数据条](templates/blocks/kpi-stat-strip.md)、[2 列双主题 WebP Bento 网格](templates/blocks/bento-grid-dual-theme.md)、[带脚注诚实对比表](templates/blocks/honest-comparison-matrix.md)、[折叠更新日志](templates/blocks/folded-news-timeline.md)、[AI 模型权重表 + BibTeX](templates/blocks/ai-model-zoo-citation.md)、[全家桶/姐妹项目表](templates/blocks/ecosystem-family-table.md)、[双主题赞助卡片与招商空位](templates/blocks/sponsor-grid.md)。
  - **经典与自动化积木**：[Story 演进动图](templates/blocks/story-walkthrough.md)、[微 GIF 状态矩阵](templates/blocks/gif-matrix-grid.md)、[量化性能证明](templates/blocks/benchmark-proof.md)、[三路径上手](templates/blocks/multi-path-quickstart.md)、[Star History](templates/blocks/star-history.md)（+ [Action](templates/blocks/update-star-history.yml)）、[Contributors 墙](templates/blocks/contributors-maintainers.md)（+ [Action](templates/blocks/update-contributors.yml)）、[PR 化定时刷新 Action](templates/blocks/sync-readme.yml)、[安全 AI 提示词](templates/blocks/ai-install-prompts.md)、[`llms.txt`](templates/blocks/llms-txt.md)、[社区二维码卡](templates/blocks/community-qr-cards.md) 与 [双许可声明](templates/blocks/trust-and-license-split.md)。

---

## 开箱即用的零依赖 CLI 与 GitHub Action

全部脚本仅依赖 **Python 3.10+ 标准库**（`dependencies = []`）。支持直接通过 PyPI 安装独立 Wheel（`pip install readme-craft-kit`，安装后直接运行 `readme-craft` 命令）、单文件直跑，或 4 行接入 GitHub Actions：

```bash
# 0. 安装独立零依赖 CLI（或通过 uvx 零安装直接体验）并体检本机工具链
pip install readme-craft-kit
uvx --from readme-craft-kit readme-craft score .
readme-craft doctor

# 1. 给本地或任意远程 GitHub 仓库打 0-100 分体检，并安全自动修复机械问题
readme-craft score .
readme-craft score owner/repo --svg-out docs/assets/readme-score --badge-out docs/assets/badges/readme-score.svg
readme-craft fix . --dry-run

# 2. 零幻觉扫仓提取真实元数据，一键生成 7 套双语模板之一
readme-craft scan . --json
readme-craft init --target . --template portal-minimal --bilingual --dry-run

# 3. 生成大厂级无框极简品牌套件（16px 剪影验收 + 1280x640 PNG 社交封面）
readme-craft icon --preset readme --palette cyan --icon-mode brand-mark --kit-dir docs/assets/brand-kit --rasterize-png
readme-craft icon --backend nano-banana --ai-style luminous-2.5d --subject "origami crane" --surface both --out docs/assets/icon --dry-run

# 4. 生成 1200x300 双主题封面图、462x62 动画安装条与 270x94 统一赞助卡片
readme-craft banner --mode cover --style editorial-glass --palette cyan --preset readme --theme both \
  --lang zh --title "MyTool" --subtitle "极速、零依赖开发者工具箱" --pills "MIT,CLI,双主题" --out docs/assets/cover
readme-craft banner --mode install-pill --theme both --command "pip install my-tool" --out docs/assets/install-pill
readme-craft banner --mode sponsor-card --theme both --placeholder --lang zh --out docs/assets/sponsor-slot

# 5. 迁移旧版 shields.io 徽章，生成动图 WebP / GIF / Studio 舞台演示
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run
readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo-dark.svg
readme-craft gif --input recording.mp4 --out docs/assets/demo.webp --format webp --profile hero --dry-run

# 6. Archify 桥接、非代码贡献者墙（.all-contributorsrc）、Star 曲线、锚点同步、MCP 与严格体检
readme-craft archify workflow .archify/workflow-zh.json docs/assets/workflow-zh --template flagship-visual --animate-flow
readme-craft contributors --repo <owner>/<repo> --merge-extra .all-contributorsrc --show-types --out docs/assets/contributors.svg
readme-craft sync . --check
readme-craft lint . --strict --format github
readme-craft mcp --list-tools
```

### 接入 GitHub Actions（支持 Sticky PR 评分评论）与 `pre-commit`

支持一行命令自动生成 `.github/workflows/readme-audit.yml` 与 `.pre-commit-config.yaml`（先跑 `readme-craft setup-ci --dry-run` 预览），也可直接复制配置：

```yaml
# .github/workflows/readme-audit.yml（开启 sticky PR 评论需 pull-requests: write）
- uses: actions/checkout@v7
- uses: YOIMIYA66/readme-craft@v1
  with:
    mode: "score"        # lint | sync-check | score（向 Step Summary 写入评分卡并导出 score/grade/passed outputs）
    min-score: "80"
    comment-pr: "true"   # 原位更新单条 PR 评论（fork PR 只读 token 自动优雅跳过）
```

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/YOIMIYA66/readme-craft
    rev: v1.9.0
    hooks:
      - id: readme-craft-lint
      - id: readme-craft-sync-check
```

---

## 快速上手、在线交互 Studio、MCP Server 与 Agent Skill

零安装浏览器直测任意 GitHub 仓库 0–100 分、双仓 A vs B 对比或**离线粘贴/拖放本地 `README.md` 草稿评分**：**[在线交互 Studio（`yoimiya66.github.io/readme-craft`）](https://yoimiya66.github.io/readme-craft/)**（默认首屏即 Live Scorer，支持细分检查项展开与修复命令一键复制；同站可直出双主题封面图、无框 Brand Mark（`16px` 黑白剪影体检）、安装胶囊、赞助卡、离线徽章与 7 套模板预览，100% 静态零后端零 CDN）；也可按 [docs/MCP_INTEGRATION.md](docs/MCP_INTEGRATION.md) 将零依赖 **`readme-craft mcp`**（8 个工具，`fix_readme` 与 `setup_ci` 默认 `dry_run=true`）接入 Cursor / Claude Code / Codex CLI / VS Code / Antigravity，或安装跨 CLI Agent Skill：

```bash
# 通用路径（~/.agents/skills）
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.agents/skills/readme-craft

# Antigravity 全局 Skill 路径（~/.gemini/config/skills）
git clone https://github.com/YOIMIYA66/readme-craft.git ~/.gemini/config/skills/readme-craft

# Claude Code 一键接入 stdio MCP Server
claude mcp add readme-craft -- readme-craft mcp
```

### 一键复制给 AI 辅助接入与体检

```text
请帮我在本机接入 YOIMIYA66/readme-craft 并只读体检当前仓库的 README：

1. 运行 `readme-craft doctor` 检查环境（需 Python 3.10+），并运行 `readme-craft scan . --json` 提取当前仓库真实元数据（禁止臆造安装命令或零依赖徽章）。
2. 将 `https://github.com/YOIMIYA66/readme-craft.git` 直接克隆到我的 Agent Skill 目录（`~/.agents/skills/readme-craft`，Antigravity 为 `~/.gemini/config/skills/readme-craft`；如路径不明确请先询问我）。
3. 先执行只读验证：在 `readme-craft` 内运行 `python -m unittest discover -s tests -v`，再在当前仓库运行 `python <readme-craft>/scripts/lint_readme.py .`。
4. 汇报体检问题、推荐 7 套模板之一 + 无框 Brand Mark / 封面图 + 匹配的 Archify 预设与动图策略，经我确认后再修改文件或执行任何 Git 推送。
```

---

## 上游生态与致谢（不重复造轮子）

本项目明确区分“上游委托”与“零依赖内置脚本”，严格遵守洁净室 MIT 许可边界（完整路由表见 [docs/UPSTREAM_ECOSYSTEM.md](docs/UPSTREAM_ECOSYSTEM.md)）：

| 上游参考项目 | 在工作流中的定位 | 协议 |
| :--- | :--- | :---: |
| **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** | 架构图与 Story 动图主引擎（`export-svg`、`story svg/video/stage`、107 离线 `brands`、源码证据 `draft`、`code-analysis drift`） | Apache-2.0 |
| **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** · **[`charmbracelet/freeze`](https://github.com/charmbracelet/freeze)** | 可复现终端 GIF `.tape` 录制与代码/终端高清截图（SVG/PNG/WebP） | MIT |
| **[`lycheeverse/lychee`](https://github.com/lycheeverse/lychee)** · **[`lingodotdev/lingo.dev`](https://github.com/lingodotdev/lingo.dev)** | 高速异步 CI 链接检查与自动化多语言 README 翻译同步 | Apache-2.0 |
| **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** · **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | 上游 AI 吉祥物/2.5D 图标 Skill 与按仓库 Token 生成的整套 UI 图标库 | MIT |
| **[`vercel/satori`](https://github.com/vercel/satori)** · **[`asciinema/agg`](https://github.com/asciinema/agg)** | 可选 Node JSX→SVG 字体转路径引擎（MPL-2.0）与外部 `.cast -> GIF` 命令行委托*（GPL-3.0 仅 CLI 路由）* | MPL-2.0 / GPL-3.0 |
| **[`star-history/star-history`](https://github.com/star-history/star-history)** · **[`all-contributors`](https://github.com/all-contributors/allcontributors.org)** | 手绘风星标趋势图与非代码贡献者分类体系（已在 `make_star_history.py` 与 `make_contributors.py` 离线支持） | MIT |

---

## 命令速查（按需展开）

<details>
<summary><strong>全部 16 个脚本与统一 CLI 子命令一览</strong></summary>

| 子命令 / 脚本 | 常用参数 | 用途 |
| :--- | :--- | :--- |
| `score` / `scripts/score_readme.py` | `[path \| owner/repo]`, `--compare <target>`, `--format {text,json,markdown}`, `--svg-out`, `--badge-out`, `--min-score` | 本地/远程 GitHub README 6 维度 0–100 打分、双仓对比、双主题评分卡 SVG 与 CI 门禁 |
| `fix` / `scripts/fix_readme.py` | `[repo_root]`, `--only {shields,motion,sync,alt,llms}`, `--with-llms-txt`, `--dry-run`, `--json` | 安全自动修复机械缺陷（离线徽章、动效保护、标记同步、缺失 alt、llms.txt）并输出修复前后分数增量 |
| `scan` / `scripts/scan_repo.py` | `[target]`, `--out`, `--json`, `--probe-cli` | 零幻觉扫仓提取元数据、CLI 入口与真实分发安装渠道 |
| `init` / `scripts/init_readme.py` | `--target`, `--template`（7 款）, `--bilingual`, `--interactive`, `--with-llms-txt`, `--dry-run` | 基于真实扫仓结果一键初始化模板、双主题图标与本地徽章 |
| `badges` / `scripts/make_badges.py` | `--manifest`, `--migrate <README>`, `--list-icons`, `--label`, `--message`, `--color`, `--dry-run` | 离线 crisp SVG 徽章、20 枚内置图标与 `shields.io` 一键迁移 |
| `icon` / `scripts/make_icon.py` | `--icon-mode {brand-mark,mono-geek,app-icon}`, `--kit-dir`, `--rasterize-png`, `--social-preview-png`, `--backend {svg,gpt-image,nano-banana}`, `--from-image`, `--gallery-html` | 无框 Brand Mark、4 件套品牌套件、`16px` 剪影验收、`1280×640` PNG 社交封面与 AI+SVG 融合 |
| `banner` / `scripts/make_banner.py` | `--mode {cover,lockup,install-pill,sponsor-card}`, `--style`, `--theme`, `--lang {en,zh}`, `--placeholder`, `--html-to-png` | `1200×300` 封面图、透明横标、`462×62` 动画安装条、`270×94` 赞助卡片与 2× HTML 快照 |
| `gif` / `scripts/make_gif.py` | `--input`, `--out`, `--format {gif,webp,mp4}`, `--profile {hero,feature,micro}`, `--stage-spec`, `--stage-svg`, `--dry-run` | 调色板优化 GIF / 动图 WebP / MP4 转换器与 1040×500 Studio 舞台动图生成器 |
| `contributors` / `scripts/make_contributors.py` | `--repo` / `--input`, `--merge-extra`, `--show-types`, `--emit-markdown`, `--mode {grid,maintainers}`, `--theme` | 自托管圆形 Base64 头像墙（支持 `.all-contributorsrc` 合并与非代码贡献微标） |
| `star-history` / `scripts/make_star_history.py` | `--repo` / `--input`, `--theme {both,light,dark}`, `--accent`, `--max-samples`, `--out`, `--dry-run` | 零超时自托管手绘风亮暗双主题 Star History SVG |
| `archify` / `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--template`, `story --mode {svg,video,stage,gif}`, `brands`, `draft`, `check-freshness` | 深度桥接 Archify v3.4+：10 图型、模板预设联动、Story SVG/MP4/GIF、107 品牌标与 `.archify/` 新鲜度门禁 |
| `sync` / `scripts/sync_readme.py` | `[repo_root]`, `--only {toc,badges,install,contributors,star-history}`, `--dry-run`, `--check`, `--json` | 基于 `<!-- readme-craft:<id>:start/end -->` 的原位刷新与 CI 漂移检查 |
| `doctor` / `scripts/doctor.py` | `--json` | 一键体检 Python、`git`、`gh`、`ffmpeg`/`libwebp`、`vhs`、`archify`、PNG 光栅器与 API Key 存在性 |
| `lint` / `scripts/lint_readme.py` | `[repo_root]`, `--strict`, `--format {text,json,github,sarif}`, `--max-hero-badges`, `--max-gif-mb`, `--check-links` | L1/L2/L3 完整性、SARIF 2.1.0 诊断输出、Camo/WebP/自定义协议/attestation/reduced-motion 规则、双语一致性与脱敏门禁 |
| `setup-ci` / `scripts/setup_ci.py` | `[target]`, `--only {all,workflow,pre-commit}`, `--mode {score,lint,sync-check}`, `--min-score`, `--no-pr-comment`, `--force`, `--dry-run`, `--json` | 一键生成 `.github/workflows/readme-audit.yml` 与 `.pre-commit-config.yaml`（默认不覆盖已有配置） |
| `mcp` / `scripts/mcp_server.py` | `--list-tools`, `--version`（默认启动 stdio JSON-RPC 2.0 服务） | 零依赖 stdio MCP Server，暴露 8 个工具（`scan_repo`、`score_readme`、`compare_readmes`、`lint_readme`、`fix_readme`、`setup_ci`、`generate_banner`、`generate_brand_mark`） |

</details>

---

## 本地自检与贡献

```bash
python -m unittest discover -s tests -v
python scripts/lint_readme.py . --strict
python scripts/score_readme.py . --min-score 95
```

变更日志见 [CHANGELOG.md](CHANGELOG.md)，贡献规范见 [CONTRIBUTING.md](CONTRIBUTING.md)，安全披露见 [SECURITY.md](SECURITY.md)，社区行为准则见 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。

## 开源协议

[MIT](LICENSE) © 2026 YOIMIYA66
