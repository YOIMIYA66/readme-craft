/* ============================================================================
 * readme-craft Interactive Studio app shell (DOM wiring, state, tabs, i18n)
 * Native ES module — zero dependencies, 100% client-side
 * ============================================================================ */

import {
  PALETTES,
  PALETTE_KEYS,
  BADGE_SWATCHES,
  BUILTIN_ICONS,
  TEMPLATES_DATA,
  I18N,
  SCORER_DEFAULT_REPO,
} from "./constants.js";
import {
  normalizeHex,
  shellQuote,
  byteLabel,
  slugify,
  renderCoverSvg,
  renderIconSvg,
  renderInstallPillSvg,
  renderSponsorCardSvg,
  renderBadgeSvg,
  renderPictureSnippet,
  builtinIconDataUri,
  scorerInt,
  scorerClamp,
  scorerGradeForScore,
  scorerColorForGrade,
  scorerRenderScoreCardSvg,
  scorerRenderScoreBadgeSvg,
} from "./svg-engines.js";
import {
  scorerParseSlug,
  scorerNormalizeNewlines,
  scorerBuildDraftSnapshot,
  scorerDraftSampleText,
  scorerScoreSnapshot,
  scorerDemoReport,
  scorerFetchSnapshot,
  scorerFixStudioTarget,
  scorerShareLink,
  scorerFormatStars,
  scorerAttachSnapshotMeta,
  scorerCompareDeltaText,
  scorerCompareReports,
  scorerBuildCompareMarkdown,
  scorerBuildPrMarkdown,
  scorerBuildPictureSnippet,
  scorerBuildCli,
} from "./scorer.js";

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

/* ─── Tab 6: Live Scorer UI (Engine lives in scorer.js) ─── */

function scorerDimLabel(dim) {
  const key = `scorer.dim.${dim.id}`;
  const val = t(key);
  return val !== key ? val : dim.label || dim.id;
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

function scorerToneForRatio(ratio) {
  if (ratio >= 0.85) return "pass";
  if (ratio >= 0.65) return "info";
  if (ratio >= 0.45) return "warn";
  return "bad";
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
  const darkSvg = scorerRenderScoreCardSvg(report, "dark", state.lang);
  const lightSvg = scorerRenderScoreCardSvg(report, "light", state.lang);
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



