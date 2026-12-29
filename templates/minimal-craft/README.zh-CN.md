<!-- 模板：minimal-craft（简体中文）| 高信噪比左对齐风格，灵感源自 uv / claude-code / codex -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位资源路径。 -->

<p align="right">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

# <project-name>

[![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/ci.yml)
[![开源协议：MIT](docs/assets/badges/license-mit.svg)](LICENSE)

使用 `<language>` 编写的高性能单一二进制 `<domain>` 工具，专为确定性的本地开发与 CI 流程打造。

<!-- 双主题性能基准或终端演示图 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmark-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/benchmark-light.svg" />
  <img src="docs/assets/benchmark-light.svg" width="760" alt="<project-name> 性能基准对比" />
</picture>

## 核心特性

- **单一静态二进制** — 零运行时依赖，冷启动耗时低于 15 ms。
- **开箱即用** — 原生兼容现有 `<ecosystem>` 配置文件与目录结构。
- **跨平台确定性** — macOS、Linux 与 Windows 下输出字节级一致。
- **安全默认项** — 提供 `--dry-run` 预演模式，先预览差异再写入磁盘。
- **结构化诊断** — 原生支持 JSON 输出与标准退出码，便于 CI 集成。

## 安装

**macOS 与 Linux：**

```bash
curl -LsSf https://github.com/<owner>/<repo>/releases/latest/download/install.sh | sh
```

**Windows (PowerShell)：**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://github.com/<owner>/<repo>/releases/latest/download/install.ps1 | iex"
```

**包管理器（Homebrew / uv）：**

```bash
brew install <project-name>   # 或：uv tool install <project-name>
```

## 快速上手

30 秒完成初始化并运行首次校验：

```bash
<project-name> init demo && cd demo
<project-name> run --verify
```

```text
Initialized demo/config.toml
[1/2] Validating inputs ... ok (4ms)
[2/2] Writing dist/output.json ... ok (9ms)
Done in 13ms.
```

在不写入磁盘的情况下预演变更，或输出供 CI 解析的 JSON：

```bash
<project-name> run --dry-run --format json
```

## 配置说明

在项目根目录创建 `config.toml`，即可统一本地与 CI 的默认参数：

```toml
[project]
name = "<project-name>"
output_dir = "dist"
strict = true
```

## 完整文档

- [安装与升级指南](docs/installation.md)
- [CLI 命令参考](docs/cli.md)
- [配置文件规范](docs/configuration.md)
- [性能基准与测试方法](docs/benchmarks.md)
- [更新日志](CHANGELOG.md)

## 开源协议

基于 [MIT License](LICENSE) 开源。
