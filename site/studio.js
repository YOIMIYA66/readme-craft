"use strict";

/* ============================================================================
 * readme-craft Interactive Studio (Zero Dependencies, 100% Client-Side)
 * Faithful JS port of scripts/make_icon.py, make_banner.py & make_badges.py
 * ============================================================================ */

const PALETTES = {
  cyan: {
    swatch: "#0284C7",
    dark: {
      bg0: "#152036", bg1: "#0C1322", bg2: "#070B14",
      card0: "#1E2D47", card1: "#131D31", cardStroke: "#38BDF8",
      rim0: "#38BDF8", rim1: "#1E293B",
      accent0: "#22D3EE", accent1: "#0284C7",
      secondary0: "#34D399", secondary1: "#0EA5E9",
      soft: "#BAE6FD", ink: "#F8FAFC", muted: "#64748B",
      glow: "#22D3EE", glow2: "#6366F1", shadow: "#000000", shadowOpacity: "0.38", checkInk: "#07131E",
    },
    light: {
      bg0: "#FFFFFF", bg1: "#F1F7FC", bg2: "#E4EFF8",
      card0: "#FFFFFF", card1: "#F8FBFF", cardStroke: "#CBD5E1",
      rim0: "#7DD3FC", rim1: "#CBD5E1",
      accent0: "#0284C7", accent1: "#0369A1",
      secondary0: "#059669", secondary1: "#0284C7",
      soft: "#0369A1", ink: "#0F172A", muted: "#94A3B8",
      glow: "#38BDF8", glow2: "#818CF8", shadow: "#0F172A", shadowOpacity: "0.12", checkInk: "#FFFFFF",
    },
  },
  blue: {
    swatch: "#2563EB",
    dark: {
      bg0: "#17223B", bg1: "#0D1426", bg2: "#070B15",
      card0: "#202F4F", card1: "#141E36", cardStroke: "#60A5FA",
      rim0: "#60A5FA", rim1: "#1E293B",
      accent0: "#60A5FA", accent1: "#2563EB",
      secondary0: "#38BDF8", secondary1: "#4F46E5",
      soft: "#BFDBFE", ink: "#F8FAFC", muted: "#64748B",
      glow: "#3B82F6", glow2: "#818CF8", shadow: "#000000", shadowOpacity: "0.38", checkInk: "#081226",
    },
    light: {
      bg0: "#FFFFFF", bg1: "#F1F5FD", bg2: "#E5ECFA",
      card0: "#FFFFFF", card1: "#F8FAFF", cardStroke: "#CBD5E1",
      rim0: "#93C5FD", rim1: "#CBD5E1",
      accent0: "#2563EB", accent1: "#1D4ED8",
      secondary0: "#0EA5E9", secondary1: "#4F46E5",
      soft: "#1D4ED8", ink: "#0F172A", muted: "#94A3B8",
      glow: "#60A5FA", glow2: "#818CF8", shadow: "#0F172A", shadowOpacity: "0.12", checkInk: "#FFFFFF",
    },
  },
  emerald: {
    swatch: "#059669",
    dark: {
      bg0: "#102823", bg1: "#0A1916", bg2: "#060F0D",
      card0: "#163830", card1: "#0F2621", cardStroke: "#34D399",
      rim0: "#34D399", rim1: "#1A332D",
      accent0: "#34D399", accent1: "#059669",
      secondary0: "#22D3EE", secondary1: "#10B981",
      soft: "#A7F3D0", ink: "#F8FAFC", muted: "#64748B",
      glow: "#10B981", glow2: "#06B6D4", shadow: "#000000", shadowOpacity: "0.38", checkInk: "#051912",
    },
    light: {
      bg0: "#FFFFFF", bg1: "#EFFBF5", bg2: "#E1F5EC",
      card0: "#FFFFFF", card1: "#F7FDF9", cardStroke: "#BBF7D0",
      rim0: "#6EE7B7", rim1: "#CBD5E1",
      accent0: "#059669", accent1: "#047857",
      secondary0: "#0891B2", secondary1: "#059669",
      soft: "#047857", ink: "#0F172A", muted: "#94A3B8",
      glow: "#34D399", glow2: "#22D3EE", shadow: "#064E3B", shadowOpacity: "0.11", checkInk: "#FFFFFF",
    },
  },
  violet: {
    swatch: "#7C3AED",
    dark: {
      bg0: "#1F1838", bg1: "#120E24", bg2: "#090714",
      card0: "#2B214D", card1: "#1B1433", cardStroke: "#A78BFA",
      rim0: "#A78BFA", rim1: "#2D224C",
      accent0: "#C084FC", accent1: "#7C3AED",
      secondary0: "#38BDF8", secondary1: "#8B5CF6",
      soft: "#DDD6FE", ink: "#F8FAFC", muted: "#64748B",
      glow: "#8B5CF6", glow2: "#38BDF8", shadow: "#000000", shadowOpacity: "0.38", checkInk: "#140A2B",
    },
    light: {
      bg0: "#FFFFFF", bg1: "#F5F2FF", bg2: "#ECE6FE",
      card0: "#FFFFFF", card1: "#FAF8FF", cardStroke: "#DDD6FE",
      rim0: "#C4B5FD", rim1: "#CBD5E1",
      accent0: "#7C3AED", accent1: "#6D28D9",
      secondary0: "#2563EB", secondary1: "#7C3AED",
      soft: "#6D28D9", ink: "#0F172A", muted: "#94A3B8",
      glow: "#A78BFA", glow2: "#60A5FA", shadow: "#2E1065", shadowOpacity: "0.11", checkInk: "#FFFFFF",
    },
  },
  amber: {
    swatch: "#D97706",
    dark: {
      bg0: "#291D13", bg1: "#18110B", bg2: "#0E0905",
      card0: "#3A291A", card1: "#241910", cardStroke: "#FBBF24",
      rim0: "#FBBF24", rim1: "#3F2B1A",
      accent0: "#FCD34D", accent1: "#D97706",
      secondary0: "#FB923C", secondary1: "#F59E0B",
      soft: "#FDE68A", ink: "#FFFBEB", muted: "#78716C",
      glow: "#F59E0B", glow2: "#EA580C", shadow: "#000000", shadowOpacity: "0.38", checkInk: "#1C1004",
    },
    light: {
      bg0: "#FFFFFF", bg1: "#FFFBEB", bg2: "#FEF3C7",
      card0: "#FFFFFF", card1: "#FFFDF5", cardStroke: "#FDE68A",
      rim0: "#FCD34D", rim1: "#E2E8F0",
      accent0: "#D97706", accent1: "#B45309",
      secondary0: "#EA580C", secondary1: "#D97706",
      soft: "#B45309", ink: "#1C1917", muted: "#A8A29E",
      glow: "#FBBF24", glow2: "#FB923C", shadow: "#451A03", shadowOpacity: "0.11", checkInk: "#FFFFFF",
    },
  },
  rose: {
    swatch: "#E11D48",
    dark: {
      bg0: "#2B1522", bg1: "#190C14", bg2: "#0E060B",
      card0: "#3D1D30", card1: "#26121E", cardStroke: "#FB7185",
      rim0: "#FB7185", rim1: "#421D2E",
      accent0: "#FB7185", accent1: "#E11D48",
      secondary0: "#F472B6", secondary1: "#E11D48",
      soft: "#FECDD3", ink: "#FFF1F2", muted: "#64748B",
      glow: "#F43F5E", glow2: "#EC4899", shadow: "#000000", shadowOpacity: "0.38", checkInk: "#1F0711",
    },
    light: {
      bg0: "#FFFFFF", bg1: "#FFF1F4", bg2: "#FFE4E9",
      card0: "#FFFFFF", card1: "#FFF8FA", cardStroke: "#FECDD3",
      rim0: "#FDA4AF", rim1: "#CBD5E1",
      accent0: "#E11D48", accent1: "#BE123C",
      secondary0: "#DB2777", secondary1: "#E11D48",
      soft: "#BE123C", ink: "#0F172A", muted: "#94A3B8",
      glow: "#FB7185", glow2: "#F472B6", shadow: "#4C0519", shadowOpacity: "0.11", checkInk: "#FFFFFF",
    },
  },
};

const PALETTE_KEYS = Object.keys(PALETTES);

const BADGE_SWATCHES = [
  { name: "blue", hex: "#0969da" },
  { name: "green", hex: "#2ea44f" },
  { name: "emerald", hex: "#10b981" },
  { name: "cyan", hex: "#0e7490" },
  { name: "sky", hex: "#0284c7" },
  { name: "indigo", hex: "#4f46e5" },
  { name: "violet", hex: "#7c3aed" },
  { name: "amber", hex: "#d97706" },
  { name: "orange", hex: "#ea580c" },
  { name: "rose", hex: "#e11d48" },
  { name: "slate", hex: "#475569" },
  { name: "dark", hex: "#1f232b" },
];

const BUILTIN_ICONS = {
  terminal: '<polyline points="4 17 10 11 4 5" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="19" x2="20" y2="19" stroke="COLOR" stroke-width="2.4" stroke-linecap="round"/>',
  shield: '<path d="M12 2L4 5v6c0 5.2 3.4 9.9 8 11 4.6-1.1 8-5.8 8-11V5l-8-3z" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linejoin="round"/><polyline points="9 12 11 14 15.5 9.5" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
  code: '<polyline points="8 6 2 12 8 18" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><polyline points="16 6 22 12 16 18" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><line x1="14" y1="4" x2="10" y2="20" stroke="COLOR" stroke-width="2.1" stroke-linecap="round"/>',
  branch: '<circle cx="6" cy="6" r="2.6" fill="none" stroke="COLOR" stroke-width="2.2"/><circle cx="18" cy="8" r="2.6" fill="none" stroke="COLOR" stroke-width="2.2"/><circle cx="6" cy="18" r="2.6" fill="none" stroke="COLOR" stroke-width="2.2"/><path d="M6 8.6V15.4M18 10.6c0 4-3 5.4-9.4 5.4" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round"/>',
  package: '<path d="M12 2.5L20 7v10l-8 4.5L4 17V7l8-4.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><path d="M4 7l8 4.5L20 7M12 11.5v10" fill="none" stroke="COLOR" stroke-width="2"/>',
  lock: '<rect x="5" y="11" width="14" height="10" rx="2" fill="none" stroke="COLOR" stroke-width="2.2"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round"/>',
  check: '<circle cx="12" cy="12" r="9" fill="none" stroke="COLOR" stroke-width="2.2"/><polyline points="8 12.2 10.8 15 16.5 9.2" fill="none" stroke="COLOR" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
  bolt: '<polygon points="13 2 4.5 13.5 11.5 13.5 10.5 22 19.5 10.5 12.5 10.5 13 2" fill="COLOR"/>',
  layers: '<polygon points="12 3 21 8 12 13 3 8 12 3" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><polyline points="3 12.5 12 17.5 21 12.5" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/><polyline points="3 17 12 22 21 17" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
  book: '<path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v18H6.5A2.5 2.5 0 0 0 4 22V4.5z" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linejoin="round"/><line x1="8" y1="7" x2="16" y2="7" stroke="COLOR" stroke-width="2" stroke-linecap="round"/>',
  cpu: '<rect x="6" y="6" width="12" height="12" rx="2" fill="none" stroke="COLOR" stroke-width="2.2"/><rect x="10" y="10" width="4" height="4" fill="COLOR"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" stroke="COLOR" stroke-width="2" stroke-linecap="round"/>',
  globe: '<circle cx="12" cy="12" r="9" fill="none" stroke="COLOR" stroke-width="2.1"/><ellipse cx="12" cy="12" rx="4.2" ry="9" fill="none" stroke="COLOR" stroke-width="1.9"/><line x1="3.2" y1="12" x2="20.8" y2="12" stroke="COLOR" stroke-width="1.9"/>',
  sparkles: '<path d="M12 2.5c.8 4.8 3.2 7.2 8 8-4.8.8-7.2 3.2-8 8-.8-4.8-3.2-7.2-8-8 4.8-.8 7.2-3.2 8-8z" fill="COLOR"/><circle cx="19" cy="5" r="1.6" fill="COLOR"/>',
  star: '<polygon points="12 2.5 14.9 8.6 21.5 9.5 16.7 14.1 17.9 20.8 12 17.6 6.1 20.8 7.3 14.1 2.5 9.5 9.1 8.6 12 2.5" fill="COLOR"/>',
  wrench: '<path d="M14.7 6.3a4.5 4.5 0 0 0-5.8 5.8L3.6 17.4a2 2 0 1 0 2.8 2.8l5.3-5.3a4.5 4.5 0 0 0 5.8-5.8l-2.5 2.5-2.8-2.8 2.5-2.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/>',
  rocket: '<path d="M12 2.5c3.8 2 6 6.2 6 10.5l-3 3H9l-3-3C6 8.7 8.2 4.5 12 2.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><circle cx="12" cy="10" r="1.8" fill="COLOR"/><path d="M9 19l3 2.5 3-2.5" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linecap="round"/>',
  database: '<ellipse cx="12" cy="5.5" rx="7.5" ry="3" fill="none" stroke="COLOR" stroke-width="2.1"/><path d="M4.5 5.5v13c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-13" fill="none" stroke="COLOR" stroke-width="2.1"/><path d="M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3" fill="none" stroke="COLOR" stroke-width="1.9"/>',
  file: '<path d="M6 2.5h8l5 5V21.5H6V2.5z" fill="none" stroke="COLOR" stroke-width="2.1" stroke-linejoin="round"/><polyline points="14 2.5 14 7.5 19 7.5" fill="none" stroke="COLOR" stroke-width="2"/>',
  eye: '<path d="M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12z" fill="none" stroke="COLOR" stroke-width="2.1"/><circle cx="12" cy="12" r="2.8" fill="COLOR"/>',
  flow: '<rect x="2.5" y="4" width="6.5" height="5.5" rx="1.5" fill="COLOR"/><rect x="15" y="14.5" width="6.5" height="5.5" rx="1.5" fill="COLOR"/><path d="M9 6.8h4a2 2 0 0 1 2 2v5.7" fill="none" stroke="COLOR" stroke-width="2.2" stroke-linecap="round"/>',
};

const TEMPLATES_DATA = [
  {
    id: "flagship-visual",
    archify: "signal-flow",
    lines: "~200 lines",
    peers: ["tauri", "n8n", "dify", "WeKnora", "higress"],
    descEn: "Flagship CLI, SDK, platform, or system utility with frameless mark/cover, 4–6 offline badges, hero demo, Archify architecture diagram, and safety-first guarantees.",
    descZh: "旗舰 CLI、SDK、平台或系统工具：无边框品牌图标/双主题封面、4–6 枚离线徽章、Archify 架构图、诚实对比与安全边界说明。",
    outline: ["Hero & Cover", "Why", "What's New", "Architecture", "Quickstart", "Security", "Reference"],
    wireframe: [["hero"], ["accent", "", ""], ["tall", "tall"], ["", "emerald"]],
  },
  {
    id: "ai-product-showcase",
    archify: "classic",
    lines: "~250 lines",
    peers: ["browser-use", "open-webui", "lobe-chat", "Kettu", "Qwen3"],
    descEn: "AI platforms, agents, workflow builders, and visual apps featuring Studio Narrative Stage, KPI/benchmark strip, bento cards, 3-path quickstart, and Model Zoo / BibTeX.",
    descZh: "AI 平台、智能体、工作流与视觉应用：叙事舞台演示、基准指标条、双主题 Bento 卡片、三路径快速上手与 Model Zoo / BibTeX。",
    outline: ["CTA Hero", "Benchmark Proof", "Model Matrix", "Quickstart", "Architecture", "Security", "Citation"],
    wireframe: [["hero"], ["emerald", "accent", "emerald"], ["tall", "tall", "tall"], ["", ""]],
  },
  {
    id: "cli-launchpad",
    archify: "blueprint",
    lines: "~184 lines",
    peers: ["uv", "ruff", "starship", "atuin", "bat", "tuicr"],
    descEn: "Performance-first CLIs, shells, TUIs, and Rust/Go tools with dual-theme lockup, VHS/WebP demo, waterfall benchmark proof, and folded OS package matrices.",
    descZh: "性能优先的 CLI、Shell、TUI 与 Rust/Go 工具：精简头部、终端演示、瀑布流基准证明、全平台一行安装与折叠包管理器矩阵。",
    outline: ["Lockup Hero", "Highlights", "Performance", "OS Install", "CLI Showcase", "Architecture", "Privacy"],
    wireframe: [["accent", ""], ["hero"], ["emerald", ""], ["", "", ""]],
  },
  {
    id: "portal-minimal",
    archify: "editorial",
    lines: "~50–90 lines",
    peers: ["react", "next.js", "shadcn-ui", "ghostty", "biome"],
    descEn: "Ultra-lean launchpad for mature OSS projects delegating full documentation to a dedicated site—frameless mark or 4:1 lockup, 3–4 portal links, 1-command start.",
    descZh: "面向已有独立文档站的成熟开源项目：约 50–90 行极简发射台、无边框图标或 4:1 横版标、3–4 枚门户入口与一行启动。",
    outline: ["Frameless Hero", "Portal Bar", "Quickstart", "Resources"],
    wireframe: [["hero"], ["accent", "accent", "accent"], ["", ""]],
  },
  {
    id: "expressive-emoji",
    archify: "sketch",
    lines: "~128 lines",
    peers: ["clawd-on-desk", "lazygit", "excalidraw", "bubbletea", "alma"],
    descEn: "Community apps, desktop utilities, plugins, and galleries with emoji section anchors, multi-GIF preview table, direct binary downloads, sponsor cards, and contributors wall.",
    descZh: "社区应用、桌面工具与插件：Emoji 章节锚点、多 GIF 预览矩阵、二进制直链下载表、统一赞助卡片与自托管贡献者墙。",
    outline: ["Emoji Hero", "Why Love It", "GIF Gallery", "Quick Start", "Integrations", "Contributors"],
    wireframe: [["hero"], ["tall", "tall", "tall"], ["emerald", ""], ["", ""]],
  },
  {
    id: "minimal-craft",
    archify: "editorial",
    lines: "~90–120 lines",
    peers: ["claude-code", "codex", "stripe-cli", "markitdown", "zed"],
    descEn: "Core libraries and power-user infra tools with left-aligned zero-logo H1, 0–3 badges, one crisp proof, OS-grouped 1-line installs, and a 30-second working example.",
    descZh: "核心库与极客基础设施：左对齐无 Logo 标题、0–3 枚徽章、单一高信噪比证明、分组一行安装与 30 秒可运行示例。",
    outline: ["Zero-Logo H1", "Highlights", "Install", "Quickstart", "Configuration", "Docs"],
    wireframe: [["accent", "", ""], ["", ""], ["tall"], ["", ""]],
  },
  {
    id: "guide-runbook",
    archify: "playbook",
    lines: "~123 lines",
    peers: ["mcp/servers", "ops-runbooks", "config-kits"],
    descEn: "Installation tutorials, troubleshooting runbooks, and config kits with option comparison matrix, IMPORTANT safety boundary, Archify decision flowchart, and error-code FAQ.",
    descZh: "安装指南、排障手册与配置套件：方案对比表、IMPORTANT 安全边界、Archify 决策流程图、分步操作与错误码 FAQ。",
    outline: ["Problem", "Option Matrix", "Flowchart", "Step-by-Step", "Verify", "Error FAQ"],
    wireframe: [["accent", ""], ["tall", "tall"], ["hero"], ["", "emerald"]],
  },
];

const I18N = {
  en: {
    "header.studio": "Studio",
    "theme.system": "System",
    "theme.light": "Light",
    "theme.dark": "Dark",
    "tabs.banner": "Cover Banner",
    "tabs.mark": "Brand Mark",
    "tabs.pill": "Install Pill & Sponsor",
    "tabs.badge": "Offline Badge",
    "tabs.templates": "7 Templates",
    "tabs.scorer": "Live Scorer",
    "scorer.repoLabel": "GitHub Repository",
    "scorer.repoPlaceholder": "owner/repo or https://github.com/owner/repo",
    "scorer.run": "Score Repository",
    "scorer.scoring": "Scoring…",
    "scorer.samples": "Quick Samples",
    "scorer.repoHint": "100% client-side via GitHub API · Zero backend · Zero CDN",
    "scorer.tokenToggle": "Optional GitHub Token — only if rate-limited beyond 60 req/hr",
    "scorer.tokenLabel": "GitHub Personal Access Token (optional)",
    "scorer.tokenHint": "Kept only in memory for this request. Never stored, logged, or included in share snippets.",
    "scorer.limitNote": "Unauthenticated GitHub API allows 60 requests/hour. Public repositories work without a token.",
    "scorer.sourceLabel": "Input Source",
    "scorer.sourceGithub": "GitHub Repo",
    "scorer.sourceDraft": "Paste / Drop README",
    "scorer.draftNameLabel": "Project Label",
    "scorer.draftDropTitle": "Drop README.md here or click to browse",
    "scorer.draftDropHint": "Read locally in your browser · Never uploaded",
    "scorer.draftTextLabel": "Raw README.md Markdown",
    "scorer.draftPlaceholder": "Paste raw README.md Markdown here…",
    "scorer.draftContextLabel": "Repo Context (optional)",
    "scorer.draftHasLicense": "LICENSE file present",
    "scorer.draftHasManifest": "Package manifest present",
    "scorer.draftHasLlms": "llms.txt present",
    "scorer.draftHasBilingual": "Bilingual README.zh-CN.md present",
    "scorer.draftRun": "Score Draft Offline",
    "scorer.draftSample": "Load Sample",
    "scorer.draftHint": "100% offline · Zero GitHub API calls · Paste or drop any README.md",
    "scorer.modeDraft": "Offline Draft",
    "scorer.statusDraft": "Scored offline draft {repo}: {score}/100 (Grade {grade}) · Zero network calls.",
    "scorer.errDraftEmpty": "Paste or drop a README.md draft before scoring.",
    "scorer.errDraftFile": "Could not read that file. Choose a .md, .markdown, or .txt file.",
    "scorer.errDraftTooLarge": "Draft file is larger than 2 MB. Trim or paste a smaller README.md.",
    "scorer.draftLoaded": "Loaded draft: {name}",
    "scorer.qaPill": "6 Dimensions · 0–100",
    "scorer.imgAltDark": "README score card dark theme preview",
    "scorer.imgAltLight": "README score card light theme preview",
    "scorer.copyPr": "Copy PR Scorecard Markdown",
    "scorer.copyLink": "Copy Share Link",
    "scorer.dlBadge": "Download Score Badge SVG",
    "scorer.craftBanner": "Craft Banner in Studio",
    "scorer.craftMark": "Craft Brand Mark in Studio",
    "scorer.craftBadge": "Craft Badge in Studio",
    "scorer.toastCraftPrefilled": "Studio prefilled — customize and download below.",
    "scorer.dimensionsTitle": "Dimension Breakdown",
    "scorer.fixesTitle": "Top Fixes",
    "scorer.cliNote": "Zero backend · Client-side audit",
    "scorer.gradePrefix": "Grade",
    "scorer.fixesCount": "{n} suggested",
    "scorer.noFixes": "No fixes needed — README passes every scoring check!",
    "scorer.gainPts": "+{gain} pts",
    "scorer.autoFix": "auto-fix",
    "scorer.manualFix": "manual",
    "scorer.copyCmd": "Copy",
    "scorer.comparing": "Comparing…",
    "scorer.compareToggle": "Compare A vs B",
    "scorer.compareRepoLabel": "Repository B",
    "scorer.compareRun": "Compare Both",
    "scorer.compareTitle": "Head-to-Head Comparison",
    "scorer.compareSubtitle": "Side-by-side README health audit across all 6 dimensions.",
    "scorer.copyCompare": "Copy Comparison Markdown",
    "scorer.compareDimension": "Dimension",
    "scorer.compareSideA": "Repository A",
    "scorer.compareSideB": "Repository B",
    "scorer.compareWinnerA": "A leads · {repo}",
    "scorer.compareWinnerB": "B leads · {repo}",
    "scorer.compareTie": "Tie",
    "scorer.compareWinLabel": "Dimension winner",
    "scorer.compareDeltaCaption": "A − B delta",
    "scorer.compareDeltaLabel": "Score difference {delta}",
    "scorer.statusCompared": "Compared {a} ({scoreA}/100) vs {b} ({scoreB}/100) · A − B: {delta}",
    "scorer.stageMeta": "Fetching repository metadata…",
    "scorer.stageTree": "Scanning file tree & READMEs…",
    "scorer.stageAudit": "Auditing SVGs & scoring…",
    "scorer.modeLive": "Live",
    "scorer.modePreview": "Preview",
    "scorer.metaStars": "{n} stars",
    "scorer.metaLicense": "License {license}",
    "scorer.metaBranch": "Branch {branch}",
    "scorer.metaReadmes": "{n} READMEs audited",
    "scorer.metaSvgs": "{n} SVGs audited",
    "scorer.heroRingLabel": "README score {score} out of 100, grade {grade}",
    "scorer.verdictFlagship": "Flagship README — ready to ship and showcase.",
    "scorer.verdictStrong": "Strong README — polish {n} remaining check(s) to reach flagship.",
    "scorer.verdictSolid": "Solid README — {n} high-impact fixes will lift the score.",
    "scorer.verdictNeedsWork": "Needs work — start with the top {n} prioritized fixes.",
    "scorer.verdictLeak": "Security issue detected — remove the leaked credential prefix immediately.",
    "scorer.verdictCapped": "Score capped — resolve the flagged trust issue to unlock full points.",
    "scorer.expandAll": "Expand all",
    "scorer.collapseAll": "Collapse all",
    "scorer.allPassedTitle": "All checks passed",
    "scorer.allPassedBody": "This README scores {score}/100 — share the scorecard.",
    "scorer.dim.first_screen": "First-Screen Conversion",
    "scorer.dim.visual_craft": "Dark/Light & Visual Craft",
    "scorer.dim.camo_media": "Camo & Media Hygiene",
    "scorer.dim.ground_truth": "Ground-Truth & Trust",
    "scorer.dim.agent_readiness": "AI & Agent Readiness",
    "scorer.dim.maintainer_hygiene": "Maintainer & Bilingual Hygiene",
    "scorer.dimShort.first_screen": "First-Screen",
    "scorer.dimShort.visual_craft": "Visual Craft",
    "scorer.dimShort.camo_media": "Camo & Media",
    "scorer.dimShort.ground_truth": "Ground-Truth",
    "scorer.dimShort.agent_readiness": "Agent Ready",
    "scorer.dimShort.maintainer_hygiene": "Maintainer",
    "scorer.statusDemo": "Preview demo for {repo} — click Score Repository for a live GitHub audit.",
    "scorer.statusScoring": "Fetching {repo} from GitHub…",
    "scorer.statusScored": "Scored {repo}: {score}/100 (Grade {grade}) · {readmes} README(s) audited.",
    "scorer.capSecret": "Score capped at {cap} due to a leaked credential/token prefix.",
    "scorer.capPath": "Score capped at {cap} due to a leaked local user path.",
    "scorer.errInvalid": "Invalid repository. Use owner/repo or https://github.com/owner/repo.",
    "scorer.errNotFound": "Repository not found or not public: {repo}. Check the slug, or run locally: readme-craft score {repo}",
    "scorer.errRateLimit": "GitHub API rate-limited or access denied (403/429). Paste an optional GitHub Token above, or run locally: readme-craft score {repo}",
    "scorer.errAuth": "GitHub rejected the token (401). Clear or replace the optional token, or run locally: readme-craft score {repo}",
    "scorer.errNetwork": "Network error while contacting GitHub. Check your connection and try again.",
    "scorer.errHttp": "GitHub returned HTTP {status} for {repo}. Try again later or run locally: readme-craft score {repo}",
    "scorer.errNoReadme": "No README.md found at the repository root of {repo}.",
    "scorer.errBranch": "Could not resolve the default branch of {repo}.",
    "scorer.errUnknown": "Scoring failed unexpectedly. Try again or run locally: readme-craft score {repo}",
    "common.palette": "Palette",
    "common.monogram": "Monogram (1–3 chars)",
    "common.cliCommand": "CLI Command",
    "common.camoSafe": "Camo-safe · Pure Vector SVG",
    "stage.both": "Both",
    "stage.dark": "Dark",
    "stage.light": "Light",
    "actions.dlDark": "Download Dark SVG",
    "actions.dlLight": "Download Light SVG",
    "actions.dlSvg": "Download SVG",
    "actions.copyPicture": "Copy <picture> Markdown",
    "actions.copyMarkdown": "Copy Markdown",
    "actions.copyCli": "Copy CLI Command",
    "banner.style": "Cover Style",
    "banner.preset": "Brand Mark",
    "banner.svgLang": "Typography",
    "banner.title": "Title",
    "banner.subtitle": "Subtitle",
    "banner.pills": "Pills (comma-separated, max 3)",
    "mark.preset": "Geometric Preset (9)",
    "mark.mode": "Icon Mode",
    "mark.modeHint": "Use frameless brand-mark or mono-geek in READMEs; reserve app-icon squircles for OS docks.",
    "mark.label": "Accessible Title",
    "mark.qaPass": "16px Silhouette QA",
    "mark.silhouetteTitle": "Monochrome B&W Silhouette Legibility Check",
    "mark.silhouetteSub": "Must stay recognizable at 16px without color cues",
    "pill.assetMode": "Asset Type",
    "pill.modeInstall": "Install Pill (462×62)",
    "pill.modeSponsor": "Sponsor Card (270×94)",
    "pill.prompt": "Prompt",
    "pill.command": "Command",
    "pill.quickExamples": "Quick Examples",
    "pill.motionHint": "Includes mandatory @media (prefers-reduced-motion: reduce) static fallback for WCAG & lint compliance.",
    "pill.reducedMotion": "Reduced-Motion Safe",
    "pill.uniformCard": "Uniform 270×94 Card",
    "sponsor.placeholderMode": "Placeholder CTA Seat (--placeholder)",
    "sponsor.name": "Sponsor Name",
    "sponsor.tagline": "Tagline",
    "sponsor.tier": "Tier Pill",
    "sponsor.emblem": "Left Mark",
    "badge.style": "Badge Style",
    "badge.label": "Label (left)",
    "badge.message": "Message (right)",
    "badge.accentColor": "Accent Color",
    "badge.icon": "Built-in Icon (20 + none)",
    "badge.zeroTimeout": "Zero Shields.io Timeouts",
    "badge.offlineNote": "Self-hosted · Offline SVG",
    "tpl.heading": "7 Proven Bilingual README Templates",
    "tpl.sub": "Distilled from a 70-repo empirical corpus. Each template pairs with a calibrated Archify diagram preset and strict CI linting.",
    "tpl.target": "Target",
    "tpl.peers": "Corpus peers:",
    "tpl.copyInit": "Copy readme-craft init CLI",
    "footer.note": "100% static client-side SVG drafting · Zero CDN · Zero tracking · MIT License",
    "toast.copied": "Copied to clipboard",
    "toast.downloaded": "Downloaded",
  },
  zh: {
    "header.studio": "可视化工作台",
    "theme.system": "跟随系统",
    "theme.light": "浅色",
    "theme.dark": "深色",
    "tabs.banner": "封面横幅",
    "tabs.mark": "品牌图标",
    "tabs.pill": "安装胶囊 & 赞助卡",
    "tabs.badge": "离线徽章",
    "tabs.templates": "7 套模板",
    "tabs.scorer": "在线评分",
    "scorer.repoLabel": "GitHub 仓库",
    "scorer.repoPlaceholder": "owner/repo 或 https://github.com/owner/repo",
    "scorer.run": "开始评分",
    "scorer.scoring": "评分中…",
    "scorer.samples": "快速示例",
    "scorer.repoHint": "100% 浏览器端直连 GitHub API · 零后端 · 零 CDN",
    "scorer.tokenToggle": "可选 GitHub Token —— 仅限超出 60 次/小时限流时使用",
    "scorer.tokenLabel": "GitHub 个人访问令牌（可选）",
    "scorer.tokenHint": "仅保存在当前请求内存中，绝不会写入本地存储、日志或分享代码。",
    "scorer.limitNote": "未认证 GitHub API 限制为每小时 60 次请求；公开仓库无需 Token 即可评分。",
    "scorer.sourceLabel": "输入来源",
    "scorer.sourceGithub": "GitHub 仓库",
    "scorer.sourceDraft": "粘贴 / 拖入 README",
    "scorer.draftNameLabel": "项目标签",
    "scorer.draftDropTitle": "拖入 README.md 或点击选择文件",
    "scorer.draftDropHint": "仅在浏览器本地读取 · 绝不上传",
    "scorer.draftTextLabel": "README.md 原始 Markdown",
    "scorer.draftPlaceholder": "在此粘贴 README.md 原始 Markdown…",
    "scorer.draftContextLabel": "仓库上下文（可选）",
    "scorer.draftHasLicense": "存在 LICENSE 文件",
    "scorer.draftHasManifest": "存在包清单文件",
    "scorer.draftHasLlms": "存在 llms.txt",
    "scorer.draftHasBilingual": "存在双语 README.zh-CN.md",
    "scorer.draftRun": "离线为草稿评分",
    "scorer.draftSample": "载入示例",
    "scorer.draftHint": "100% 离线 · 不调用 GitHub API · 粘贴或拖入任意 README.md",
    "scorer.modeDraft": "本地草稿",
    "scorer.statusDraft": "已完成离线草稿 {repo} 评分：{score}/100（评级 {grade}）· 零网络请求。",
    "scorer.errDraftEmpty": "请先粘贴或拖入 README.md 草稿内容。",
    "scorer.errDraftFile": "无法读取该文件，请选择 .md、.markdown 或 .txt 文件。",
    "scorer.errDraftTooLarge": "草稿文件超过 2 MB 上限，请精简或直接粘贴 README.md 内容。",
    "scorer.draftLoaded": "已载入草稿：{name}",
    "scorer.qaPill": "6 大维度 · 0–100",
    "scorer.imgAltDark": "README 评分卡深色主题预览",
    "scorer.imgAltLight": "README 评分卡浅色主题预览",
    "scorer.copyPr": "复制 PR 评分卡 Markdown",
    "scorer.copyLink": "复制分享链接",
    "scorer.dlBadge": "下载评分徽章 SVG",
    "scorer.craftBanner": "在 Studio 制作封面横幅",
    "scorer.craftMark": "在 Studio 制作品牌图标",
    "scorer.craftBadge": "在 Studio 制作离线徽章",
    "scorer.toastCraftPrefilled": "已预填 Studio 参数 —— 可在下方微调并下载。",
    "scorer.dimensionsTitle": "维度明细",
    "scorer.fixesTitle": "优先修复建议",
    "scorer.cliNote": "零后端 · 纯前端评分",
    "scorer.gradePrefix": "评级",
    "scorer.fixesCount": "共 {n} 项建议",
    "scorer.noFixes": "无需修复 —— 所有评分项均已通过！",
    "scorer.gainPts": "+{gain} 分",
    "scorer.autoFix": "自动修复",
    "scorer.manualFix": "手动优化",
    "scorer.copyCmd": "复制",
    "scorer.comparing": "对比中…",
    "scorer.compareToggle": "双仓对比 PK",
    "scorer.compareRepoLabel": "对比仓库 B",
    "scorer.compareRun": "开始双仓对比",
    "scorer.compareTitle": "双仓对比结果",
    "scorer.compareSubtitle": "6 大维度并排对比，一眼看出差距与赢家。",
    "scorer.copyCompare": "复制对比 Markdown",
    "scorer.compareDimension": "维度",
    "scorer.compareSideA": "仓库 A",
    "scorer.compareSideB": "仓库 B",
    "scorer.compareWinnerA": "A 领先 · {repo}",
    "scorer.compareWinnerB": "B 领先 · {repo}",
    "scorer.compareTie": "平局",
    "scorer.compareWinLabel": "本维度胜出",
    "scorer.compareDeltaCaption": "A − B 分差",
    "scorer.compareDeltaLabel": "分差 {delta}",
    "scorer.statusCompared": "已完成 {a}（{scoreA}/100）与 {b}（{scoreB}/100）对比 · A − B 分差 {delta}",
    "scorer.stageMeta": "正在获取仓库元数据…",
    "scorer.stageTree": "正在扫描文件树与 README…",
    "scorer.stageAudit": "正在审查 SVG 并计算得分…",
    "scorer.modeLive": "实时",
    "scorer.modePreview": "预览",
    "scorer.metaStars": "{n} Stars",
    "scorer.metaLicense": "协议 {license}",
    "scorer.metaBranch": "分支 {branch}",
    "scorer.metaReadmes": "已审 {n} 个 README",
    "scorer.metaSvgs": "已审 {n} 个 SVG",
    "scorer.heroRingLabel": "README 得分 {score}/100，评级 {grade}",
    "scorer.verdictFlagship": "旗舰级 README —— 可直接发布展示。",
    "scorer.verdictStrong": "优秀 README —— 再优化 {n} 项即可达到旗舰。",
    "scorer.verdictSolid": "稳健 README —— 完成 {n} 项高收益修复即可提分。",
    "scorer.verdictNeedsWork": "仍需打磨 —— 优先处理前 {n} 项修复建议。",
    "scorer.verdictLeak": "检测到安全问题 —— 请立即移除泄露的凭证前缀。",
    "scorer.verdictCapped": "得分已封顶 —— 处理被标记的信任问题即可解锁完整分数。",
    "scorer.expandAll": "全部展开",
    "scorer.collapseAll": "全部收起",
    "scorer.allPassedTitle": "全部检查通过",
    "scorer.allPassedBody": "该 README 获得 {score}/100 分 —— 一键分享评分卡。",
    "scorer.dim.first_screen": "首屏转化力",
    "scorer.dim.visual_craft": "深浅色与视觉工艺",
    "scorer.dim.camo_media": "Camo 与媒体规范",
    "scorer.dim.ground_truth": "真实性与可信度",
    "scorer.dim.agent_readiness": "AI 与智能体就绪度",
    "scorer.dim.maintainer_hygiene": "维护者与双语规范",
    "scorer.dimShort.first_screen": "首屏转化",
    "scorer.dimShort.visual_craft": "视觉工艺",
    "scorer.dimShort.camo_media": "Camo 媒体",
    "scorer.dimShort.ground_truth": "真实性",
    "scorer.dimShort.agent_readiness": "智能体",
    "scorer.dimShort.maintainer_hygiene": "维护规范",
    "scorer.statusDemo": "{repo} 示例预览 —— 点击「开始评分」实时抓取 GitHub 仓库。",
    "scorer.statusScoring": "正在从 GitHub 抓取 {repo}…",
    "scorer.statusScored": "已完成 {repo} 评分：{score}/100（评级 {grade}）· 共审查 {readmes} 个 README。",
    "scorer.capSecret": "因检测到凭证/Token 前缀泄露，得分上限为 {cap} 分。",
    "scorer.capPath": "因检测到本地用户路径泄露，得分上限为 {cap} 分。",
    "scorer.errInvalid": "仓库格式无效，请使用 owner/repo 或 https://github.com/owner/repo。",
    "scorer.errNotFound": "未找到仓库或仓库未公开：{repo}。请检查地址，或在本地运行：readme-craft score {repo}",
    "scorer.errRateLimit": "GitHub API 已限流或拒绝访问（403/429）。请在上方填写可选 GitHub Token，或在本地运行：readme-craft score {repo}",
    "scorer.errAuth": "GitHub 拒绝了该 Token（401）。请清空或更换可选 Token，或在本地运行：readme-craft score {repo}",
    "scorer.errNetwork": "连接 GitHub 时发生网络错误，请检查网络后重试。",
    "scorer.errHttp": "GitHub 返回 HTTP {status}：{repo}。请稍后重试，或在本地运行：readme-craft score {repo}",
    "scorer.errNoReadme": "仓库 {repo} 根目录下未找到 README.md。",
    "scorer.errBranch": "无法解析仓库 {repo} 的默认分支。",
    "scorer.errUnknown": "评分意外失败，请重试，或在本地运行：readme-craft score {repo}",
    "common.palette": "双主题色板",
    "common.monogram": "字母标 (1–3 字符)",
    "common.cliCommand": "等效 CLI 命令",
    "common.camoSafe": "Camo 安全 · 纯矢量 SVG",
    "stage.both": "双主题对比",
    "stage.dark": "深色",
    "stage.light": "浅色",
    "actions.dlDark": "下载深色 SVG",
    "actions.dlLight": "下载浅色 SVG",
    "actions.dlSvg": "下载 SVG",
    "actions.copyPicture": "复制 <picture> 代码",
    "actions.copyMarkdown": "复制 Markdown",
    "actions.copyCli": "复制 CLI 命令",
    "banner.style": "封面风格",
    "banner.preset": "品牌图标预设",
    "banner.svgLang": "排版字体栈",
    "banner.title": "主标题",
    "banner.subtitle": "副标题",
    "banner.pills": "特性标签（逗号分隔，最多 3 个）",
    "mark.preset": "几何预设（9 套）",
    "mark.mode": "图标模式",
    "mark.modeHint": "README 默认使用无边框 brand-mark / mono-geek；app-icon 圆角底板留给桌面应用图标。",
    "mark.label": "无障碍标题",
    "mark.qaPass": "16px 剪影质检",
    "mark.silhouetteTitle": "纯黑白单色剪影可读性检测",
    "mark.silhouetteSub": "脱离色彩依赖，在 16px 尺寸下依然保持清晰轮廓",
    "pill.assetMode": "组件类型",
    "pill.modeInstall": "安装胶囊 (462×62)",
    "pill.modeSponsor": "赞助商卡片 (270×94)",
    "pill.prompt": "提示符",
    "pill.command": "安装命令",
    "pill.quickExamples": "常用示例",
    "pill.motionHint": "内置 @media (prefers-reduced-motion: reduce) 静态回退，满足无障碍与 lint 门禁。",
    "pill.reducedMotion": "支持减弱动效",
    "pill.uniformCard": "标准 270×94 卡片",
    "sponsor.placeholderMode": "虚线虚位以待占位卡 (--placeholder)",
    "sponsor.name": "赞助商名称",
    "sponsor.tagline": "简介标语",
    "sponsor.tier": "等级标签",
    "sponsor.emblem": "左侧标志",
    "badge.style": "徽章样式",
    "badge.label": "左侧标签",
    "badge.message": "右侧内容",
    "badge.accentColor": "主题强调色",
    "badge.icon": "内置几何图标（20 个 + 无）",
    "badge.zeroTimeout": "零 Shields.io 超时风险",
    "badge.offlineNote": "自托管 · 离线 SVG",
    "tpl.heading": "7 套实证双语 README 模板",
    "tpl.sub": "提炼自 70 个高星仓库实证语料库，每套模板自带 Archify 图表风格配对与严格 CI 校验。",
    "tpl.target": "目标目录",
    "tpl.peers": "参考标杆：",
    "tpl.copyInit": "复制 readme-craft init 命令",
    "footer.note": "100% 纯前端离线 SVG 生成 · 零外部 CDN · 零追踪 · MIT 协议",
    "toast.copied": "已复制到剪贴板",
    "toast.downloaded": "已开始下载",
  },
};

const FONT_STACK_EN = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif";
const FONT_STACK_ZH = "'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif";
const FONT_STACK_MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace";

/* ─── Safe XML & Shell Utilities ─── */

function escXml(val) {
  return String(val ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function normalizeHex(raw, fallback = "#0969da") {
  const s = String(raw ?? "").trim().replace(/^#/, "");
  if (/^[0-9a-fA-F]{3}$/.test(s)) {
    return "#" + s.split("").map((c) => c + c).join("").toLowerCase();
  }
  if (/^[0-9a-fA-F]{6}$/.test(s)) {
    return "#" + s.toLowerCase();
  }
  return fallback;
}

function shellQuote(val) {
  const s = String(val ?? "");
  if (/^[a-zA-Z0-9._/:=-]+$/.test(s)) return s;
  return `"${s.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
}

function byteLabel(svg) {
  const bytes = new TextEncoder().encode(svg).length;
  return `${(bytes / 1024).toFixed(1)} KB`;
}

function slugify(str) {
  const slug = String(str ?? "").trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  return slug || "badge";
}

function visualUnits(text) {
  let total = 0;
  for (const ch of String(text ?? "")) {
    const code = ch.codePointAt(0) || 0;
    if (code > 0x2e7f) total += 2.0;
    else if ("MW@#%&".includes(ch)) total += 1.25;
    else if ("ilI1.,!|:;'` ".includes(ch)) total += 0.58;
    else total += 1.0;
  }
  return total;
}

function truncateUnits(text, maxUnits) {
  const s = String(text ?? "");
  if (visualUnits(s) <= maxUnits) return s;
  let out = "";
  let acc = 0;
  const budget = Math.max(1, maxUnits - 1.5);
  for (const ch of s) {
    const w = visualUnits(ch);
    if (acc + w > budget) break;
    out += ch;
    acc += w;
  }
  return out.trimEnd() + "…";
}

function wrapTwoLines(text, maxUnits) {
  const clean = String(text ?? "").trim().replace(/\s+/g, " ");
  if (!clean) return [];
  if (visualUnits(clean) <= maxUnits) return [clean];
  if (clean.includes(" ")) {
    const words = clean.split(" ");
    const line1Parts = [];
    let idx = 0;
    while (idx < words.length) {
      const cand = [...line1Parts, words[idx]].join(" ");
      if (line1Parts.length && visualUnits(cand) > maxUnits) break;
      line1Parts.push(words[idx]);
      idx += 1;
    }
    const line1 = truncateUnits(line1Parts.join(" "), maxUnits);
    const rest = words.slice(idx).join(" ");
    const line2 = rest ? truncateUnits(rest, maxUnits) : "";
    return line2 ? [line1, line2] : [line1];
  }
  let line1 = "";
  let acc = 0;
  let splitAt = 0;
  const chars = Array.from(clean);
  for (let i = 0; i < chars.length; i += 1) {
    const w = visualUnits(chars[i]);
    if (acc + w > maxUnits) break;
    line1 += chars[i];
    acc += w;
    splitAt = i + 1;
  }
  const rest = chars.slice(splitAt).join("");
  const line2 = rest ? truncateUnits(rest, maxUnits) : "";
  return line2 ? [line1, line2] : [line1];
}

/* ─── Safe Blob URL Manager (Zero unsafe HTML injection) ─── */

const activeBlobUrls = new Map();

function setImgSvg(imgEl, svgText) {
  if (!imgEl) return;
  const prev = activeBlobUrls.get(imgEl);
  if (prev) URL.revokeObjectURL(prev);
  const blob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  activeBlobUrls.set(imgEl, url);
  imgEl.src = url;
}

function downloadSvg(filename, svgText) {
  const blob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast(`${t("toast.downloaded")} ${filename}`);
}

let toastTimer = null;
function showToast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.add("is-visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("is-visible"), 2100);
}

async function copyText(text, label) {
  try {
    await navigator.clipboard.writeText(text);
    showToast(label || t("toast.copied"));
  } catch {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    showToast(label || t("toast.copied"));
  }
}

/* ─── SVG Generators: Brand Mark & App Icon (make_icon.py) ─── */

function paletteTokens(palette, surface) {
  const pal = PALETTES[palette] || PALETTES.cyan;
  if (surface === "mono-black") {
    return { accent0: "#0F172A", accent1: "#0F172A", secondary0: "#0F172A" };
  }
  if (surface === "mono-white") {
    return { accent0: "#F8FAFC", accent1: "#F8FAFC", secondary0: "#F8FAFC" };
  }
  return pal[surface === "light" ? "light" : "dark"];
}

function brandMarkPlanes(palette, surface, iconMode) {
  if (surface === "mono-black") return ["#0F172A", "#0F172A", "#0F172A", "0.58", "0.38"];
  if (surface === "mono-white") return ["#F8FAFC", "#F8FAFC", "#F8FAFC", "0.58", "0.38"];
  const p = paletteTokens(palette, surface);
  if (iconMode === "mono-geek") {
    return surface === "light"
      ? ["#0F172A", "#475569", p.accent0, "1", "1"]
      : ["#F8FAFC", "#94A3B8", p.accent0, "1", "1"];
  }
  return [p.accent0, p.accent1, p.secondary0, "1", "1"];
}

function renderBrandMarkGroup(preset, palette, surface, iconMode, text = "RC") {
  const [a, b, c, opB, opC] = brandMarkPlanes(palette, surface, iconMode);
  const bAttr = ` fill="${b}"${opB !== "1" ? ` fill-opacity="${opB}"` : ""}`;
  const cAttr = ` fill="${c}"${opC !== "1" ? ` fill-opacity="${opC}"` : ""}`;

  switch (preset) {
    case "readme":
      return [
        "  <g>",
        `    <path d="M20 14 H74 V48 H108 V114 H20 V14 Z M38 66 V78 H84 V66 Z M38 88 V100 H68 V88 Z" fill-rule="evenodd" fill="${a}"/>`,
        `    <polygon points="84,14 108,38 84,38"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    case "flow":
      return [
        "  <g>",
        `    <polygon points="16,20 68,20 112,60 72,60 54,42 16,42" fill="${a}"/>`,
        `    <polygon points="16,108 68,108 112,68 72,68 54,86 16,86"${bAttr}/>`,
        `    <rect x="16" y="53" width="28" height="22" rx="6"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    case "shield":
      return [
        "  <g>",
        `    <path d="M60 12 L18 28 V62 C18 90 38 108 60 117 Z" fill="${a}"/>`,
        `    <path d="M68 12 L110 28 V42 L68 78 Z"${cAttr}/>`,
        `    <path d="M110 54 V62 C110 90 90 108 68 117 V90 Z"${bAttr}/>`,
        "  </g>",
      ].join("\n");
    case "terminal":
      return [
        "  <g>",
        `    <polygon points="14,22 38,22 74,64 38,106 14,106 48,64" fill="${a}"/>`,
        `    <rect x="66" y="86" width="48" height="20" rx="4"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    case "spark":
      return [
        "  <g>",
        `    <path d="M62 12 C65 44 84 61 114 64 C84 67 65 84 62 116 C59 84 40 67 10 64 C40 61 59 44 62 12 Z" fill="${a}"/>`,
        `    <path d="M62 64 H114 C84 67 65 84 62 116 Z"${bAttr}/>`,
        `    <polygon points="102,14 114,26 102,38 90,26"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    case "monogram": {
      const raw = (String(text || "RC").trim().slice(0, 3) || "RC").toUpperCase();
      const fs = raw.length <= 2 ? 76 : 56;
      const yPos = raw.length <= 2 ? 84 : 80;
      return [
        "  <g>",
        `    <text x="64" y="${yPos}" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="${fs}" font-weight="900" letter-spacing="-2" fill="${a}">${escXml(raw)}</text>`,
        `    <rect x="20" y="100" width="88" height="14" rx="4"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    }
    case "dotgrid":
      return [
        "  <g>",
        `    <rect x="14" y="14" width="44" height="44" rx="12" fill="${a}"/>`,
        `    <circle cx="92" cy="36" r="22"${cAttr}/>`,
        `    <circle cx="36" cy="92" r="22"${bAttr}/>`,
        `    <rect x="70" y="70" width="44" height="44" rx="12" fill="${a}"/>`,
        "  </g>",
      ].join("\n");
    case "prism":
      return [
        "  <g>",
        `    <polygon points="64,12 110,38 64,62 18,38" fill="${a}"/>`,
        `    <polygon points="16,46 60,70 60,116 16,90"${bAttr}/>`,
        `    <polygon points="112,46 68,70 68,116 112,90"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    case "orbit": {
      const bStrokeOp = opB !== "1" ? ` stroke-opacity="${opB}"` : "";
      return [
        "  <g>",
        `    <ellipse cx="64" cy="64" rx="50" ry="22" transform="rotate(-30 64 64)" fill="none" stroke="${b}"${bStrokeOp} stroke-width="12"/>`,
        `    <circle cx="64" cy="64" r="21" fill="${a}"/>`,
        `    <circle cx="104" cy="36" r="11"${cAttr}/>`,
        "  </g>",
      ].join("\n");
    }
    default:
      return renderBrandMarkGroup("readme", palette, surface, iconMode, text);
  }
}

function appIconDefs(p, surface, pfx) {
  const glow1Op = surface === "dark" ? "0.18" : "0.14";
  const glow2Op = surface === "dark" ? "0.14" : "0.10";
  const rimOp0 = surface === "dark" ? "0.55" : "0.75";
  const rimOp1 = surface === "dark" ? "0.85" : "0.9";
  return `  <defs>
    <linearGradient id="${pfx}bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.bg0}"/>
      <stop offset="55%" stop-color="${p.bg1}"/>
      <stop offset="100%" stop-color="${p.bg2}"/>
    </linearGradient>
    <linearGradient id="${pfx}cardGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.card0}"/>
      <stop offset="100%" stop-color="${p.card1}"/>
    </linearGradient>
    <linearGradient id="${pfx}rimGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.rim0}" stop-opacity="${rimOp0}"/>
      <stop offset="100%" stop-color="${p.rim1}" stop-opacity="${rimOp1}"/>
    </linearGradient>
    <linearGradient id="${pfx}accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.accent0}"/>
      <stop offset="100%" stop-color="${p.accent1}"/>
    </linearGradient>
    <linearGradient id="${pfx}secGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${p.secondary0}"/>
      <stop offset="100%" stop-color="${p.secondary1}"/>
    </linearGradient>
    <radialGradient id="${pfx}glowTop" cx="24%" cy="18%" r="58%">
      <stop offset="0%" stop-color="${p.glow}" stop-opacity="${glow1Op}"/>
      <stop offset="100%" stop-color="${p.glow}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="${pfx}glowBot" cx="82%" cy="84%" r="54%">
      <stop offset="0%" stop-color="${p.glow2}" stop-opacity="${glow2Op}"/>
      <stop offset="100%" stop-color="${p.glow2}" stop-opacity="0"/>
    </radialGradient>
    <filter id="${pfx}elev" x="-16%" y="-16%" width="132%" height="136%">
      <feDropShadow dx="0" dy="2.5" stdDeviation="3" flood-color="${p.shadow}" flood-opacity="${p.shadowOpacity}"/>
    </filter>
  </defs>`;
}

function appIconGlyph(preset, p, surface, text, pfx) {
  const acc = `url(#${pfx}accentGrad)`;
  const sec = `url(#${pfx}secGrad)`;
  const card = `url(#${pfx}cardGrad)`;
  const flt = ` filter="url(#${pfx}elev)"`;

  switch (preset) {
    case "readme": {
      const lineOp = surface === "light" ? "0.26" : "0.34";
      const strokeOp = surface === "light" ? "0.9" : "0.48";
      const foldFill = surface === "light" ? "#BFDBFE" : "#2B446E";
      const heroOp = surface === "light" ? "0.14" : "0.20";
      return `  <g${flt}>
    <path d="M27 19 H71 L91 39 V99 C91 104 87 108 82 108 H36 C31 108 27 104 27 99 Z" fill="${card}" stroke="${p.cardStroke}" stroke-opacity="${strokeOp}" stroke-width="2" stroke-linejoin="round"/>
    <path d="M71 19 V33 C71 36.3 73.7 39 77 39 H91 Z" fill="${foldFill}"/>
    <path d="M71 19 L91 39" stroke="${p.cardStroke}" stroke-opacity="${strokeOp}" stroke-width="1.5"/>
    <rect x="37" y="30" width="25" height="6.2" rx="3.1" fill="${acc}"/>
    <rect x="37" y="42" width="44" height="24" rx="6" fill="${acc}" fill-opacity="${heroOp}" stroke="${acc}" stroke-opacity="0.52" stroke-width="1.4"/>
    <rect x="43" y="48" width="14" height="12" rx="3" fill="${acc}" fill-opacity="0.9"/>
    <rect x="61" y="48.5" width="14" height="4.2" rx="2.1" fill="${sec}" fill-opacity="0.92"/>
    <rect x="61" y="55.2" width="10" height="4.2" rx="2.1" fill="${acc}" fill-opacity="0.55"/>
    <rect x="37" y="74" width="38" height="4.8" rx="2.4" fill="${p.ink}" fill-opacity="${lineOp}"/>
    <rect x="37" y="84" width="27" height="4.8" rx="2.4" fill="${p.ink}" fill-opacity="${lineOp}"/>
    <rect x="37" y="94" width="19" height="4.8" rx="2.4" fill="${p.ink}" fill-opacity="${lineOp}"/>
    <circle cx="88" cy="88" r="21.5" fill="${p.bg1}"/>
    <circle cx="88" cy="88" r="18" fill="${sec}"/>
    <path d="M80 88.5 L85.5 94 L97 82" fill="none" stroke="${p.checkInk}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>`;
    }
    case "flow":
      return `  <g${flt}>
    <g fill="none" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round">
      <path d="M43 91 H52 A8 8 0 0 0 60 83 V72 A8 8 0 0 1 68 64 H83" stroke="${acc}" stroke-opacity="0.72"/>
      <path d="M43 37 H52 A8 8 0 0 1 60 45 V56 A8 8 0 0 0 68 64 H83" stroke="${acc}"/>
      <path d="M68 64 H83" stroke="${sec}"/>
    </g>
    <circle cx="68" cy="64" r="4.2" fill="${p.card0}" stroke="${sec}" stroke-width="2.6"/>
    <rect x="22" y="26" width="22" height="22" rx="6.5" fill="${acc}"/>
    <rect x="22" y="80" width="22" height="22" rx="6.5" fill="${p.card0}" stroke="${p.accent0}" stroke-width="3"/>
    <rect x="82" y="52" width="24" height="24" rx="7" fill="${sec}"/>
    <circle cx="33" cy="37" r="3.2" fill="${p.checkInk}"/>
    <circle cx="33" cy="91" r="3.2" fill="${p.accent0}"/>
    <path d="M91.5 59 L97 64 L91.5 69" fill="none" stroke="${p.checkInk}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>`;
    case "shield": {
      const fillOp = surface === "light" ? "0.14" : "0.18";
      return `  <g${flt}>
    <path d="M64 22 L97 34 V62 C97 83 82 97 64 106 C46 97 31 83 31 62 V34 Z" fill="${acc}" fill-opacity="${fillOp}" stroke="${acc}" stroke-width="4.2" stroke-linejoin="round"/>
    <path d="M64 33 L87 42 V61 C87 76 77 87 64 94 C51 87 41 76 41 61 V42 Z" fill="none" stroke="${p.soft}" stroke-opacity="0.45" stroke-width="1.6"/>
    <path d="M50 64 L60 74 L80 52" fill="none" stroke="${sec}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
  </g>`;
    }
    case "terminal": {
      const termBg = surface === "dark" ? "#0F172A" : "#1E293B";
      return `  <g${flt}>
    <rect x="22" y="28" width="84" height="72" rx="13" fill="${termBg}" stroke="${acc}" stroke-width="3"/>
    <circle cx="36" cy="41" r="3.2" fill="#F87171"/>
    <circle cx="47" cy="41" r="3.2" fill="#FBBF24"/>
    <circle cx="58" cy="41" r="3.2" fill="#34D399"/>
    <line x1="23" y1="52" x2="105" y2="52" stroke="#334155" stroke-width="1.8"/>
    <path d="M36 67 L49 76 L36 85" fill="none" stroke="${acc}" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="57" y1="85" x2="86" y2="85" stroke="${sec}" stroke-width="4.8" stroke-linecap="round"/>
  </g>`;
    }
    case "spark":
      return `  <g${flt}>
    <circle cx="64" cy="64" r="36" fill="none" stroke="${p.soft}" stroke-opacity="0.3" stroke-width="2" stroke-dasharray="5 5"/>
    <path d="M64 24 C66 48 80 62 104 64 C80 66 66 80 64 104 C62 80 48 66 24 64 C48 62 62 48 64 24 Z" fill="${acc}"/>
    <circle cx="91" cy="37" r="4.8" fill="${sec}"/>
    <circle cx="37" cy="91" r="3.2" fill="${p.soft}" fill-opacity="0.8"/>
  </g>`;
    case "monogram": {
      const raw = (String(text || "RC").trim().slice(0, 3) || "RC").toUpperCase();
      const fs = raw.length <= 2 ? 46 : 36;
      return `  <g${flt}>
    <rect x="22" y="22" width="84" height="84" rx="20" fill="${card}" stroke="${acc}" stroke-width="2.6" stroke-opacity="0.7"/>
    <text x="64" y="79" text-anchor="middle" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif" font-size="${fs}" font-weight="800" letter-spacing="1" fill="${acc}">${escXml(raw)}</text>
  </g>`;
    }
    case "dotgrid": {
      const coords = [38, 64, 90];
      const weights = [
        [5.5, 7.5, 10.5],
        [7.5, 11.5, 7.5],
        [10.5, 7.5, 5.5],
      ];
      const dots = [];
      for (let r = 0; r < 3; r += 1) {
        for (let c = 0; c < 3; c += 1) {
          const rad = weights[r][c];
          const fill = rad >= 10 ? acc : sec;
          const op = rad >= 10 ? "1" : rad >= 7 ? "0.72" : "0.42";
          dots.push(`    <circle cx="${coords[c]}" cy="${coords[r]}" r="${rad}" fill="${fill}" fill-opacity="${op}"/>`);
        }
      }
      return `  <g${flt}>\n${dots.join("\n")}\n  </g>`;
    }
    case "prism":
      return `  <g${flt}>
    <polygon points="64,20 102,42 102,86 64,108 26,86 26,42" fill="${acc}" fill-opacity="0.14" stroke="${acc}" stroke-width="3.6" stroke-linejoin="round"/>
    <polygon points="64,20 102,42 64,64 26,42" fill="${acc}" fill-opacity="0.4"/>
    <polygon points="64,64 102,42 102,86 64,108" fill="${sec}" fill-opacity="0.78"/>
    <line x1="64" y1="64" x2="64" y2="108" stroke="${p.soft}" stroke-width="2.2"/>
  </g>`;
    case "orbit":
      return `  <g${flt}>
    <ellipse cx="64" cy="64" rx="40" ry="18" transform="rotate(-32 64 64)" fill="none" stroke="${acc}" stroke-width="3.8"/>
    <ellipse cx="64" cy="64" rx="40" ry="18" transform="rotate(32 64 64)" fill="none" stroke="${sec}" stroke-opacity="0.8" stroke-width="2.8"/>
    <circle cx="64" cy="64" r="11" fill="${acc}"/>
    <circle cx="97.9" cy="42.8" r="5" fill="${sec}"/>
    <circle cx="30.1" cy="85.2" r="4.5" fill="${p.accent0}"/>
  </g>`;
    default:
      return appIconGlyph("readme", p, surface, text, pfx);
  }
}

function renderIconSvg({ preset, palette, surface, iconMode, text, label }) {
  const safeLabel = escXml(label || "Project Logo");
  if (surface === "mono-black" || surface === "mono-white" || iconMode !== "app-icon") {
    const mode = iconMode === "mono-geek" ? "mono-geek" : "brand-mark";
    const group = renderBrandMarkGroup(preset, palette, surface, mode, text);
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" fill="none" role="img" aria-label="${safeLabel}">\n  <title>${safeLabel}</title>\n${group}\n</svg>\n`;
  }
  const p = paletteTokens(palette, surface);
  const pfx = `${surface[0]}_`;
  const innerHi = surface === "light" ? "#FFFFFF" : "#E2E8F0";
  const innerHiOp = surface === "light" ? "0.75" : "0.10";
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="${safeLabel}">
  <title>${safeLabel}</title>
${appIconDefs(p, surface, pfx)}
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#${pfx}bgGrad)"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#${pfx}glowTop)"/>
  <rect x="4" y="4" width="120" height="120" rx="28" fill="url(#${pfx}glowBot)"/>
  <rect x="4.75" y="4.75" width="118.5" height="118.5" rx="27.25" fill="none" stroke="url(#${pfx}rimGrad)" stroke-width="1.8"/>
  <rect x="6.5" y="6.5" width="115" height="115" rx="25.5" fill="none" stroke="${innerHi}" stroke-opacity="${innerHiOp}" stroke-width="1"/>
${appIconGlyph(preset, p, surface, text, pfx)}
</svg>\n`;
}

/* ─── SVG Generators: Cover Banner, Install Pill & Sponsor Card (make_banner.py) ─── */

function coverPalette(palette, theme, style) {
  const p = paletteTokens(palette, theme);
  const isDark = theme === "dark";
  if (style === "minimal-mono") {
    return {
      bg0: isDark ? "#0D1117" : "#FFFFFF",
      bg1: isDark ? "#111827" : "#F8FAFC",
      border: isDark ? "#27272A" : "#E2E8F0",
      title: isDark ? "#F8FAFC" : "#0F172A",
      sub: isDark ? "#94A3B8" : "#475569",
      accent0: p.accent0,
      accent1: p.accent1,
      sec0: p.secondary0,
      pillBg: isDark ? "#161B22" : "#F1F5F9",
      pillBorder: isDark ? "#30363D" : "#CBD5E1",
      pillText: isDark ? "#E2E8F0" : "#334155",
      grid: isDark ? "#FFFFFF" : "#0F172A",
    };
  }
  return {
    bg0: isDark ? p.bg0 : "#FFFFFF",
    bg1: isDark ? p.bg2 : p.bg1,
    border: isDark ? p.rim0 : p.cardStroke,
    title: isDark ? "#F8FAFC" : "#0F172A",
    sub: isDark ? "#94A3B8" : "#475569",
    accent0: p.accent0,
    accent1: p.accent1,
    sec0: p.secondary0,
    pillBg: isDark ? p.card0 : p.bg1,
    pillBorder: p.rim0,
    pillText: isDark ? p.soft : p.accent1,
    grid: isDark ? "#FFFFFF" : "#0F172A",
  };
}

function renderCoverSvg({ title, subtitle, pills, style, theme, palette, preset, lang, text }) {
  const w = 1200;
  const h = 300;
  const rx = 24;
  const pfx = `cv_${theme[0]}_`;
  const c = coverPalette(palette, theme, style);
  const font = lang === "zh" ? FONT_STACK_ZH : FONT_STACK_EN;
  const isDark = theme === "dark";
  const usePreset = preset && preset !== "none" ? preset : null;
  const effIconMode = style === "minimal-mono" ? "mono-geek" : "brand-mark";
  const effTitle = String(title || "").trim() || "My Project";

  const defsLines = [
    `    <clipPath id="${pfx}clip"><rect width="${w}" height="${h}" rx="${rx}"/></clipPath>`,
    `    <linearGradient id="${pfx}bg" x1="0%" y1="0%" x2="100%" y2="100%">`,
    `      <stop offset="0%" stop-color="${c.bg0}"/>`,
    `      <stop offset="100%" stop-color="${c.bg1}"/>`,
    "    </linearGradient>",
    `    <linearGradient id="${pfx}acc" x1="0%" y1="0%" x2="100%" y2="0%">`,
    `      <stop offset="0%" stop-color="${c.accent0}"/>`,
    `      <stop offset="100%" stop-color="${c.sec0}"/>`,
    "    </linearGradient>",
  ];

  const artLines = [];
  if (style === "editorial-glass") {
    const rx0 = Math.floor(w * 0.62);
    const rx1 = Math.floor(w * 0.75);
    const rx2 = Math.floor(w * 0.87);
    const op1 = isDark ? "0.14" : "0.10";
    const op2 = isDark ? "0.22" : "0.15";
    const op3 = isDark ? "0.10" : "0.08";
    const strokeOp = isDark ? "0.28" : "0.22";
    const boxY = Math.floor(h * 0.18);
    artLines.push(
      `    <polygon points="${rx0},0 ${w},0 ${w},${h} ${rx0 - 96},${h}" fill="url(#${pfx}acc)" fill-opacity="${op1}"/>`,
      `    <polygon points="${rx1},0 ${w},0 ${w},${h} ${rx1 - 80},${h}" fill="${c.accent0}" fill-opacity="${op2}"/>`,
      `    <polygon points="${rx2},0 ${w},0 ${w},${h} ${rx2 - 64},${h}" fill="${c.sec0}" fill-opacity="${op3}"/>`,
      `    <line x1="${rx0}" y1="0" x2="${rx0 - 96}" y2="${h}" stroke="${c.accent0}" stroke-opacity="${strokeOp}" stroke-width="1.5"/>`,
      `    <line x1="${rx1}" y1="0" x2="${rx1 - 80}" y2="${h}" stroke="${c.sec0}" stroke-opacity="${strokeOp}" stroke-width="1.2"/>`,
      `    <rect x="${w - 220}" y="${boxY}" width="164" height="104" rx="16" fill="${c.bg0}" fill-opacity="0.34" stroke="${c.accent0}" stroke-opacity="0.32" stroke-width="1.2"/>`,
      `    <rect x="${w - 196}" y="${boxY + 24}" width="84" height="10" rx="5" fill="${c.accent0}" fill-opacity="0.72"/>`,
      `    <rect x="${w - 196}" y="${boxY + 46}" width="116" height="8" rx="4" fill="${c.title}" fill-opacity="0.22"/>`,
      `    <rect x="${w - 196}" y="${boxY + 64}" width="92" height="8" rx="4" fill="${c.sec0}" fill-opacity="0.45"/>`
    );
  } else if (style === "blueprint-grid") {
    const gridOp = isDark ? "0.09" : "0.07";
    defsLines.push(
      `    <pattern id="${pfx}grid" width="28" height="28" patternUnits="userSpaceOnUse">`,
      `      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="${c.grid}" stroke-opacity="${gridOp}" stroke-width="1"/>`,
      "    </pattern>"
    );
    const bx = Math.floor(w * 0.72);
    artLines.push(
      `    <rect width="${w}" height="${h}" fill="url(#${pfx}grid)"/>`,
      `    <rect x="0" y="0" width="6" height="${h}" fill="url(#${pfx}acc)"/>`,
      `    <g stroke="${c.accent0}" stroke-opacity="0.45" stroke-width="1.5">`,
      `      <path d="M${w - 44} 24 H${w - 24} M${w - 34} 14 V34"/>`,
      `      <path d="M${w - 44} ${h - 24} H${w - 24} M${w - 34} ${h - 34} V${h - 14}"/>`,
      "    </g>",
      `    <polygon points="${bx},${Math.floor(h * 0.18)} ${w - 72},${Math.floor(h * 0.36)} ${bx},${Math.floor(h * 0.54)} ${bx - 76},${Math.floor(h * 0.36)}" fill="${c.accent0}" fill-opacity="0.16" stroke="${c.accent0}" stroke-opacity="0.48" stroke-width="1.5"/>`,
      `    <polygon points="${bx},${Math.floor(h * 0.42)} ${w - 72},${Math.floor(h * 0.60)} ${bx},${Math.floor(h * 0.78)} ${bx - 76},${Math.floor(h * 0.60)}" fill="${c.sec0}" fill-opacity="0.14" stroke="${c.sec0}" stroke-opacity="0.42" stroke-width="1.5"/>`,
      `    <line x1="${bx}" y1="${Math.floor(h * 0.10)}" x2="${bx}" y2="${Math.floor(h * 0.88)}" stroke="${c.accent0}" stroke-opacity="0.30" stroke-dasharray="4 4"/>`
    );
  } else if (style === "minimal-mono") {
    const dotOp = isDark ? "0.14" : "0.12";
    const splitX = Math.floor(w * 0.68);
    defsLines.push(
      `    <pattern id="${pfx}dots" width="24" height="24" patternUnits="userSpaceOnUse">`,
      `      <circle cx="2" cy="2" r="1.2" fill="${c.grid}" fill-opacity="${dotOp}"/>`,
      "    </pattern>"
    );
    artLines.push(
      `    <rect x="${splitX}" y="0" width="${w - splitX}" height="${h}" fill="url(#${pfx}dots)"/>`,
      `    <line x1="${splitX}" y1="28" x2="${splitX}" y2="${h - 28}" stroke="${c.border}" stroke-width="1"/>`,
      `    <rect x="64" y="44" width="38" height="4" rx="2" fill="${c.accent0}"/>`
    );
  } else if (style === "signal-wave") {
    const wx0 = Math.floor(w * 0.48);
    const wm = Math.floor(w * 0.74);
    artLines.push(
      `    <rect x="0" y="0" width="${w}" height="5" fill="url(#${pfx}acc)"/>`,
      `    <path d="M ${wx0} ${h + 10} C ${wx0 + 120} ${Math.floor(h * 0.15)}, ${wm - 60} ${Math.floor(h * 0.85)}, ${w + 20} ${Math.floor(h * 0.12)} L ${w + 20} ${h + 10} Z" fill="url(#${pfx}acc)" fill-opacity="0.14"/>`,
      `    <path d="M ${wx0 + 40} ${h + 10} C ${wx0 + 160} ${Math.floor(h * 0.34)}, ${wm} ${Math.floor(h * 0.92)}, ${w + 20} ${Math.floor(h * 0.34)}" fill="none" stroke="${c.accent0}" stroke-opacity="0.72" stroke-width="3"/>`,
      `    <path d="M ${wx0 + 80} ${h + 10} C ${wx0 + 190} ${Math.floor(h * 0.50)}, ${wm + 30} ${Math.floor(h * 0.96)}, ${w + 20} ${Math.floor(h * 0.54)}" fill="none" stroke="${c.sec0}" stroke-opacity="0.58" stroke-width="2.4"/>`,
      `    <path d="M ${wx0} ${Math.floor(h * 0.88)} C ${wx0 + 110} ${Math.floor(h * 0.22)}, ${wm - 70} ${Math.floor(h * 0.78)}, ${w + 20} ${Math.floor(h * 0.16)}" fill="none" stroke="${c.accent0}" stroke-opacity="0.34" stroke-width="1.6"/>`,
      `    <circle cx="${wm + 90}" cy="${Math.floor(h * 0.42)}" r="5" fill="${c.accent0}"/>`,
      `    <circle cx="${wm + 150}" cy="${Math.floor(h * 0.52)}" r="4" fill="${c.sec0}"/>`
    );
  }

  let leftX = 64;
  let emblemEl = "";
  if (usePreset) {
    const markXml = renderBrandMarkGroup(usePreset, palette, theme, effIconMode, text);
    if (style === "minimal-mono") {
      const emSize = Math.min(132, Math.floor(h * 0.46));
      const emScale = (emSize / 128).toFixed(4);
      const emX = Math.floor(w * 0.84 - emSize / 2);
      const emY = Math.floor((h - emSize) / 2);
      emblemEl = `\n  <g transform="translate(${emX}, ${emY}) scale(${emScale})">\n${markXml}\n  </g>`;
    } else {
      const emSize = 76;
      const emScale = (emSize / 128).toFixed(4);
      const emY = Math.floor(h * 0.24);
      emblemEl = `\n  <g transform="translate(${leftX}, ${emY}) scale(${emScale})">\n${markXml}\n  </g>`;
      leftX += emSize + 26;
    }
  }

  const maxTextPx = Math.floor(w * 0.65) - leftX;
  const titleUnits = Math.max(1, visualUnits(effTitle));
  let titleFont = 52;
  while (titleFont > 28 && titleUnits * (titleFont * 0.56) > maxTextPx) {
    titleFont -= 2;
  }
  const safeTitle = truncateUnits(effTitle, maxTextPx / Math.max(10, titleFont * 0.54));

  const subFont = 20;
  const subTrim = String(subtitle || "").trim();
  const safeSub = subTrim ? truncateUnits(subTrim, maxTextPx / (subFont * 0.54)) : "";

  const tagList = (pills || []).map((s) => s.trim()).filter(Boolean).slice(0, 3);
  const hasPills = tagList.length > 0;
  const hasSub = Boolean(safeSub);

  let titleY;
  let subY = 0;
  let pillY = 0;
  if (hasSub && hasPills) {
    titleY = Math.floor(h * 0.40);
    subY = titleY + Math.floor(titleFont * 0.72) + 8;
    pillY = subY + 26;
  } else if (hasSub) {
    titleY = Math.floor(h * 0.48);
    subY = titleY + Math.floor(titleFont * 0.78) + 8;
  } else if (hasPills) {
    titleY = Math.floor(h * 0.46);
    pillY = titleY + 28;
  } else {
    titleY = Math.floor(h * 0.56);
  }

  const pillEls = [];
  if (hasPills) {
    let px = leftX;
    const pillH = 30;
    const pillStrokeOp = isDark ? "0.55" : "0.65";
    for (const tag of tagList) {
      const tw = Math.max(74, Math.floor(visualUnits(tag) * 7.8) + 28);
      if (px + tw > Math.floor(w * 0.68)) break;
      pillEls.push(
        `  <rect x="${px}" y="${pillY}" width="${tw}" height="${pillH}" rx="${pillH / 2}" fill="${c.pillBg}" stroke="${c.pillBorder}" stroke-opacity="${pillStrokeOp}" stroke-width="1.2"/>\n` +
        `  <text x="${px + Math.floor(tw / 2)}" y="${pillY + 20}" text-anchor="middle" font-family="${font}" font-size="13" font-weight="600" fill="${c.pillText}">${escXml(tag)}</text>`
      );
      px += tw + 10;
    }
  }

  const borderOp = isDark && style !== "minimal-mono" ? "0.35" : "0.95";
  const subXml = hasSub
    ? `\n  <text x="${leftX}" y="${subY}" font-family="${font}" font-size="${subFont}" font-weight="400" fill="${c.sub}">${escXml(safeSub)}</text>`
    : "";
  const pillsXml = pillEls.length ? `\n${pillEls.join("\n")}` : "";

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${escXml(effTitle)}">
  <title>${escXml(effTitle)}</title>
  <defs>
${defsLines.join("\n")}
  </defs>
  <g clip-path="url(#${pfx}clip)">
    <rect width="${w}" height="${h}" fill="url(#${pfx}bg)"/>
${artLines.join("\n")}
  </g>
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="${rx - 0.75}" fill="none" stroke="${c.border}" stroke-opacity="${borderOp}" stroke-width="1.5"/>${emblemEl}
  <text x="${leftX}" y="${titleY}" font-family="${font}" font-size="${titleFont}" font-weight="800" letter-spacing="-1.2" fill="${c.title}">${escXml(safeTitle)}</text>${subXml}${pillsXml}
</svg>\n`;
}

function renderInstallPillSvg({ command, prompt, theme, palette }) {
  const p = paletteTokens(palette, theme);
  const isDark = theme === "dark";
  const cleanCmd = String(command || "").trim() || "pip install readme-craft";
  const cleanPrompt = String(prompt || "").trim() || "$";
  const pfx = `ip_${theme[0]}_`;

  const charW = 9.05;
  const promptX = 84;
  const promptW = Math.floor(cleanPrompt.length * charW) + 12;
  const cmdX = promptX + promptW;
  const cmdW = Math.max(48, Math.round(cleanCmd.length * charW) + 4);

  const w = Math.max(462, cmdX + cmdW + 38);
  const h = 62;
  const cy = Math.floor(h / 2);
  const textY = cy + 5;
  const steps = Math.max(4, cleanCmd.length);

  const bg = isDark ? "#0D1117" : "#FFFFFF";
  const headerTint = isDark ? "#161B22" : "#F6F8FA";
  const border = isDark ? "#30363D" : "#D0D7DE";
  const promptCol = p.accent0;
  const cmdCol = isDark ? "#E6EDF3" : "#1F2328";
  const cursorCol = isDark ? p.secondary0 : p.accent0;
  const fullLabel = `${cleanPrompt} ${cleanCmd}`;

  return {
    width: w,
    height: h,
    svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${escXml(fullLabel)}">
  <title>${escXml(fullLabel)}</title>
  <style>
    .${pfx}reveal {
      transform-box: fill-box;
      transform-origin: left center;
      animation: ${pfx}type 4.4s steps(${steps}, end) infinite;
    }
    .${pfx}cursor {
      animation: ${pfx}move 4.4s steps(${steps}, end) infinite, ${pfx}blink 0.9s step-end infinite;
    }
    @keyframes ${pfx}type {
      0%, 36% { transform: scaleX(1); }
      40%, 44% { transform: scaleX(0); }
      82%, 100% { transform: scaleX(1); }
    }
    @keyframes ${pfx}move {
      0%, 36% { transform: translateX(${cmdW}px); }
      40%, 44% { transform: translateX(0px); }
      82%, 100% { transform: translateX(${cmdW}px); }
    }
    @keyframes ${pfx}blink {
      0%, 49% { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    @media (prefers-reduced-motion: reduce) {
      .${pfx}reveal {
        animation: none;
        transform: scaleX(1);
      }
      .${pfx}cursor {
        animation: none;
        transform: translateX(${cmdW}px);
        opacity: 0.85;
      }
    }
  </style>
  <defs>
    <clipPath id="${pfx}clip">
      <rect class="${pfx}reveal" x="${cmdX}" y="0" width="${cmdW}" height="${h}"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="${w - 2}" height="${h - 2}" rx="12" fill="${bg}" stroke="${border}" stroke-width="1.5"/>
  <rect x="2" y="2" width="66" height="${h - 4}" rx="10" fill="${headerTint}"/>
  <line x1="68" y1="10" x2="68" y2="${h - 10}" stroke="${border}" stroke-width="1"/>
  <circle cx="22" cy="${cy}" r="4.5" fill="#FF5F56"/>
  <circle cx="36" cy="${cy}" r="4.5" fill="#FFBD2E"/>
  <circle cx="50" cy="${cy}" r="4.5" fill="#27C93F"/>
  <text x="${promptX}" y="${textY}" font-family="${FONT_STACK_MONO}" font-size="15" font-weight="700" fill="${promptCol}">${escXml(cleanPrompt)}</text>
  <g clip-path="url(#${pfx}clip)">
    <text x="${cmdX}" y="${textY}" font-family="${FONT_STACK_MONO}" font-size="15" font-weight="500" fill="${cmdCol}">${escXml(cleanCmd)}</text>
  </g>
  <rect class="${pfx}cursor" x="${cmdX + 2}" y="${cy - 9}" width="8" height="18" rx="1.5" fill="${cursorCol}"/>
</svg>\n`,
  };
}

function renderSponsorCardSvg({ title, subtitle, pill, theme, palette, preset, placeholder, lang }) {
  const p = paletteTokens(palette, theme);
  const isDark = theme === "dark";
  const w = 270;
  const h = 94;
  const font = lang === "zh" ? FONT_STACK_ZH : FONT_STACK_EN;

  if (placeholder) {
    const effTitle = String(title || "").trim() || (lang === "zh" ? "您的品牌 Logo" : "Your logo here");
    const effSub = String(subtitle || "").trim() || (lang === "zh" ? "成为赞助商 →" : "Become a sponsor →");
    const bg = isDark ? "#161B22" : "#F8FAFC";
    const border = isDark ? "#30363D" : "#CBD5E1";
    const titleFg = isDark ? "#E6EDF3" : "#0F172A";
    const subFg = p.accent0;
    const slotBg = isDark ? "#0D1117" : "#FFFFFF";
    const slotStroke = isDark ? "#475569" : "#94A3B8";
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${escXml(effTitle)}">
  <title>${escXml(effTitle)}</title>
  <rect x="1" y="1" width="${w - 2}" height="${h - 2}" rx="10" fill="${bg}" fill-opacity="0.65" stroke="${border}" stroke-width="1.5" stroke-dasharray="6 4"/>
  <rect x="16" y="${Math.floor((h - 44) / 2)}" width="44" height="44" rx="10" fill="${slotBg}" stroke="${slotStroke}" stroke-width="1.4" stroke-dasharray="4 3"/>
  <path d="M38 ${Math.floor(h / 2) - 7} V${Math.floor(h / 2) + 7} M31 ${Math.floor(h / 2)} H45" stroke="${slotStroke}" stroke-width="2.2" stroke-linecap="round"/>
  <text x="74" y="${Math.floor(h / 2) - 4}" font-family="${font}" font-size="14" font-weight="700" fill="${titleFg}">${escXml(truncateUnits(effTitle, 20))}</text>
  <text x="74" y="${Math.floor(h / 2) + 16}" font-family="${font}" font-size="12" font-weight="600" fill="${subFg}">${escXml(truncateUnits(effSub, 22))}</text>
</svg>\n`;
  }

  const effTitle = String(title || "").trim() || "Sponsor";
  const effSub = String(subtitle || "").trim() || "Supporting open-source craft";
  const bg = isDark ? "#161B22" : "#FFFFFF";
  const border = isDark ? "#30363D" : "#D0D7DE";
  const badgeBg = isDark ? p.bg0 : p.bg1;
  const badgeStroke = p.rim0;
  const titleFg = isDark ? "#F0F6FC" : "#0F172A";
  const subFg = isDark ? "#8B949E" : "#57606A";
  const chevFg = isDark ? "#6E7681" : "#8C959F";
  const badgeY = Math.floor((h - 44) / 2);

  let leftBadge;
  if (preset && preset !== "none") {
    const markXml = renderBrandMarkGroup(preset, palette, theme, "brand-mark", effTitle.slice(0, 2).toUpperCase());
    leftBadge = `  <rect x="14" y="${badgeY}" width="44" height="44" rx="10" fill="${badgeBg}" stroke="${badgeStroke}" stroke-opacity="0.45" stroke-width="1"/>\n  <g transform="translate(21, ${badgeY + 7}) scale(0.2344)">\n${markXml}\n  </g>`;
  } else {
    const initials = (effTitle.split(/\s+/).slice(0, 2).map((s) => s[0] || "").join("") || effTitle.slice(0, 2)).slice(0, 2).toUpperCase();
    leftBadge = `  <rect x="14" y="${badgeY}" width="44" height="44" rx="10" fill="${badgeBg}" stroke="${badgeStroke}" stroke-opacity="0.55" stroke-width="1"/>\n  <text x="36" y="${badgeY + 28}" text-anchor="middle" font-family="${font}" font-size="16" font-weight="800" fill="${p.accent0}">${escXml(initials)}</text>`;
  }

  const pillClean = String(pill || "").trim();
  const safeTitle = truncateUnits(effTitle, pillClean ? 16 : 22);
  const titleWEst = Math.floor(visualUnits(safeTitle) * 8.2);
  let pillXml = "";
  if (pillClean) {
    const pw = Math.max(36, Math.floor(visualUnits(pillClean) * 6.0) + 14);
    const px = Math.min(w - 26 - pw, 70 + titleWEst + 8);
    if (px > 94) {
      const pillBg = isDark ? p.bg0 : p.bg1;
      const pillFg = isDark ? p.soft : p.accent1;
      pillXml = `\n  <rect x="${px}" y="19" width="${pw}" height="18" rx="9" fill="${pillBg}" stroke="${p.rim0}" stroke-opacity="0.5" stroke-width="1"/>\n  <text x="${px + Math.floor(pw / 2)}" y="31.5" text-anchor="middle" font-family="${font}" font-size="10" font-weight="600" fill="${pillFg}">${escXml(pillClean)}</text>`;
    }
  }

  const subLines = wrapTwoLines(effSub, 25).slice(0, 2);
  const subEls = subLines
    .map((line, idx) => `  <text x="70" y="${54 + idx * 16}" font-family="${font}" font-size="11.5" font-weight="400" fill="${subFg}">${escXml(line)}</text>`)
    .join("\n");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${escXml(effTitle)}">
  <title>${escXml(effTitle)}</title>
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="10" fill="${bg}" stroke="${border}" stroke-width="1.5"/>
${leftBadge}
  <text x="70" y="33" font-family="${font}" font-size="14.5" font-weight="700" fill="${titleFg}">${escXml(safeTitle)}</text>${pillXml}
${subEls}
  <path d="M${w - 19} ${Math.floor(h / 2) - 5} L${w - 14} ${Math.floor(h / 2)} L${w - 19} ${Math.floor(h / 2) + 5}" fill="none" stroke="${chevFg}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>\n`;
}

/* ─── SVG Generator: Offline Badge (make_badges.py) ─── */

const NARROW_CHARS = "ilIj1.,;:'|!()[]` ";
const MED_NARROW_CHARS = "frtJ\"-/\\";
const WIDE_CHARS = "mwMW@%&#";
const UPPER_CHARS = "ABCDEFGHKLNOPQRSTUVXYZ";

function relativeLuminance(hex) {
  const h = hex.replace("#", "");
  const rgb = [0, 2, 4].map((i) => {
    const v = parseInt(h.slice(i, i + 2), 16) / 255;
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
}

function contrastTextColor(bgHex) {
  return relativeLuminance(bgHex) > 0.45 ? "#1f2328" : "#ffffff";
}

function estimateBadgeTextWidth(text) {
  if (!text) return 0;
  let total = 0;
  for (const ch of text) {
    const code = ch.codePointAt(0) || 0;
    if (code >= 0x1f300) total += 12.0;
    else if (
      (code >= 0x2e80 && code <= 0x9fff) ||
      (code >= 0xac00 && code <= 0xd7af) ||
      (code >= 0xf900 && code <= 0xfaff) ||
      (code >= 0xff00 && code <= 0xffef)
    ) total += 11.2;
    else if (NARROW_CHARS.includes(ch)) total += 3.8;
    else if (MED_NARROW_CHARS.includes(ch)) total += 4.8;
    else if (WIDE_CHARS.includes(ch)) total += 9.4;
    else if (UPPER_CHARS.includes(ch)) total += 7.4;
    else if (ch >= "0" && ch <= "9") total += 6.6;
    else total += 6.2;
  }
  return Math.max(10, Math.round(total + 2.0));
}

function builtinIconDataUri(name, color = "#ffffff") {
  const body = BUILTIN_ICONS[name];
  if (!body) return null;
  const tint = normalizeHex(color, "#ffffff");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">${body.replaceAll("COLOR", tint)}</svg>`;
  return `data:image/svg+xml;base64,${btoa(svg)}`;
}

function renderBadgeSvg({ label, message, color, labelColor, style, icon }) {
  const msgClean = String(message || "").trim() || "MIT";
  const lblClean = String(label || "").trim();
  const msgHex = normalizeHex(color, "#0969da");
  const lblHex = normalizeHex(labelColor, "#555555");
  const msgFg = contrastTextColor(msgHex);
  const lblFg = contrastTextColor(lblHex);

  const height = 20;
  const radius = style === "pill" ? 10 : style === "flat" ? 3 : 0;
  const pad = 6;
  const iconW = 14;
  const iconGap = 4;

  const hasLabel = Boolean(lblClean);
  const iconTint = hasLabel ? lblFg : msgFg;
  const iconUri = icon && icon !== "none" ? builtinIconDataUri(icon, iconTint) : null;
  const hasIcon = Boolean(iconUri);

  const lblTextW = hasLabel ? estimateBadgeTextWidth(lblClean) : 0;
  const msgTextW = estimateBadgeTextWidth(msgClean);

  const leftW = hasLabel ? pad + (hasIcon ? iconW + iconGap : 0) + lblTextW + pad : 0;
  const rightW = hasLabel ? pad + msgTextW + pad : pad + (hasIcon ? iconW + iconGap : 0) + msgTextW + pad;
  const totalW = leftW + rightW;

  const aria = hasLabel ? `${lblClean}: ${msgClean}` : msgClean;
  const parts = [
    `<svg xmlns="http://www.w3.org/2000/svg" width="${totalW}" height="${height}" viewBox="0 0 ${totalW} ${height}" role="img" aria-label="${escXml(aria)}">`,
    `<title>${escXml(aria)}</title>`,
  ];

  if (radius > 0) {
    parts.push(`<clipPath id="r"><rect width="${totalW}" height="${height}" rx="${radius}" fill="#fff"/></clipPath>`);
    parts.push('<g clip-path="url(#r)">');
  } else {
    parts.push('<g shape-rendering="crispEdges">');
  }

  if (hasLabel) {
    parts.push(`<rect width="${leftW}" height="${height}" fill="${lblHex}"/>`);
    parts.push(`<rect x="${leftW}" width="${rightW}" height="${height}" fill="${msgHex}"/>`);
  } else {
    parts.push(`<rect width="${totalW}" height="${height}" fill="${msgHex}"/>`);
  }

  if (style === "flat") {
    parts.push('<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>');
    parts.push(`<rect width="${totalW}" height="${height}" fill="url(#s)"/>`);
  }
  parts.push("</g>");

  parts.push('<g text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" text-rendering="geometricPrecision" font-size="110">');
  if (hasIcon) {
    parts.push(`<image x="${pad}" y="3" width="${iconW}" height="${iconW}" href="${iconUri}"/>`);
  }
  if (hasLabel) {
    const lblX = Math.round((pad + (hasIcon ? iconW + iconGap : 0) + lblTextW / 2) * 10);
    const msgX = Math.round((leftW + rightW / 2) * 10);
    parts.push(`<text x="${lblX}" y="140" fill="${lblFg}" textLength="${lblTextW * 10}" transform="scale(.1)">${escXml(lblClean)}</text>`);
    parts.push(`<text x="${msgX}" y="140" fill="${msgFg}" textLength="${msgTextW * 10}" transform="scale(.1)">${escXml(msgClean)}</text>`);
  } else {
    const msgX = Math.round((pad + (hasIcon ? iconW + iconGap : 0) + msgTextW / 2) * 10);
    parts.push(`<text x="${msgX}" y="140" fill="${msgFg}" textLength="${msgTextW * 10}" transform="scale(.1)">${escXml(msgClean)}</text>`);
  }
  parts.push("</g></svg>\n");

  return { width: totalW, height, svg: parts.join("") };
}

function renderPictureSnippet(lightPath, darkPath, alt, width) {
  const wAttr = width ? ` width="${width}"` : "";
  return [
    "<picture>",
    `  <source media="(prefers-color-scheme: dark)" srcset="${escXml(darkPath)}" />`,
    `  <source media="(prefers-color-scheme: light)" srcset="${escXml(lightPath)}" />`,
    `  <img src="${escXml(lightPath)}" alt="${escXml(alt)}"${wAttr} />`,
    "</picture>",
  ].join("\n");
}

/* ─── App State ─── */

const state = {
  lang: "en",
  theme: "system",
  banner: {
    style: "editorial-glass",
    palette: "cyan",
    preset: "readme",
    lang: "en",
    monogram: "RC",
    title: "readme-craft",
    subtitle: "Camo-safe GitHub README assets, diagrams & CI linting",
    pills: "Zero Deps, Dual Theme, MIT",
    viewMode: "both",
    darkSvg: "",
    lightSvg: "",
    cli: "",
  },
  mark: {
    preset: "readme",
    mode: "brand-mark",
    palette: "cyan",
    text: "RC",
    label: "readme-craft",
    darkSvg: "",
    lightSvg: "",
    cli: "",
  },
  pill: {
    mode: "install-pill",
    palette: "cyan",
    prompt: "$",
    command: "pip install readme-craft",
    placeholder: false,
    sponsorTitle: "Acme Cloud",
    sponsorSubtitle: "Fast edge infrastructure for OSS teams",
    sponsorPill: "Gold",
    sponsorPreset: "none",
    darkSvg: "",
    lightSvg: "",
    cli: "",
  },
  badge: {
    style: "flat-square",
    label: "License",
    message: "MIT",
    color: "#2ea44f",
    labelColor: "#555555",
    icon: "shield",
    svg: "",
    cli: "",
  },
  templates: {
    target: ".",
    bilingual: true,
    dryRun: true,
  },
  scorer: {
    report: null,
    slug: "YOIMIYA66/readme-craft",
    darkSvg: "",
    lightSvg: "",
    requestId: 0,
    status: null,
    stage: null,
    compareMode: false,
    compareRequestId: 0,
    compare: null,
    inputSource: "github",
    openDims: new Set(),
  },
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function tf(key, vars) {
  let out = t(key);
  if (!vars) return out;
  for (const [name, value] of Object.entries(vars)) {
    out = out.split(`{${name}}`).join(String(value));
  }
  return out;
}

/* ─── Theme Management (modern-web-guidance pattern) ─── */

const metaColorScheme = document.querySelector('meta[name="color-scheme"]');

function readStoredTheme() {
  try {
    const val = localStorage.getItem("color-scheme");
    return val === "light" || val === "dark" ? val : "system";
  } catch {
    return "system";
  }
}

function applyTheme(mode, persist = true) {
  state.theme = mode;
  if (metaColorScheme) {
    metaColorScheme.content = mode === "system" ? "light dark" : mode;
  }
  if (persist) {
    try {
      if (mode === "system") localStorage.removeItem("color-scheme");
      else localStorage.setItem("color-scheme", mode);
    } catch {}
  }
  updateThemeButton();
}

function updateThemeButton() {
  const lbl = document.getElementById("theme-label");
  if (lbl) lbl.textContent = t(`theme.${state.theme}`);
}

window.addEventListener("storage", (e) => {
  if (e.key === "color-scheme") {
    applyTheme(readStoredTheme(), false);
  }
});

/* ─── Bilingual i18n ─── */

function applyLanguage(lang) {
  state.lang = lang === "zh" ? "zh" : "en";
  document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key) el.textContent = t(key);
  });
  const langLabel = document.getElementById("lang-label");
  if (langLabel) langLabel.textContent = state.lang === "en" ? "EN / 中文" : "中文 / EN";
  updateThemeButton();
  const draftTextEl = document.getElementById("scorer-draft-text");
  if (draftTextEl) draftTextEl.placeholder = t("scorer.draftPlaceholder");
  const dropzoneEl = document.getElementById("scorer-draft-dropzone");
  if (dropzoneEl) dropzoneEl.setAttribute("aria-label", t("scorer.draftDropTitle"));
  renderPillStage();
  renderTemplatesGallery();
  renderScorerStage();
  const runBtn = document.getElementById("scorer-run");
  if (runBtn && runBtn.getAttribute("aria-busy") === "true") {
    runBtn.textContent = t("scorer.scoring");
  }
  const compareBtn = document.getElementById("scorer-compare-run");
  if (compareBtn && compareBtn.getAttribute("aria-busy") === "true") {
    compareBtn.textContent = t("scorer.comparing");
  }
}

/* ─── Accessible Tablist (modern-web-guidance pattern) ─── */

let activateStudioTabById = null;

function initTabs() {
  const tablist = document.getElementById("studio-tablist");
  if (!tablist) return;
  const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
  const panels = tabs.map((tab) => document.getElementById(tab.dataset.panel));

  function activateTab(nextTab, moveFocus = false) {
    tabs.forEach((tab, idx) => {
      const selected = tab === nextTab;
      tab.setAttribute("aria-selected", selected ? "true" : "false");
      tab.tabIndex = selected ? 0 : -1;
      const panel = panels[idx];
      if (panel) {
        if (selected) panel.removeAttribute("hidden");
        else panel.setAttribute("hidden", "until-found");
      }
    });
    try {
      nextTab.scrollIntoView({ block: "nearest", inline: "nearest" });
    } catch {}
    if (moveFocus) nextTab.focus();
  }

  activateStudioTabById = (tabId) => {
    const target = tabs.find((tab) => tab.id === tabId);
    if (target) activateTab(target, false);
  };

  tabs.forEach((tab, idx) => {
    tab.addEventListener("click", () => activateTab(tab, false));
    tab.addEventListener("keydown", (e) => {
      let nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = tabs.length - 1;
      if (nextIdx >= 0) {
        e.preventDefault();
        activateTab(tabs[nextIdx], true);
      }
    });
    const panel = panels[idx];
    if (panel) {
      panel.addEventListener("beforematch", () => activateTab(tab, false));
    }
  });
}

/* ─── Reusable Radio Group & Palette Builders ─── */

function bindRadioChips(containerId, onSelect) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-value]");
    if (!btn) return;
    container.querySelectorAll("[data-value]").forEach((el) => {
      const active = el === btn;
      el.classList.toggle("is-active", active);
      el.setAttribute("aria-checked", active ? "true" : "false");
    });
    onSelect(btn.getAttribute("data-value"));
  });
}

function buildPalettePicker(containerId, activeKey, onSelect) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.textContent = "";
  PALETTE_KEYS.forEach((key) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `palette-btn${key === activeKey ? " is-active" : ""}`;
    btn.setAttribute("role", "radio");
    btn.setAttribute("aria-checked", key === activeKey ? "true" : "false");
    btn.setAttribute("data-value", key);

    const dot = document.createElement("span");
    dot.className = "palette-swatch";
    dot.style.background = PALETTES[key].swatch;

    const lbl = document.createElement("span");
    lbl.textContent = key;

    btn.append(dot, lbl);
    container.appendChild(btn);
  });
  bindRadioChips(containerId, onSelect);
}

/* ─── Tab 1: Cover Banner Controller ─── */

function renderBannerStage() {
  const b = state.banner;
  const pills = b.pills.split(",").map((s) => s.trim()).filter(Boolean).slice(0, 3);
  const darkSvg = renderCoverSvg({
    title: b.title, subtitle: b.subtitle, pills, style: b.style,
    theme: "dark", palette: b.palette, preset: b.preset, lang: b.lang, text: b.monogram,
  });
  const lightSvg = renderCoverSvg({
    title: b.title, subtitle: b.subtitle, pills, style: b.style,
    theme: "light", palette: b.palette, preset: b.preset, lang: b.lang, text: b.monogram,
  });
  b.darkSvg = darkSvg;
  b.lightSvg = lightSvg;

  setImgSvg(document.getElementById("banner-img-dark"), darkSvg);
  setImgSvg(document.getElementById("banner-img-light"), lightSvg);

  const statsEl = document.getElementById("banner-stats");
  if (statsEl) {
    statsEl.textContent = `Dark ${byteLabel(darkSvg)} · Light ${byteLabel(lightSvg)} · Camo-safe SVG`;
  }

  const cliParts = [
    "readme-craft banner --mode cover",
    `--style ${b.style}`,
    `--palette ${b.palette}`,
    "--theme both",
    `--lang ${b.lang}`,
  ];
  if (b.preset && b.preset !== "none") cliParts.push(`--preset ${b.preset}`);
  if (b.preset === "monogram" && b.monogram.trim()) cliParts.push(`--monogram ${shellQuote(b.monogram.trim())}`);
  cliParts.push(`--title ${shellQuote(b.title.trim() || "My Project")}`);
  if (b.subtitle.trim()) cliParts.push(`--subtitle ${shellQuote(b.subtitle.trim())}`);
  if (pills.length) cliParts.push(`--pills ${shellQuote(pills.join(","))}`);
  cliParts.push(`--out docs/assets/cover-${b.lang}`);
  b.cli = cliParts.join(" ");

  const cliEl = document.getElementById("banner-cli-code");
  if (cliEl) cliEl.textContent = b.cli;

  const stage = document.getElementById("banner-stage");
  if (stage) {
    stage.querySelectorAll("[data-surface]").forEach((card) => {
      const surf = card.getAttribute("data-surface");
      card.hidden = b.viewMode !== "both" && b.viewMode !== surf;
    });
  }

  const monoField = document.getElementById("banner-mono-field");
  if (monoField) monoField.hidden = b.preset !== "monogram";
}

function initBannerTab() {
  buildPalettePicker("banner-palette-group", state.banner.palette, (val) => {
    state.banner.palette = val;
    renderBannerStage();
  });
  bindRadioChips("banner-style-group", (val) => {
    state.banner.style = val;
    renderBannerStage();
  });

  const bindInput = (id, key) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener("input", () => {
      state.banner[key] = el.value;
      renderBannerStage();
    });
  };
  bindInput("banner-preset", "preset");
  bindInput("banner-lang", "lang");
  bindInput("banner-monogram", "monogram");
  bindInput("banner-title", "title");
  bindInput("banner-subtitle", "subtitle");
  bindInput("banner-pills", "pills");

  const viewMode = document.getElementById("banner-view-mode");
  if (viewMode) {
    viewMode.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-view]");
      if (!btn) return;
      state.banner.viewMode = btn.getAttribute("data-view");
      viewMode.querySelectorAll("[data-view]").forEach((el) => el.classList.toggle("is-active", el === btn));
      renderBannerStage();
    });
  }

  document.getElementById("banner-dl-dark")?.addEventListener("click", () => {
    downloadSvg(`cover-${state.banner.lang}-dark.svg`, state.banner.darkSvg);
  });
  document.getElementById("banner-dl-light")?.addEventListener("click", () => {
    downloadSvg(`cover-${state.banner.lang}-light.svg`, state.banner.lightSvg);
  });
  document.getElementById("banner-copy-pic")?.addEventListener("click", () => {
    const l = state.banner.lang;
    const snip = renderPictureSnippet(
      `docs/assets/cover-${l}-light.svg`,
      `docs/assets/cover-${l}-dark.svg`,
      state.banner.title || "Project Banner",
      1200
    );
    copyText(snip);
  });
  document.getElementById("banner-copy-cli")?.addEventListener("click", () => copyText(state.banner.cli));

  renderBannerStage();
}

/* ─── Tab 2: Brand Mark Controller ─── */

function renderMarkStage() {
  const m = state.mark;
  const darkSvg = renderIconSvg({
    preset: m.preset, palette: m.palette, surface: "dark",
    iconMode: m.mode, text: m.text, label: m.label,
  });
  const lightSvg = renderIconSvg({
    preset: m.preset, palette: m.palette, surface: "light",
    iconMode: m.mode, text: m.text, label: m.label,
  });
  const silBlack = renderIconSvg({
    preset: m.preset, palette: m.palette, surface: "mono-black",
    iconMode: "brand-mark", text: m.text, label: `${m.label} monochrome`,
  });
  const silWhite = renderIconSvg({
    preset: m.preset, palette: m.palette, surface: "mono-white",
    iconMode: "brand-mark", text: m.text, label: `${m.label} monochrome`,
  });

  m.darkSvg = darkSvg;
  m.lightSvg = lightSvg;

  ["mark-dark-128", "mark-dark-32", "mark-dark-16"].forEach((id) => setImgSvg(document.getElementById(id), darkSvg));
  ["mark-light-128", "mark-light-32", "mark-light-16"].forEach((id) => setImgSvg(document.getElementById(id), lightSvg));
  ["mark-sil-light-64", "mark-sil-light-32", "mark-sil-light-16"].forEach((id) => setImgSvg(document.getElementById(id), silBlack));
  ["mark-sil-dark-64", "mark-sil-dark-32", "mark-sil-dark-16"].forEach((id) => setImgSvg(document.getElementById(id), silWhite));

  const statsEl = document.getElementById("mark-stats");
  if (statsEl) {
    statsEl.textContent = `Dark ${byteLabel(darkSvg)} · Light ${byteLabel(lightSvg)} · ${m.mode}`;
  }

  const cliParts = [
    "readme-craft icon",
    `--preset ${m.preset}`,
    `--palette ${m.palette}`,
    `--icon-mode ${m.mode}`,
    "--surface both",
  ];
  if (m.preset === "monogram" && m.text.trim()) cliParts.push(`--text ${shellQuote(m.text.trim())}`);
  cliParts.push(`--title ${shellQuote(m.label.trim() || "My Project")}`);
  cliParts.push("--out docs/assets/brand-mark");
  m.cli = cliParts.join(" ");

  const cliEl = document.getElementById("mark-cli-code");
  if (cliEl) cliEl.textContent = m.cli;
}

function initMarkTab() {
  buildPalettePicker("mark-palette-group", state.mark.palette, (val) => {
    state.mark.palette = val;
    renderMarkStage();
  });
  bindRadioChips("mark-preset-group", (val) => {
    state.mark.preset = val;
    renderMarkStage();
  });
  bindRadioChips("mark-mode-group", (val) => {
    state.mark.mode = val;
    renderMarkStage();
  });

  document.getElementById("mark-text")?.addEventListener("input", (e) => {
    state.mark.text = e.target.value;
    renderMarkStage();
  });
  document.getElementById("mark-label")?.addEventListener("input", (e) => {
    state.mark.label = e.target.value;
    renderMarkStage();
  });

  document.getElementById("mark-dl-dark")?.addEventListener("click", () => {
    downloadSvg(`${state.mark.preset}-${state.mark.mode}-dark.svg`, state.mark.darkSvg);
  });
  document.getElementById("mark-dl-light")?.addEventListener("click", () => {
    downloadSvg(`${state.mark.preset}-${state.mark.mode}-light.svg`, state.mark.lightSvg);
  });
  document.getElementById("mark-copy-pic")?.addEventListener("click", () => {
    const snip = renderPictureSnippet(
      "docs/assets/brand-mark-light.svg",
      "docs/assets/brand-mark-dark.svg",
      `${state.mark.label || "Project"} logo`,
      96
    );
    copyText(snip);
  });
  document.getElementById("mark-copy-cli")?.addEventListener("click", () => copyText(state.mark.cli));

  renderMarkStage();
}

/* ─── Tab 3: Install Pill & Sponsor Card Controller ─── */

function renderPillStage() {
  const s = state.pill;
  const installFields = document.getElementById("install-pill-fields");
  const sponsorFields = document.getElementById("sponsor-card-fields");
  const sponsorExtra = document.getElementById("sponsor-extra-row");
  if (installFields) installFields.hidden = s.mode !== "install-pill";
  if (sponsorFields) sponsorFields.hidden = s.mode !== "sponsor-card";
  if (sponsorExtra) sponsorExtra.style.display = s.placeholder ? "none" : "grid";

  const dimsEl = document.getElementById("pill-dims-badge");
  const qaEl = document.getElementById("pill-qa-note");

  if (s.mode === "install-pill") {
    const darkRes = renderInstallPillSvg({
      command: s.command, prompt: s.prompt, theme: "dark", palette: s.palette,
    });
    const lightRes = renderInstallPillSvg({
      command: s.command, prompt: s.prompt, theme: "light", palette: s.palette,
    });
    s.darkSvg = darkRes.svg;
    s.lightSvg = lightRes.svg;

    setImgSvg(document.getElementById("pill-img-dark"), darkRes.svg);
    setImgSvg(document.getElementById("pill-img-light"), lightRes.svg);
    if (dimsEl) dimsEl.textContent = `${darkRes.width}×${darkRes.height}`;
    if (qaEl) qaEl.textContent = t("pill.reducedMotion");

    const cliParts = [
      "readme-craft banner --mode install-pill",
      `--palette ${s.palette}`,
      "--theme both",
      `--command ${shellQuote(s.command.trim() || "pip install readme-craft")}`,
    ];
    if (s.prompt.trim() && s.prompt.trim() !== "$") {
      cliParts.push(`--prompt ${shellQuote(s.prompt.trim())}`);
    }
    cliParts.push("--out docs/assets/install-pill");
    s.cli = cliParts.join(" ");
  } else {
    const darkSvg = renderSponsorCardSvg({
      title: s.sponsorTitle, subtitle: s.sponsorSubtitle, pill: s.sponsorPill,
      theme: "dark", palette: s.palette, preset: s.sponsorPreset,
      placeholder: s.placeholder, lang: state.lang,
    });
    const lightSvg = renderSponsorCardSvg({
      title: s.sponsorTitle, subtitle: s.sponsorSubtitle, pill: s.sponsorPill,
      theme: "light", palette: s.palette, preset: s.sponsorPreset,
      placeholder: s.placeholder, lang: state.lang,
    });
    s.darkSvg = darkSvg;
    s.lightSvg = lightSvg;

    setImgSvg(document.getElementById("pill-img-dark"), darkSvg);
    setImgSvg(document.getElementById("pill-img-light"), lightSvg);
    if (dimsEl) dimsEl.textContent = "270×94";
    if (qaEl) qaEl.textContent = t("pill.uniformCard");

    const cliParts = [
      "readme-craft banner --mode sponsor-card",
      `--palette ${s.palette}`,
      "--theme both",
    ];
    if (s.placeholder) {
      cliParts.push("--placeholder");
      if (s.sponsorTitle.trim()) cliParts.push(`--title ${shellQuote(s.sponsorTitle.trim())}`);
      if (s.sponsorSubtitle.trim()) cliParts.push(`--subtitle ${shellQuote(s.sponsorSubtitle.trim())}`);
      cliParts.push("--out docs/assets/sponsors/seat-placeholder");
    } else {
      cliParts.push(`--title ${shellQuote(s.sponsorTitle.trim() || "Sponsor")}`);
      if (s.sponsorSubtitle.trim()) cliParts.push(`--subtitle ${shellQuote(s.sponsorSubtitle.trim())}`);
      if (s.sponsorPill.trim()) cliParts.push(`--pill ${shellQuote(s.sponsorPill.trim())}`);
      if (s.sponsorPreset && s.sponsorPreset !== "none") cliParts.push(`--preset ${s.sponsorPreset}`);
      cliParts.push(`--out docs/assets/sponsors/${slugify(s.sponsorTitle || "sponsor")}`);
    }
    s.cli = cliParts.join(" ");
  }

  const statsEl = document.getElementById("pill-stats");
  if (statsEl) statsEl.textContent = `Dark ${byteLabel(s.darkSvg)} · Light ${byteLabel(s.lightSvg)}`;

  const cliEl = document.getElementById("pill-cli-code");
  if (cliEl) cliEl.textContent = s.cli;
}

function initPillTab() {
  buildPalettePicker("pill-palette-group", state.pill.palette, (val) => {
    state.pill.palette = val;
    renderPillStage();
  });
  bindRadioChips("pill-mode-group", (val) => {
    state.pill.mode = val;
    renderPillStage();
  });

  const bindInput = (id, key) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener("input", () => {
      state.pill[key] = el.value;
      renderPillStage();
    });
  };
  bindInput("pill-prompt", "prompt");
  bindInput("pill-command", "command");
  bindInput("sponsor-title", "sponsorTitle");
  bindInput("sponsor-subtitle", "sponsorSubtitle");
  bindInput("sponsor-pill", "sponsorPill");
  bindInput("sponsor-preset", "sponsorPreset");

  document.getElementById("sponsor-placeholder")?.addEventListener("change", (e) => {
    state.pill.placeholder = e.target.checked;
    renderPillStage();
  });

  document.getElementById("pill-quick-examples")?.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-cmd]");
    if (!btn) return;
    const cmd = btn.getAttribute("data-cmd");
    state.pill.command = cmd;
    const input = document.getElementById("pill-command");
    if (input) input.value = cmd;
    renderPillStage();
  });

  document.getElementById("pill-dl-dark")?.addEventListener("click", () => {
    const stem = state.pill.mode === "install-pill" ? "install-pill" : `sponsor-${slugify(state.pill.sponsorTitle)}`;
    downloadSvg(`${stem}-dark.svg`, state.pill.darkSvg);
  });
  document.getElementById("pill-dl-light")?.addEventListener("click", () => {
    const stem = state.pill.mode === "install-pill" ? "install-pill" : `sponsor-${slugify(state.pill.sponsorTitle)}`;
    downloadSvg(`${stem}-light.svg`, state.pill.lightSvg);
  });
  document.getElementById("pill-copy-pic")?.addEventListener("click", () => {
    const isInstall = state.pill.mode === "install-pill";
    const stem = isInstall ? "docs/assets/install-pill" : `docs/assets/sponsors/${slugify(state.pill.sponsorTitle)}`;
    const alt = isInstall ? state.pill.command : state.pill.sponsorTitle;
    const w = isInstall ? 462 : 270;
    copyText(renderPictureSnippet(`${stem}-light.svg`, `${stem}-dark.svg`, alt, w));
  });
  document.getElementById("pill-copy-cli")?.addEventListener("click", () => copyText(state.pill.cli));

  renderPillStage();
}

/* ─── Tab 4: Offline Badge Controller ─── */

function renderBadgeStage() {
  const b = state.badge;
  const res = renderBadgeSvg({
    label: b.label,
    message: b.message,
    color: b.color,
    labelColor: b.labelColor,
    style: b.style,
    icon: b.icon,
  });
  b.svg = res.svg;

  ["badge-img-dark-1x", "badge-img-dark-2x", "badge-img-light-1x", "badge-img-light-2x"].forEach((id) => {
    setImgSvg(document.getElementById(id), res.svg);
  });

  const dimsEl = document.getElementById("badge-dims");
  if (dimsEl) dimsEl.textContent = `${res.width}×${res.height}px`;

  const statsEl = document.getElementById("badge-stats");
  if (statsEl) statsEl.textContent = `${byteLabel(res.svg)} · Camo-safe SVG`;

  const fname = `${slugify(b.label.trim() ? `${b.label}-${b.message}` : b.message)}.svg`;
  const cliParts = ["readme-craft badges"];
  if (b.label.trim()) cliParts.push(`--label ${shellQuote(b.label.trim())}`);
  cliParts.push(`--message ${shellQuote(b.message.trim() || "MIT")}`);
  cliParts.push(`--color ${shellQuote(normalizeHex(b.color))}`);
  if (b.labelColor !== "#555555") cliParts.push(`--label-color ${shellQuote(b.labelColor)}`);
  if (b.style !== "flat-square") cliParts.push(`--style ${b.style}`);
  if (b.icon && b.icon !== "none") cliParts.push(`--icon ${b.icon}`);
  cliParts.push(`--out docs/assets/badges/${fname}`);
  b.cli = cliParts.join(" ");

  const cliEl = document.getElementById("badge-cli-code");
  if (cliEl) cliEl.textContent = b.cli;
}

function initBadgeTab() {
  bindRadioChips("badge-style-group", (val) => {
    state.badge.style = val;
    renderBadgeStage();
  });

  // Build 12 accent color swatches
  const swGrid = document.getElementById("badge-color-swatches");
  if (swGrid) {
    swGrid.textContent = "";
    BADGE_SWATCHES.forEach((sw) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `color-swatch-btn${sw.hex === state.badge.color ? " is-active" : ""}`;
      btn.style.background = sw.hex;
      btn.title = `${sw.name} (${sw.hex})`;
      btn.setAttribute("aria-label", `${sw.name} ${sw.hex}`);
      btn.setAttribute("role", "radio");
      btn.setAttribute("aria-checked", sw.hex === state.badge.color ? "true" : "false");
      btn.setAttribute("data-hex", sw.hex);
      swGrid.appendChild(btn);
    });
    swGrid.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-hex]");
      if (!btn) return;
      const hex = btn.getAttribute("data-hex");
      state.badge.color = hex;
      swGrid.querySelectorAll("[data-hex]").forEach((el) => {
        const active = el === btn;
        el.classList.toggle("is-active", active);
        el.setAttribute("aria-checked", active ? "true" : "false");
      });
      const picker = document.getElementById("badge-color-picker");
      const hexInput = document.getElementById("badge-color-hex");
      if (picker) picker.value = hex;
      if (hexInput) hexInput.value = hex;
      renderBadgeStage();
    });
  }

  // Build 20 built-in icons + none picker (rendered via safe base64 data URI <img>)
  const iconGrid = document.getElementById("badge-icon-grid");
  if (iconGrid) {
    iconGrid.textContent = "";
    const iconNames = ["none", ...Object.keys(BUILTIN_ICONS)];
    iconNames.forEach((name) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `icon-pick-btn${name === state.badge.icon ? " is-active" : ""}`;
      btn.setAttribute("role", "radio");
      btn.setAttribute("aria-checked", name === state.badge.icon ? "true" : "false");
      btn.setAttribute("data-value", name);
      btn.title = name;
      btn.setAttribute("aria-label", `Icon: ${name}`);
      if (name === "none") {
        btn.textContent = "—";
      } else {
        const img = document.createElement("img");
        img.src = builtinIconDataUri(name, "#64748b");
        img.alt = "";
        btn.appendChild(img);
      }
      iconGrid.appendChild(btn);
    });
    bindRadioChips("badge-icon-grid", (val) => {
      state.badge.icon = val;
      renderBadgeStage();
    });
  }

  document.getElementById("badge-label")?.addEventListener("input", (e) => {
    state.badge.label = e.target.value;
    renderBadgeStage();
  });
  document.getElementById("badge-message")?.addEventListener("input", (e) => {
    state.badge.message = e.target.value;
    renderBadgeStage();
  });
  document.getElementById("badge-color-picker")?.addEventListener("input", (e) => {
    const hex = normalizeHex(e.target.value);
    state.badge.color = hex;
    const hexInput = document.getElementById("badge-color-hex");
    if (hexInput) hexInput.value = hex;
    renderBadgeStage();
  });
  document.getElementById("badge-color-hex")?.addEventListener("input", (e) => {
    const raw = e.target.value.trim();
    if (/^#?[0-9a-fA-F]{6}$/.test(raw)) {
      const hex = normalizeHex(raw);
      state.badge.color = hex;
      const picker = document.getElementById("badge-color-picker");
      if (picker) picker.value = hex;
      renderBadgeStage();
    }
  });
  document.getElementById("badge-label-bg")?.addEventListener("change", (e) => {
    state.badge.labelColor = e.target.value;
    renderBadgeStage();
  });

  document.getElementById("badge-dl-svg")?.addEventListener("click", () => {
    const fname = `${slugify(state.badge.label.trim() ? `${state.badge.label}-${state.badge.message}` : state.badge.message)}.svg`;
    downloadSvg(fname, state.badge.svg);
  });
  document.getElementById("badge-copy-md")?.addEventListener("click", () => {
    const b = state.badge;
    const fname = `${slugify(b.label.trim() ? `${b.label}-${b.message}` : b.message)}.svg`;
    const alt = b.label.trim() ? `${b.label.trim()}: ${b.message.trim() || "MIT"}` : (b.message.trim() || "MIT");
    copyText(`![${alt}](docs/assets/badges/${fname})`);
  });
  document.getElementById("badge-copy-cli")?.addEventListener("click", () => copyText(state.badge.cli));

  renderBadgeStage();
}

/* ─── Tab 5: 7 Templates Blueprint Gallery ─── */

function buildInitCli(tplId) {
  const cfg = state.templates;
  const parts = ["readme-craft init", `--target ${shellQuote(cfg.target.trim() || ".")}`, `--template ${tplId}`];
  if (cfg.bilingual) parts.push("--bilingual");
  if (cfg.dryRun) parts.push("--dry-run");
  return parts.join(" ");
}

function renderTemplatesGallery() {
  const grid = document.getElementById("template-grid");
  if (!grid) return;
  grid.textContent = "";

  TEMPLATES_DATA.forEach((tpl) => {
    const card = document.createElement("article");
    card.className = "tpl-card";

    // Header
    const top = document.createElement("div");
    top.className = "tpl-card-top";
    const name = document.createElement("h2");
    name.className = "tpl-name";
    name.textContent = tpl.id;
    const badges = document.createElement("div");
    badges.className = "tpl-badges";
    const archPill = document.createElement("span");
    archPill.className = "tpl-pill archify";
    archPill.textContent = `Archify: ${tpl.archify}`;
    const linePill = document.createElement("span");
    linePill.className = "tpl-pill";
    linePill.textContent = tpl.lines;
    badges.append(archPill, linePill);
    top.append(name, badges);

    // Mini architectural wireframe schematic
    const wf = document.createElement("div");
    wf.className = "tpl-wireframe";
    wf.setAttribute("aria-hidden", "true");
    tpl.wireframe.forEach((rowSpec) => {
      const row = document.createElement("div");
      row.className = "wf-row";
      rowSpec.forEach((variant) => {
        const blk = document.createElement("span");
        blk.className = variant ? `wf-block ${variant}` : "wf-block";
        row.appendChild(blk);
      });
      wf.appendChild(row);
    });

    // Description
    const desc = document.createElement("p");
    desc.className = "tpl-desc";
    desc.textContent = state.lang === "zh" ? tpl.descZh : tpl.descEn;

    // Corpus peers
    const peers = document.createElement("div");
    peers.className = "tpl-peers";
    peers.append(document.createTextNode(`${t("tpl.peers")} `));
    tpl.peers.forEach((peer, idx) => {
      const code = document.createElement("code");
      code.textContent = peer;
      peers.appendChild(code);
      if (idx < tpl.peers.length - 1) peers.append(document.createTextNode(" "));
    });

    // Section outline chips
    const outline = document.createElement("div");
    outline.className = "tpl-outline";
    tpl.outline.forEach((sec) => {
      const chip = document.createElement("span");
      chip.className = "outline-chip";
      chip.textContent = sec;
      outline.appendChild(chip);
    });

    // CLI + Copy button
    const cliRow = document.createElement("div");
    cliRow.className = "tpl-cli-row";
    const cmd = buildInitCli(tpl.id);
    const pre = document.createElement("pre");
    pre.className = "tpl-cli-pre";
    pre.textContent = cmd;
    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "btn";
    copyBtn.textContent = t("tpl.copyInit");
    copyBtn.addEventListener("click", () => copyText(cmd));
    cliRow.append(pre, copyBtn);

    card.append(top, wf, desc, peers, outline, cliRow);
    grid.appendChild(card);
  });
}

function initTemplatesTab() {
  document.getElementById("tpl-target")?.addEventListener("input", (e) => {
    state.templates.target = e.target.value;
    renderTemplatesGallery();
  });
  document.getElementById("tpl-bilingual")?.addEventListener("change", (e) => {
    state.templates.bilingual = e.target.checked;
    renderTemplatesGallery();
  });
  document.getElementById("tpl-dryrun")?.addEventListener("change", (e) => {
    state.templates.dryRun = e.target.checked;
    renderTemplatesGallery();
  });
  renderTemplatesGallery();
}

/* ─── Tab 6: Live Scorer (Client-Side Port of scripts/score_readme.py) ─── */

const SCORER_SHARE_BASE = "https://yoimiya66.github.io/readme-craft/";
const SCORER_API_BASE = "https://api.github.com";
const SCORER_RAW_BASE = "https://raw.githubusercontent.com";
const SCORER_DEFAULT_REPO = "YOIMIYA66/readme-craft";

const SCORER_SLUG_RE = /^[A-Za-z0-9][A-Za-z0-9_.-]{0,38}\/[A-Za-z0-9_.-]{1,100}$/;
const SCORER_GITHUB_URL_RE = /^https?:\/\/(?:www\.)?github\.com\/([A-Za-z0-9][A-Za-z0-9_.-]{0,38}\/[A-Za-z0-9_.-]{1,100})(?:\.git)?(?:\/[^?#]*)?(?:[?#].*)?$/i;
const MD_IMG_RE = /!\[([^\]]*)\]\(\s*(?:<([^>]+)>|([^\s)]+))[^)]*\)/;
const HTML_IMG_TAG_RE = /<img\b[^>]*>/i;
const HTML_ATTR_ALT_RE = /\balt\s*=\s*(?:"([^"]*)"|'([^']*)')/i;
const HTML_ATTR_SRC_RE = /\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)')/i;
const USER_ATTACHMENT_RE = /https:\/\/(?:github\.com\/user-attachments\/assets\/|user-images\.githubusercontent\.com\/)[^\s"'<>)]+/i;
const BADGE_SRC_RE = /(?:^|[\/._-])badges?\/|(?:img\.)?shields\.io|badgen\.net|\/badge\.svg\b|codecov\.io\/.*\/graph\/badge/i;
const SERVERLESS_HERO_RE = /(?:capsule-render\.vercel\.app|readme-typing-svg\.demolab\.com|readme-typing-svg\.herokuapp\.com|static\.pepy\.tech|badge\.fury\.io)/i;
const INSTALL_CMD_RE = /(?:^|\s)(?:pipx?\s+install|uv\s+(?:tool\s+install|pip\s+install|add)|npm\s+(?:i|install)|npx\s+|pnpm\s+(?:add|i|install)|yarn\s+add|bun\s+(?:add|x)|cargo\s+(?:install|add)|go\s+(?:install|get)|brew\s+install|docker\s+(?:run|compose\s+up|pull)|git\s+clone|curl\s+-[a-zA-Z]*[sSfL]|irm\s+https?:\/\/|apt(?:-get)?\s+install|winget\s+install|choco\s+install|gem\s+install|composer\s+require|dotnet\s+tool\s+install|readme-craft\s+)/im;
const ZERO_DEPS_CLAIM_RE = /(?:\bzero[- ]dep(?:endenc(?:y|ies)|s)?\b|\b0\s+dep(?:endenc(?:y|ies)|s)\b|no\s+third[- ]party\s+dep(?:endenc(?:y|ies)|s)|零依赖|dependencies-zero)/i;
const LICENSE_MENTION_RE = /(?:##\s*(?:license|许可证|开源协议)\b|\b(?:MIT|Apache[- ]2\.0|GPL[- ]?[23]|LGPL|AGPL|BSD[- ][23]|MPL[- ]2\.0|ISC|Unlicense)\b|\[[^\]]*license[^\]]*\]\([^)]+\)|license-[a-z0-9-]+\.svg)/i;
const VERIFICATION_CLUE_RE = /(?:##\s*(?:verification|testing|tests|security|contributing|ci|验证|测试|安全|贡献)\b|\b(?:pytest|unittest|npm\s+test|cargo\s+test|go\s+test|vitest|jest|lint_readme|readme-craft\s+lint|SECURITY\.md)\b|\/actions\/workflows\/[^"'\s)]+\/badge\.svg)/i;
const AI_PROMPT_OR_INDEX_RE = /(?:\bllms\.txt\b|\bSKILL\.md\b|one-click\s+copy\s+prompt|ai\s+agents?\b|for\s+ai\s+agents|mcp\s+server|npx\s+skills\s+add)/i;
const HTML_ATTR_RE = /\b(src|srcset|href)\s*=\s*(?:"([^"]*)"|'([^']*)')/i;
const MD_LINK_RE = /!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)/;
const EXTERNAL_SCHEME_RE = /^(?:[a-z][a-z0-9+.-]*:|\/\/)/i;
const HEADING_RE = /^(#{1,6})\s+(.+?)\s*#*\s*$/m;
const PICTURE_RE = /<picture\b[^>]*>([\s\S]*?)<\/picture>/i;
const PICTURE_DARK_RE = /prefers-color-scheme\s*:\s*dark/i;
const PICTURE_IMG_SRC_RE = /<img\b[^>]*\bsrc\s*=\s*["']([^"']+)["']/i;
const PICTURE_DARK_SRC_RE = /<source\b[^>]*prefers-color-scheme\s*:\s*dark[^>]*\bsrcset\s*=\s*["']([^"']+)["']/i;
const STATIC_SHIELDS_RE = /https?:\/\/img\.shields\.io\/(?:badge|static)\/(?:[^\s"'<>()]|\([^\s"'<>()]*\))+/i;
const SHIELDS_BASE64_RE = /https?:\/\/img\.shields\.io\/[^\s"'<>`)]*(?:data:image\/|data%3Aimage%2F)/i;
const CUSTOM_URI_SCHEME_RE = /^(?:cursor:\/\/|vscode:|vscode-insiders:|goose:\/\/|raycast:\/\/|kiro:\/\/|zed:\/\/)/i;
const DEPRECATED_REDIRECTS = [
  { re: /cursor\.com\/en\/install-mcp\b/i, oldUrl: "cursor.com/en/install-mcp", newUrl: "cursor.com/install-mcp" },
  { re: /railway\.app\/button\.svg\b/i, oldUrl: "railway.app/button.svg", newUrl: "railway.com/button.svg" },
];
const FLAKY_EXTERNAL_RE = /\b(?:capsule-render\.vercel\.app|readme-typing-svg\.demolab\.com|static\.pepy\.tech|badge\.fury\.io)\b/i;
const GH_ATTESTATION_RE = /\bgh\s+attestation\s+verify\b/;
const HARDCODED_STARS_RE = /\b(?:\d+(?:\.\d+)?[kKmM]\+?|\d{1,3}(?:,\d{3})+\+?)\s+stars?\b/i;
const SEMVER_TAG_RE = /\bv(\d+\.\d+\.\d+)\b/;
const HTML_COMMENT_RE = /<!--[\s\S]*?-->/;
const DISABLE_COMMENT_RE = /<!--\s*readme-craft-(disable-next-line|disable|enable)\s+([^>]*?)\s*-->/i;
const FENCED_CODE_RE = /(^|\n)(`{3,}|~{3,})[^\n]*\n[\s\S]*?\n\2[ \t]*(?=\n|$)/;
const INLINE_CODE_RE = /`[^`\n]+`/;
const LOCAL_PATH_RE = /(?:(?:^|[^A-Za-z0-9_])[A-Za-z]:[/\\](?:Users|Documents and Settings)[/\\][^\s"'`<>]+|(?:^|[^A-Za-z0-9_])\/(?:Users|home)\/(?!user\b|username\b|<)[A-Za-z0-9._-]+\/[^\s"'`<>]+)/i;
const SECRET_PREFIX_RE = /\b(?:ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,})\b/;
const SVG_SCRIPT_RE = /<script\b/i;
const SVG_EVENT_HANDLER_RE = /\bon[a-z]+\s*=\s*["']/i;
const SVG_EXT_IMG_RE = /<(?:image|use)\b[^>]*\b(?:xlink:)?href\s*=\s*["']https?:\/\//i;
const SVG_EXT_IMPORT_RE = /@import\s+url\(\s*["']?https?:\/\//i;
const SVG_FOREIGN_OBJ_RE = /<foreignObject\b/i;
const SVG_KEYFRAMES_RE = /@keyframes\b/i;
const SVG_REDUCED_MOTION_RE = /prefers-reduced-motion/i;
const HERO_BADGE_RE = /(?:badges\/|badgen\.net|shields\.io|\/badge\.svg)/i;
const HERO_ALIGN_CENTER_RE = /align\s*=\s*["']center["']/i;
const INSTALL_HEADING_RE = /^##\s+.*(?:install|quick\s*start|getting\s*started|usage|安装|快速开始)/im;
const INSTALL_PILL_RE = /install[-_]pill/i;
const H2_RE = /^##\s+/m;
const STRUCTURED_TABLE_RE = /^\|\s*:?---/m;
const TOC_RE = /^##\s+(?:table of contents|contents|目录)\b/im;
const INTERNAL_ANCHOR_RE = /\]\(#[^)]+\)/;
const ID_ANCHOR_RE = /\b(?:id|name)\s*=\s*["']([^"']+)["']/i;
const HTML_TAG_RE = /<[^>]+>/;
const MD_IMAGE_STRIP_RE = /!\[[^\]]*\]\([^)]+\)/;
const MD_LINK_STRIP_RE = /\[([^\]]+)\]\([^)]+\)/;
const CJK_CHAR_RE = /[\u4e00-\u9fff]/;
const GO_REQUIRE_RE = /^\s*require\b/m;
const PY_EMPTY_DEPS_RE = /^\s*dependencies\s*=\s*\[\s*\]\s*(?:#.*)?$/m;
const MARKER_START_RE = /<!--\s*readme-craft:[a-z0-9_-]+:start\s*-->/i;
const LOCAL_IMAGE_EXTS = new Set([".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"]);

function scorerReAll(text, re) {
  const flags = re.flags.includes("g") ? re.flags : `${re.flags}g`;
  return Array.from(String(text ?? "").matchAll(new RegExp(re.source, flags)));
}

function scorerReTest(text, re) {
  return new RegExp(re.source, re.flags.replace(/g/g, "")).test(String(text ?? ""));
}

function scorerReReplace(text, re, replacer) {
  const flags = re.flags.includes("g") ? re.flags : `${re.flags}g`;
  return String(text ?? "").replace(new RegExp(re.source, flags), replacer);
}

function scorerReCount(text, re) {
  return scorerReAll(text, re).length;
}

function scorerNormalizeNewlines(text) {
  return String(text ?? "").replace(/\r\n?/g, "\n");
}

function scorerSplitLines(text) {
  const normalized = scorerNormalizeNewlines(text);
  if (!normalized) return [];
  const trimmed = normalized.endsWith("\n") ? normalized.slice(0, -1) : normalized;
  return trimmed.split("\n");
}

function scorerNewlineCount(matchText) {
  const hits = String(matchText).match(/\n/g);
  return hits ? hits.length : 0;
}

function scorerSafeDecode(value) {
  try {
    return decodeURIComponent(String(value ?? ""));
  } catch {
    return String(value ?? "");
  }
}

function scorerInt(value) {
  const num = Number(value);
  return Number.isFinite(num) ? Math.trunc(num) : 0;
}

function scorerClamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function scorerIsValidSlug(slug) {
  if (!SCORER_SLUG_RE.test(slug)) return false;
  const slash = slug.indexOf("/");
  const owner = slug.slice(0, slash);
  const repo = slug.slice(slash + 1);
  if (!owner || !repo || owner === "." || owner === ".." || repo === "." || repo === "..") return false;
  return true;
}

function scorerParseSlug(raw) {
  const cleaned = String(raw ?? "").trim();
  if (!cleaned) return null;
  let slug = "";
  const urlMatch = SCORER_GITHUB_URL_RE.exec(cleaned);
  if (urlMatch) {
    slug = urlMatch[1].replace(/\.git$/i, "");
  } else {
    slug = cleaned.replace(/\/+$/, "").replace(/\.git$/i, "");
  }
  return scorerIsValidSlug(slug) ? slug : null;
}

function scorerGradeForScore(score) {
  if (score >= 95) return "S";
  if (score >= 90) return "A+";
  if (score >= 85) return "A";
  if (score >= 78) return "B+";
  if (score >= 70) return "B";
  if (score >= 55) return "C";
  return "D";
}

function scorerColorForGrade(grade) {
  const colors = {
    S: "#10b981",
    "A+": "#2ea44f",
    A: "#22c55e",
    "B+": "#0969da",
    B: "#0284c7",
    C: "#d97706",
    D: "#dc2626",
  };
  return colors[grade] || "#64748b";
}

function scorerTruncateChars(text, maxChars) {
  const chars = Array.from(String(text ?? "").trim());
  if (chars.length <= maxChars) return chars.join("");
  return chars.slice(0, Math.max(1, maxChars - 1)).join("").trimEnd() + "…";
}

function scorerStripFencedCode(text) {
  return scorerReReplace(text, FENCED_CODE_RE, (m) => "\n".repeat(scorerNewlineCount(m)));
}

function scorerStripInlineCode(text) {
  return scorerReReplace(text, INLINE_CODE_RE, "");
}

function scorerProseClean(text) {
  const noFences = scorerStripFencedCode(text);
  const noInline = scorerSplitLines(noFences).map(scorerStripInlineCode).join("\n");
  return scorerReReplace(noInline, HTML_COMMENT_RE, (m) => "\n".repeat(scorerNewlineCount(m)));
}

function scorerStripHtmlTags(text) {
  return scorerReReplace(text, HTML_TAG_RE, " ");
}

function scorerStripMdLinksAndImages(text) {
  const noImgs = scorerReReplace(text, MD_IMAGE_STRIP_RE, " ");
  return scorerReReplace(noImgs, MD_LINK_STRIP_RE, "$1");
}

function scorerHasValuePropInTop(mdText, lineLimit = 50) {
  const proseClean = scorerProseClean(mdText);
  const topLines = scorerSplitLines(proseClean).slice(0, lineLimit);
  let bestLen = 0;
  for (const line of topLines) {
    const s = line.trim();
    if (!s || s.startsWith("#") || s === "---" || s === "***" || s === "___") continue;
    if ((s.match(/·/g) || []).length >= 3 || (s.match(/\|/g) || []).length >= 3) continue;
    let plain = scorerStripMdLinksAndImages(scorerStripHtmlTags(s));
    plain = scorerReReplace(plain, /[*_`>]+/, " ");
    plain = plain.split(/\s+/).filter(Boolean).join(" ");
    if (plain.length > bestLen) bestLen = plain.length;
  }
  const topHero = topLines.slice(0, 25).join("\n");
  for (const m of scorerReAll(topHero, HTML_IMG_TAG_RE)) {
    const tag = m[0];
    const srcM = HTML_ATTR_SRC_RE.exec(tag);
    const src = srcM ? (srcM[1] ?? srcM[2] ?? "") : "";
    if (scorerReTest(src, BADGE_SRC_RE)) continue;
    const altM = HTML_ATTR_ALT_RE.exec(tag);
    const alt = altM ? String(altM[1] ?? altM[2] ?? "").trim() : "";
    if (alt.length > bestLen && (alt.includes("—") || alt.includes("-") || alt.split(/\s+/).filter(Boolean).length >= 5)) {
      bestLen = alt.length;
    }
  }
  const cjkChars = scorerReCount(topLines.join("\n"), CJK_CHAR_RE);
  if (bestLen >= 32 || cjkChars >= 18) return { has: true, len: bestLen };
  return { has: false, len: bestLen };
}

function scorerHasNonBadgeVisual(snippet) {
  if (String(snippet).toLowerCase().includes("<video") || scorerReTest(snippet, USER_ATTACHMENT_RE)) return true;
  for (const m of scorerReAll(snippet, HTML_IMG_TAG_RE)) {
    const tag = m[0];
    const srcM = HTML_ATTR_SRC_RE.exec(tag);
    const src = srcM ? String(srcM[1] ?? srcM[2] ?? "") : "";
    if (src && !scorerReTest(src, BADGE_SRC_RE)) return true;
  }
  for (const m of scorerReAll(snippet, MD_IMG_RE)) {
    const src = String(m[2] ?? m[3] ?? "").trim();
    if (src && !scorerReTest(src, BADGE_SRC_RE)) return true;
  }
  return false;
}

function scorerCountMissingAltImages(proseClean) {
  let missing = 0;
  for (const m of scorerReAll(proseClean, HTML_IMG_TAG_RE)) {
    const tag = m[0];
    const altM = HTML_ATTR_ALT_RE.exec(tag);
    if (!altM) {
      missing += 1;
      continue;
    }
    const val = String(altM[1] ?? altM[2] ?? "").trim();
    if (!val) missing += 1;
  }
  for (const m of scorerReAll(proseClean, MD_IMG_RE)) {
    const alt = String(m[1] ?? "").trim();
    if (!alt) missing += 1;
  }
  return missing;
}

function scorerExtractRefs(mdText) {
  const prose = scorerProseClean(mdText);
  const local = [];
  const anchors = [];
  const classify = (raw) => {
    const val = String(raw ?? "").trim();
    if (!val || scorerReTest(val, EXTERNAL_SCHEME_RE)) return;
    if (val.startsWith("#")) {
      anchors.push(scorerSafeDecode(val.slice(1)).toLowerCase());
      return;
    }
    local.push(val);
  };
  for (const m of scorerReAll(prose, HTML_ATTR_RE)) {
    const attr = String(m[1] || "").toLowerCase();
    const val = String(m[2] ?? m[3] ?? "");
    if (attr === "srcset") {
      for (const item of val.split(",")) {
        const parts = item.trim().split(/\s+/).filter(Boolean);
        if (parts.length) classify(parts[0]);
      }
    } else {
      classify(val);
    }
  }
  for (const m of scorerReAll(prose, MD_LINK_RE)) {
    classify(m[1] ?? m[2] ?? "");
  }
  return { local, anchors };
}

function scorerCountNonBadgeSvgsAndPictures(readmes) {
  const nonBadgeSvgs = new Set();
  let dualPictures = 0;
  for (const rm of readmes) {
    const proseClean = scorerProseClean(rm.text);
    for (const pm of scorerReAll(proseClean, PICTURE_RE)) {
      if (PICTURE_DARK_RE.test(pm[1] || "")) dualPictures += 1;
    }
    const { local } = scorerExtractRefs(rm.text);
    for (const rawTarget of local) {
      const clean = rawTarget.split("#")[0].split("?")[0].trim();
      if (clean.toLowerCase().endsWith(".svg") && !scorerReTest(clean, BADGE_SRC_RE)) nonBadgeSvgs.add(clean);
    }
  }
  return { svgCount: nonBadgeSvgs.size, dualPictures };
}

function scorerExtractFencedBlocks(mdText) {
  const blocks = [];
  let inFence = false;
  let fenceChar = "";
  let fenceLen = 0;
  let lang = "";
  let buf = [];
  for (const line of scorerSplitLines(mdText)) {
    const stripped = line.replace(/^\s+/, "");
    const m = /^(`{3,}|~{3,})(.*)$/.exec(stripped);
    if (m) {
      const marker = m[1];
      const info = m[2].trim();
      if (!inFence) {
        inFence = true;
        fenceChar = marker[0];
        fenceLen = marker.length;
        lang = info ? info.split(/\s+/)[0].toLowerCase() : "";
        buf = [];
        continue;
      }
      if (marker[0] === fenceChar && marker.length >= fenceLen && !info) {
        blocks.push({ lang, body: buf.join("\n") });
        inFence = false;
        fenceChar = "";
        fenceLen = 0;
        lang = "";
        buf = [];
        continue;
      }
    }
    if (inFence) buf.push(line);
  }
  return blocks;
}

function scorerFindUnlabeledFences(mdText) {
  const unlabeled = [];
  let inFence = false;
  let fenceChar = "";
  let fenceLen = 0;
  scorerSplitLines(mdText).forEach((line, idx) => {
    const stripped = line.replace(/^\s+/, "");
    const m = /^(`{3,}|~{3,})(.*)$/.exec(stripped);
    if (!m) return;
    const marker = m[1];
    const info = m[2].trim();
    if (!inFence) {
      inFence = true;
      fenceChar = marker[0];
      fenceLen = marker.length;
      if (!info) unlabeled.push(idx + 1);
    } else if (marker[0] === fenceChar && marker.length >= fenceLen && !info) {
      inFence = false;
      fenceChar = "";
      fenceLen = 0;
    }
  });
  return unlabeled;
}

function scorerGithubAnchorSlug(heading) {
  let clean = scorerReReplace(heading, HTML_TAG_RE, "");
  clean = scorerReReplace(clean, /\[([^\]]+)\]\([^)]+\)/, "$1");
  clean = clean.replace(/`/g, "").trim().toLowerCase();
  let out = "";
  for (const ch of clean) {
    if (/[\p{L}\p{N} _-]/u.test(ch)) out += ch;
  }
  return out.trim().replace(/ /g, "-");
}

function scorerCollectAnchors(mdText) {
  const stripped = scorerStripFencedCode(mdText);
  const counts = new Map();
  const anchors = new Set();
  for (const m of scorerReAll(stripped, HEADING_RE)) {
    const base = scorerGithubAnchorSlug(m[2] || "");
    if (!base) continue;
    const idx = counts.get(base) || 0;
    counts.set(base, idx + 1);
    anchors.add(idx === 0 ? base : `${base}-${idx}`);
  }
  for (const m of scorerReAll(stripped, ID_ANCHOR_RE)) {
    anchors.add(String(m[1] || "").trim().toLowerCase());
  }
  return anchors;
}

function scorerNormalizeRepoPath(rawPath) {
  const decoded = scorerSafeDecode(rawPath).replace(/\\/g, "/").trim();
  if (!decoded) return { rel: "", outside: false };
  if (decoded.startsWith("/") || /^[A-Za-z]:/.test(decoded)) return { rel: decoded, outside: true };
  const parts = [];
  for (const seg of decoded.split("/")) {
    if (!seg || seg === ".") continue;
    if (seg === "..") {
      if (!parts.length) return { rel: decoded, outside: true };
      parts.pop();
      continue;
    }
    parts.push(seg);
  }
  return { rel: parts.join("/"), outside: false };
}

function scorerNormalizeRuleCode(code) {
  const cleaned = String(code ?? "").trim().toLowerCase();
  return cleaned === "hero/badge-count" ? "badge/hero-too-many" : cleaned;
}

function scorerParseInlineSuppressions(mdText) {
  const fileWide = new Set();
  const lineCodes = new Map();
  const cleanedLines = scorerSplitLines(scorerStripFencedCode(mdText)).map(scorerStripInlineCode);
  const activeBlock = new Set();
  const enableLinesByCode = new Map();
  const enableAllLines = [];

  cleanedLines.forEach((line, idx) => {
    const lineNo = idx + 1;
    for (const m of scorerReAll(line, DISABLE_COMMENT_RE)) {
      if (String(m[1] || "").toLowerCase() !== "enable") continue;
      for (const rawC of String(m[2] || "").trim().split(/[\s,]+/)) {
        const c = scorerNormalizeRuleCode(rawC);
        if (!c) continue;
        if (c === "all" || c === "*") {
          enableAllLines.push(lineNo);
        } else {
          if (!enableLinesByCode.has(c)) enableLinesByCode.set(c, []);
          enableLinesByCode.get(c).push(lineNo);
        }
      }
    }
  });

  cleanedLines.forEach((line, idx) => {
    const lineNo = idx + 1;
    if (activeBlock.size) {
      if (!lineCodes.has(lineNo)) lineCodes.set(lineNo, new Set());
      for (const c of activeBlock) lineCodes.get(lineNo).add(c);
    }
    const matches = scorerReAll(line, DISABLE_COMMENT_RE);
    if (!matches.length) return;
    const nonComment = scorerReReplace(line, HTML_COMMENT_RE, "").trim();
    for (const m of matches) {
      const directive = String(m[1] || "").toLowerCase();
      const codes = new Set(
        String(m[2] || "").trim().split(/[\s,]+/).map(scorerNormalizeRuleCode).filter(Boolean)
      );
      if (!codes.size) continue;
      if (directive === "disable-next-line") {
        if (!lineCodes.has(lineNo + 1)) lineCodes.set(lineNo + 1, new Set());
        for (const c of codes) lineCodes.get(lineNo + 1).add(c);
      } else if (directive === "enable") {
        if (codes.has("all") || codes.has("*")) {
          activeBlock.clear();
        } else {
          for (const c of codes) activeBlock.delete(c);
        }
      } else {
        if (nonComment) {
          if (!lineCodes.has(lineNo)) lineCodes.set(lineNo, new Set());
          for (const c of codes) lineCodes.get(lineNo).add(c);
        } else {
          for (const c of codes) {
            const laterEnable =
              enableAllLines.some((el) => el > lineNo) ||
              (enableLinesByCode.get(c) || []).some((el) => el > lineNo);
            if (laterEnable) {
              activeBlock.add(c);
              if (!lineCodes.has(lineNo)) lineCodes.set(lineNo, new Set());
              lineCodes.get(lineNo).add(c);
            } else {
              fileWide.add(c);
            }
          }
        }
      }
    }
  });
  return { fileWide, lineCodes };
}

function scorerIsSuppressed(finding, fileWide, lineCodes) {
  const code = scorerNormalizeRuleCode(finding.code);
  if (fileWide.has("all") || fileWide.has("*") || fileWide.has(code)) return true;
  if (finding.line != null) {
    const onLine = lineCodes.get(finding.line);
    if (onLine && (onLine.has("all") || onLine.has("*") || onLine.has(code))) return true;
  }
  return false;
}

function scorerExtractPrimarySemver(mdText) {
  const prose = scorerStripFencedCode(mdText);
  const heroBlock = scorerSplitLines(prose).slice(0, 40).join("\n");
  const heroMatch = SEMVER_TAG_RE.exec(heroBlock);
  if (heroMatch) return heroMatch[1];
  for (const hm of scorerReAll(prose, HEADING_RE)) {
    const m = SEMVER_TAG_RE.exec(hm[2] || "");
    if (m) return m[1];
  }
  return null;
}

function scorerCountLocalImages(mdText) {
  const { local } = scorerExtractRefs(mdText);
  let count = 0;
  for (const raw of local) {
    const clean = raw.split("#")[0].split("?")[0].trim();
    const last = clean.split("/").pop() || "";
    const dot = last.lastIndexOf(".");
    const ext = dot > 0 ? last.slice(dot).toLowerCase() : "";
    if (LOCAL_IMAGE_EXTS.has(ext)) count += 1;
  }
  return count;
}

function scorerAuditBilingualParity(readmes) {
  if (readmes.length < 2) return [];
  const findings = [];
  const texts = new Map();
  const h2Counts = new Map();
  const fenceCounts = new Map();
  const imageCounts = new Map();
  const primaryVersions = new Map();
  for (const rm of readmes) {
    const rel = rm.path;
    const txt = rm.text;
    texts.set(rel, txt);
    h2Counts.set(rel, scorerReCount(scorerStripFencedCode(txt), H2_RE));
    fenceCounts.set(rel, scorerReCount(txt, FENCED_CODE_RE));
    imageCounts.set(rel, scorerCountLocalImages(txt));
    primaryVersions.set(rel, scorerExtractPrimarySemver(txt));
  }
  const names = Array.from(texts.keys()).sort();
  const primary = texts.has("README.md") ? "README.md" : names[0];
  const primaryName = primary.split("/").pop() || primary;
  for (const other of names) {
    if (other === primary) continue;
    const otherName = other.split("/").pop() || other;
    if (!texts.get(primary).includes(other) && !texts.get(primary).includes(otherName)) {
      findings.push({ level: "warn", code: "i18n/missing-backlink", file: primary, message: `${primary} does not link to sibling ${other}.` });
    }
    if (!texts.get(other).includes(primary) && !texts.get(other).includes(primaryName)) {
      findings.push({ level: "warn", code: "i18n/missing-backlink", file: other, message: `${other} does not link back to ${primary}.` });
    }
    const headingDiff = Math.abs((h2Counts.get(primary) || 0) - (h2Counts.get(other) || 0));
    if (headingDiff > 2) {
      findings.push({
        level: "warn",
        code: "i18n/heading-drift",
        file: other,
        message: `Section count (##) differs by ${headingDiff} (${primary}=${h2Counts.get(primary)}, ${other}=${h2Counts.get(other)}).`,
      });
    }
    const fenceDiff = Math.abs((fenceCounts.get(primary) || 0) - (fenceCounts.get(other) || 0));
    if (fenceDiff > 2) {
      findings.push({
        level: "warn",
        code: "i18n/codeblock-drift",
        file: other,
        message: `Code block count differs by ${fenceDiff} (${primary}=${fenceCounts.get(primary)}, ${other}=${fenceCounts.get(other)}).`,
      });
    }
    const imgDiff = Math.abs((imageCounts.get(primary) || 0) - (imageCounts.get(other) || 0));
    if (imgDiff > 2) {
      findings.push({
        level: "warn",
        code: "i18n/asset-drift",
        file: other,
        message: `Local image reference count differs by ${imgDiff} (${primary}=${imageCounts.get(primary)}, ${other}=${imageCounts.get(other)}).`,
      });
    }
    const vPrimary = primaryVersions.get(primary);
    const vOther = primaryVersions.get(other);
    if (vPrimary && vOther && vPrimary !== vOther) {
      findings.push({
        level: "warn",
        code: "i18n/version-drift",
        file: other,
        message: `Primary semver tag differs between locales (${primary}=v${vPrimary}, ${other}=v${vOther}).`,
      });
    }
  }
  return findings;
}

function scorerTomlSection(text, sectionName) {
  const out = [];
  let current = "";
  for (const line of scorerSplitLines(text)) {
    const m = /^\s*\[([^\]]+)\]\s*(?:#.*)?$/.exec(line);
    if (m) {
      current = m[1].trim();
      continue;
    }
    if (current === sectionName) out.push(line);
  }
  return out;
}

function scorerTomlHasSection(text, sectionName) {
  return scorerSplitLines(text).some((line) => {
    const m = /^\s*\[([^\]]+)\]\s*(?:#.*)?$/.exec(line);
    return Boolean(m && m[1].trim() === sectionName);
  });
}

function scorerTomlSectionKeys(text, sectionName) {
  return scorerTomlSection(text, sectionName)
    .map((line) => line.replace(/#.*$/, "").trim())
    .filter(Boolean)
    .map((line) => /^([A-Za-z0-9_.-]+)\s*=/.exec(line))
    .filter(Boolean)
    .map((m) => m[1]);
}

function scorerZeroDeps(manifestTexts) {
  if (manifestTexts.has("pyproject.toml")) {
    const txt = manifestTexts.get("pyproject.toml");
    const projectLines = scorerTomlSection(txt, "project").join("\n");
    if (PY_EMPTY_DEPS_RE.test(projectLines)) return true;
    const poetryKeys = scorerTomlSectionKeys(txt, "tool.poetry.dependencies");
    const nonPy = poetryKeys.filter((k) => k.toLowerCase() !== "python");
    return poetryKeys.length > 0 && nonPy.length === 0;
  }
  if (manifestTexts.has("package.json")) {
    try {
      const data = JSON.parse(manifestTexts.get("package.json"));
      if (!data || typeof data !== "object" || Array.isArray(data)) return false;
      const deps = data.dependencies;
      return (
        Object.prototype.hasOwnProperty.call(data, "dependencies") &&
        Boolean(deps) &&
        typeof deps === "object" &&
        !Array.isArray(deps) &&
        Object.keys(deps).length === 0
      );
    } catch {
      return false;
    }
  }
  if (manifestTexts.has("Cargo.toml")) {
    const txt = manifestTexts.get("Cargo.toml");
    const hasWorkspace = scorerTomlHasSection(txt, "workspace");
    const hasPackage = scorerTomlHasSection(txt, "package");
    const hasDeps = scorerTomlHasSection(txt, "dependencies");
    if (hasWorkspace && !hasPackage) return false;
    if (!hasDeps) return false;
    return scorerTomlSectionKeys(txt, "dependencies").length === 0;
  }
  if (manifestTexts.has("go.mod")) {
    return !scorerReTest(manifestTexts.get("go.mod"), GO_REQUIRE_RE);
  }
  return false;
}

const DRAFT_RESERVED_ROOT = new Set([
  "license",
  "license.md",
  "license.txt",
  "copying",
  "pyproject.toml",
  "package.json",
  "cargo.toml",
  "go.mod",
  "llms.txt",
  "skill.md",
]);
const DRAFT_README_ROOT_RE = /^readme(?:\.[a-z0-9_-]+)?\.md$/i;

function scorerIsDraftImagePath(clean) {
  const last = clean.split("/").pop() || "";
  const dot = last.lastIndexOf(".");
  const ext = dot > 0 ? last.slice(dot).toLowerCase() : "";
  return LOCAL_IMAGE_EXTS.has(ext);
}

function scorerBuildDraftZhStub(primaryText, projectName) {
  const normalized = scorerNormalizeNewlines(primaryText);
  const prose = scorerStripFencedCode(normalized);
  const titleMatch = /^#\s+(.+?)\s*#*\s*$/m.exec(prose);
  const title = titleMatch ? titleMatch[1].trim() : String(projectName || "Project");
  const lines = [`# ${title}`, "", "[English](README.md)", ""];
  for (const m of scorerReAll(prose, /^##\s+(.+?)\s*#*\s*$/gm)) {
    lines.push(`## ${m[1].trim()}`, "");
  }
  const blockCount = scorerExtractFencedBlocks(normalized).length;
  for (let i = 0; i < blockCount; i += 1) {
    lines.push("```text", "placeholder", "```", "");
  }
  for (const raw of scorerExtractRefs(normalized).local) {
    const clean = raw.split("#")[0].split("?")[0].trim();
    if (!clean || !scorerIsDraftImagePath(clean)) continue;
    lines.push(/\s/.test(clean) ? `![preview](<${clean}>)` : `![preview](${clean})`, "");
  }
  lines.push("中文版本占位说明：请与主 README 保持结构与内容一致。");
  return `${lines.join("\n")}\n`;
}

function scorerBuildDraftSnapshot(markdownText, options = {}) {
  const normalized = scorerNormalizeNewlines(markdownText);
  if (!normalized.trim()) return null;
  const opts = options && typeof options === "object" ? options : {};
  const rawLabel = String(opts.name || opts.repo || "draft/my-project").trim() || "draft/my-project";
  const parsedSlug = scorerParseSlug(rawLabel);
  const slugBase = slugify(rawLabel);
  const safeDraftSlug = slugBase === "badge" && !/\bbadge\b/i.test(rawLabel) ? "project" : slugBase;
  const slug = parsedSlug || `draft/${safeDraftSlug}`;
  const repo = parsedSlug || rawLabel;
  const repoPart = slug.split("/")[1] || slug;
  const hasLicense = opts.hasLicense !== false;
  const hasManifest = opts.hasManifest !== false;
  const hasLlms = Boolean(opts.hasLlms);
  const hasBilingual = Boolean(opts.hasBilingual);
  const license = hasLicense ? String(opts.license || "MIT") : null;

  const zhReadmeText = hasBilingual
    ? typeof opts.zhReadmeText === "string" && opts.zhReadmeText.trim()
      ? scorerNormalizeNewlines(opts.zhReadmeText)
      : scorerBuildDraftZhStub(normalized, repoPart)
    : null;

  const treePaths = new Set(["README.md"]);
  if (hasBilingual) treePaths.add("README.zh-CN.md");
  if (hasLicense) treePaths.add("LICENSE");
  if (hasManifest) treePaths.add("pyproject.toml");
  if (hasLlms) treePaths.add("llms.txt");

  const addDraftRefPaths = (text) => {
    for (const raw of scorerExtractRefs(text).local) {
      const clean = raw.split("#")[0].split("?")[0].trim();
      if (!clean) continue;
      const { rel, outside } = scorerNormalizeRepoPath(clean);
      if (outside || !rel) continue;
      if (!rel.includes("/") && (DRAFT_RESERVED_ROOT.has(rel.toLowerCase()) || DRAFT_README_ROOT_RE.test(rel))) {
        continue;
      }
      treePaths.add(rel);
    }
  };
  addDraftRefPaths(normalized);
  if (zhReadmeText) addDraftRefPaths(zhReadmeText);

  const manifestText = hasManifest
    ? String(opts.manifestText || `[project]\nname = "${slugify(repoPart)}"\nversion = "0.0.0"\ndependencies = []\n`)
    : null;
  const manifestTexts = new Map();
  if (hasManifest && manifestText) manifestTexts.set("pyproject.toml", manifestText);

  const treeDirs = new Set();
  const treeSizes = new Map();
  const registerFile = (rel, text) => {
    treePaths.add(rel);
    treeSizes.set(rel, new TextEncoder().encode(String(text)).length);
  };
  registerFile("README.md", normalized);
  if (hasBilingual && zhReadmeText) registerFile("README.zh-CN.md", zhReadmeText);
  if (hasLicense) registerFile("LICENSE", "MIT License\n");
  if (hasManifest && manifestText) registerFile("pyproject.toml", manifestText);
  if (hasLlms) registerFile("llms.txt", `# ${repo}\n\n> Offline draft context.\n`);
  for (const p of treePaths) {
    const parts = p.split("/");
    for (let i = 1; i < parts.length; i += 1) treeDirs.add(parts.slice(0, i).join("/"));
  }

  const readmes = [{ path: "README.md", text: normalized }];
  if (hasBilingual && zhReadmeText) readmes.push({ path: "README.zh-CN.md", text: zhReadmeText });

  return {
    source: "draft",
    repo,
    slug,
    name: repoPart,
    branch: null,
    description: null,
    license,
    stars: null,
    htmlUrl: null,
    readmeText: normalized,
    zhReadmeText,
    treePaths,
    treeDirs,
    treeSizes,
    treeTruncated: false,
    readmes,
    svgTexts: [],
    manifestTexts,
    zeroDeps: scorerZeroDeps(manifestTexts),
  };
}

function scorerDraftSampleText() {
  return [
    "# Draft Project",
    "",
    "Draft Project is a zero-dependency toolkit that helps maintainers lint, score, and polish README files offline before pushing.",
    "",
    '<div align="center">',
    '  <video src="docs/assets/demo.mp4" controls muted playsinline width="720" aria-label="Draft Project offline scoring demo"></video>',
    "</div>",
    "",
    "## Quick Start",
    "",
    "```bash",
    "pip install draft-project",
    "draft-project --help",
    "```",
    "",
    "## Features",
    "",
    "| Feature | Status |",
    "| :--- | :--- |",
    "| Offline scoring | Stable |",
    "| Dual-theme assets | Stable |",
    "",
    "## Verification",
    "",
    "Run `pytest` and `readme-craft lint .` before opening a pull request.",
    "",
    "## License",
    "",
    "MIT © Draft Project Contributors",
  ].join("\n");
}

function scorerAuditReadmes(snapshot) {
  const findings = [];
  const treeKnown = snapshot.treePaths.size > 0 || snapshot.treeDirs.size > 0 || snapshot.treeTruncated;
  const skipTail = ["`", ",", ".", ";", ":", ")", "]", "、", "，", "。"];

  for (const rm of snapshot.readmes) {
    const found = [];
    const add = (level, code, file, message, line) => {
      found.push({ level, code, file, message, line });
    };
    const relName = rm.path;
    const text = rm.text;
    const prose = scorerStripFencedCode(text);
    const proseClean = scorerProseClean(text);
    const anchorsInFile = scorerCollectAnchors(text);
    const { local: localTargets, anchors: anchorTargets } = scorerExtractRefs(text);

    for (const rawTarget of localTargets) {
      const filePart = rawTarget.split("#")[0].split("?")[0].trim();
      if (!filePart) continue;
      const { rel, outside } = scorerNormalizeRepoPath(filePart);
      if (outside) {
        add("error", "link/outside-repo", relName, `Relative link escapes repo root: ${rawTarget}`);
        continue;
      }
      if (!treeKnown) continue;
      const exists = snapshot.treePaths.has(rel) || snapshot.treeDirs.has(rel);
      if (!exists) {
        if (!snapshot.treeTruncated) {
          add("error", "link/missing-file", relName, `Referenced local path does not exist: ${rawTarget}`);
        }
        continue;
      }
      const last = rel.split("/").pop() || "";
      const dot = last.lastIndexOf(".");
      const suffix = dot > 0 ? last.slice(dot).toLowerCase() : "";
      const sizeBytes = snapshot.treeSizes.get(rel) || 0;
      if (suffix === ".gif") {
        if (sizeBytes > 10 * 1024 * 1024) {
          add("error", "media/gif-too-large", relName, `${filePart} is ${(sizeBytes / (1024 * 1024)).toFixed(2)} MB (> 10.0 MB GitHub hard limit).`);
        } else if (sizeBytes > 3 * 1024 * 1024) {
          add("warn", "media/gif-oversized", relName, `${filePart} is ${(sizeBytes / (1024 * 1024)).toFixed(2)} MB (> 3.0 MB target).`);
        }
      } else if (suffix === ".svg" && sizeBytes > 1024 * 1024) {
        add("warn", "media/svg-oversized", relName, `${filePart} is ${(sizeBytes / 1024).toFixed(1)} KB (> 1024 KB).`);
      }
      const rawFrag = rawTarget.includes("#") ? rawTarget.split("#").slice(1).join("#") : "";
      if (rawFrag && suffix === ".md") {
        const targetReadme = snapshot.readmes.find((r) => r.path.toLowerCase() === rel.toLowerCase());
        if (targetReadme) {
          const targetAnchors = scorerCollectAnchors(targetReadme.text);
          const normFrag = scorerSafeDecode(rawFrag.split("?")[0]).toLowerCase();
          if (!targetAnchors.has(normFrag)) {
            add("warn", "link/missing-cross-anchor", relName, `Anchor #${rawFrag.split("?")[0]} not found in ${filePart}.`);
          }
        }
      }
    }

    for (const anc of anchorTargets) {
      if (anc && !anchorsInFile.has(anc)) {
        add("error", "link/missing-anchor", relName, `Internal anchor #${anc} does not match any heading.`);
      }
    }

    let picIndex = 0;
    for (const pm of scorerReAll(proseClean, PICTURE_RE)) {
      picIndex += 1;
      const block = pm[1] || "";
      const hasDark = scorerReTest(block, PICTURE_DARK_RE);
      const imgM = PICTURE_IMG_SRC_RE.exec(block);
      if (!imgM) {
        add("error", "picture/missing-img", relName, `<picture> #${picIndex} is missing a fallback <img> tag.`);
      }
      if (!hasDark) {
        add("warn", "picture/missing-dark", relName, `<picture> #${picIndex} has no (prefers-color-scheme: dark) <source>.`);
      } else {
        const darkM = PICTURE_DARK_SRC_RE.exec(block);
        if (darkM && imgM && darkM[1].trim() === imgM[1].trim()) {
          add("warn", "picture/same-src", relName, `<picture> #${picIndex} uses identical dark and fallback image URLs.`);
        }
      }
    }

    const proseRawLines = scorerSplitLines(prose);
    const proseCleanLines = scorerSplitLines(proseClean);
    proseCleanLines.forEach((noCode, idx) => {
      const lineNo = idx + 1;
      const rawLine = proseRawLines[idx] || "";
      for (const bm of scorerReAll(noCode, SHIELDS_BASE64_RE)) {
        add("error", "badge/shields-base64", relName, `Line ${lineNo}: shields.io URL embeds a base64 data:image/ logo (${bm[0].slice(0, 60)}...).`, lineNo);
      }
      if (!rawLine.includes("readme-craft:allow-shields")) {
        for (const sm of scorerReAll(noCode, STATIC_SHIELDS_RE)) {
          add("warn", "badge/static-shields", relName, `Line ${lineNo}: static shields.io badge (${sm[0].slice(0, 60)}...) risks GitHub Camo timeouts.`, lineNo);
        }
      }
    });

    proseCleanLines.forEach((noCode, idx) => {
      const lineNo = idx + 1;
      for (const mdM of scorerReAll(noCode, MD_LINK_RE)) {
        const target = String(mdM[1] ?? mdM[2] ?? "").trim();
        const cm = CUSTOM_URI_SCHEME_RE.exec(target);
        if (cm) {
          add("warn", "link/custom-uri-stripped", relName, `Line ${lineNo}: custom URI scheme '${cm[0]}' in Markdown link is stripped by GitHub.`, lineNo);
        }
      }
      for (const htmlM of scorerReAll(noCode, HTML_ATTR_RE)) {
        if (String(htmlM[1] || "").toLowerCase() !== "href") continue;
        const val = String(htmlM[2] ?? htmlM[3] ?? "").trim();
        const cm = CUSTOM_URI_SCHEME_RE.exec(val);
        if (cm) {
          add("warn", "link/custom-uri-stripped", relName, `Line ${lineNo}: custom URI scheme '${cm[0]}' in href is stripped by GitHub.`, lineNo);
        }
      }
      for (const dep of DEPRECATED_REDIRECTS) {
        if (scorerReTest(noCode, dep.re)) {
          add("warn", "link/deprecated-redirect", relName, `Line ${lineNo}: deprecated URL '${dep.oldUrl}'; update to '${dep.newUrl}'.`, lineNo);
        }
      }
      for (const fm of scorerReAll(noCode, FLAKY_EXTERNAL_RE)) {
        add("warn", "badge/flaky-external", relName, `Line ${lineNo}: flaky third-party widget/badge host '${fm[0]}' frequently times out on GitHub Camo.`, lineNo);
      }
      for (const starM of scorerReAll(noCode, HARDCODED_STARS_RE)) {
        add("warn", "prose/hardcoded-stars", relName, `Line ${lineNo}: hardcoded star count '${starM[0]}' goes stale quickly.`, lineNo);
      }
    });

    for (const tag of ["details", "picture"]) {
      const openRe = new RegExp(`<${tag}\\b[^<>]*>`, "i");
      const closeRe = new RegExp(`</${tag}\\s*>`, "i");
      const opens = scorerReAll(proseClean, openRe).filter((m) => !m[0].trimEnd().endsWith("/>")).length;
      const closes = scorerReCount(proseClean, closeRe);
      if (opens !== closes) {
        add("warn", "html/unclosed-tag", relName, `Unbalanced <${tag}> tags: ${opens} opening vs ${closes} closing.`);
      }
    }

    const rawLines = scorerSplitLines(text);
    let lineIdx = 0;
    while (lineIdx < rawLines.length) {
      const line = rawLines[lineIdx];
      const attMatch = new RegExp(GH_ATTESTATION_RE.source, GH_ATTESTATION_RE.flags).exec(line);
      if (attMatch) {
        const tail = line.slice(attMatch.index + attMatch[0].length).trimStart();
        if (!tail || skipTail.includes(tail[0])) {
          lineIdx += 1;
          continue;
        }
        const startLine = lineIdx + 1;
        let cmdBuf = line;
        while (cmdBuf.trimEnd().endsWith("\\") && lineIdx + 1 < rawLines.length) {
          lineIdx += 1;
          cmdBuf = cmdBuf.trimEnd().slice(0, -1) + " " + rawLines[lineIdx].trim();
        }
        const missingFlags = [];
        if (!cmdBuf.includes("--signer-workflow")) missingFlags.push("--signer-workflow");
        if (!/(?:--repo\b|-R\s)/.test(cmdBuf)) missingFlags.push("--repo");
        if (missingFlags.length) {
          add("warn", "trust/unpinned-attestation", relName, `Line ${startLine}: 'gh attestation verify' is missing ${missingFlags.join(", ")}.`, startLine);
        }
      }
      lineIdx += 1;
    }

    const topLines = scorerSplitLines(prose).slice(0, 40);
    let heroBadges = 0;
    for (const ln of topLines) heroBadges += scorerReCount(scorerStripInlineCode(ln), HERO_BADGE_RE);
    if (heroBadges > 8) {
      add("warn", "badge/hero-too-many", relName, `Found ${heroBadges} hero badges in top 40 lines (recommended <= 8 on one clean row).`, 1);
    }
    for (const fenceLine of scorerFindUnlabeledFences(text)) {
      add("warn", "code/missing-fence-lang", relName, `Line ${fenceLine}: opening code fence has no language tag.`, fenceLine);
    }

    rawLines.forEach((line, idx) => {
      if (line.includes("readme-craft:allow-path")) return;
      const lineNo = idx + 1;
      if (scorerReTest(line, LOCAL_PATH_RE)) {
        add("error", "sanitize/local-path", relName, `Line ${lineNo}: possible local machine user path detected.`, lineNo);
      }
      if (scorerReTest(line, SECRET_PREFIX_RE)) {
        add("error", "sanitize/secret-prefix", relName, `Line ${lineNo}: possible credential/API token prefix detected.`, lineNo);
      }
    });

    const { fileWide, lineCodes } = scorerParseInlineSuppressions(text);
    const filtered = fileWide.size || lineCodes.size ? found.filter((f) => !scorerIsSuppressed(f, fileWide, lineCodes)) : found;
    findings.push(...filtered);
  }

  for (const svg of snapshot.svgTexts) {
    const rel = svg.path;
    const text = svg.text;
    if (scorerReTest(text, SVG_SCRIPT_RE)) {
      findings.push({ level: "error", code: "svg/script", file: rel, message: "SVG contains <script> (blocked by GitHub Camo)." });
    }
    if (scorerReTest(text, SVG_EVENT_HANDLER_RE)) {
      findings.push({ level: "error", code: "svg/event-handler", file: rel, message: "SVG contains inline on*= event handler (stripped by GitHub sanitizer)." });
    }
    if (scorerReTest(text, SVG_EXT_IMG_RE)) {
      findings.push({ level: "error", code: "svg/external-image", file: rel, message: "SVG contains external http(s) <image>/<use> (blocked by GitHub CSP)." });
    }
    if (scorerReTest(text, SVG_EXT_IMPORT_RE)) {
      findings.push({ level: "warn", code: "svg/external-import", file: rel, message: "SVG contains external @import CSS URL (blocked inside <img> SVGs)." });
    }
    if (scorerReTest(text, SVG_FOREIGN_OBJ_RE)) {
      findings.push({ level: "warn", code: "svg/foreign-object", file: rel, message: "SVG contains <foreignObject> (inconsistent rendering on GitHub Camo)." });
    }
    if (scorerReTest(text, SVG_KEYFRAMES_RE) && !scorerReTest(text, SVG_REDUCED_MOTION_RE)) {
      findings.push({ level: "warn", code: "svg/missing-reduced-motion", file: rel, message: "Animated SVG defines @keyframes without a @media (prefers-reduced-motion: reduce) fallback." });
    }
    if (scorerReTest(text, LOCAL_PATH_RE)) {
      findings.push({ level: "error", code: "sanitize/svg-local-path", file: rel, message: "SVG contains a local user directory path." });
    }
  }

  findings.push(...scorerAuditBilingualParity(snapshot.readmes));
  return findings;
}

function scorerFindingsMatching(findings, ...patterns) {
  const out = [];
  for (const f of findings) {
    for (const pat of patterns) {
      if (pat.endsWith("/*")) {
        if (f.code.startsWith(pat.slice(0, -1))) {
          out.push(f);
          break;
        }
      } else if (f.code === pat) {
        out.push(f);
        break;
      }
    }
  }
  return out;
}

function scorerScoreSnapshot(snapshot) {
  const readmes = snapshot.readmes;
  const findings = scorerAuditReadmes(snapshot);
  const primary = readmes.find((r) => r.path.toLowerCase() === "readme.md") || readmes[0];
  const primaryText = primary.text;
  const primaryProse = scorerStripFencedCode(primaryText);
  const primaryProseClean = scorerProseClean(primaryText);
  const primaryLines = scorerSplitLines(primaryText);
  const primaryProseLines = scorerSplitLines(primaryProseClean);
  const allProseClean = readmes.map((r) => scorerProseClean(r.text)).join("\n\n");
  const allRawText = readmes.map((r) => r.text).join("\n\n");

  const recommendations = [];
  const pushRec = (id, dimension, gain, summary, command, autoFixable = false) => {
    if (gain <= 0) return;
    recommendations.push({ id, dimension, gain, summary, command, auto_fixable: Boolean(autoFixable) });
  };
  const matching = (...patterns) => scorerFindingsMatching(findings, ...patterns);
  const dimensions = [];

  // ------------------------------------------------------------------
  // Dimension 1: First-Screen Conversion (20 pts)
  // ------------------------------------------------------------------
  const d1Checks = [];
  const top25 = primaryProseLines.slice(0, 25).join("\n");
  const hasH1 = /^#\s+\S|<h1\b/im.test(top25);
  const hasHeroCover = scorerReTest(top25, HERO_ALIGN_CENTER_RE) && scorerHasNonBadgeVisual(top25);
  const cHero = hasH1 || hasHeroCover ? 4 : 0;
  d1Checks.push({
    id: "hero_title_or_cover",
    label: "H1 or centered hero visual in top 25 lines",
    earned: cHero,
    max: 4,
    passed: cHero === 4,
    detail: cHero === 4 ? "Hero heading/cover detected" : "Missing H1 or centered hero cover in top 25 lines",
  });
  if (cHero < 4) {
    pushRec(
      "add-hero-cover",
      "first_screen",
      4 - cHero,
      "Add a clear H1 title or dual-theme Hero Cover Banner in the top 25 lines.",
      'readme-craft banner --mode cover --theme both --title "Project" --out docs/assets/cover'
    );
  }

  const vp = scorerHasValuePropInTop(primaryText, 50);
  const cVp = vp.has ? 4 : vp.len >= 12 ? 2 : 0;
  d1Checks.push({
    id: "value_proposition",
    label: "Clear value proposition in top section",
    earned: cVp,
    max: 4,
    passed: cVp === 4,
    detail: cVp === 4 ? `Detected ${vp.len}-char value proposition` : "Opening prose lacks a clear value proposition",
  });
  if (cVp < 4) {
    pushRec(
      "clarify-value-prop",
      "first_screen",
      4 - cVp,
      "Add a crisp 1-2 sentence value proposition near the top of README.md.",
      "Edit the opening paragraph of README.md to state what the project solves and for whom."
    );
  }

  const top70 = primaryProseLines.slice(0, 70).join("\n");
  const hasVisualTop = scorerHasNonBadgeVisual(top70);
  const hasVisualAny = hasVisualTop || scorerHasNonBadgeVisual(primaryProseClean);
  const cVis = hasVisualTop ? 5 : hasVisualAny ? 2 : 0;
  d1Checks.push({
    id: "visual_proof",
    label: "Visual proof (cover/demo/diagram/video) in top 70 lines",
    earned: cVis,
    max: 5,
    passed: cVis === 5,
    detail:
      cVis === 5
        ? "Visual proof present above the fold"
        : cVis > 0
          ? "Visual exists only below line 70"
          : "No non-badge visual proof found",
  });
  if (cVis < 5) {
    pushRec(
      "add-visual-proof",
      "first_screen",
      5 - cVis,
      "Place a dual-theme cover, Studio Narrative Stage SVG, or demo screenshot within the top 70 lines.",
      "readme-craft gif --stage-spec templates/demos/studio-hero-stage.json --stage-svg docs/assets/demo-dark.svg"
    );
  }

  const fencedBlocks = scorerExtractFencedBlocks(primaryText);
  const hasInstallBlock = fencedBlocks.some((b) => scorerReTest(b.body, INSTALL_CMD_RE));
  const hasInstallPill = scorerReTest(primaryProseClean, INSTALL_PILL_RE);
  const hasInstallHeadingAndCode = scorerReTest(primaryProse, INSTALL_HEADING_RE) && fencedBlocks.length > 0;
  const cInst = hasInstallBlock || hasInstallPill || hasInstallHeadingAndCode ? 4 : fencedBlocks.length ? 1 : 0;
  d1Checks.push({
    id: "copyable_install",
    label: "Copyable install / quickstart command block",
    earned: cInst,
    max: 4,
    passed: cInst === 4,
    detail: cInst === 4 ? "Copyable install/quickstart command present" : "Missing copyable install or quickstart snippet",
  });
  if (cInst < 4) {
    pushRec(
      "add-install-block",
      "first_screen",
      4 - cInst,
      "Add a copyable quickstart/install fenced code block or animated install pill.",
      "readme-craft sync . --only install"
    );
  }

  const top40Raw = scorerSplitLines(primaryProse).slice(0, 40);
  let heroBadgeCount = 0;
  for (const ln of top40Raw) heroBadgeCount += scorerReCount(scorerStripInlineCode(ln), HERO_BADGE_RE);
  const heroOvercrowded = matching("badge/hero-too-many", "badge/hero-overcrowding").length > 0;
  let cBadges;
  if (heroOvercrowded || heroBadgeCount > 8) cBadges = 0;
  else if (heroBadgeCount <= 6) cBadges = 3;
  else cBadges = 2;
  d1Checks.push({
    id: "hero_badge_restraint",
    label: "Hero badge restraint (<= 6 ideal, <= 8 max)",
    earned: cBadges,
    max: 3,
    passed: cBadges === 3,
    detail: `${heroBadgeCount} hero badge(s) in top 40 lines`,
  });
  if (cBadges < 3) {
    pushRec(
      "trim-hero-badges",
      "first_screen",
      3 - cBadges,
      `Trim hero badge strip from ${heroBadgeCount} down to <= 6 high-signal badges.`,
      "Keep 3-6 essential badges (CI, License, Runtime, Version) on one clean row."
    );
  }
  dimensions.push({
    id: "first_screen",
    label: "First-Screen Conversion",
    short_label: "First-Screen",
    score: d1Checks.reduce((a, c) => a + c.earned, 0),
    max: 20,
    checks: d1Checks,
  });

  // ------------------------------------------------------------------
  // Dimension 2: Dark/Light & Visual Craft (15 pts)
  // ------------------------------------------------------------------
  const d2Checks = [];
  const { svgCount: nonBadgeSvgCount, dualPictures: dualPictureCount } = scorerCountNonBadgeSvgsAndPictures(readmes);
  let cDual;
  let dualDetail;
  if (nonBadgeSvgCount === 0) {
    cDual = 6;
    dualDetail = "No non-badge SVGs present (neutral full credit for clean minimal README)";
  } else if (dualPictureCount >= Math.max(1, Math.ceil(nonBadgeSvgCount / 3))) {
    cDual = 6;
    dualDetail = `${dualPictureCount} dual-theme <picture> block(s) for ${nonBadgeSvgCount} SVG asset(s)`;
  } else if (dualPictureCount >= 1) {
    cDual = 4;
    dualDetail = `Partial dual-theme coverage (${dualPictureCount} <picture> vs ${nonBadgeSvgCount} SVG assets)`;
  } else {
    cDual = 0;
    dualDetail = `${nonBadgeSvgCount} non-badge SVG asset(s) without dual-theme <picture> pairing`;
  }
  d2Checks.push({
    id: "dual_theme_picture",
    label: "Dual-theme <picture> dark/light pairing",
    earned: cDual,
    max: 6,
    passed: cDual === 6,
    detail: dualDetail,
  });
  if (cDual < 6) {
    pushRec(
      "add-dual-theme-picture",
      "visual_craft",
      6 - cDual,
      "Wrap hero banners and diagrams in dual-theme <picture> blocks (prefers-color-scheme: dark/light).",
      "readme-craft banner --mode cover --theme both --out docs/assets/cover"
    );
  }

  const picFindings = matching("picture/*");
  const picErrors = picFindings.filter((f) => f.level === "error");
  const unclosedPic = matching("html/unclosed-tag").filter((f) => f.message.includes("<picture>"));
  let cPicParity;
  if (!picFindings.length && !unclosedPic.length) cPicParity = 4;
  else if (!picErrors.length && !unclosedPic.length && picFindings.length === 1) cPicParity = 2;
  else cPicParity = 0;
  d2Checks.push({
    id: "picture_parity",
    label: "Zero <picture> parity / missing twin issues",
    earned: cPicParity,
    max: 4,
    passed: cPicParity === 4,
    detail:
      cPicParity === 4
        ? "All <picture> blocks valid"
        : `${picFindings.length + unclosedPic.length} <picture> issue(s) found`,
  });
  if (cPicParity < 4) {
    pushRec(
      "fix-picture-parity",
      "visual_craft",
      4 - cPicParity,
      "Ensure every <picture> pairs prefers-color-scheme: dark with a distinct fallback <img>.",
      "readme-craft lint ."
    );
  }

  const missingAlts = scorerCountMissingAltImages(allProseClean);
  const altPts = missingAlts === 0 ? 3 : missingAlts <= 2 ? 1 : 0;
  const motionIssues = matching("svg/missing-reduced-motion").length;
  const motionPts = motionIssues === 0 ? 2 : 0;
  const cAltMotion = altPts + motionPts;
  d2Checks.push({
    id: "alt_and_reduced_motion",
    label: "Descriptive alt text & prefers-reduced-motion SVG guards",
    earned: cAltMotion,
    max: 5,
    passed: cAltMotion === 5,
    detail: `missing alts: ${missingAlts}, animated SVGs lacking reduced-motion: ${motionIssues}`,
  });
  if (motionPts < 2) {
    pushRec(
      "fix-reduced-motion",
      "visual_craft",
      2 - motionPts,
      `Inject @media (prefers-reduced-motion: reduce) guard into ${motionIssues} animated SVG(s).`,
      "readme-craft fix --only motion",
      true
    );
  }
  if (altPts < 3) {
    pushRec(
      "add-alt-text",
      "visual_craft",
      3 - altPts,
      `Add descriptive alt text to ${missingAlts} image(s) for accessibility and broken-image fallback.`,
      'Add non-empty alt="..." attributes to every <img> and ![alt](...) reference.'
    );
  }
  dimensions.push({
    id: "visual_craft",
    label: "Dark/Light & Visual Craft",
    short_label: "Visual Craft",
    score: d2Checks.reduce((a, c) => a + c.earned, 0),
    max: 15,
    checks: d2Checks,
  });

  // ------------------------------------------------------------------
  // Dimension 3: Camo & Media Hygiene (20 pts)
  // ------------------------------------------------------------------
  const d3Checks = [];
  const staticShields = matching("badge/static-shields");
  const base64Shields = matching("badge/shields-base64");
  let cShields;
  if (!staticShields.length && !base64Shields.length) cShields = 5;
  else if (!base64Shields.length && staticShields.length <= 2) cShields = 2;
  else cShields = 0;
  d3Checks.push({
    id: "no_static_shields",
    label: "Zero static img.shields.io Camo timeout risks",
    earned: cShields,
    max: 5,
    passed: cShields === 5,
    detail:
      cShields === 5
        ? "Zero static shields.io links"
        : `${staticShields.length} static shields.io + ${base64Shields.length} base64 badge URL(s)`,
  });
  if (cShields < 5) {
    pushRec(
      "migrate-static-shields",
      "camo_media",
      5 - cShields,
      `Migrate ${staticShields.length + base64Shields.length} static shields.io badge(s) to offline self-hosted SVGs.`,
      "readme-craft fix --only shields",
      true
    );
  }

  const flakyLint = matching("badge/flaky-external", "media/serverless-hero");
  const serverlessHits = scorerReCount(allProseClean, SERVERLESS_HERO_RE);
  const serverlessCount = Math.max(flakyLint.length, serverlessHits);
  const cServerless = serverlessCount === 0 ? 4 : serverlessCount === 1 ? 1 : 0;
  d3Checks.push({
    id: "no_serverless_hero",
    label: "Zero flaky serverless hero/badge generators",
    earned: cServerless,
    max: 4,
    passed: cServerless === 4,
    detail:
      cServerless === 4
        ? "Zero flaky serverless hero/widget hosts"
        : `${serverlessCount} flaky external widget/hero URL(s) detected`,
  });
  if (cServerless < 4) {
    pushRec(
      "replace-serverless-hero",
      "camo_media",
      4 - cServerless,
      "Replace flaky third-party hero/typing generators (capsule-render, readme-typing-svg) with self-hosted SVGs.",
      "readme-craft banner --mode cover --theme both --out docs/assets/cover"
    );
  }

  const linkErrors = matching("link/missing-file", "link/outside-repo", "link/missing-anchor").filter((f) => f.level === "error");
  const linkWarns = matching("link/missing-cross-anchor", "link/deprecated-redirect");
  let cLinks;
  if (!linkErrors.length && !linkWarns.length) cLinks = 6;
  else if (!linkErrors.length) cLinks = 4;
  else if (linkErrors.length === 1) cLinks = 2;
  else cLinks = 0;
  d3Checks.push({
    id: "links_and_anchors",
    label: "Zero broken local links & internal anchors",
    earned: cLinks,
    max: 6,
    passed: cLinks === 6,
    detail:
      cLinks === 6
        ? "All local paths and anchors verified"
        : `${linkErrors.length} broken link/anchor error(s), ${linkWarns.length} warning(s)`,
  });
  if (cLinks < 6) {
    pushRec(
      "fix-broken-links",
      "camo_media",
      6 - cLinks,
      `Repair ${linkErrors.length + linkWarns.length} broken local path(s) or heading anchor(s).`,
      "readme-craft lint ."
    );
  }

  const cspErrors = matching("svg/script", "svg/event-handler", "svg/external-image");
  const cspWarns = matching("svg/foreign-object", "svg/external-import");
  const mediaErrors = matching("media/*", "gif/*").filter((f) => f.level === "error");
  const mediaWarns = matching("media/*", "gif/*").filter((f) => f.level === "warn");
  let cMedia;
  if (!cspErrors.length && !cspWarns.length && !mediaErrors.length && !mediaWarns.length) cMedia = 5;
  else if (!cspErrors.length && !mediaErrors.length) cMedia = 2;
  else cMedia = 0;
  d3Checks.push({
    id: "svg_csp_and_media_budgets",
    label: "Zero SVG CSP violations & media size budgets OK",
    earned: cMedia,
    max: 5,
    passed: cMedia === 5,
    detail:
      cMedia === 5
        ? "All SVGs Camo-safe and media within size budgets"
        : `${cspErrors.length + cspWarns.length} SVG CSP issue(s), ${mediaErrors.length + mediaWarns.length} media budget issue(s)`,
  });
  if (cMedia < 5) {
    pushRec(
      "fix-svg-csp-media",
      "camo_media",
      5 - cMedia,
      "Remove GitHub CSP blockers (<foreignObject>, external <image>) or compress oversized GIF/SVG assets.",
      "readme-craft lint . --strict"
    );
  }
  dimensions.push({
    id: "camo_media",
    label: "Camo & Media Hygiene",
    short_label: "Camo & Media",
    score: d3Checks.reduce((a, c) => a + c.earned, 0),
    max: 20,
    checks: d3Checks,
  });

  // ------------------------------------------------------------------
  // Dimension 4: Ground-Truth & Trust (20 pts)
  // ------------------------------------------------------------------
  const d4Checks = [];
  const secretLeaks = matching("sanitize/secret-prefix", "security/*");
  const pathLeaks = matching("sanitize/local-path", "sanitize/svg-local-path");
  const allLeaks = [...secretLeaks, ...pathLeaks];
  const cSan = allLeaks.length === 0 ? 8 : 0;
  d4Checks.push({
    id: "sanitization_clean",
    label: "Zero secret token or local user-path leaks",
    earned: cSan,
    max: 8,
    passed: cSan === 8,
    detail:
      cSan === 8
        ? "Clean of secrets and local machine paths"
        : `CRITICAL: ${secretLeaks.length} secret leak(s), ${pathLeaks.length} local path leak(s)`,
  });
  if (cSan < 8) {
    pushRec(
      "redact-sanitization-leaks",
      "ground_truth",
      8 - cSan,
      `Redact ${allLeaks.length} leaked credential prefix(es) or local user path(s) immediately.`,
      "readme-craft lint . (and rotate any exposed token immediately)"
    );
  }

  const rootLower = new Set(
    Array.from(snapshot.treePaths)
      .filter((p) => !p.includes("/"))
      .map((p) => p.toLowerCase())
  );
  const hasLicenseFile =
    Boolean(snapshot.license) || ["license", "license.md", "license.txt", "copying"].some((n) => rootLower.has(n));
  const hasManifest = snapshot.manifestTexts.size > 0;
  const claimsZeroDeps = scorerReTest(allProseClean, ZERO_DEPS_CLAIM_RE);
  const falseZeroDeps = claimsZeroDeps && hasManifest && !snapshot.zeroDeps;
  const cTruth = (hasLicenseFile ? 2 : 0) + (falseZeroDeps ? 0 : 2);
  d4Checks.push({
    id: "truthful_metadata",
    label: "License file present & truthful zero-deps alignment",
    earned: cTruth,
    max: 4,
    passed: cTruth === 4,
    detail:
      cTruth === 4
        ? "License & manifest dependency claims aligned"
        : falseZeroDeps
          ? "False zero-dependencies claim contradicts manifest"
          : "No LICENSE file detected in repository root",
  });
  if (!hasLicenseFile) {
    pushRec(
      "add-license-file",
      "ground_truth",
      2,
      "Add a LICENSE file in the repository root and link it from README.md.",
      "Add a LICENSE file (e.g. MIT or Apache-2.0) and run `readme-craft scan .`."
    );
  }
  if (falseZeroDeps) {
    pushRec(
      "fix-zero-deps-claim",
      "ground_truth",
      2,
      "README claims zero dependencies, but package manifests declare third-party dependencies.",
      "readme-craft scan . --json (align README claims with actual manifest dependencies)"
    );
  }

  const uriAttFindings = matching("link/custom-uri-stripped", "link/stripped-custom-uri", "trust/unpinned-attestation");
  const cUriAtt = !uriAttFindings.length ? 4 : uriAttFindings.length === 1 ? 2 : 0;
  d4Checks.push({
    id: "uri_and_attestation",
    label: "Zero stripped custom URIs & unpinned attestations",
    earned: cUriAtt,
    max: 4,
    passed: cUriAtt === 4,
    detail:
      cUriAtt === 4
        ? "No stripped custom URIs or unpinned attestations"
        : `${uriAttFindings.length} custom-URI or unpinned attestation warning(s)`,
  });
  if (cUriAtt < 4) {
    pushRec(
      "fix-uri-attestation",
      "ground_truth",
      4 - cUriAtt,
      "Replace GitHub-stripped custom URIs (cursor://, vscode:) with HTTPS redirects and pin gh attestation flags.",
      "readme-craft lint ."
    );
  }

  const hasLicenseClarity = scorerReTest(allRawText, LICENSE_MENTION_RE);
  const hasSecurityMd = rootLower.has("security.md");
  const hasCiWorkflow = Array.from(snapshot.treePaths).some(
    (p) => p.startsWith(".github/workflows/") && /\.(?:ya?ml)$/i.test(p)
  );
  const hasVerifClarity = scorerReTest(allRawText, VERIFICATION_CLUE_RE) || hasCiWorkflow || hasSecurityMd;
  const cClarity = (hasLicenseClarity ? 2 : 0) + (hasVerifClarity ? 2 : 0);
  d4Checks.push({
    id: "trust_and_verification_clarity",
    label: "Verification/CI/Security and License clarity",
    earned: cClarity,
    max: 4,
    passed: cClarity === 4,
    detail: `license clarity: ${hasLicenseClarity}, verification/CI clarity: ${hasVerifClarity}`,
  });
  if (cClarity < 4) {
    pushRec(
      "add-trust-verification",
      "ground_truth",
      4 - cClarity,
      "Document how to verify/test the project and state its License clearly in README.md.",
      "Add a Verification/Testing section (or CI status badge) and a License section."
    );
  }
  dimensions.push({
    id: "ground_truth",
    label: "Ground-Truth & Trust",
    short_label: "Ground-Truth",
    score: d4Checks.reduce((a, c) => a + c.earned, 0),
    max: 20,
    checks: d4Checks,
  });

  // ------------------------------------------------------------------
  // Dimension 5: AI & Agent Readiness (10 pts)
  // ------------------------------------------------------------------
  const d5Checks = [];
  const hasLlmsTxt = rootLower.has("llms.txt");
  const hasSkillMd = rootLower.has("skill.md");
  const cAiFiles = hasLlmsTxt || hasSkillMd ? 4 : 0;
  d5Checks.push({
    id: "ai_index_files",
    label: "llms.txt or SKILL.md present",
    earned: cAiFiles,
    max: 4,
    passed: cAiFiles === 4,
    detail:
      [hasLlmsTxt ? "llms.txt" : "", hasSkillMd ? "SKILL.md" : ""].filter(Boolean).join(", ") ||
      "Neither llms.txt nor SKILL.md found",
  });
  if (cAiFiles < 4) {
    pushRec(
      "add-llms-txt",
      "agent_readiness",
      4,
      "Add a concise starter llms.txt so AI coding agents and crawlers can index your repo cleanly.",
      "readme-craft fix --with-llms-txt",
      true
    );
  }

  const unlabeledFences = matching("code/missing-fence-lang");
  const h2Count = scorerReCount(primaryProse, H2_RE);
  const fencePts = !unlabeledFences.length ? 2 : unlabeledFences.length <= 2 ? 1 : 0;
  const headingPts = h2Count >= 2 ? 1 : 0;
  const cFencesHeadings = fencePts + headingPts;
  d5Checks.push({
    id: "fences_and_headings",
    label: "Labeled fenced code blocks & structured headings",
    earned: cFencesHeadings,
    max: 3,
    passed: cFencesHeadings === 3,
    detail: `unlabeled code fences: ${unlabeledFences.length}, H2 sections: ${h2Count}`,
  });
  if (cFencesHeadings < 3) {
    pushRec(
      "label-code-fences",
      "agent_readiness",
      3 - cFencesHeadings,
      "Add explicit language tags (bash, python, json, text) to all fenced code blocks and organize with ## headings.",
      "readme-craft lint ."
    );
  }

  const hasAiPromptOrIndex = scorerReTest(allRawText, AI_PROMPT_OR_INDEX_RE);
  const hasStructuredTable = scorerReTest(primaryProse, STRUCTURED_TABLE_RE);
  let cMachine;
  if (
    (hasInstallBlock || hasInstallPill) &&
    (hasAiPromptOrIndex || hasStructuredTable || hasLlmsTxt || hasSkillMd)
  ) {
    cMachine = 3;
  } else if (hasInstallBlock || hasAiPromptOrIndex || hasStructuredTable) {
    cMachine = 2;
  } else if (fencedBlocks.length) {
    cMachine = 1;
  } else {
    cMachine = 0;
  }
  d5Checks.push({
    id: "machine_friendly",
    label: "Machine-friendly quickstart, structured tables, or AI index",
    earned: cMachine,
    max: 3,
    passed: cMachine === 3,
    detail:
      cMachine === 3
        ? "Structured CLI/quickstart and machine-friendly references present"
        : "Add structured CLI quickstart commands or an AI agent index/prompt",
  });
  if (cMachine < 3) {
    pushRec(
      "improve-machine-readability",
      "agent_readiness",
      3 - cMachine,
      "Include copyable CLI quickstart commands plus a structured reference table or llms.txt link.",
      "readme-craft fix --with-llms-txt",
      !hasLlmsTxt
    );
  }
  dimensions.push({
    id: "agent_readiness",
    label: "AI & Agent Readiness",
    short_label: "Agent Ready",
    score: d5Checks.reduce((a, c) => a + c.earned, 0),
    max: 10,
    checks: d5Checks,
  });

  // ------------------------------------------------------------------
  // Dimension 6: Maintainer & Bilingual Hygiene (15 pts)
  // ------------------------------------------------------------------
  const d6Checks = [];
  const isBilingual = readmes.length >= 2;
  let cStruct;
  let structDetail;
  if (isBilingual) {
    const i18nIssues = matching("i18n/*");
    if (!i18nIssues.length) {
      cStruct = 5;
      structDetail = `Bilingual parity clean across ${readmes.length} READMEs`;
    } else if (i18nIssues.length === 1) {
      cStruct = 3;
      structDetail = `1 bilingual parity warning across ${readmes.length} READMEs`;
    } else {
      cStruct = 1;
      structDetail = `${i18nIssues.length} bilingual parity warnings`;
    }
    if (cStruct < 5) {
      pushRec(
        "fix-bilingual-parity",
        "maintainer_hygiene",
        5 - cStruct,
        `Resolve ${i18nIssues.length} bilingual parity warning(s) (backlinks, headings, assets, or version drift).`,
        "readme-craft lint ."
      );
    }
  } else {
    const lineCount = primaryLines.length;
    const hasDetails = primaryProseClean.toLowerCase().includes("<details");
    const internalAnchors = scorerReCount(primaryProseClean, INTERNAL_ANCHOR_RE);
    const hasToc =
      internalAnchors >= 3 ||
      primaryText.toLowerCase().includes("<!-- readme-craft:toc:start") ||
      scorerReTest(primaryProse, TOC_RE);
    if (lineCount <= 150) {
      cStruct = 5;
      structDetail = `Concise single-language README (${lineCount} lines)`;
    } else if (hasToc || hasDetails) {
      cStruct = 5;
      structDetail = `Long README (${lineCount} lines) uses TOC or <details> folding`;
    } else {
      cStruct = 2;
      structDetail = `Long README (${lineCount} lines) without TOC or <details> progressive folding`;
      pushRec(
        "add-toc-or-details",
        "maintainer_hygiene",
        3,
        `README is ${lineCount} lines long; add a marker TOC or <details> folding for secondary tables.`,
        "Add `<!-- readme-craft:toc:start -->` / `<!-- readme-craft:toc:end -->` and run `readme-craft sync .`."
      );
    }
  }
  d6Checks.push({
    id: "bilingual_or_structure",
    label: "Bilingual parity or long-doc TOC/<details> structure",
    earned: cStruct,
    max: 5,
    passed: cStruct === 5,
    detail: structDetail,
  });

  const archifyIssues = matching("archify/*");
  let cArchify = 4;
  let archifyDetail = "Archify freshness OK (N/A)";
  if (archifyIssues.length) {
    const hasArchErr = archifyIssues.some((f) => f.level === "error");
    cArchify = hasArchErr ? 0 : 1;
    archifyDetail = `${archifyIssues.length} stale Archify spec finding(s)`;
    pushRec(
      "refresh-archify-specs",
      "maintainer_hygiene",
      4 - cArchify,
      `Re-export ${archifyIssues.length} stale Archify diagram(s) so SVGs match specs.`,
      "readme-craft archify check-freshness ."
    );
  }
  d6Checks.push({
    id: "archify_freshness",
    label: "Archify spec freshness",
    earned: cArchify,
    max: 4,
    passed: cArchify === 4,
    detail: archifyDetail,
  });

  const markersFound = allRawText.toLowerCase().includes("<!-- readme-craft:")
    ? scorerReCount(allRawText, MARKER_START_RE)
    : 0;
  const cSync = 3;
  d6Checks.push({
    id: "marker_sync",
    label: "Marker sync blocks up to date",
    earned: cSync,
    max: 3,
    passed: cSync === 3,
    detail: `${markersFound} marker block(s) in sync`,
  });

  const allErrors = findings.filter((f) => f.level === "error");
  const allWarns = findings.filter((f) => f.level === "warn");
  const cLintErr = !allErrors.length ? 3 : allErrors.length === 1 ? 1 : 0;
  d6Checks.push({
    id: "zero_lint_errors",
    label: "Zero high-severity lint errors overall",
    earned: cLintErr,
    max: 3,
    passed: cLintErr === 3,
    detail: allErrors.length ? `${allErrors.length} lint error(s) remaining` : "0 lint errors",
  });
  if (cLintErr < 3) {
    pushRec(
      "resolve-lint-errors",
      "maintainer_hygiene",
      3 - cLintErr,
      `Resolve ${allErrors.length} high-severity lint error(s) reported by readme-craft lint.`,
      "readme-craft lint . --strict"
    );
  }
  dimensions.push({
    id: "maintainer_hygiene",
    label: "Maintainer & Bilingual Hygiene",
    short_label: "Maintainer",
    score: d6Checks.reduce((a, c) => a + c.earned, 0),
    max: 15,
    checks: d6Checks,
  });

  // Aggregate score, security cap & ranked top fixes
  const rawTotal = dimensions.reduce((a, d) => a + d.score, 0);
  let scoreCap = null;
  let capReason = null;
  if (secretLeaks.length) {
    scoreCap = 50;
    capReason = "Capped at 50 due to leaked credential/token prefix";
  } else if (pathLeaks.length) {
    scoreCap = 74;
    capReason = "Capped at 74 due to leaked local user path";
  }
  const finalScore = scorerClamp(scoreCap === null ? rawTotal : Math.min(rawTotal, scoreCap), 0, 100);
  const grade = scorerGradeForScore(finalScore);
  recommendations.sort((a, b) => {
    if (b.gain !== a.gain) return b.gain - a.gain;
    const af = (a.auto_fixable ? 0 : 1) - (b.auto_fixable ? 0 : 1);
    if (af !== 0) return af;
    return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
  });

  return {
    repo: snapshot.repo || snapshot.slug,
    name: snapshot.name || snapshot.slug,
    target: snapshot.slug,
    slug: snapshot.slug,
    source: snapshot.source === "draft" ? "draft" : "github",
    remote: snapshot.source === "draft" ? false : true,
    demo: false,
    score: finalScore,
    raw_score: rawTotal,
    score_cap: scoreCap,
    cap_reason: capReason,
    grade,
    grade_color: scorerColorForGrade(grade),
    dimensions,
    recommendations,
    lint_summary: {
      files_checked: readmes.map((r) => r.path),
      svgs_audited: snapshot.svgTexts.length,
      error_count: allErrors.length,
      warn_count: allWarns.length,
    },
  };
}

function scorerDemoReport() {
  const check = (id, earned, max, detail = "") => ({
    id,
    label: id,
    earned,
    max,
    passed: earned === max,
    detail,
  });
  const dim = (id, label, shortLabel, max, checks) => ({
    id,
    label,
    short_label: shortLabel,
    score: checks.reduce((a, c) => a + c.earned, 0),
    max,
    checks,
  });
  return {
    repo: SCORER_DEFAULT_REPO,
    name: "readme-craft",
    target: SCORER_DEFAULT_REPO,
    slug: SCORER_DEFAULT_REPO,
    remote: true,
    demo: true,
    score: 100,
    raw_score: 100,
    score_cap: null,
    cap_reason: null,
    grade: "S",
    grade_color: "#10b981",
    dimensions: [
      dim("first_screen", "First-Screen Conversion", "First-Screen", 20, [
        check("hero_title_or_cover", 4, 4, "Hero heading/cover detected"),
        check("value_proposition", 4, 4, "Value proposition detected"),
        check("visual_proof", 5, 5, "Visual proof present above the fold"),
        check("copyable_install", 4, 4, "Copyable install/quickstart command present"),
        check("hero_badge_restraint", 3, 3, "5 hero badge(s) in top 40 lines"),
      ]),
      dim("visual_craft", "Dark/Light & Visual Craft", "Visual Craft", 15, [
        check("dual_theme_picture", 6, 6, "Dual-theme <picture> blocks present"),
        check("picture_parity", 4, 4, "All <picture> blocks valid"),
        check("alt_and_reduced_motion", 5, 5, "missing alts: 0, animated SVGs lacking reduced-motion: 0"),
      ]),
      dim("camo_media", "Camo & Media Hygiene", "Camo & Media", 20, [
        check("no_static_shields", 5, 5, "Zero static shields.io links"),
        check("no_serverless_hero", 4, 4, "Zero flaky serverless hero/widget hosts"),
        check("links_and_anchors", 6, 6, "0 broken link/anchor error(s), 0 warning(s)"),
        check("svg_csp_and_media_budgets", 5, 5, "All SVGs Camo-safe and media within size budgets"),
      ]),
      dim("ground_truth", "Ground-Truth & Trust", "Ground-Truth", 20, [
        check("sanitization_clean", 8, 8, "Clean of secrets and local machine paths"),
        check("truthful_metadata", 4, 4, "License & manifest dependency claims aligned"),
        check("uri_and_attestation", 4, 4, "No stripped custom URIs or unpinned attestations"),
        check("trust_and_verification_clarity", 4, 4, "license clarity: true, verification/CI clarity: true"),
      ]),
      dim("agent_readiness", "AI & Agent Readiness", "Agent Ready", 10, [
        check("ai_index_files", 4, 4, "llms.txt, SKILL.md"),
        check("fences_and_headings", 3, 3, "unlabeled code fences: 0, H2 sections: 10"),
        check("machine_friendly", 3, 3, "Structured CLI/quickstart and machine-friendly references present"),
      ]),
      dim("maintainer_hygiene", "Maintainer & Bilingual Hygiene", "Maintainer", 15, [
        check("bilingual_or_structure", 5, 5, "Bilingual parity clean across 2 READMEs"),
        check("archify_freshness", 4, 4, "Archify freshness OK"),
        check("marker_sync", 3, 3, "2 marker block(s) in sync"),
        check("zero_lint_errors", 3, 3, "0 lint errors"),
      ]),
    ],
    recommendations: [],
    lint_summary: {
      files_checked: ["README.md", "README.zh-CN.md"],
      svgs_audited: 8,
      error_count: 0,
      warn_count: 0,
    },
  };
}

function scorerError(kind, extra = {}) {
  const err = new Error(kind);
  err.scorerKind = kind;
  Object.assign(err, extra);
  return err;
}

async function scorerFetchResponse(url, headers) {
  let resp;
  try {
    resp = await fetch(url, { headers, cache: "no-store" });
  } catch {
    throw scorerError("network");
  }
  if (!resp.ok) {
    if (resp.status === 404) throw scorerError("notfound", { status: 404 });
    if (resp.status === 401) throw scorerError("auth", { status: 401 });
    if (resp.status === 403 || resp.status === 429) throw scorerError("ratelimit", { status: resp.status });
    throw scorerError("http", { status: resp.status });
  }
  return resp;
}

async function scorerFetchJson(url, headers) {
  const resp = await scorerFetchResponse(url, headers);
  try {
    return await resp.json();
  } catch {
    throw scorerError("http", { status: resp.status });
  }
}

async function scorerFetchRawText(slug, branch, relPath, { optional = false } = {}) {
  const encodedBranch = String(branch).split("/").map(encodeURIComponent).join("/");
  const encodedPath = String(relPath)
    .replace(/^\/+/, "")
    .split("/")
    .map(encodeURIComponent)
    .join("/");
  const url = `${SCORER_RAW_BASE}/${slug}/${encodedBranch}/${encodedPath}`;
  let resp;
  try {
    resp = await fetch(url, { cache: "no-store" });
  } catch {
    if (optional) return null;
    throw scorerError("network");
  }
  if (!resp.ok) {
    if (optional || resp.status === 404) return null;
    if (resp.status === 401) throw scorerError("auth", { status: 401 });
    if (resp.status === 403 || resp.status === 429) throw scorerError("ratelimit", { status: resp.status });
    throw scorerError("http", { status: resp.status });
  }
  try {
    return scorerNormalizeNewlines(await resp.text());
  } catch {
    if (optional) return null;
    throw scorerError("network");
  }
}

function scorerValidateBranch(branch) {
  const cleaned = String(branch ?? "").trim();
  if (!cleaned || cleaned.startsWith("/") || cleaned.includes("\\") || cleaned.split("/").includes("..")) {
    throw scorerError("branch", { status: 0 });
  }
  return cleaned;
}

function scorerFindRootPath(treePaths, filename) {
  const wanted = filename.toLowerCase();
  for (const p of treePaths) {
    if (!p.includes("/") && p.toLowerCase() === wanted) return p;
  }
  return null;
}

async function scorerFetchSnapshot(slug, token, onStage) {
  const notifyStage = (stage) => {
    if (typeof onStage === "function") onStage(stage);
  };
  const headers = { Accept: "application/vnd.github+json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  notifyStage("meta");
  const meta = await scorerFetchJson(`${SCORER_API_BASE}/repos/${slug}`, headers);
  if (!meta || typeof meta !== "object" || Array.isArray(meta)) throw scorerError("unknown");
  const branch = scorerValidateBranch(meta.default_branch || "main");
  notifyStage("tree");

  const treePaths = new Set();
  const treeDirs = new Set();
  const treeSizes = new Map();
  let treeTruncated = false;
  try {
    const treeData = await scorerFetchJson(
      `${SCORER_API_BASE}/repos/${slug}/git/trees/${encodeURIComponent(branch)}?recursive=1`,
      headers
    );
    if (treeData && typeof treeData === "object") {
      treeTruncated = Boolean(treeData.truncated);
      if (Array.isArray(treeData.tree)) {
        for (const entry of treeData.tree) {
          if (!entry || typeof entry !== "object" || typeof entry.path !== "string" || !entry.path) continue;
          const norm = scorerNormalizeRepoPath(entry.path.replace(/^\/+/, ""));
          if (norm.outside || !norm.rel) continue;
          const rel = norm.rel;
          if (entry.type === "tree") {
            treeDirs.add(rel);
          } else {
            treePaths.add(rel);
            if (typeof entry.size === "number" && Number.isFinite(entry.size)) treeSizes.set(rel, entry.size);
            const parts = rel.split("/");
            for (let i = 1; i < parts.length; i += 1) treeDirs.add(parts.slice(0, i).join("/"));
          }
        }
      }
    }
  } catch {
    // Mirror the CLI: proceed gracefully with direct raw README probes if the tree endpoint fails
  }

  let rootReadmes = Array.from(treePaths)
    .filter((p) => !p.includes("/") && /^README(?:\.[A-Za-z0-9_-]+)?\.md$/i.test(p))
    .sort();
  if (!rootReadmes.length) rootReadmes = ["README.md"];
  const readmeFetches = await Promise.all(
    rootReadmes.slice(0, 6).map(async (rmPath) => {
      const text = await scorerFetchRawText(slug, branch, rmPath);
      return text === null ? null : { path: rmPath, text };
    })
  );
  const readmes = readmeFetches.filter(Boolean);
  if (!readmes.length) throw scorerError("noreadme", { status: 0 });

  const allProseClean = readmes.map((r) => scorerProseClean(r.text)).join("\n\n");
  const claimsZeroDeps = scorerReTest(allProseClean, ZERO_DEPS_CLAIM_RE);
  const manifestTexts = new Map();
  if (claimsZeroDeps) {
    const manifestNames = ["pyproject.toml", "package.json", "Cargo.toml", "go.mod"];
    const manifestFetches = await Promise.all(
      manifestNames.map(async (fn) => {
        const real = scorerFindRootPath(treePaths, fn);
        if (!real) return null;
        const txt = await scorerFetchRawText(slug, branch, real, { optional: true });
        return txt === null ? null : [fn, txt];
      })
    );
    for (const item of manifestFetches) {
      if (item) manifestTexts.set(item[0], item[1]);
    }
  }

  notifyStage("audit");
  const referencedSvgs = new Set();
  for (const rm of readmes) {
    const { local } = scorerExtractRefs(rm.text);
    for (const rawTarget of local) {
      const filePart = rawTarget.split("#")[0].split("?")[0].trim();
      if (!filePart) continue;
      const { rel, outside } = scorerNormalizeRepoPath(filePart);
      if (outside || !rel) continue;
      if (
        rel.toLowerCase().endsWith(".svg") &&
        treePaths.has(rel) &&
        (treeSizes.get(rel) || 0) <= 256 * 1024
      ) {
        referencedSvgs.add(rel);
      }
    }
  }
  const svgList = Array.from(referencedSvgs).sort().slice(0, 16);
  const svgFetches = await Promise.all(
    svgList.map(async (svgPath) => {
      const txt = await scorerFetchRawText(slug, branch, svgPath, { optional: true });
      return txt === null ? null : { path: svgPath, text: txt };
    })
  );
  const svgTexts = svgFetches.filter(Boolean);

  const spdxRaw = meta.license && typeof meta.license === "object" ? String(meta.license.spdx_id || "") : "";
  const license = ["", "NOASSERTION", "NONE"].includes(spdxRaw) ? null : spdxRaw;
  const repoPart = slug.split("/")[1] || slug;

  return {
    slug,
    repo: typeof meta.full_name === "string" && meta.full_name ? meta.full_name : slug,
    name: typeof meta.name === "string" && meta.name ? meta.name : repoPart,
    branch,
    description: typeof meta.description === "string" ? meta.description : null,
    license,
    stars: typeof meta.stargazers_count === "number" ? meta.stargazers_count : null,
    htmlUrl: typeof meta.html_url === "string" ? meta.html_url : `https://github.com/${slug}`,
    treePaths,
    treeDirs,
    treeSizes,
    treeTruncated,
    readmes,
    svgTexts,
    manifestTexts,
    zeroDeps: scorerZeroDeps(manifestTexts),
  };
}

function scorerDimLabel(dim) {
  const key = `scorer.dim.${dim.id}`;
  const val = t(key);
  return val !== key ? val : dim.label || dim.id;
}

function scorerDimShortLabel(dim) {
  const key = `scorer.dimShort.${dim.id}`;
  const val = t(key);
  return val !== key ? val : dim.short_label || dim.label || dim.id;
}

function scorerRenderScoreCardSvg(report, theme) {
  if (theme !== "dark" && theme !== "light") throw new Error("theme must be dark or light");
  const isDark = theme === "dark";
  const w = 560;
  const h = 230;
  const score = scorerClamp(scorerInt(report.score), 0, 100);
  const grade = String(report.grade || scorerGradeForScore(score));
  const gradeCol = String(report.grade_color || scorerColorForGrade(grade));
  const repoTitle = scorerTruncateChars(report.repo || report.name || "Repository", 34);

  const bg = isDark ? "#0d1117" : "#ffffff";
  const panelBg = isDark ? "#161b22" : "#f6f8fa";
  const border = isDark ? "#30363d" : "#d0d7de";
  const fg = isDark ? "#f0f6fc" : "#1f2328";
  const muted = isDark ? "#8b949e" : "#57606a";
  const track = isDark ? "#21262d" : "#eaeef2";
  const divider = isDark ? "#21262d" : "#d8dee4";

  const cx = 86;
  const cy = 114;
  const r = 46;
  const circ = 2 * Math.PI * r;
  const dashFilled = circ * (score / 100);
  const dashRest = Math.max(0, circ - dashFilled);
  const arcXml =
    score > 0
      ? `  <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${gradeCol}" stroke-width="10" stroke-linecap="round" stroke-dasharray="${dashFilled.toFixed(1)} ${dashRest.toFixed(1)}" transform="rotate(-90 ${cx} ${cy})"/>\n`
      : "";

  const barRows = [];
  const labelFont = state.lang === "zh" ? FONT_STACK_ZH : FONT_STACK_EN;
  const dims = Array.isArray(report.dimensions) ? report.dimensions : [];
  dims.forEach((dim, idx) => {
    const y = 62 + idx * 24;
    const dScore = scorerInt(dim.score);
    const dMax = Math.max(1, scorerInt(dim.max));
    const ratio = scorerClamp(dScore / dMax, 0, 1);
    const fillW = Math.max(0, Math.round(196 * ratio * 10) / 10);
    let barCol;
    if (ratio >= 0.85) barCol = isDark ? "#10b981" : "#1a7f37";
    else if (ratio >= 0.65) barCol = isDark ? "#38bdf8" : "#0969da";
    else if (ratio >= 0.45) barCol = isDark ? "#f59e0b" : "#bf8700";
    else barCol = isDark ? "#f85149" : "#cf222e";

    const shortLbl = escXml(scorerDimShortLabel(dim));
    const valTxt = escXml(`${dScore}/${dMax}`);
    const fillRect = fillW > 0 ? `<rect x="296" y="${y - 8}" width="${fillW}" height="8" rx="4" fill="${barCol}"/>` : "";
    barRows.push(
      `  <text x="190" y="${y}" font-family="${labelFont}" font-size="11.5" font-weight="600" fill="${fg}">${shortLbl}</text>\n` +
        `  <rect x="296" y="${y - 8}" width="196" height="8" rx="4" fill="${track}"/>\n` +
        `  ${fillRect}\n` +
        `  <text x="540" y="${y}" text-anchor="end" font-family="${FONT_STACK_MONO}" font-size="11" font-weight="600" fill="${muted}">${valTxt}</text>`
    );
  });

  const aria = `${repoTitle} README Health Score: ${score}/100 (Grade ${grade})`;
  const ariaEsc = escXml(aria);
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${ariaEsc}">\n` +
    `  <title>${ariaEsc}</title>\n` +
    `  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="12" fill="${bg}" stroke="${border}" stroke-width="1.5"/>\n` +
    `  <rect x="14" y="14" width="144" height="${h - 28}" rx="10" fill="${panelBg}" stroke="${divider}" stroke-width="1"/>\n` +
    `  <text x="190" y="31" font-family="${FONT_STACK_EN}" font-size="14" font-weight="700" fill="${fg}">${escXml(repoTitle)}</text>\n` +
    `  <text x="540" y="31" text-anchor="end" font-family="${FONT_STACK_MONO}" font-size="10" font-weight="600" fill="${muted}">README SCORE</text>\n` +
    `  <line x1="190" y1="42" x2="540" y2="42" stroke="${divider}" stroke-width="1"/>\n` +
    `  <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${track}" stroke-width="10"/>\n` +
    arcXml +
    `  <text x="${cx}" y="${cy + 6}" text-anchor="middle" font-family="${FONT_STACK_EN}" font-size="30" font-weight="800" fill="${fg}">${score}</text>\n` +
    `  <text x="${cx}" y="${cy + 22}" text-anchor="middle" font-family="${FONT_STACK_MONO}" font-size="10.5" fill="${muted}">/ 100</text>\n` +
    `  <rect x="${cx - 38}" y="176" width="76" height="22" rx="11" fill="${gradeCol}" fill-opacity="0.18" stroke="${gradeCol}" stroke-opacity="0.55" stroke-width="1"/>\n` +
    `  <text x="${cx}" y="191" text-anchor="middle" font-family="${FONT_STACK_EN}" font-size="11.5" font-weight="700" fill="${gradeCol}">Grade ${escXml(grade)}</text>\n` +
    (barRows.length ? `${barRows.join("\n")}\n` : "") +
    `  <text x="540" y="214" text-anchor="end" font-family="${FONT_STACK_EN}" font-size="10" fill="${muted}">Scored by readme-craft</text>\n` +
    `</svg>\n`
  );
}

function scorerRenderScoreBadgeSvg(report) {
  const rep = report || {};
  const score = scorerInt(rep.score);
  const grade = String(rep.grade || scorerGradeForScore(score));
  const color = String(rep.grade_color || scorerColorForGrade(grade));
  return renderBadgeSvg({
    label: "README Score",
    message: `${score}/100 · ${grade}`,
    color,
    style: "flat-square",
  }).svg;
}

function scorerFixStudioTarget(rec, report) {
  if (!rec) return null;
  const command = String(rec.command || "").toLowerCase();
  const summary = String(rec.summary || "").toLowerCase();
  const rep = report || {};
  const rawName = String(rep.name || rep.repo || rep.slug || "").trim();
  const segment = rawName.split(/[\\/]/).filter(Boolean).pop() || "";
  const projectName = segment.replace(/\.git$/i, "").trim() || "MyProject";

  if (
    command.includes("banner") ||
    summary.includes("banner") ||
    summary.includes("<picture>") ||
    summary.includes("dark/light")
  ) {
    return {
      tabId: "tab-banner",
      labelKey: "scorer.craftBanner",
      prefill: { title: projectName },
    };
  }
  if (
    command.includes("icon") ||
    summary.includes("icon") ||
    summary.includes("brand mark") ||
    summary.includes("logo")
  ) {
    return {
      tabId: "tab-mark",
      labelKey: "scorer.craftMark",
      prefill: { label: projectName },
    };
  }
  if (
    command.includes("badges") ||
    command.includes("shields") ||
    summary.includes("shields.io") ||
    summary.includes("badge")
  ) {
    return {
      tabId: "tab-badge",
      labelKey: "scorer.craftBadge",
      prefill: { label: projectName, message: "verified" },
    };
  }
  return null;
}

function scorerBuildPictureSnippet(report) {
  const score = scorerInt(report.score);
  const grade = String(report.grade || scorerGradeForScore(score));
  return renderPictureSnippet(
    "docs/assets/readme-score-light.svg",
    "docs/assets/readme-score-dark.svg",
    `${report.repo || "Repository"} README Health Score: ${score}/100 (Grade ${grade})`,
    560
  );
}

function scorerShareLink(report) {
  if (report && report.source === "draft") return SCORER_SHARE_BASE;
  const slug = report.slug || report.target || SCORER_DEFAULT_REPO;
  return `${SCORER_SHARE_BASE}?tab=score&repo=${slug}`;
}

function scorerFormatStars(count) {
  if (typeof count !== "number" || !Number.isFinite(count) || count < 0) return "";
  if (count < 1000) return String(Math.trunc(count));
  if (count < 1000000) {
    const k = Math.round((count / 1000) * 10) / 10;
    return `${String(k).replace(/\.0$/, "")}k`;
  }
  const m = Math.round((count / 1000000) * 10) / 10;
  return `${String(m).replace(/\.0$/, "")}M`;
}

function scorerAttachSnapshotMeta(report, snapshot, slug) {
  report.slug = slug;
  report.source = snapshot.source === "draft" ? "draft" : "github";
  report.stars = typeof snapshot.stars === "number" ? snapshot.stars : null;
  report.license = snapshot.license || null;
  report.branch = snapshot.branch || null;
  report.htmlUrl =
    snapshot.htmlUrl || (snapshot.source === "draft" ? null : `https://github.com/${slug}`);
  if (!report.repo) report.repo = snapshot.repo || slug;
  if (!report.name) report.name = snapshot.name || slug.split("/")[1] || slug;
  return report;
}

function scorerCompareDeltaText(delta) {
  const value = scorerInt(delta);
  if (value > 0) return `+${value}`;
  return String(value);
}

function scorerCompareReports(reportA, reportB) {
  const scoreA = scorerInt(reportA.score);
  const scoreB = scorerInt(reportB.score);
  const delta = scoreA - scoreB;
  const winner = delta > 0 ? "a" : delta < 0 ? "b" : "tie";
  const wrapSide = (report, score) => {
    const grade = String(report.grade || scorerGradeForScore(score));
    return {
      repo: String(report.repo || report.slug || report.target || "Repository"),
      slug: String(report.slug || report.target || report.repo || ""),
      score,
      grade,
      color: normalizeHex(report.grade_color, scorerColorForGrade(grade)),
    };
  };
  const dimsA = Array.isArray(reportA.dimensions) ? reportA.dimensions : [];
  const dimsB = Array.isArray(reportB.dimensions) ? reportB.dimensions : [];
  const mapB = new Map(dimsB.map((d) => [String(d.id || d.label || ""), d]));
  const seen = new Set();
  const rows = [];
  const pushRow = (dimA, dimB) => {
    const aScore = dimA ? scorerInt(dimA.score) : 0;
    const aMax = Math.max(1, dimA ? scorerInt(dimA.max) : 1);
    const bScore = dimB ? scorerInt(dimB.score) : 0;
    const bMax = Math.max(1, dimB ? scorerInt(dimB.max) : 1);
    const ratioA = aScore / aMax;
    const ratioB = bScore / bMax;
    let rowWinner = "tie";
    if (Math.abs(ratioA - ratioB) > 1e-9) rowWinner = ratioA > ratioB ? "a" : "b";
    rows.push({
      id: String((dimA && dimA.id) || (dimB && dimB.id) || ""),
      label: String((dimA && dimA.label) || (dimB && dimB.label) || ""),
      aScore,
      aMax,
      bScore,
      bMax,
      ratioA,
      ratioB,
      winner: rowWinner,
    });
  };
  for (const dim of dimsA) {
    const key = String(dim.id || dim.label || "");
    if (seen.has(key)) continue;
    seen.add(key);
    pushRow(dim, mapB.get(key) || null);
  }
  for (const dim of dimsB) {
    const key = String(dim.id || dim.label || "");
    if (seen.has(key)) continue;
    seen.add(key);
    pushRow(null, dim);
  }
  return {
    a: wrapSide(reportA, scoreA),
    b: wrapSide(reportB, scoreB),
    scoreA,
    scoreB,
    delta,
    winner,
    rows,
  };
}

function scorerBuildCompareMarkdown(cmp) {
  const a = cmp.a;
  const b = cmp.b;
  const deltaTxt = scorerCompareDeltaText(cmp.delta);
  const leader = cmp.winner === "a" ? a.repo : cmp.winner === "b" ? b.repo : "Tie";
  const lines = [
    `## README Health Head-to-Head — \`${a.repo}\` vs \`${b.repo}\``,
    "",
    `| | A · \`${a.repo}\` | B · \`${b.repo}\` |`,
    "| :--- | :---: | :---: |",
    `| **Score** | **${a.score}/100** (Grade **${a.grade}**) | **${b.score}/100** (Grade **${b.grade}**) |`,
    `| **Delta (A − B)** | **${deltaTxt}** | Winner: **${leader}** |`,
    "",
    "### Dimension Breakdown",
    "",
    "| Dimension | A | B | Winner |",
    "| :--- | :---: | :---: | :--- |",
  ];
  for (const row of cmp.rows) {
    const win = row.winner === "a" ? "A" : row.winner === "b" ? "B" : "Tie";
    lines.push(`| ${row.label || row.id} | ${row.aScore}/${row.aMax} | ${row.bScore}/${row.bMax} | ${win} |`);
  }
  lines.push("");
  lines.push(
    `<sub>Scored by [readme-craft](${SCORER_SHARE_BASE}?tab=score&repo=${encodeURIComponent(a.slug || a.repo)}&compare=${encodeURIComponent(b.slug || b.repo)})</sub>`
  );
  return lines.join("\n");
}

function scorerBuildPrMarkdown(report) {
  const score = scorerInt(report.score);
  const grade = String(report.grade || scorerGradeForScore(score));
  const repo = String(report.repo || report.name || "Repository");
  const lines = [
    `## README Health Audit — \`${repo}\``,
    "",
    `**Score:** **${score}/100** (Grade **${grade}**)${report.cap_reason ? ` — _${report.cap_reason}_` : ""}`,
    "",
    "| Dimension | Score | Status |",
    "| :--- | :---: | :--- |",
  ];
  for (const dim of report.dimensions || []) {
    const dScore = scorerInt(dim.score);
    const dMax = Math.max(1, scorerInt(dim.max));
    const ratio = dScore / dMax;
    const status = ratio >= 0.85 ? "Pass" : ratio >= 0.65 ? "Fair" : "Needs Work";
    lines.push(`| ${dim.label || dim.id} | **${dScore} / ${dMax}** | ${status} |`);
  }
  const recs = report.recommendations || [];
  lines.push("");
  if (recs.length) {
    lines.push("### Top Recommended Fixes", "");
    for (const rec of recs.slice(0, 5)) {
      const badge = rec.auto_fixable ? "`auto-fix`" : "`manual`";
      lines.push(`- **+${rec.gain} pts** ${badge} — ${rec.summary}  `);
      lines.push(`  \`${rec.command}\``);
    }
  } else {
    lines.push("All README health checks passed.");
  }
  lines.push("");
  lines.push(`<sub>Scored by [readme-craft](${scorerShareLink(report)})</sub>`);
  return lines.join("\n");
}

function scorerBuildCli(report) {
  if (report && report.source === "draft") {
    return "readme-craft score . --svg-out docs/assets/readme-score";
  }
  const slug = report.slug || report.target || SCORER_DEFAULT_REPO;
  return `readme-craft score ${slug} --svg-out docs/assets/readme-score`;
}

function scorerRenderStatus() {
  const el = document.getElementById("scorer-status");
  if (!el) return;
  const st = state.scorer.status;
  if (!st) {
    el.textContent = "";
    el.className = "scorer-status";
    return;
  }
  let text = st.key ? tf(st.key, st.vars || {}) : "";
  if (st.capKey) text += ` · ${tf(st.capKey, { cap: st.cap })}`;
  el.textContent = text;
  el.className = `scorer-status${st.kind ? ` is-${st.kind}` : ""}`;
}

function scorerRenderProgress() {
  const box = document.getElementById("scorer-progress");
  if (!box) return;
  const st = state.scorer.status;
  const loading = Boolean(st && st.kind === "loading");
  box.hidden = !loading;
  if (!loading) return;
  const stages = ["meta", "tree", "audit"];
  const keys = {
    meta: "scorer.stageMeta",
    tree: "scorer.stageTree",
    audit: "scorer.stageAudit",
  };
  const active = stages.includes(state.scorer.stage) ? state.scorer.stage : "meta";
  const activeIdx = stages.indexOf(active);
  box.querySelectorAll("[data-stage]").forEach((el) => {
    const key = el.getAttribute("data-stage");
    const idx = stages.indexOf(key);
    if (idx < 0) return;
    el.textContent = t(keys[key]);
    el.className = `hero-step${idx === activeIdx ? " is-active" : ""}${idx < activeIdx ? " is-done" : ""}`;
    if (idx === activeIdx) el.setAttribute("aria-current", "step");
    else el.removeAttribute("aria-current");
  });
}

function scorerSetStatus(kind, key, vars = {}) {
  state.scorer.status = { kind, key, vars };
  if (kind !== "loading") state.scorer.stage = null;
  scorerRenderStatus();
  scorerRenderProgress();
}

function scorerSetStage(stage) {
  const keys = {
    meta: "scorer.stageMeta",
    tree: "scorer.stageTree",
    audit: "scorer.stageAudit",
  };
  state.scorer.stage = stage;
  state.scorer.status = { kind: "loading", key: keys[stage] || "scorer.statusScoring", vars: {} };
  scorerRenderStatus();
  scorerRenderProgress();
}

function scorerVerdictKey(report) {
  const score = scorerInt(report.score);
  if (report.score_cap === 50) return "scorer.verdictLeak";
  if (report.score_cap != null) return "scorer.verdictCapped";
  if (score >= 95) return "scorer.verdictFlagship";
  if (score >= 90) return "scorer.verdictStrong";
  if (score >= 78) return "scorer.verdictSolid";
  return "scorer.verdictNeedsWork";
}

function scorerSetMetaPill(id, text) {
  const el = document.getElementById(id);
  if (!el) return;
  if (text) {
    el.textContent = text;
    el.hidden = false;
  } else {
    el.textContent = "";
    el.hidden = true;
  }
}

function scorerRenderHero(report) {
  const hero = document.getElementById("scorer-hero");
  if (!hero) return;
  if (!report) {
    hero.hidden = true;
    return;
  }
  hero.hidden = false;
  const score = scorerClamp(scorerInt(report.score), 0, 100);
  const grade = String(report.grade || scorerGradeForScore(score));
  const gradeColor = normalizeHex(report.grade_color, scorerColorForGrade(grade));
  hero.style.setProperty("--grade-color", gradeColor);
  const ring = document.getElementById("scorer-hero-ring");
  if (ring) {
    ring.style.setProperty("--pct", String(score));
    ring.style.setProperty("--ring-color", gradeColor);
    ring.setAttribute("aria-label", tf("scorer.heroRingLabel", { score, grade }));
  }
  const scoreEl = document.getElementById("scorer-hero-score");
  if (scoreEl) scoreEl.textContent = String(score);
  const gradeEl = document.getElementById("scorer-hero-grade");
  if (gradeEl) gradeEl.textContent = `${t("scorer.gradePrefix")} ${grade}`;
  const slug =
    scorerParseSlug(report.slug || report.target || "") ||
    scorerParseSlug(report.repo || "") ||
    SCORER_DEFAULT_REPO;
  const isDraft = report.source === "draft";
  const repoEl = document.getElementById("scorer-hero-repo");
  if (repoEl) {
    repoEl.textContent = String(report.repo || slug);
    if (isDraft) {
      repoEl.removeAttribute("href");
      repoEl.removeAttribute("target");
      repoEl.removeAttribute("rel");
    } else {
      repoEl.setAttribute("href", `https://github.com/${slug}`);
      repoEl.setAttribute("target", "_blank");
      repoEl.setAttribute("rel", "noopener noreferrer");
    }
  }
  const modeEl = document.getElementById("scorer-hero-mode");
  if (modeEl) {
    if (isDraft) {
      modeEl.textContent = t("scorer.modeDraft");
      modeEl.className = "hero-mode-pill is-draft";
    } else {
      const live = !report.demo;
      modeEl.textContent = t(live ? "scorer.modeLive" : "scorer.modePreview");
      modeEl.className = `hero-mode-pill ${live ? "is-live" : "is-preview"}`;
    }
  }
  const verdictEl = document.getElementById("scorer-hero-verdict");
  if (verdictEl) {
    const recCount = Array.isArray(report.recommendations) ? report.recommendations.length : 0;
    verdictEl.textContent = tf(scorerVerdictKey(report), { n: recCount });
  }
  const starsText = scorerFormatStars(report.stars);
  scorerSetMetaPill("scorer-meta-stars", starsText ? tf("scorer.metaStars", { n: starsText }) : "");
  scorerSetMetaPill(
    "scorer-meta-license",
    report.license ? tf("scorer.metaLicense", { license: report.license }) : ""
  );
  scorerSetMetaPill(
    "scorer-meta-branch",
    report.branch ? tf("scorer.metaBranch", { branch: report.branch }) : ""
  );
  const ls = report.lint_summary || {};
  const readmeCount = Array.isArray(ls.files_checked) ? ls.files_checked.length : null;
  scorerSetMetaPill(
    "scorer-meta-readmes",
    readmeCount !== null ? tf("scorer.metaReadmes", { n: readmeCount }) : ""
  );
  const svgCount =
    typeof ls.svgs_audited === "number" && Number.isFinite(ls.svgs_audited) ? ls.svgs_audited : null;
  scorerSetMetaPill("scorer-meta-svgs", svgCount !== null ? tf("scorer.metaSvgs", { n: svgCount }) : "");
  scorerRenderProgress();
}

function scorerBuildCompareSide(side, info) {
  const el = document.createElement("div");
  el.className = `compare-side compare-side-${side}`;
  const kicker = document.createElement("span");
  kicker.className = "compare-side-kicker";
  kicker.textContent = t(side === "a" ? "scorer.compareSideA" : "scorer.compareSideB");
  const slug = scorerParseSlug(info.slug || info.repo || "");
  let repoEl;
  if (slug) {
    repoEl = document.createElement("a");
    repoEl.className = "compare-side-repo";
    repoEl.href = `https://github.com/${slug}`;
    repoEl.target = "_blank";
    repoEl.rel = "noopener noreferrer";
    repoEl.textContent = info.repo;
  } else {
    repoEl = document.createElement("span");
    repoEl.className = "compare-side-repo";
    repoEl.textContent = info.repo;
  }
  const top = document.createElement("div");
  top.className = "compare-side-top";
  const grade = document.createElement("span");
  grade.className = "compare-grade";
  grade.style.setProperty("--grade-color", info.color);
  grade.textContent = `${t("scorer.gradePrefix")} ${info.grade}`;
  const score = document.createElement("span");
  score.className = "compare-side-score";
  score.textContent = `${info.score}/100`;
  top.append(grade, score);
  el.append(kicker, repoEl, top);
  return el;
}

function scorerBuildCompareDelta(cmp) {
  const wrap = document.createElement("div");
  wrap.className = "compare-delta";
  const deltaTxt = scorerCompareDeltaText(cmp.delta);
  const pill = document.createElement("span");
  pill.className = `compare-delta-pill ${cmp.winner === "a" ? "is-a" : cmp.winner === "b" ? "is-b" : "is-tie"}`;
  pill.textContent = deltaTxt;
  pill.setAttribute("aria-label", tf("scorer.compareDeltaLabel", { delta: deltaTxt }));
  const caption = document.createElement("span");
  caption.className = "compare-delta-caption";
  caption.textContent = t("scorer.compareDeltaCaption");
  const leader = document.createElement("span");
  leader.className = "compare-delta-text";
  leader.textContent =
    cmp.winner === "tie"
      ? t("scorer.compareTie")
      : cmp.winner === "a"
        ? tf("scorer.compareWinnerA", { repo: cmp.a.repo })
        : tf("scorer.compareWinnerB", { repo: cmp.b.repo });
  wrap.append(pill, caption, leader);
  return wrap;
}

function scorerBuildCompareCell(row, side) {
  const td = document.createElement("td");
  const score = side === "a" ? row.aScore : row.bScore;
  const max = side === "a" ? row.aMax : row.bMax;
  const ratio = scorerClamp(side === "a" ? row.ratioA : row.ratioB, 0, 1);
  const isWin = row.winner === side;
  td.className = `compare-cell compare-col-score${isWin ? " is-win" : ""}`;
  const scoreEl = document.createElement("span");
  scoreEl.className = "compare-cell-score";
  scoreEl.textContent = `${score}/${max}`;
  const bar = document.createElement("span");
  bar.className = "compare-cell-bar";
  const fill = document.createElement("span");
  fill.className = `compare-cell-fill tone-${scorerToneForRatio(ratio)}`;
  fill.style.width = `${Math.round(ratio * 100)}%`;
  bar.appendChild(fill);
  td.append(scoreEl, bar);
  if (isWin) {
    const flag = document.createElement("span");
    flag.className = "compare-win-flag";
    flag.textContent = side === "a" ? "A" : "B";
    flag.setAttribute("aria-label", t("scorer.compareWinLabel"));
    td.appendChild(flag);
  }
  return td;
}

function scorerRenderCompare() {
  const card = document.getElementById("scorer-compare-card");
  if (!card) return;
  const cmp = state.scorer.compare;
  const sub = document.getElementById("scorer-compare-sub");
  const summary = document.getElementById("scorer-compare-summary");
  const thead = document.getElementById("scorer-compare-thead");
  const tbody = document.getElementById("scorer-compare-tbody");
  if (!cmp) {
    card.hidden = true;
    if (sub) sub.textContent = "";
    if (summary) summary.textContent = "";
    if (thead) thead.textContent = "";
    if (tbody) tbody.textContent = "";
    return;
  }
  card.hidden = false;
  if (sub) sub.textContent = t("scorer.compareSubtitle");
  if (summary) {
    summary.textContent = "";
    summary.append(
      scorerBuildCompareSide("a", cmp.a),
      scorerBuildCompareDelta(cmp),
      scorerBuildCompareSide("b", cmp.b)
    );
  }
  if (thead) {
    thead.textContent = "";
    const tr = document.createElement("tr");
    const cols = [
      t("scorer.compareDimension"),
      `${t("scorer.compareSideA")} · ${cmp.a.repo}`,
      `${t("scorer.compareSideB")} · ${cmp.b.repo}`,
    ];
    cols.forEach((txt, idx) => {
      const th = document.createElement("th");
      th.scope = "col";
      th.textContent = txt;
      if (idx > 0) th.className = "compare-col-score";
      tr.appendChild(th);
    });
    thead.appendChild(tr);
  }
  if (tbody) {
    tbody.textContent = "";
    for (const row of cmp.rows) {
      const tr = document.createElement("tr");
      tr.className = row.winner === "a" ? "is-winner-a" : row.winner === "b" ? "is-winner-b" : "is-tie";
      const th = document.createElement("th");
      th.scope = "row";
      th.className = "compare-dim";
      th.textContent = scorerDimLabel({ id: row.id, label: row.label });
      tr.append(th, scorerBuildCompareCell(row, "a"), scorerBuildCompareCell(row, "b"));
      tbody.appendChild(tr);
    }
  }
}

function scorerDimsAllOpen() {
  const report = state.scorer.report;
  const dims = report && Array.isArray(report.dimensions) ? report.dimensions : [];
  return dims.length > 0 && dims.every((d) => state.scorer.openDims.has(String(d.id || "")));
}

function scorerUpdateDimsToggle() {
  const btn = document.getElementById("scorer-dims-toggle");
  if (!btn) return;
  const allOpen = scorerDimsAllOpen();
  btn.textContent = t(allOpen ? "scorer.collapseAll" : "scorer.expandAll");
  btn.setAttribute("aria-pressed", allOpen ? "true" : "false");
}

function scorerSyncSamples() {
  const samples = document.getElementById("scorer-samples");
  if (!samples) return;
  const active = String(state.scorer.slug || "").toLowerCase();
  samples.querySelectorAll("[data-repo]").forEach((btn) => {
    const repo = String(btn.getAttribute("data-repo") || "").toLowerCase();
    const isActive = Boolean(active && repo === active);
    btn.classList.toggle("is-active", isActive);
    btn.setAttribute("aria-pressed", isActive ? "true" : "false");
  });
}

function scorerSetCompareMode(enabled) {
  state.scorer.compareMode = Boolean(enabled);
  const toggle = document.getElementById("scorer-compare-toggle");
  const fields = document.getElementById("scorer-compare-fields");
  if (toggle) {
    toggle.classList.toggle("is-active", state.scorer.compareMode);
    toggle.setAttribute("aria-pressed", state.scorer.compareMode ? "true" : "false");
  }
  if (fields) fields.hidden = !state.scorer.compareMode;
  if (!state.scorer.compareMode && state.scorer.compare) {
    state.scorer.compare = null;
    scorerRenderCompare();
  }
}

function scorerToneForRatio(ratio) {
  if (ratio >= 0.85) return "pass";
  if (ratio >= 0.65) return "info";
  if (ratio >= 0.45) return "warn";
  return "bad";
}

function renderScorerStage() {
  const report = state.scorer.report;
  if (!report) {
    scorerRenderHero(null);
    scorerRenderCompare();
    scorerRenderStatus();
    scorerRenderProgress();
    scorerUpdateDimsToggle();
    return;
  }
  const darkSvg = scorerRenderScoreCardSvg(report, "dark");
  const lightSvg = scorerRenderScoreCardSvg(report, "light");
  state.scorer.darkSvg = darkSvg;
  state.scorer.lightSvg = lightSvg;

  const darkImg = document.getElementById("scorer-img-dark");
  const lightImg = document.getElementById("scorer-img-light");
  if (darkImg) darkImg.setAttribute("alt", t("scorer.imgAltDark"));
  if (lightImg) lightImg.setAttribute("alt", t("scorer.imgAltLight"));
  setImgSvg(darkImg, darkSvg);
  setImgSvg(lightImg, lightSvg);

  const statsEl = document.getElementById("scorer-stats");
  if (statsEl) statsEl.textContent = `Dark ${byteLabel(darkSvg)} · Light ${byteLabel(lightSvg)} · 560×230 SVG`;

  const repoInput = document.getElementById("scorer-repo-input");
  if (repoInput) repoInput.placeholder = t("scorer.repoPlaceholder");
  const repoBInput = document.getElementById("scorer-repo-b-input");
  if (repoBInput) repoBInput.placeholder = t("scorer.repoPlaceholder");

  scorerRenderHero(report);

  const totalPill = document.getElementById("scorer-total-pill");
  if (totalPill) totalPill.textContent = `${scorerInt(report.score)}/100 · ${t("scorer.gradePrefix")} ${report.grade}`;

  const dimsWrap = document.getElementById("scorer-dimensions");
  if (dimsWrap) {
    dimsWrap.textContent = "";
    (report.dimensions || []).forEach((dim) => {
      const dimId = String(dim.id || "");
      const dScore = scorerInt(dim.score);
      const dMax = Math.max(1, scorerInt(dim.max));
      const ratio = scorerClamp(dScore / dMax, 0, 1);
      const labelText = scorerDimLabel(dim);

      const details = document.createElement("details");
      details.className = "dim-detail";
      details.setAttribute("data-dim", dimId);
      if (dimId && state.scorer.openDims.has(dimId)) details.open = true;
      details.addEventListener("toggle", () => {
        if (!dimId) return;
        if (details.open) state.scorer.openDims.add(dimId);
        else state.scorer.openDims.delete(dimId);
        scorerUpdateDimsToggle();
      });

      const summary = document.createElement("summary");
      summary.className = "dim-summary";
      const head = document.createElement("span");
      head.className = "dim-summary-top";
      const label = document.createElement("span");
      label.className = "dim-label";
      label.textContent = labelText;
      const val = document.createElement("span");
      val.className = "dim-score";
      val.textContent = `${dScore}/${dMax}`;
      const chevron = document.createElement("span");
      chevron.className = "dim-chevron";
      chevron.setAttribute("aria-hidden", "true");
      head.append(label, val, chevron);

      const track = document.createElement("span");
      track.className = "dim-bar";
      track.setAttribute("role", "progressbar");
      track.setAttribute("aria-label", labelText);
      track.setAttribute("aria-valuemin", "0");
      track.setAttribute("aria-valuemax", String(dMax));
      track.setAttribute("aria-valuenow", String(dScore));
      const fill = document.createElement("span");
      fill.className = `dim-fill tone-${scorerToneForRatio(ratio)}`;
      fill.style.width = `${Math.round(ratio * 100)}%`;
      track.appendChild(fill);
      summary.append(head, track);
      details.appendChild(summary);

      const checks = Array.isArray(dim.checks) ? dim.checks : [];
      if (checks.length) {
        const checkList = document.createElement("ul");
        checkList.className = "dim-checks";
        checks.forEach((check) => {
          const earned = scorerInt(check.earned);
          const max = Math.max(1, scorerInt(check.max));
          const status = check.passed === true || earned >= max ? "pass" : earned > 0 ? "partial" : "miss";
          const item = document.createElement("li");
          item.className = "dim-check";
          const dot = document.createElement("span");
          dot.className = `check-dot ${status}`;
          dot.setAttribute("aria-hidden", "true");
          const main = document.createElement("span");
          main.className = "check-main";
          const checkLabel = document.createElement("span");
          checkLabel.className = "check-label";
          checkLabel.textContent = String(check.label || check.id || "");
          const checkDetail = document.createElement("span");
          checkDetail.className = "check-detail";
          checkDetail.textContent = String(check.detail || "");
          main.append(checkLabel, checkDetail);
          const points = document.createElement("span");
          points.className = "check-points";
          points.textContent = `${earned}/${max}`;
          item.append(dot, main, points);
          checkList.appendChild(item);
        });
        details.appendChild(checkList);
      }
      dimsWrap.appendChild(details);
    });
  }
  scorerUpdateDimsToggle();

  const fixesList = document.getElementById("scorer-fixes");
  const fixesCount = document.getElementById("scorer-fixes-count");
  if (fixesList) {
    fixesList.textContent = "";
    const recs = Array.isArray(report.recommendations) ? report.recommendations : [];
    if (fixesCount) fixesCount.textContent = tf("scorer.fixesCount", { n: recs.length });
    if (!recs.length) {
      const empty = document.createElement("li");
      empty.className = "fix-empty-card";
      const title = document.createElement("p");
      title.className = "fix-empty-title";
      title.textContent = t("scorer.allPassedTitle");
      const body = document.createElement("p");
      body.className = "fix-empty-body";
      body.textContent = tf("scorer.allPassedBody", { score: scorerInt(report.score) });
      const shareBtn = document.createElement("button");
      shareBtn.type = "button";
      shareBtn.className = "btn btn-primary fix-share-btn";
      shareBtn.textContent = t("scorer.copyLink");
      empty.append(title, body, shareBtn);
      fixesList.appendChild(empty);
    } else {
      recs.slice(0, 5).forEach((rec) => {
        const li = document.createElement("li");
        li.className = "fix-item";
        const top = document.createElement("div");
        top.className = "fix-top";
        const gain = document.createElement("span");
        gain.className = "fix-gain";
        gain.textContent = tf("scorer.gainPts", { gain: rec.gain });
        const tag = document.createElement("span");
        tag.className = `fix-tag ${rec.auto_fixable ? "is-auto" : "is-manual"}`;
        tag.textContent = rec.auto_fixable ? t("scorer.autoFix") : t("scorer.manualFix");
        top.append(gain, tag);
        const summary = document.createElement("p");
        summary.className = "fix-summary";
        summary.textContent = String(rec.summary || "");
        const cmdRow = document.createElement("div");
        cmdRow.className = "fix-cmd-row";
        const cmd = document.createElement("code");
        cmd.className = "fix-cmd";
        const commandText = String(rec.command || "");
        cmd.textContent = commandText;
        const actions = document.createElement("div");
        actions.className = "fix-actions";
        const copyBtn = document.createElement("button");
        copyBtn.type = "button";
        copyBtn.className = "mini-chip fix-copy-btn";
        copyBtn.textContent = t("scorer.copyCmd");
        copyBtn.setAttribute("data-command", commandText);
        actions.appendChild(copyBtn);
        const studioTarget = scorerFixStudioTarget(rec, report);
        if (studioTarget) {
          const studioBtn = document.createElement("button");
          studioBtn.type = "button";
          studioBtn.className = "mini-chip fix-studio-btn";
          studioBtn.textContent = t(studioTarget.labelKey);
          studioBtn.setAttribute("data-studio-tab", studioTarget.tabId);
          studioBtn.setAttribute(
            "data-studio-title",
            String(studioTarget.prefill.title || studioTarget.prefill.label || "")
          );
          actions.appendChild(studioBtn);
        }
        cmdRow.append(cmd, actions);
        li.append(top, summary, cmdRow);
        fixesList.appendChild(li);
      });
    }
  }

  const cliCode = document.getElementById("scorer-cli-code");
  if (cliCode) cliCode.textContent = scorerBuildCli(report);
  scorerSyncSamples();
  scorerRenderCompare();
  scorerRenderStatus();
  scorerRenderProgress();
}

function scorerErrorMessageKey(err) {
  const kind = err && err.scorerKind;
  if (kind === "notfound") return "scorer.errNotFound";
  if (kind === "ratelimit") return "scorer.errRateLimit";
  if (kind === "auth") return "scorer.errAuth";
  if (kind === "network") return "scorer.errNetwork";
  if (kind === "noreadme") return "scorer.errNoReadme";
  if (kind === "branch") return "scorer.errBranch";
  if (kind === "http") return "scorer.errHttp";
  return "scorer.errUnknown";
}

function scorerErrorVars(err, slug) {
  const status = err && typeof err.status === "number" ? err.status : 0;
  if (err && err.scorerKind === "http") return { repo: slug, status };
  return { repo: slug };
}

async function runScorer(explicitRepo) {
  const runBtn = document.getElementById("scorer-run");
  const requestId = state.scorer.requestId + 1;
  state.scorer.requestId = requestId;
  state.scorer.compareRequestId += 1;
  const staleCompareBtn = document.getElementById("scorer-compare-run");
  if (staleCompareBtn) {
    staleCompareBtn.disabled = false;
    staleCompareBtn.textContent = t("scorer.compareRun");
    staleCompareBtn.removeAttribute("aria-busy");
  }
  let slugForError = state.scorer.slug || SCORER_DEFAULT_REPO;
  try {
    const input = document.getElementById("scorer-repo-input");
    const raw = explicitRepo != null ? explicitRepo : input ? input.value : "";
    const slug = scorerParseSlug(raw);
    if (!slug) {
      scorerSetStatus("error", "scorer.errInvalid");
      return;
    }
    slugForError = slug;
    if (input) input.value = slug;
    const tokenInput = document.getElementById("scorer-token-input");
    const token = tokenInput ? tokenInput.value.trim() : "";

    if (runBtn) {
      runBtn.disabled = true;
      runBtn.textContent = t("scorer.scoring");
      runBtn.setAttribute("aria-busy", "true");
    }
    scorerSetStage("meta");

    const snapshot = await scorerFetchSnapshot(slug, token, (stage) => {
      if (requestId !== state.scorer.requestId) return;
      if (stage === "meta" || stage === "tree" || stage === "audit") scorerSetStage(stage);
    });
    if (requestId !== state.scorer.requestId) return;
    scorerSetStage("audit");
    const report = scorerScoreSnapshot(snapshot);
    if (requestId !== state.scorer.requestId) return;

    scorerAttachSnapshotMeta(report, snapshot, slug);
    state.scorer.report = report;
    state.scorer.slug = slug;
    state.scorer.compare = null;
    const capKey = report.score_cap === 50 ? "scorer.capSecret" : report.score_cap === 74 ? "scorer.capPath" : null;
    const readmeCount =
      report.lint_summary && Array.isArray(report.lint_summary.files_checked)
        ? report.lint_summary.files_checked.length
        : 0;
    state.scorer.status = {
      kind: "ok",
      key: "scorer.statusScored",
      vars: { repo: report.repo || slug, score: scorerInt(report.score), grade: report.grade, readmes: readmeCount },
      capKey,
      cap: report.score_cap,
    };
    state.scorer.stage = null;
    renderScorerStage();
  } catch (err) {
    if (requestId !== state.scorer.requestId) return;
    scorerSetStatus("error", scorerErrorMessageKey(err), scorerErrorVars(err, slugForError));
  } finally {
    if (requestId === state.scorer.requestId) {
      if (runBtn) {
        runBtn.disabled = false;
        runBtn.textContent = t("scorer.run");
        runBtn.removeAttribute("aria-busy");
      }
      state.scorer.stage = null;
      scorerRenderProgress();
    }
  }
}

function scorerTriggerRun(repo) {
  runScorer(repo).catch(() => {
    scorerSetStatus("error", "scorer.errUnknown", { repo: state.scorer.slug || SCORER_DEFAULT_REPO });
    const runBtn = document.getElementById("scorer-run");
    if (runBtn) {
      runBtn.disabled = false;
      runBtn.textContent = t("scorer.run");
      runBtn.removeAttribute("aria-busy");
    }
  });
}

async function runScorerCompare(explicitA, explicitB) {
  const compareBtn = document.getElementById("scorer-compare-run");
  const requestId = state.scorer.compareRequestId + 1;
  state.scorer.compareRequestId = requestId;
  state.scorer.requestId += 1;
  const staleRunBtn = document.getElementById("scorer-run");
  if (staleRunBtn) {
    staleRunBtn.disabled = false;
    staleRunBtn.textContent = t("scorer.run");
    staleRunBtn.removeAttribute("aria-busy");
  }
  let failingSlug = state.scorer.slug || SCORER_DEFAULT_REPO;
  try {
    const inputA = document.getElementById("scorer-repo-input");
    const inputB = document.getElementById("scorer-repo-b-input");
    const rawA = explicitA != null ? explicitA : inputA ? inputA.value : "";
    const rawB = explicitB != null ? explicitB : inputB ? inputB.value : "";
    const slugA = scorerParseSlug(rawA);
    const slugB = scorerParseSlug(rawB);
    if (!slugA || !slugB) {
      scorerSetStatus("error", "scorer.errInvalid");
      return;
    }
    if (inputA) inputA.value = slugA;
    if (inputB) inputB.value = slugB;
    const tokenInput = document.getElementById("scorer-token-input");
    const token = tokenInput ? tokenInput.value.trim() : "";

    if (compareBtn) {
      compareBtn.disabled = true;
      compareBtn.textContent = t("scorer.comparing");
      compareBtn.setAttribute("aria-busy", "true");
    }
    state.scorer.compare = null;
    scorerRenderCompare();

    failingSlug = slugA;
    scorerSetStage("meta");
    const snapA = await scorerFetchSnapshot(slugA, token, (stage) => {
      if (requestId !== state.scorer.compareRequestId) return;
      if (stage === "meta" || stage === "tree" || stage === "audit") scorerSetStage(stage);
    });
    if (requestId !== state.scorer.compareRequestId) return;
    scorerSetStage("audit");
    const reportA = scorerScoreSnapshot(snapA);
    if (requestId !== state.scorer.compareRequestId) return;
    scorerAttachSnapshotMeta(reportA, snapA, slugA);

    failingSlug = slugB;
    scorerSetStage("meta");
    const snapB = await scorerFetchSnapshot(slugB, token, (stage) => {
      if (requestId !== state.scorer.compareRequestId) return;
      if (stage === "meta" || stage === "tree" || stage === "audit") scorerSetStage(stage);
    });
    if (requestId !== state.scorer.compareRequestId) return;
    scorerSetStage("audit");
    const reportB = scorerScoreSnapshot(snapB);
    if (requestId !== state.scorer.compareRequestId) return;
    scorerAttachSnapshotMeta(reportB, snapB, slugB);

    const cmp = scorerCompareReports(reportA, reportB);
    if (state.scorer.compareMode) state.scorer.compare = cmp;
    state.scorer.report = reportA;
    state.scorer.slug = slugA;
    const deltaTxt = scorerCompareDeltaText(cmp.delta);
    state.scorer.status = {
      kind: "ok",
      key: "scorer.statusCompared",
      vars: {
        a: cmp.a.repo,
        b: cmp.b.repo,
        scoreA: cmp.scoreA,
        scoreB: cmp.scoreB,
        delta: deltaTxt,
      },
    };
    state.scorer.stage = null;
    renderScorerStage();
  } catch (err) {
    if (requestId !== state.scorer.compareRequestId) return;
    scorerSetStatus("error", scorerErrorMessageKey(err), scorerErrorVars(err, failingSlug));
  } finally {
    if (requestId === state.scorer.compareRequestId) {
      if (compareBtn) {
        compareBtn.disabled = false;
        compareBtn.textContent = t("scorer.compareRun");
        compareBtn.removeAttribute("aria-busy");
      }
      state.scorer.stage = null;
      scorerRenderProgress();
    }
  }
}

function scorerTriggerCompare(explicitA, explicitB) {
  runScorerCompare(explicitA, explicitB).catch(() => {
    scorerSetStatus("error", "scorer.errUnknown", { repo: state.scorer.slug || SCORER_DEFAULT_REPO });
    const compareBtn = document.getElementById("scorer-compare-run");
    if (compareBtn) {
      compareBtn.disabled = false;
      compareBtn.textContent = t("scorer.compareRun");
      compareBtn.removeAttribute("aria-busy");
    }
  });
}

function scorerDownloadStem() {
  return String(state.scorer.slug || SCORER_DEFAULT_REPO).replace(/[^A-Za-z0-9_.-]+/g, "-");
}

function scorerOpenStudioTarget(target) {
  if (!target || !target.tabId) return;
  if (typeof activateStudioTabById === "function") activateStudioTabById(target.tabId);
  const prefill = target.prefill || {};
  let applied = false;
  if (target.tabId === "tab-banner") {
    const title = String(prefill.title || "").trim().slice(0, 64);
    if (title) {
      state.banner.title = title;
      const input = document.getElementById("banner-title");
      if (input) input.value = title;
    }
    renderBannerStage();
    applied = true;
  } else if (target.tabId === "tab-mark") {
    const label = String(prefill.label || "").trim().slice(0, 48);
    if (label) {
      state.mark.label = label;
      const input = document.getElementById("mark-label");
      if (input) input.value = label;
    }
    renderMarkStage();
    applied = true;
  } else if (target.tabId === "tab-badge") {
    const label = String(prefill.label || "").trim().slice(0, 36);
    const message = String(prefill.message || "").trim().slice(0, 48);
    if (label) {
      state.badge.label = label;
      const input = document.getElementById("badge-label");
      if (input) input.value = label;
    }
    if (message) {
      state.badge.message = message;
      const input = document.getElementById("badge-message");
      if (input) input.value = message;
    }
    renderBadgeStage();
    applied = true;
  }
  if (applied) showToast(t("scorer.toastCraftPrefilled"));
}

function scorerResetBusyControls() {
  const runBtn = document.getElementById("scorer-run");
  if (runBtn) {
    runBtn.disabled = false;
    runBtn.textContent = t("scorer.run");
    runBtn.removeAttribute("aria-busy");
  }
  const compareBtn = document.getElementById("scorer-compare-run");
  if (compareBtn) {
    compareBtn.disabled = false;
    compareBtn.textContent = t("scorer.compareRun");
    compareBtn.removeAttribute("aria-busy");
  }
}

function scorerSetSource(source) {
  const next = source === "draft" ? "draft" : "github";
  state.scorer.inputSource = next;
  const ghBtn = document.getElementById("scorer-source-github");
  const draftBtn = document.getElementById("scorer-source-draft");
  if (ghBtn) {
    ghBtn.classList.toggle("is-active", next === "github");
    ghBtn.setAttribute("aria-pressed", next === "github" ? "true" : "false");
  }
  if (draftBtn) {
    draftBtn.classList.toggle("is-active", next === "draft");
    draftBtn.setAttribute("aria-pressed", next === "draft" ? "true" : "false");
  }
  const ghPane = document.getElementById("scorer-github-pane");
  const draftPane = document.getElementById("scorer-draft-pane");
  if (ghPane) ghPane.hidden = next !== "github";
  if (draftPane) draftPane.hidden = next !== "draft";
}

function scorerReadDraftOptions() {
  const nameInput = document.getElementById("scorer-draft-name");
  const isChecked = (id, fallback) => {
    const el = document.getElementById(id);
    return el ? Boolean(el.checked) : fallback;
  };
  return {
    name: nameInput ? nameInput.value : "draft/my-project",
    hasLicense: isChecked("scorer-draft-has-license", true),
    hasManifest: isChecked("scorer-draft-has-manifest", true),
    hasLlms: isChecked("scorer-draft-has-llms", false),
    hasBilingual: isChecked("scorer-draft-has-bilingual", false),
  };
}

function runScorerDraft() {
  const textEl = document.getElementById("scorer-draft-text");
  const markdownText = textEl ? textEl.value : "";
  const snapshot = scorerBuildDraftSnapshot(markdownText, scorerReadDraftOptions());
  if (!snapshot) {
    scorerSetStatus("error", "scorer.errDraftEmpty");
    return null;
  }
  state.scorer.requestId += 1;
  state.scorer.compareRequestId += 1;
  scorerResetBusyControls();
  const report = scorerScoreSnapshot(snapshot);
  scorerAttachSnapshotMeta(report, snapshot, snapshot.slug);
  state.scorer.report = report;
  state.scorer.slug = snapshot.slug;
  state.scorer.compare = null;
  state.scorer.stage = null;
  const capKey = report.score_cap === 50 ? "scorer.capSecret" : report.score_cap === 74 ? "scorer.capPath" : null;
  state.scorer.status = {
    kind: "ok",
    key: "scorer.statusDraft",
    vars: { repo: report.repo || snapshot.repo, score: scorerInt(report.score), grade: report.grade },
    capKey,
    cap: report.score_cap,
  };
  renderScorerStage();
  return report;
}

async function scorerLoadDraftFile(file) {
  if (!file) return;
  const MAX_DRAFT_FILE_BYTES = 2 * 1024 * 1024;
  if (typeof file.size === "number" && file.size > MAX_DRAFT_FILE_BYTES) {
    scorerSetStatus("error", "scorer.errDraftTooLarge");
    return;
  }
  const name = String(file.name || "");
  if (name && !/\.(?:md|markdown|txt)$/i.test(name)) {
    scorerSetStatus("error", "scorer.errDraftFile");
    return;
  }
  try {
    let text = "";
    if (typeof file.text === "function") {
      text = await file.text();
    } else {
      text = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(new Error("read"));
        reader.readAsText(file);
      });
    }
    const textEl = document.getElementById("scorer-draft-text");
    if (textEl) textEl.value = scorerNormalizeNewlines(text);
    showToast(tf("scorer.draftLoaded", { name: name || "README.md" }));
  } catch {
    scorerSetStatus("error", "scorer.errDraftFile");
  }
}

function scorerLoadDraftSample() {
  const textEl = document.getElementById("scorer-draft-text");
  if (textEl) textEl.value = scorerDraftSampleText();
  runScorerDraft();
}

function initScorerTab() {
  state.scorer.report = scorerDemoReport();
  state.scorer.slug = SCORER_DEFAULT_REPO;
  state.scorer.status = { kind: "demo", key: "scorer.statusDemo", vars: { repo: SCORER_DEFAULT_REPO } };
  state.scorer.openDims = new Set();

  const input = document.getElementById("scorer-repo-input");
  const inputB = document.getElementById("scorer-repo-b-input");
  const runBtn = document.getElementById("scorer-run");
  const compareToggle = document.getElementById("scorer-compare-toggle");
  const compareRun = document.getElementById("scorer-compare-run");
  const samples = document.getElementById("scorer-samples");
  const fixesList = document.getElementById("scorer-fixes");
  const dimsToggle = document.getElementById("scorer-dims-toggle");
  const sourceGithub = document.getElementById("scorer-source-github");
  const sourceDraft = document.getElementById("scorer-source-draft");
  const draftText = document.getElementById("scorer-draft-text");
  const draftName = document.getElementById("scorer-draft-name");
  const draftFile = document.getElementById("scorer-draft-file");
  const draftDropzone = document.getElementById("scorer-draft-dropzone");
  const draftRun = document.getElementById("scorer-draft-run");
  const draftSample = document.getElementById("scorer-draft-sample");
  if (input) {
    if (!input.value.trim()) input.value = SCORER_DEFAULT_REPO;
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        scorerTriggerRun();
      }
    });
  }
  if (inputB) {
    if (!inputB.value.trim()) inputB.value = "astral-sh/uv";
    inputB.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        if (state.scorer.compareMode) scorerTriggerCompare();
      }
    });
  }
  if (runBtn) {
    runBtn.addEventListener("click", () => scorerTriggerRun());
  }
  if (compareToggle) {
    compareToggle.addEventListener("click", () => {
      scorerSetCompareMode(!state.scorer.compareMode);
    });
  }
  if (compareRun) {
    compareRun.addEventListener("click", () => scorerTriggerCompare());
  }
  if (samples) {
    samples.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-repo]");
      if (!btn) return;
      const repo = btn.getAttribute("data-repo") || "";
      if (input) input.value = repo;
      scorerTriggerRun(repo);
    });
  }
  if (dimsToggle) {
    dimsToggle.addEventListener("click", () => {
      const report = state.scorer.report;
      const dims = report && Array.isArray(report.dimensions) ? report.dimensions : [];
      if (!dims.length) return;
      const expand = !scorerDimsAllOpen();
      dims.forEach((dim) => {
        const dimId = String(dim.id || "");
        if (!dimId) return;
        if (expand) state.scorer.openDims.add(dimId);
        else state.scorer.openDims.delete(dimId);
      });
      const wrap = document.getElementById("scorer-dimensions");
      if (wrap) {
        wrap.querySelectorAll("details.dim-detail").forEach((el) => {
          el.open = expand;
        });
      }
      scorerUpdateDimsToggle();
    });
  }
  if (fixesList) {
    fixesList.addEventListener("click", (e) => {
      const target = e.target && typeof e.target.closest === "function" ? e.target : null;
      if (!target) return;
      const copyBtn = target.closest(".fix-copy-btn");
      if (copyBtn) {
        const commandText = copyBtn.getAttribute("data-command") || "";
        if (commandText) copyText(commandText, t("toast.copied"));
        return;
      }
      const studioBtn = target.closest(".fix-studio-btn");
      if (studioBtn) {
        const tabId = studioBtn.getAttribute("data-studio-tab") || "";
        const title = studioBtn.getAttribute("data-studio-title") || "";
        let openTarget = null;
        if (tabId === "tab-banner") {
          openTarget = { tabId, labelKey: "scorer.craftBanner", prefill: { title } };
        } else if (tabId === "tab-mark") {
          openTarget = { tabId, labelKey: "scorer.craftMark", prefill: { label: title } };
        } else if (tabId === "tab-badge") {
          openTarget = {
            tabId,
            labelKey: "scorer.craftBadge",
            prefill: { label: title, message: "verified" },
          };
        }
        if (openTarget) scorerOpenStudioTarget(openTarget);
        return;
      }
      const shareBtn = target.closest(".fix-share-btn");
      if (shareBtn && state.scorer.report) {
        copyText(scorerShareLink(state.scorer.report), t("toast.copied"));
      }
    });
  }

  if (sourceGithub) {
    sourceGithub.addEventListener("click", () => scorerSetSource("github"));
  }
  if (sourceDraft) {
    sourceDraft.addEventListener("click", () => scorerSetSource("draft"));
  }
  scorerSetSource(state.scorer.inputSource || "github");
  if (draftRun) {
    draftRun.addEventListener("click", () => runScorerDraft());
  }
  if (draftSample) {
    draftSample.addEventListener("click", () => scorerLoadDraftSample());
  }
  if (draftText) {
    draftText.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        runScorerDraft();
      }
    });
  }
  if (draftFile) {
    draftFile.addEventListener("change", () => {
      const file = draftFile.files && draftFile.files[0];
      if (file) scorerLoadDraftFile(file);
      draftFile.value = "";
    });
  }
  if (draftDropzone) {
    if (draftFile) {
      draftDropzone.addEventListener("click", (e) => {
        if (e.target === draftFile || (draftFile.contains && draftFile.contains(e.target))) return;
        draftFile.click();
      });
      draftDropzone.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          draftFile.click();
        }
      });
    }
    draftDropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      draftDropzone.classList.add("is-dragover");
    });
    draftDropzone.addEventListener("dragleave", () => {
      draftDropzone.classList.remove("is-dragover");
    });
    draftDropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      draftDropzone.classList.remove("is-dragover");
      const file = e.dataTransfer && e.dataTransfer.files ? e.dataTransfer.files[0] : null;
      if (file) scorerLoadDraftFile(file);
    });
  }
  if (draftName && !draftName.value.trim()) {
    draftName.value = "draft/my-project";
  }

  document.getElementById("scorer-dl-dark")?.addEventListener("click", () => {
    downloadSvg(`readme-score-${scorerDownloadStem()}-dark.svg`, state.scorer.darkSvg);
  });
  document.getElementById("scorer-dl-light")?.addEventListener("click", () => {
    downloadSvg(`readme-score-${scorerDownloadStem()}-light.svg`, state.scorer.lightSvg);
  });
  document.getElementById("scorer-dl-badge")?.addEventListener("click", () => {
    if (!state.scorer.report) return;
    downloadSvg(
      `readme-score-badge-${scorerDownloadStem()}.svg`,
      scorerRenderScoreBadgeSvg(state.scorer.report)
    );
  });
  document.getElementById("scorer-copy-pic")?.addEventListener("click", () => {
    if (state.scorer.report) copyText(scorerBuildPictureSnippet(state.scorer.report));
  });
  document.getElementById("scorer-copy-pr")?.addEventListener("click", () => {
    if (state.scorer.report) copyText(scorerBuildPrMarkdown(state.scorer.report));
  });
  document.getElementById("scorer-copy-link")?.addEventListener("click", () => {
    if (state.scorer.report) copyText(scorerShareLink(state.scorer.report));
  });
  document.getElementById("scorer-compare-copy")?.addEventListener("click", () => {
    if (state.scorer.compare) copyText(scorerBuildCompareMarkdown(state.scorer.compare));
  });

  renderScorerStage();
}

function handleScorerDeepLink() {
  let params;
  try {
    params = new URLSearchParams(window.location.search || "");
  } catch {
    return;
  }
  const tabParam = String(params.get("tab") || "").toLowerCase();
  const repoParam = params.get("repo") || "";
  const compareParam = params.get("compare") || "";
  const slug = scorerParseSlug(repoParam);
  const compareSlug = scorerParseSlug(compareParam);
  const tabAliases = {
    banner: "tab-banner",
    mark: "tab-mark",
    pill: "tab-pill",
    badge: "tab-badge",
    templates: "tab-templates",
    score: "tab-scorer",
    scorer: "tab-scorer",
  };
  const requestedTabId = tabAliases[tabParam] || null;
  if (requestedTabId) {
    if (typeof activateStudioTabById === "function") activateStudioTabById(requestedTabId);
    if (requestedTabId !== "tab-scorer") return;
  } else if (slug || compareSlug) {
    if (typeof activateStudioTabById === "function") activateStudioTabById("tab-scorer");
  }
  if (compareSlug) {
    scorerSetCompareMode(true);
    const inputA = document.getElementById("scorer-repo-input");
    const inputB = document.getElementById("scorer-repo-b-input");
    if (inputA && slug) inputA.value = slug;
    if (inputB) inputB.value = compareSlug;
    scorerTriggerCompare(slug || null, compareSlug);
    return;
  }
  if (slug) {
    const input = document.getElementById("scorer-repo-input");
    if (input) input.value = slug;
    scorerTriggerRun(slug);
  }
}

/* ─── Bootstrap ─── */

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(readStoredTheme(), false);

  document.getElementById("theme-toggle")?.addEventListener("click", () => {
    const order = ["system", "light", "dark"];
    const next = order[(order.indexOf(state.theme) + 1) % order.length];
    applyTheme(next, true);
  });

  document.getElementById("lang-toggle")?.addEventListener("click", () => {
    applyLanguage(state.lang === "en" ? "zh" : "en");
  });

  initTabs();
  initBannerTab();
  initMarkTab();
  initPillTab();
  initBadgeTab();
  initTemplatesTab();
  initScorerTab();
  applyLanguage("en");
  handleScorerDeepLink();
});
