<!-- 模板：ai-product-showcase（简体中文）| 适用于 AI Agent、智能体工作流、桌面 Studio 与旗舰开源产品 -->
<!-- 发布前请替换 <owner>/<repo>、<project-name> 与占位资源路径。 -->

<div align="center">

<!-- 双主题矢量图标：可通过 scripts/make_icon.py --surface both 或上游图标技能生成 -->
<a href="https://github.com/<owner>/<repo>">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/icon-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/icon-light.svg" />
    <img src="docs/assets/icon-light.svg" width="84" height="84" alt="<project-name> 图标" />
  </picture>
</a>

# <project-name>

**几分钟内完成可靠 AI 智能体工作流的构建、评测与生产级交付。**

<!-- 简洁内联 CTA 入口 -->
<p>
  <a href="https://<project-name>.dev"><strong>云端体验</strong></a> ·
  <a href="#快速开始"><strong>快速开始</strong></a> ·
  <a href="https://docs.<project-name>.dev"><strong>官方文档</strong></a>
</p>

<!-- 精简三级徽章（<= 6 枚）：GitHub 原生 CI + flat.badgen.net 发布版本 + 本地自托管 SVG（零超时） -->
<p>
  <a href="https://github.com/<owner>/<repo>/actions/workflows/ci.yml">
    <img src="https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg" alt="CI 状态" />
  </a>
  <a href="https://github.com/<owner>/<repo>/releases">
    <img src="https://flat.badgen.net/github/release/<owner>/<repo>" alt="最新版本" />
  </a>
  <a href="LICENSE">
    <img src="docs/assets/badges/license-mit.svg" alt="开源协议：MIT" />
  </a>
  <img src="docs/assets/badges/platform-cross-platform.svg" alt="支持平台：macOS / Linux / Windows" />
  <img src="docs/assets/badges/runtime-local-first.svg" alt="本地优先运行时" />
</p>

<!-- 双语切换 -->
<p>
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<!-- 单行锚点导航 -->
<p>
  <a href="#基准性能与实测数据">性能实测</a> ·
  <a href="#模型与产物矩阵">模型矩阵</a> ·
  <a href="#核心场景与能力">核心能力</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#系统架构">系统架构</a> ·
  <a href="#安全与数据边界">安全边界</a> ·
  <a href="#引用格式">引用格式</a>
</p>

<br />

<!-- 叙事型产品首屏动图：可通过 python scripts/make_gif.py --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/hero.svg（或 --input recording.mp4 --out docs/assets/hero.gif）生成 -->
<img src="docs/assets/hero.gif" width="840" alt="<project-name> 产品全流程演示" />

</div>

---

## 基准性能与实测数据

> [!TIP]
> 在公开 500 项智能体评测集中实现 **94.2% 端到端任务完成率**，端到端延迟较单循环 ReAct 基线降低 **3.8 倍**。[查看完整评测方法与复现脚本 ->](docs/benchmarks.md)

| 评测指标 | 传统单循环基线 | `<project-name>` | 提升幅度 |
| :--- | :---: | :---: | :---: |
| **任务完成率** | 71.4% | **94.2%** | **+22.8 个百分点** |
| **中位延迟（p50）** | 14.8 s | **3.9 s** | **提速 3.8 倍** |
| **单任务 Token 成本** | \$0.18 | **\$0.05** | **降低 72%** |
| **确定性轨迹回放** | 手动排查 | **原生内置** | **100% 可复现** |

## 模型与产物矩阵

| 模型 / 产物 | 总参数 / 激活参数 | 上下文长度 | Hugging Face | ModelScope（魔搭） |
| :--- | :---: | :---: | :---: | :---: |
| **`<project-name>-8B`** | 8B / 8B（稠密） | 128K | [HF 仓库](https://huggingface.co/<owner>/<project-name>-8B) | [魔搭社区](https://modelscope.cn/models/<owner>/<project-name>-8B) |
| **`<project-name>-32B-MoE`** | 32B / 4B（MoE） | 256K | [HF 仓库](https://huggingface.co/<owner>/<project-name>-32B-MoE) | [魔搭社区](https://modelscope.cn/models/<owner>/<project-name>-32B-MoE) |
| **`<project-name>-Eval-Suite`** | 500 项评测集（JSONL） | — | [HF 数据集](https://huggingface.co/datasets/<owner>/<project-name>-eval) | [魔搭数据集](https://modelscope.cn/datasets/<owner>/<project-name>-eval) |

## 核心场景与能力

### 1. 可视化多智能体编排

无需手写繁琐的重试循环或脆弱的提示词胶水代码，即可编排带条件分支的调研、编码与验收工作流。每个节点自动输出强类型结果并持久化检查点，长任务中断后可精确断点续跑。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/feature-1-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/feature-1-light.png" />
  <img src="docs/assets/feature-1-light.png" width="100%" alt="可视化多智能体工作流画布" />
</picture>

### 2. 可溯源知识库与工具调用

按细粒度读写权限安全接入本地代码仓、SQL 数据库与沙箱化 MCP 工具。内置引用溯源引擎会将每条结论直接关联至原始代码行号或接口返回体，杜绝无依据幻觉。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/feature-2-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/feature-2-light.png" />
  <img src="docs/assets/feature-2-light.png" width="100%" alt="可溯源知识检索与沙箱工具检查器" />
</picture>

### 3. 生产级可观测性与安全护栏

在统一的本地 Trace 面板中实时审阅提示词差异、工具调用耗时与 Schema 校验结果。支持在任意外部写入前强制启用预算上限、敏感信息脱敏与人工审批闸门。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/feature-3-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/feature-3-light.png" />
  <img src="docs/assets/feature-3-light.png" width="100%" alt="轨迹时间线与安全护栏策略面板" />
</picture>

## 快速开始

根据你的使用方式选择最合适的上手路径：**云端 / 容器镜像**（最快体验）、**CLI 本地工作区**（团队协作），或 **SDK / 源码构建**（深度定制）。

### 路径 1：云端托管或预编译二进制

使用 Docker 一键启动独立本地 Studio，或直接访问云端托管版：

```bash
docker run -d --name <project-name> -p 3000:3000 \
  -v <project-name>-data:/data \
  ghcr.io/<owner>/<repo>:latest
```

### 路径 2：CLI 本地工作区

安装独立命令行工具并在现有仓库中初始化可执行工作流：

```bash
uv tool install <project-name>
<project-name> init --template starter
<project-name> run workflows/research.yaml --verify
```

### 路径 3：SDK 集成与源码构建

将 `<project-name>` 直接嵌入你的 Python 应用：

```python
from project_name import Agent, Workflow

workflow = Workflow.from_file("workflows/research.yaml")
result = workflow.run(query="检查发布就绪状态", dry_run=True)
print(result.summary)
```

<details>
<summary><strong>从源码构建（适合贡献者与自定义扩展）</strong></summary>

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>
uv sync --dev
uv run pytest
```

</details>

### 一键复制 AI 助手安装提示词

<details>
<summary>点击展开：适用于 Claude Code、Codex、Cursor 或 Antigravity 的安装提示词</summary>

```text
请先检查我当前的操作系统与工作区环境，然后从 https://github.com/<owner>/<repo> 安装 `<project-name>`。
请优先采用最小权限的用户级安装方式（如 `uv tool install`、Homebrew 或无需全局 sudo 的 Docker）。
在执行任何会修改仓库外部文件或需要提权的命令前，请先列出完整命令并等待我确认。
安装完成后，仅运行只读命令 `<project-name> --version` 与 `<project-name> --help` 验证结果。
```

</details>

## 主题与运行状态矩阵

<!-- 紧凑 3 列微动图矩阵：建议单个动图控制在 350 KB 以内 -->
<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/assets/state-planning.gif" width="100%" alt="规划与路由状态" /><br />
      <sub><strong>规划路由</strong> · DAG 任务拆解</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/state-executing.gif" width="100%" alt="沙箱工具执行状态" /><br />
      <sub><strong>沙箱执行</strong> · 受控工具调用</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/state-verified.gif" width="100%" alt="校验与回放状态" /><br />
      <sub><strong>确定性校验</strong> · 轨迹与差异回放</sub>
    </td>
  </tr>
</table>

## 系统架构

<!-- 双主题 Archify SVG 架构图：GitHub 会按深浅主题自动切换 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/architecture-light.svg" />
  <img src="docs/assets/architecture-light.svg" width="100%" alt="<project-name> 系统架构图" />
</picture>

## 安全与数据边界

| 能力 / 数据面 | 是否离开本机？ | 目标去向 | 用户可控边界 |
| :--- | :---: | :--- | :--- |
| **本地工作区与轨迹存储** | 否 | 本地磁盘（`./.state/`） | 全程离线；默认零后台遥测 |
| **本地模型推理（Ollama / vLLM）** | 否 | `127.0.0.1` 本地回环 | 私有仓库与隔离内网默认模式 |
| **云端托管 / 外部大模型 API** | 是（显式开启） | 用户配置的模型服务商端点 | 需手动配置 API Key 与工具审批闸门 |

## 社区与生态

<!-- 超过 50 Star 后替换为本地自托管 SVG（参见 templates/blocks/star-history.md 与 contributors-maintainers.md） -->
<a href="https://github.com/<owner>/<repo>/stargazers">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/star-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/star-history-light.svg" />
    <img src="docs/assets/star-history-light.svg" width="100%" alt="Star 增长趋势图" />
  </picture>
</a>

<a href="https://github.com/<owner>/<repo>/graphs/contributors">
  <img src="docs/assets/contributors.svg" width="100%" alt="项目贡献者墙" />
</a>

## 引用格式

<details>
<summary><strong>在论文或技术报告中引用 <code>&lt;project-name&gt;</code>（BibTeX）</strong></summary>

```bibtex
@software{project_name_2026,
  author       = {<owner> and Contributors},
  title        = {<project-name>: Deterministic Multi-Agent Workflow Studio},
  year         = {2026},
  url          = {https://github.com/<owner>/<repo>},
  version      = {1.0.0}
}
```

</details>

## 开源协议

代码基于 [MIT License](LICENSE) 开源。欢迎阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 参与贡献。
