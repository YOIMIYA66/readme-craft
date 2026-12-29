<!-- 模板：portal-minimal（简体中文）| 极简大厂门户风格，灵感源自 vercel/next.js、anthropics/claude-code、raycast/extensions 与 zed-industries/zed -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位资源路径。 -->

<div align="center">

<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
    <img src="docs/assets/icon-light.svg" width="72" height="72" alt="<project-name> 标识" />
  </picture>
</a>

<h1><project-name></h1>

<p>面向本地工程与自动化 CI 流水线的高性能、确定性 <code>&lt;domain&gt;</code> 运行时。</p>

<p>
  <a href="https://github.com/<owner>/<repo>/actions/workflows/ci.yml">
    <img src="https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg" alt="CI 状态" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="开源协议：MIT" />
  </a>
</p>

<p>
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

</div>

## 快速开始

```bash
# 安装
curl -LsSf https://github.com/<owner>/<repo>/releases/latest/download/install.sh | sh

# 初始化并校验
<project-name> init && <project-name> run --verify
```

## 相关资源

- **[官方文档](https://docs.<project-name>.dev)** — 安装指南、CLI 参考、配置规范与版本迁移说明。
- **[示例项目](examples/)** — 最小化启动模板、CI 工作流与生产环境集成范例。
- **[安全与隐私](SECURITY.md)** — 漏洞披露通道、数据边界说明与发布产物校验方式。
- **[参与贡献与协议](CONTRIBUTING.md)** — 本地开发配置、Pull Request 规范与 [MIT License](LICENSE)。
