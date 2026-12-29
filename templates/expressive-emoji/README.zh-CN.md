<!-- 模板：expressive-emoji（简体中文）| 适用于桌面应用、创意工具、AI 伴侣与社区驱动项目 -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位资源路径。 -->

<div align="center">

<!-- 居中 Hero 横幅（双主题 <picture>：GitHub 会按用户深浅主题自动切换） -->
<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg" />
    <img src="docs/assets/banner-light.svg" width="680" alt="<project-name> 双主题封面横幅" />
  </picture>
</a>

# ✨ <project-name>

**用一句话传递产品温度与核心体验：说明 `<project-name>` 为你的桌面、编辑器或日常工作流带来什么改变。**

<p>
  <a href="https://github.com/<owner>/<repo>/releases">
    <img src="https://flat.badgen.net/github/release/<owner>/<repo>" alt="最新版本徽章" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="开源协议：MIT" />
  </a>
  <img src="docs/assets/badges/platform-macos-win-linux.svg" alt="支持 macOS · Windows · Linux" />
</p>

<p>
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<br />

<!-- 主视觉演示 GIF -->
<img src="docs/assets/hero-demo.gif" width="780" alt="<project-name> 使用演示" />

</div>

---

## 🎯 核心亮点

- 🚀 **即开即用** — 无需繁琐配置文件，打开即可获得实时反馈。
- 🎨 **主题与皮肤** — 内置清爽浅色、柔和深色与可扩展自定义主题。
- 🔌 **融入现有工具链** — 通过轻量适配器无缝衔接你常用的编辑器与工作流。
- 🛡️ **本地隐私优先** — 全程本地运行，无需注册云端账号。

## 🎬 功能预览画廊

<!-- 灵感源自 clawd-on-desk：紧凑三栏预览表，可替换为 GIF 或 GitHub 原生 MP4 视频 -->
<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/assets/preview-workspace.gif" width="240" alt="实时工作区预览" /><br />
      <strong>⚡ 实时工作区</strong><br />
      <sub>输入即预览，所见即所得</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/preview-themes.gif" width="240" alt="自适应主题预览" /><br />
      <strong>🌙 自适应主题</strong><br />
      <sub>自动跟随系统浅色 / 深色模式</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/preview-shortcuts.gif" width="240" alt="键盘优先演示" /><br />
      <strong>⌨️ 键盘优先</strong><br />
      <sub>命令面板一键直达全部操作</sub>
    </td>
  </tr>
</table>

## ⚡ 快速开始

### 方式一：下载预编译安装包（推荐）

前往 [Releases 页面](https://github.com/<owner>/<repo>/releases/latest) 下载对应系统版本：

- **macOS**：`<project-name>-darwin-universal.dmg`（同时支持 Apple Silicon 与 Intel）
- **Windows**：`<project-name>-win32-x64-setup.exe`
- **Linux**：`<project-name>-linux-x86_64.AppImage`

### 方式二：从源码运行

<details>
<summary>🛠️ 展开查看本地构建与启动命令</summary>

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>

# 安装依赖并启动开发模式
npm install
npm run dev
```

</details>

## 🧩 生态集成

> **无缝配合以下工具使用：** `VS Code` · `Cursor` · `Claude Code` · `Obsidian` · `Raycast` · `GitHub Actions`

## 📚 使用指南

| 指南 | 内容概览 | 链接 |
| :--- | :--- | :--- |
| **新手入门** | 首次启动、系统权限与工作区初始化 | [docs/getting-started.md](docs/getting-started.md) |
| **自定义主题** | 编写自己的配色方案与图标包 | [docs/themes.md](docs/themes.md) |
| **插件接口** | 通过自定义触发器扩展 `<project-name>` | [docs/plugins.md](docs/plugins.md) |
| **故障排查** | 常见系统问题修复与日志路径说明 | [docs/troubleshooting.md](docs/troubleshooting.md) |

## 🤝 社区与贡献者

<!-- 可选：使用 scripts/make_contributors.py 生成自托管 SVG 后取消注释 -->
<!--
<p align="center">
  <img src="docs/assets/maintainers.svg" width="660" alt="项目维护者徽章墙" />
</p>
<p align="center">
  <a href="https://github.com/<owner>/<repo>/graphs/contributors">
    <img src="docs/assets/contributors.svg" width="840" alt="项目贡献者徽章墙" />
  </a>
</p>
-->

<!-- 可选：仓库 Star 达到 50+ 后可启用 Star History 图表（见 templates/blocks/star-history.md） -->

有创意想法或想分享你的桌面搭配？欢迎前往 [GitHub Discussions](https://github.com/<owner>/<repo>/discussions) 交流或提交 Issue！

## 📄 开源协议与致谢

- **开源协议**：代码遵循 [MIT License](LICENSE)。（若形象/美术资源采用独立协议，可参考 `templates/blocks/trust-and-license-split.md` 进行拆分声明。）
- **致谢**：感谢每一位 `<project-name>` 社区贡献者与测试用户的支持！
