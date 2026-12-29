# Launch & Distribution Kit

Honest, verifiable checklist and ready-to-submit copy for publishing and sharing **`YOIMIYA66/readme-craft`** organically across GitHub, PyPI, GitHub Pages, awesome lists, and developer communities. All statements below reflect verified repository facts only.

---

## 1. GitHub About Metadata & Curated Topics

### Repository Description

```text
Zero-dependency GitHub README engineering kit: 0-100 scorer, safe auto-fixer, strict Camo/CSP linter, dual-theme SVG Brand & Banner engine, Composite Action, Agent Skill, and stdio MCP server.
```

### Curated GitHub Topics (18 tags)

```text
readme
readme-generator
readme-templates
github-readme
documentation
markdown-linter
svg-generator
badges
dark-mode
github-actions
python-cli
zero-dependencies
mcp-server
agent-skill
developer-tools
open-source-tools
llms-txt
archify
```

---

## 2. PyPI Trusted Publishing Checklist (3 Steps)

`.github/workflows/release.yml` is pre-wired for OIDC Trusted Publishing (`pypa/gh-action-pypi-publish@release/v1`) and gated behind both a `v*.*.*` tag and `vars.PYPI_PUBLISH_ENABLED == 'true'`:

1. **Register Pending Publisher on PyPI:**
   - Open [PyPI Publishing Settings](https://pypi.org/manage/account/publishing/) -> **Add a new pending publisher**:
     - **PyPI Project Name:** `readme-craft-kit` *(installs the `readme-craft` CLI command)*
     - **Owner:** `YOIMIYA66`
     - **Repository name:** `readme-craft`
     - **Workflow name:** `release.yml`
     - **Environment name:** `pypi`
2. **Configure GitHub Environment & Variable:**
   - In GitHub repository **Settings -> Environments**, create an environment named `pypi` (optional: restrict deployment branches/tags to `v*.*.*`).
   - In **Settings -> Secrets and variables -> Actions -> Variables**, add `PYPI_PUBLISH_ENABLED` = `true`.
3. **Tag, Release & Verify Clean Install:**
   - Ensure `pyproject.toml` and `readme_craft/__init__.py` match the release tag, then push the tag:
     ```bash
     git tag v1.8.0
     git push origin v1.8.0
     ```
   - Watch the `Release` workflow (`build-and-verify` clean-venv wheel smoke test -> `publish-pypi`) and confirm `pip install readme-craft-kit && readme-craft --version` works outside the repo.

---

## 3. GitHub Pages Enablement Checklist

Publish the live documentation & interactive site via `pages.yml` to **`https://yoimiya66.github.io/readme-craft/`**:

1. Open GitHub repository **Settings -> Pages -> Build and deployment** and set **Source** to **GitHub Actions**.
2. Confirm `.github/workflows/pages.yml` declares `permissions: { contents: read, pages: write, id-token: write }` and triggers on pushes to `main` (plus `workflow_dispatch`).
3. Trigger or wait for the `pages.yml` run to succeed, then verify `https://yoimiya66.github.io/readme-craft/` in both light and dark color schemes and add the URL to the repository's **About -> Website** field.

---

## 4. Ready-to-Submit Distribution Copy

### A. `matiassingers/awesome-readme` PR Entry

**Proposed entry (under `Tools`):**

```markdown
- [readme-craft](https://github.com/YOIMIYA66/readme-craft) - Zero-dependency Python CLI (16 commands), GitHub Action ([Marketplace](https://github.com/marketplace/actions/readme-craft-lint)) with Sticky PR Comments, pre-commit hooks, Agent Skill, and 8-tool stdio MCP server that scores and compares local or remote READMEs (0-100), safely auto-fixes mechanical issues, lints Camo/CSP/bilingual parity with SARIF output (`lint --format sarif`), and generates dual-theme SVG badges, frameless brand marks, and cover banners; also includes a zero-backend Live Browser Studio & Scorer (https://yoimiya66.github.io/readme-craft/) with GitHub Repo scoring, A vs B Compare Mode, and offline Paste/Drop README draft scoring.
```

**Short PR summary:**

```text
Add `readme-craft` under Tools.

`readme-craft` is an MIT-licensed, zero-dependency Python 3.10+ toolkit distilled from 70 real-world repositories. It ships 16 CLI commands, scoring and comparing (`score --compare`) local or remote GitHub READMEs across 6 dimensions (0-100), safely auto-fixing mechanical defects (static shields.io migration, SVG reduced-motion guards, marker sync, starter llms.txt), lints Camo/CSP and bilingual parity in CI via a Composite GitHub Action on the GitHub Marketplace with Sticky PR Comments and pre-commit hooks (emitting PR annotations or SARIF via `lint --format sarif`), ships a zero-dependency 8-tool stdio MCP server (`fix_readme` and `setup_ci` default to `dry_run=true`), and includes a zero-backend Live Browser Studio & Scorer (GitHub Repo scoring, A vs B Compare Mode, and offline Paste/Drop README scoring). It also generates offline dual-theme SVG badges, frameless brand marks, and <10 KB cover banners.
```

---

### B. Show HN Post

**Title:**

```text
Show HN: Readme-craft – Zero-dependency README scorer, Camo-safe SVG kit, and MCP server
```

**Body:**

```text
Hi HN,

I built readme-craft (https://github.com/YOIMIYA66/readme-craft) because most README template repos stop at placeholder Markdown, while real GitHub READMEs keep breaking in the same mechanical ways:

- Static img.shields.io badges time out behind GitHub's Camo proxy.
- Animated or hand-edited SVGs break under GitHub's CSP (external <image>, <script>, inline handlers) or omit prefers-reduced-motion.
- Dark-box icons and single-theme diagrams clash in light/dark mode.
- Custom URI links like cursor:// or vscode: get silently stripped by GitHub's Markdown sanitizer.
- Bilingual READMEs and install snippets drift away from pyproject.toml / package.json / Cargo.toml / go.mod.

readme-craft is a pure Python 3.10+ stdlib-only toolkit (dependencies = []) distilled from patterns across 70 public repositories. It ships as:
1. A CLI with 16 commands (`score`, `fix`, `lint`, `scan`, `init`, `sync`, `badges`, `icon`, `banner`, `gif`, `contributors`, `star-history`, `archify`, `doctor`, `setup-ci`, `mcp`), plus `lint --format sarif` for SARIF 2.1.0 diagnostics.
2. A 0-100 README Health & Conversion scorer that works on both local directories and remote `owner/repo` slugs (with `--compare` head-to-head diffing), paired with a dry-run-first mechanical fixer (`fix`) that never rewrites user prose.
3. A Composite GitHub Action on the GitHub Marketplace (https://github.com/marketplace/actions/readme-craft-lint) for PR annotations, Sticky PR Comments, and Step Summary scorecards, plus ready-to-run pre-commit hooks (`readme-craft setup-ci`).
4. A zero-dependency 8-tool stdio MCP server (`readme-craft mcp`, where `fix_readme` and `setup_ci` default to `dry_run=true`) and cross-CLI Agent Skill (`SKILL.md`).
5. A Live Browser Studio & Scorer (https://yoimiya66.github.io/readme-craft/) with GitHub Repo scoring, A vs B Compare Mode, and offline Paste/Drop README draft scoring — zero backend and zero CDN.

Try scoring any public repo without modifying anything:
  pip install readme-craft-kit
  readme-craft score .
  readme-craft fix . --dry-run

I would love feedback on the 6-dimension scoring weights, edge cases in the linter (especially monorepos and non-Python projects), and what checks you wish CI caught before a release.
```

---

### C. Reddit (`r/Python` / `r/opensource`)

**Title (`r/Python`):**

```text
I built a zero-dependency Python 3.10+ CLI & stdio MCP server to score, lint, and auto-fix GitHub READMEs (Camo-safe SVGs, dark/light banners, CI action)
```

**Body:**

```markdown
I got tired of debugging broken `shields.io` badges behind GitHub Camo, SVG CSP rejections, dark-mode contrast issues, and out-of-sync bilingual READMEs across repos — so I built **readme-craft** using only the Python 3.10+ standard library (`dependencies = []`).

**Repo:** https://github.com/YOIMIYA66/readme-craft (MIT)

### What it does
- **Live Browser Studio & Scorer (https://yoimiya66.github.io/readme-craft/):** 100% client-side, zero-backend, zero-CDN GitHub Pages app with **GitHub Repo scoring**, **A vs B Compare Mode**, and **Offline Paste/Drop README scoring** — draft and compare READMEs without sending anything to a server.
- **0–100 README Scorer (`readme-craft score .`, `score owner/repo`, or `score . --compare astral-sh/uv`):** Grades and compares repos across 6 transparent dimensions (First-Screen Conversion, Dark/Light & Visual Craft, Camo & Media Hygiene, Ground-Truth & Trust, AI & Agent Readiness, Maintainer & Bilingual Hygiene) and exports `< 6 KB` dual-theme Score Card SVGs or Markdown PR cards.
- **Dry-run-first mechanical auto-fixer (`readme-craft fix . --dry-run`):** Migrates static `img.shields.io` links to offline SVG badges, injects `@media (prefers-reduced-motion: reduce)` into animated local SVGs, refreshes `<!-- readme-craft:* -->` marker sections, and optionally scaffolds a truthful `llms.txt` from real package manifests — without ever touching prose.
- **Strict Linter, Composite GitHub Action & pre-commit hooks:** Catches broken links/anchors, oversized GIFs/WebPs/PNGs (pure-stdlib header dimension parsing), stripped custom URI schemes (`cursor://`, `vscode:`), unpinned `gh attestation verify` flags, bilingual heading/version drift, and accidentally committed local paths or token prefixes. Run it via the **Composite GitHub Action on the GitHub Marketplace** (https://github.com/marketplace/actions/readme-craft-lint) with **Sticky PR Comments**, emit **SARIF 2.1.0** via `lint --format sarif`, or install the **pre-commit hooks** with `readme-craft setup-ci`.
- **Dual-Theme SVG Engine & 16 CLI commands:** Generates frameless Brand Marks, `< 10 KB` `1200×300` Cover Banners, `462×62` CSS Install Pills, `270×94` Sponsor Cards, and `1280×640` Social Previews across all 16 zero-dependency commands (`score`, `fix`, `lint`, `scan`, `init`, `sync`, `badges`, `icon`, `banner`, `gif`, `contributors`, `star-history`, `archify`, `doctor`, `setup-ci`, `mcp`).
- **Zero-dep 8-tool stdio MCP Server (`readme-craft mcp`):** Exposes 8 tools (`scan_repo`, `score_readme`, `compare_readmes`, `lint_readme`, `fix_readme` & `setup_ci` with `dry_run=true` default, `generate_banner`, `generate_brand_mark`) for Cursor, Claude Code, Codex CLI, VS Code, and Antigravity.

### Quick try
```bash
pip install readme-craft-kit
readme-craft score .
readme-craft lint . --strict
```

Happy to hear feedback on any false positives or missing checks!
```

---

### D. 中文开发者社区（V2EX / Linux.do / 阮一峰科技爱好者周刊）

#### V2EX / Linux.do 分享帖模板

**标题：**

```text
开源了一个零依赖的 GitHub README 工程化工具箱 readme-craft：0-100 评分、安全自动修复、深浅双模 SVG 生成与 stdio MCP Server
```

**正文：**

```markdown
写开源项目 README 时经常遇到一堆机械但很烦人的问题：
- `img.shields.io` 静态徽章在 GitHub Camo 代理下间歇性超时裂图；
- 自己画的图或图标没有适配 GitHub 深浅双模，在暗色/亮色下观感割裂；
- SVG 动画忘了加 `prefers-reduced-motion`，或引用了外部资源被 GitHub CSP 静默拦截；
- 中英文双语 README（`README.md` / `README.zh-CN.md`）改着改着章节、图片和版本号就漂移了；
- 介绍文案和实际的 `pyproject.toml` / `package.json` / `Cargo.toml` / `go.mod` 脱节。

于是做了 **readme-craft**（MIT 协议，纯 Python 3.10+ 标准库零第三方依赖）：
https://github.com/YOIMIYA66/readme-craft

### 核心能力
1. **在线 Live Browser Studio & Scorer（https://yoimiya66.github.io/readme-craft/）：** 纯前端、零后端、零 CDN，支持 **GitHub 仓库 README 评分**、**A vs B 对比模式** 以及 **离线粘贴/拖拽 README 草稿评分**，文档不会上传到任何服务器。
2. **README 0–100 六维体检评分与对比（`score` / `--compare`）：** 支持本地仓库、远程 `owner/repo` 及双仓横向对比，给出分项得分、可导出双模 SVG 评分卡与 Markdown PR 卡片。
3. **只改机械项、不改正文的安全自动修复（`fix`）：** 自动把静态 `shields.io` 迁成本地离线 SVG 徽章、给动画 SVG 补 `prefers-reduced-motion`、刷新标记区块（TOC/徽章/安装方式）、按真实项目清单生成 `llms.txt`，并输出修复前后分数变化。
4. **严格 Lint + GitHub Marketplace Composite Action + pre-commit hooks（`lint` / `action.yml` / `setup-ci`）：** 检查断链/锚点、`<picture>` 深浅配对、超标 GIF/PNG/WebP 尺寸、会被 GitHub 吞掉的 `cursor://` 自定义协议、双语漂移，以及发布前本地路径/密钥前缀脱敏；支持 `--format github` PR 注解与 `--format sarif`（SARIF 2.1.0），并通过 [GitHub Marketplace Action](https://github.com/marketplace/actions/readme-craft-lint) 提供 Sticky PR Comments，`readme-craft setup-ci` 可生成 CI workflow 与 pre-commit 配置。
5. **双模 SVG 品牌与 Banner 引擎（`icon` / `banner` / `badges`）：** 离线生成无底框 Brand Mark、`< 10 KB` 的 `1200×300` 中英文双模封面 Banner、`462×62` 终端安装胶囊和赞助商卡片，全套 16 个零依赖 CLI 命令开箱即用。
6. **AI Agent 友好（8-tool MCP Server + Cross-CLI Skill）：** 内置零依赖 stdio MCP Server（`readme-craft mcp`，8 个工具：`scan_repo`、`score_readme`、`compare_readmes`、`lint_readme`、`fix_readme`、`setup_ci`、`generate_banner`、`generate_brand_mark`；`fix_readme` 与 `setup_ci` 默认 `dry_run=true`），可直接接入 Cursor / Claude Code / Codex CLI / VS Code / Antigravity。

### 试用命令
```bash
pip install readme-craft-kit
readme-craft score .
readme-craft fix . --dry-run
```

欢迎大家拿自己的项目跑一下 `score` 和 `lint`，有误报或建议直接提 Issue！
```

#### 阮一峰《科技爱好者周刊》投稿模板

```markdown
- **项目名称：** readme-craft
- **仓库地址：** https://github.com/YOIMIYA66/readme-craft
- **开源协议：** MIT
- **一句话简介：** 零依赖 Python 3.10+ GitHub README 工程化工具箱（16 个 CLI 命令），支持本地/远程 README 六维 0–100 评分与 `--compare` 双仓对比、机械缺陷安全自动修复、Camo/CSP 与双语一致性检查（含 `lint --format sarif` 输出 SARIF 2.1.0）、GitHub Marketplace Composite Action（Sticky PR Comments）与 pre-commit hooks、深浅双模 SVG 封面/图标生成、零后端在线 Studio（GitHub 仓库评分 + A vs B 对比 + 离线粘贴/拖拽草稿评分），以及面向 AI 编程客户端的 8-tool 零依赖 stdio MCP Server（`fix_readme` 与 `setup_ci` 默认 `dry_run=true`）。
- **推荐理由：** 总结了 70 个开源项目的 README 实践，用纯标准库实现了徽章离线化（避免 shields.io Camo 超时）、双模 `<picture>` 资产生成、发布前敏感路径/密钥检查、GitHub Actions / Marketplace 集成与 pre-commit 工作流，并附带纯前端零后端的在线评分 Studio，开箱即用。
```
