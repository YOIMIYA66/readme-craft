<!-- 模板：guide-runbook（简体中文）| 适用于环境配置手册、迁移指南与故障排查 Runbook -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位路径。 -->

<p align="right">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

# <guide-title>：配置与排障手册

## 问题背景

清晰描述本手册解决的具体故障现象、网络/权限限制或迁移目标（例如：*“在受限网络或双栈环境下安全安装并校验 `<tool>`，同时不破坏系统原有软件包”*）。

## 方案速览对比

| 方案 | 适用场景 | 所需权限 | 是否可回滚 | 推荐度 |
| :--- | :--- | :--- | :--- | :--- |
| **方案 A：用户级包管理器安装** | 常规个人开发机 | 仅当前用户权限 | 是（`uninstall`） | **推荐（默认）** |
| **方案 B：离线压缩包安装** | 离线环境或代理受限主机 | 仅当前用户权限 | 是（删除目录） | 备选兜底 |
| **方案 C：系统级后台服务** | 需常驻守护进程的共享服务器 | 提权（`sudo` / 管理员） | 需先停止服务 | 仅按需使用 |

> [!IMPORTANT]
> **安全与范围声明**
> - 在修改 Shell 配置文件、系统 `PATH` 或服务定义前，请先执行只读预检并核对完整命令。
> - 除非明确需要方案 C，否则请**不要**使用 `sudo` 或管理员权限运行安装命令。
> - 覆盖现有配置文件前，请先保留备份。

## 决策与排障流程图

<!-- 双主题 Archify 流程图：帮助用户选择合适方案或快速定位卡点 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/flowchart-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/flowchart-light.svg" />
  <img src="docs/assets/flowchart-light.svg" width="100%" alt="<guide-title> 决策与排障流程图" />
</picture>

## 分步操作指南

### 方案 A：用户级安装（推荐）

1. **只读预检：**

   ```bash
   command -v <tool> || echo "not installed"
   <package-manager> --version
   ```

2. **安装到当前用户目录：**

   ```bash
   <package-manager> install <package-name>
   ```

3. **配置环境变量（若可执行文件尚未加入 `PATH`）：**

   ```bash
   export PATH="$HOME/.local/bin:$PATH"
   ```

### 方案 B：离线 / 兜底压缩包

1. **下载安装包并校验 SHA-256：**

   ```bash
   curl -fsSLO https://github.com/<owner>/<repo>/releases/download/vX.Y.Z/<archive>.tar.gz
   curl -fsSLO https://github.com/<owner>/<repo>/releases/download/vX.Y.Z/SHA256SUMS
   sha256sum -c SHA256SUMS --ignore-missing
   ```

2. **解压至用户可执行目录：**

   ```bash
   mkdir -p "$HOME/.local/bin"
   tar -xzf <archive>.tar.gz -C "$HOME/.local/bin"
   ```

## 验证与后续更新

每次安装或升级后，请运行以下命令确认状态正常：

```bash
# 1. 确认实际命中的可执行文件路径与版本
which <tool> && <tool> --version

# 2. 运行内置只读自检
<tool> doctor --read-only
```

后续通过方案 A 升级：

```bash
<package-manager> upgrade <package-name>
```

## 常见问题与错误码

| 错误码 / 现象 | 常见原因 | 解决方案 |
| :--- | :--- | :--- |
| `E_NOT_FOUND` / `command not found` | 用户二进制目录未加入 `PATH` | 将 `$HOME/.local/bin` 写入 Shell 配置并重开终端 |
| `E_TLS_HANDSHAKE` / 请求超时 | 代理配置或根证书未就绪 | 检查 `HTTPS_PROXY` / `SSL_CERT_FILE`，或改用方案 B |
| `E_PERMISSION_DENIED` | 历史残留的全局版本归属 `root` | 清理旧的全局二进制，改用纯用户目录安装 |

## 本地 AI 助手安全提示词

<details>
<summary>点击展开：可直接复制给本地 AI 编程助手的安全执行提示词</summary>

```text
请严格按照 https://github.com/<owner>/<repo> 的排障手册协助我配置 `<tool>`，并遵守以下安全约束：
1. 先执行只读诊断命令（如系统信息、`which <tool>`、包管理器可用性检查），汇报当前环境现状。
2. 优先推荐最小权限方案（优先选择方案 A 用户级安装，避免无必要的系统级提权修改）。
3. 在执行任何安装包、修改 Shell 配置或更改系统状态的命令前，必须先列出完整命令、目标路径与回滚方式，等待我明确确认后再执行。
4. 严禁读取、打印或外传任何令牌、环境变量密钥或无关本地文件。
5. 完成后运行“验证与后续更新”中的只读校验命令，并汇报真实输出。
```

</details>

## 验证基线与免责声明

- **验证基线**：已基于 `vX.Y.Z` 版本在 macOS (arm64)、Ubuntu 24.04 (x86_64) 与 Windows 11 (`pwsh`) 环境完成验证。
- **免责声明**：手册命令仅供参考；在生产环境执行任何脚本或二进制文件前，请务必自行核对校验和与权限边界。
