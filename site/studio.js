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

/* ─── Safe Blob URL Manager (Zero innerHTML SVG injection) ─── */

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
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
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
  renderPillStage();
  renderTemplatesGallery();
}

/* ─── Accessible Tablist (modern-web-guidance pattern) ─── */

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
  applyLanguage("en");
});
