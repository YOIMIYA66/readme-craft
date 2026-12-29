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
     - **PyPI Project Name:** `readme-craft`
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
     git tag v1.5.0
     git push origin v1.5.0
     ```
   - Watch the `Release` workflow (`build-and-verify` clean-venv wheel smoke test -> `publish-pypi`) and confirm `pip install readme-craft && readme-craft --version` works outside the repo.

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
- [readme-craft](https://github.com/YOIMIYA66/readme-craft) - Zero-dependency Python CLI, GitHub Action, Agent Skill, and stdio MCP server that scores local or remote READMEs (0-100), safely auto-fixes mechanical issues, lints Camo/CSP/bilingual parity, and generates dual-theme SVG badges, frameless brand marks, and cover banners.
```

**Short PR summary:**

```text
Add `readme-craft` under Tools.

`readme-craft` is an MIT-licensed, zero-dependency Python 3.10+ toolkit distilled from 70 real-world repositories. It scores local or remote GitHub READMEs across 6 dimensions (0-100), safely auto-fixes mechanical defects (static shields.io migration, SVG reduced-motion guards, marker sync, starter llms.txt), lints Camo/CSP and bilingual parity in CI via a Composite GitHub Action, and generates offline dual-theme SVG badges, frameless brand marks, and <10 KB cover banners.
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
1. A CLI (`score`, `fix`, `lint`, `scan`, `init`, `sync`, `badges`, `icon`, `banner`, `gif`, `contributors`, `star-history`, `archify`, `doctor`, `mcp`).
2. A 0-100 README Health & Conversion scorer that works on both local directories and remote `owner/repo` slugs, paired with a dry-run-first mechanical fixer (`fix`) that never rewrites user prose.
3. A Composite GitHub Action (`YOIMIYA66/readme-craft@v1`) for PR annotations and Step Summary scorecards.
4. A zero-dependency stdio MCP server (`readme-craft mcp`) and cross-CLI Agent Skill (`SKILL.md`).

Try scoring any public repo without modifying anything:
  pip install git+https://github.com/YOIMIYA66/readme-craft.git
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
- **0–100 README Scorer (`readme-craft score .` or `score owner/repo`):** Grades a repo across 6 transparent dimensions (First-Screen Conversion, Dark/Light & Visual Craft, Camo & Media Hygiene, Ground-Truth & Trust, AI & Agent Readiness, Maintainer & Bilingual Hygiene) and exports `< 6 KB` dual-theme Score Card SVGs or Markdown PR cards.
- **Dry-run-first mechanical auto-fixer (`readme-craft fix . --dry-run`):** Migrates static `img.shields.io` links to offline SVG badges, injects `@media (prefers-reduced-motion: reduce)` into animated local SVGs, refreshes `<!-- readme-craft:* -->` marker sections, and optionally scaffolds a truthful `llms.txt` from real package manifests — without ever touching prose.
- **Strict Linter & Composite GitHub Action:** Catches broken links/anchors, oversized GIFs/WebPs/PNGs (pure-stdlib header dimension parsing), stripped custom URI schemes (`cursor://`, `vscode:`), unpinned `gh attestation verify` flags, bilingual heading/version drift, and accidentally committed local paths or token prefixes.
- **Dual-Theme SVG Engine:** Generates frameless Brand Marks, `< 10 KB` `1200×300` Cover Banners, `462×62` CSS Install Pills, `270×94` Sponsor Cards, and `1280×640` Social Previews.
- **Zero-dep stdio MCP Server (`readme-craft mcp`):** Exposes 6 tools (`scan_repo`, `score_readme`, `lint_readme`, `fix_readme` with `dry_run=true` default, `generate_banner`, `generate_brand_mark`) for Cursor, Claude Code, Codex CLI, VS Code, and Antigravity.

### Quick try
```bash
pip install git+https://github.com/YOIMIYA66/readme-craft.git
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
1. **README 0–100 六维体检评分（`score`）**：支持本地仓库和远程 `owner/repo`，给出分项得分、可导出双模 SVG 评分卡与 Markdown PR 卡片。
2. **只改机械项、不改正文的安全自动修复（`fix`）**：自动把静态 `shields.io` 迁成本地离线 SVG 徽章、给动画 SVG 补 `prefers-reduced-motion`、刷新标记区块（TOC/徽章/安装方式）、按真实项目清单生成 `llms.txt`，并输出修复前后分数变化。
3. **严格 Lint + 4 行接入 GitHub Actions（`lint` / `action.yml`）**：检查断链/锚点、`<picture>` 深浅配对、超标 GIF/PNG/WebP 尺寸、会被 GitHub 吞掉的 `cursor://` 自定义协议、双语漂移，以及发布前本地路径/密钥前缀脱敏。
4. **双模 SVG 品牌与 Banner 引擎（`icon` / `banner` / `badges`）**：离线生成无底框 Brand Mark、`< 10 KB` 的 `1200×300` 中英文双模封面 Banner、`462×62` 终端安装胶囊和赞助商卡片。
5. **AI Agent 友好（MCP Server + Cross-CLI Skill）**：内置零依赖 stdio MCP Server（`readme-craft mcp`，6 个工具，`fix_readme` 默认 `dry_run=true`），可直接接入 Cursor / Claude Code / Codex CLI / VS Code / Antigravity。

### 试用命令
```bash
pip install git+https://github.com/YOIMIYA66/readme-craft.git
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
- **一句话简介：** 零依赖 Python 3.10+ GitHub README 工程化工具箱，支持本地/远程 README 六维 0–100 评分、机械缺陷安全自动修复、Camo/CSP 与双语一致性检查、深浅双模 SVG 封面/图标生成，以及面向 AI 编程客户端的 stdio MCP Server。
- **推荐理由：** 总结了 70 个开源项目的 README 实践，用纯标准库实现了徽章离线化（避免 shields.io Camo 超时）、双模 `<picture>` 资产生成、发布前敏感路径/密钥检查与 GitHub Actions 集成，开箱即用。
```
