<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
  <img src="docs/assets/icon-light.svg" alt="readme-craft logo" width="84" height="84" />
</picture>

# readme-craft

**高转化、零超时的 GitHub README 工程化套件 — 绑定 Archify 亮暗双主题流程图、4 套双语模板、一键迁移 `shields.io`、Composite GitHub Action、跨 CLI Agent Skill 与零依赖 Python 3 工具箱。**

<p>
  <a href="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml"><img src="https://github.com/YOIMIYA66/readme-craft/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" height="20" /></a>
  <a href="LICENSE"><img src="docs/assets/badges/license-mit.svg" alt="MIT License" height="20" /></a>
  <img src="docs/assets/badges/python-3-10.svg" alt="Python 3.10+" height="20" />
  <img src="docs/assets/badges/dependencies-zero-stdlib.svg" alt="零第三方依赖" height="20" />
  <a href="#内置-4-套双语模板"><img src="docs/assets/badges/templates-4-styles.svg" alt="4 套双语模板" height="20" /></a>
  <a href="docs/SVG_PLAYBOOK.md"><img src="docs/assets/badges/diagrams-archify.svg" alt="Archify 上游流程图" height="20" /></a>
  <a href="SKILL.md"><img src="docs/assets/badges/agent-skill-cross-cli.svg" alt="跨 CLI Agent Skill" height="20" /></a>
</p>

[English](README.md) · **简体中文** · [工作流指南](docs/WORKFLOW.md) · [SVG 实战手册](docs/SVG_PLAYBOOK.md) · [徽章防超时策略](docs/BADGE_STRATEGY.md) · [上游生态与致谢](docs/UPSTREAM_ECOSYSTEM.md) · [Agent Skill](SKILL.md)

<br />

<img src="docs/assets/terminal-demo.svg" alt="readme-craft CLI 终端演示：一键脚手架、迁移 shields.io 徽章、导出 Archify 双主题 SVG 并通过严格体检" width="92%" />

</div>

> **给 AI 智能体与检索工具：** 请先阅读 [llms.txt](llms.txt) 获取模板、可选积木、生成器脚本与门禁规则的轻量索引，或直接加载 [SKILL.md](SKILL.md)。

---

## 为什么做 `readme-craft`？

市面上大多数 README 模板库只停留在静态 Markdown 占位符。真实开源项目的 README 往往会在同一批工程细节上翻车：`img.shields.io` 徽章经过 GitHub `camo.githubusercontent.com` 代理频频超时裂图；架构图在深色模式下刺眼发白；SVG 里的外链 `<image>` 被 GitHub CSP 静默拦截；演示 GIF 动辄 15 MB 加载极慢；中英文 README 更新几轮后彻底漂移。

`readme-craft` 提炼自 GitHub 10 万+ Star 热门项目（`uv`、`browser-use`、`dify`、`claude-code`、`codex`、`clawd-on-desk` 等）与优秀上游 Skill，将整套流程沉淀为 **1 个跨 CLI Agent Skill**、**1 个可 4 行接入的 Composite GitHub Action** 与 **7 个零依赖 Python 3 开箱即用脚本**。

| 常见痛点 | 传统 README 模板 | `readme-craft` 方案 |
| :--- | :--- | :--- |
| **徽章经 Camo 加载超时** | 大量硬编码 `img.shields.io/badge/...` 外链 | **三层策略 + 一键 `--migrate`**：老仓库静态 `shields.io` 一键离线本地化（`make_badges.py`）+ 20 枚内置几何图标 + GitHub 原生 CI + `flat.badgen.net` |
| **深色模式架构图刺眼** | 裸 Mermaid 或白底 PNG | **绑定 Archify 上游（`archify_bridge.py`）**：一键导出亮暗双主题 `--animate-flow` 动效 SVG + 响应式 `<picture>` |
| **Logo、图标与封面图** | 手写 SVG 坐标或依赖外部付费工具 | **不重复造轮子**：IP 吉祥物/拟物图标路由到 `ip-as-logo-skill`、完整 UI 图标库路由到 `generate-icons`；离线矢量 Logo 用 `make_icon.py`（8 套预设 + 32px 亮暗画廊 + 1280×640 社交封面图） |
| **贡献者墙与 Star 曲线** | 依赖易限流的第三方服务或外链头像失效 | **100% 自托管 `make_contributors.py` 与 `make_star_history.py`**（Base64 圆形 `<clipPath>` 头像墙 + 手绘风亮暗双主题星标曲线 + 每周自动刷新 Action） |
| **断链、PR 门禁与脱敏** | 全靠肉眼检查 | **`lint_readme.py --strict --format github` + `action.yml`**：PR 行内标红报错，覆盖断链、锚点、`<picture>`、shields 回归、Camo CSP、图片尺寸、代码块语言与本机路径泄露 |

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

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/templates-overview-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/templates-overview-light.svg" />
    <img src="docs/assets/templates-overview-light.svg" alt="4 套内置双语 README 模板视觉结构总览" width="100%" />
  </picture>
</p>

每套模板均同时提供 **英文（`README.md`）** 与 **简体中文（`README.zh-CN.md`）** 版本：

| 模板 | 风格特征 | 适用项目 | 文件 |
| :--- | :--- | :--- | :--- |
| **`flagship-visual`**（视觉旗舰） | 居中 80px 矢量 Logo、自托管徽章、首屏演示、Archify 双主题流程图、痛点对比表、安全优先 AI 提示词、`<details>` 折叠参考 | 旗舰 CLI、SDK、AI Agent 工具、系统软件 | [EN](templates/flagship-visual/README.md) · [中文](templates/flagship-visual/README.zh-CN.md) |
| **`expressive-emoji`**（Emoji 亲和） | 轻快 Emoji 视觉锚点、多格 GIF 预览墙 `<table>`、二进制直装表 + 折叠源码构建、生态栏、社区与贡献者墙 | 社区应用、桌面小工具、插件、合集/画廊 | [EN](templates/expressive-emoji/README.md) · [中文](templates/expressive-emoji/README.zh-CN.md) |
| **`minimal-craft`**（极简硬核） | 左对齐纯文本标题、0–3 个核心徽章、单张高信噪比视觉证明、按 OS 分组一行安装、30 秒跑通示例，严控 ~90 行 | 底层库、轻量 CLI、基础设施工具 | [EN](templates/minimal-craft/README.md) · [中文](templates/minimal-craft/README.zh-CN.md) |
| **`guide-runbook`**（教程排障） | 方案对比速选表、`> [!IMPORTANT]` 安全边界框、Archify 排障决策图、错误码 FAQ、折叠本地 AI 助手提示词 | 安装指南、系统/IDE 排障手册、配置模板库 | [EN](templates/guide-runbook/README.md) · [中文](templates/guide-runbook/README.zh-CN.md) |

### 按需拼装的可选积木（`templates/blocks/`）

- **[Star History 手绘趋势图](templates/blocks/star-history.md)** — 官方 `star-history.com` 亮暗 `<picture>` 或 100% 自托管 `make_star_history.py` + 每周刷新 [GitHub Action](templates/blocks/update-star-history.yml)（建议项目达 `50+` Stars 后开启）。
- **[Maintainers / Contributors SVG 头像墙](templates/blocks/contributors-maintainers.md)** — 通过 `make_contributors.py` 生成零外部依赖的自托管圆形头像墙 + 每周刷新 [GitHub Action](templates/blocks/update-contributors.yml)（同步保留 `contrib.rocks` 一行备选）。
- **[一键复制给 AI 的提示词](templates/blocks/ai-install-prompts.md)** — 分三档安全护栏：普通 CLI（A 档）、涉系统权限（B 档：只读预检 + 确认门禁 + 回滚校验）、教程排障折叠块（C 档）。
- **[`llms.txt` 仓库导航](templates/blocks/llms-txt.md)**、**[多格 GIF 预览墙](templates/blocks/gif-showcase-grid.md)**、**[VHS `.tape` 脚本](templates/blocks/demo.tape)**、**[社区二维码双栏卡](templates/blocks/community-qr-cards.md)** 与 **[代码/素材双许可声明](templates/blocks/trust-and-license-split.md)**。

---

## 开箱即用的零依赖 CLI 与 GitHub Action

全部脚本仅依赖 **Python 3.10+ 标准库**（`dependencies = []`）。既可单文件拷走直跑，也可本地 `pip install -e .` 启用统一 `readme-craft` 命令，或 4 行接入 GitHub Actions：

```bash
# 0. 可选：安装统一命令行入口（零第三方依赖）
pip install -e .

# 1. 自动识别 git / LICENSE / 语言版本 / CI，一键生成 README + Logo + 本地徽章
readme-craft init --target . --template flagship-visual --bilingual --dry-run

# 2. 老仓库一键迁移：把 README.md 中所有静态 img.shields.io/badge/... 无损转为本地 SVG
readme-craft badges --migrate README.md --out-dir docs/assets/badges --dry-run

# 3. 生成亮/暗双背景 128x128 矢量 Logo、32px 对比画廊 HTML 与 1280x640 GitHub 社交封面图
readme-craft icon --preset readme --palette cyan --surface both --label "MyTool" \
  --out docs/assets/icon --gallery-html .tmp/gallery.html --social-preview docs/assets/social-preview.svg

# 4. 调用上游 Archify 导出亮暗双主题动效 SVG、校验 Camo 安全并输出 <picture>
readme-craft archify workflow .archify/flow.json docs/assets/workflow --theme both --animate-flow

# 5. 自托管生成 Contributors 头像墙与手绘风亮暗 Star History 趋势图
readme-craft contributors --repo <owner>/<repo> --out docs/assets/contributors.svg
readme-craft star-history --repo <owner>/<repo> --theme both --out docs/assets/star-history

# 6. 执行严格 README 体检门禁（支持 text / json / github PR 行内注释）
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
4. 汇报体检问题、推荐 4 套模板之一及适配的可选积木（以及是否用 `--migrate` 一键本地化旧版 shields.io 徽章），经我确认后再修改文件或执行任何 Git 推送。
```

---

## 上游生态与致谢（不重复造轮子）

本项目明确区分“上游委托”与“零依赖内置脚本”，并严格遵守洁净室 MIT 许可边界（完整路由表见 [docs/UPSTREAM_ECOSYSTEM.md](docs/UPSTREAM_ECOSYSTEM.md)）：

| 上游参考项目 | 在工作流中的定位 | 协议 |
| :--- | :--- | :---: |
| **[`tt-a1i/archify`](https://github.com/tt-a1i/archify)** | 架构图/流程图主引擎（`export-svg --theme both --animate-flow`、`story svg/video`） | Apache-2.0 |
| **[`s1dashu/ip-as-logo-skill`](https://github.com/s1dashu/ip-as-logo-skill)** | 推荐上游：AI 生成 IP 吉祥物与轻拟物 2.5D App Icon（启发了我们的 32×32 剪影清晰度检查） | MIT |
| **[`sergiobanhos/generate-icons`](https://github.com/sergiobanhos/generate-icons)** | 推荐上游：扫描仓库 CSS Design Token 自动绘制整套定制 UI 图标库 | MIT |
| **[`op7418/logo-generator-skill`](https://github.com/op7418/logo-generator-skill)** | 启发了多方案几何 Logo 同屏对比画廊思路*（`make_icon.py` 为纯洁净室重写）* | 仅参考 |
| **[`rullerzhou-afk/clawd-on-desk`](https://github.com/rullerzhou-afk/clawd-on-desk)** | 启发了自托管 Base64 头像墙与多格 GIF 预览墙*（纯洁净室 MIT Python 重写）* | 仅参考 |
| **[`star-history/star-history`](https://github.com/star-history/star-history)** | 标志性的 XKCD 手绘风星标曲线（同时支持在线 `<picture>` 与离线自托管 `make_star_history.py`） | MIT |
| **[`simple-icons`](https://github.com/simple-icons/simple-icons)** · **[`lucide`](https://github.com/lucide-icons/lucide)** · **[`charmbracelet/vhs`](https://github.com/charmbracelet/vhs)** | 传入 `--icon <file.svg>` 的标准品牌/UI 图标库，以及可复现终端 GIF `.tape` 录制 | CC0 / ISC / MIT |

---

## 命令速查（按需展开）

<details>
<summary><strong>全部 7 个脚本与统一 CLI 子命令一览</strong></summary>

| 子命令 / 脚本 | 常用参数 | 用途 |
| :--- | :--- | :--- |
| `init` / `scripts/init_readme.py` | `--target`, `--template`, `--bilingual`, `--icon-preset`, `--palette`, `--with-llms-txt`, `--force`, `--dry-run` | 自动探测仓库元数据，一键初始化模板、Logo 与本地徽章 |
| `badges` / `scripts/make_badges.py` | `--manifest`, `--migrate <README>`, `--list-icons`, `--label`, `--message`, `--color`, `--style`, `--icon`, `--emit`, `--dry-run` | 离线 crisp SVG 徽章、20 枚内置图标与 `shields.io` 一键迁移 |
| `icon` / `scripts/make_icon.py` | `--preset`（9 款）, `--palette`（6 套）, `--surface {dark,light,both}`, `--lockup-stem`, `--gallery-html`, `--social-preview`, `--dry-run` | 亮/暗双背景 128×128 矢量 Logo、亮暗横幅、32px 对比画廊与 1280×640 社交封面图 |
| `contributors` / `scripts/make_contributors.py` | `--repo` / `--input`, `--mode {grid,maintainers}`, `--columns`, `--limit`, `--theme {universal,light,dark,both}`, `--refresh`, `--dry-run` | 自托管圆形 Base64 头像墙（支持增量缓存与 `[bot]` 自动过滤） |
| `star-history` / `scripts/make_star_history.py` | `--repo` / `--input`, `--theme {both,light,dark}`, `--accent`, `--max-samples`, `--out`, `--dry-run` | 零超时自托管手绘风亮暗双主题 Star History SVG |
| `archify` / `scripts/archify_bridge.py` | `<type> <spec> <out_stem>`, `--theme {both,light,dark}`, `--animate-flow`, `--mobile-stem`, `--alt`, `--caption`, `--dry-run`, `--json` | 桥接上游 `archify export-svg`，自动审计 Camo 安全并输出 `<picture>` |
| `lint` / `scripts/lint_readme.py` | `[repo_root]`, `--files`, `--strict`, `--format {text,json,github}`, `--allow-static-shields`, `--no-hygiene`, `--check-links` | L1/L2/L3 质量、Camo 安全、徽章回归、图片尺寸、代码块卫生与脱敏门禁 |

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
