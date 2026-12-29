/* ============================================================================
 * readme-craft Studio SVG engines (pure string generators, zero DOM)
 * Faithful ES module port of scripts/make_icon.py, make_banner.py & make_badges.py
 * ============================================================================ */

import {
  PALETTES,
  BUILTIN_ICONS,
  I18N,
  FONT_STACK_EN,
  FONT_STACK_ZH,
  FONT_STACK_MONO,
} from "./constants.js";

/* ─── Safe XML & Shell Utilities ─── */

export function escXml(val) {
  return String(val ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function normalizeHex(raw, fallback = "#0969da") {
  const s = String(raw ?? "").trim().replace(/^#/, "");
  if (/^[0-9a-fA-F]{3}$/.test(s)) {
    return "#" + s.split("").map((c) => c + c).join("").toLowerCase();
  }
  if (/^[0-9a-fA-F]{6}$/.test(s)) {
    return "#" + s.toLowerCase();
  }
  return fallback;
}

export function shellQuote(val) {
  const s = String(val ?? "");
  if (/^[a-zA-Z0-9._/:=-]+$/.test(s)) return s;
  return `"${s.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
}

export function byteLabel(svg) {
  const bytes = new TextEncoder().encode(svg).length;
  return `${(bytes / 1024).toFixed(1)} KB`;
}

export function slugify(str) {
  const slug = String(str ?? "").trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  return slug || "badge";
}

export function visualUnits(text) {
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

export function truncateUnits(text, maxUnits) {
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

export function wrapTwoLines(text, maxUnits) {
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

export function scorerInt(value) {
  const num = Number(value);
  return Number.isFinite(num) ? Math.trunc(num) : 0;
}

export function scorerClamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

export function scorerTruncateChars(text, maxChars) {
  const chars = Array.from(String(text ?? "").trim());
  if (chars.length <= maxChars) return chars.join("");
  return chars.slice(0, Math.max(1, maxChars - 1)).join("").trimEnd() + "…";
}

export function scorerGradeForScore(score) {
  if (score >= 95) return "S";
  if (score >= 90) return "A+";
  if (score >= 85) return "A";
  if (score >= 78) return "B+";
  if (score >= 70) return "B";
  if (score >= 55) return "C";
  return "D";
}

export function scorerColorForGrade(grade) {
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

export function renderIconSvg({ preset, palette, surface, iconMode, text, label }) {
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

export function renderCoverSvg({ title, subtitle, pills, style, theme, palette, preset, lang, text }) {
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

export function renderInstallPillSvg({ command, prompt, theme, palette }) {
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

export function renderSponsorCardSvg({ title, subtitle, pill, theme, palette, preset, placeholder, lang }) {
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

export function builtinIconDataUri(name, color = "#ffffff") {
  const body = BUILTIN_ICONS[name];
  if (!body) return null;
  const tint = normalizeHex(color, "#ffffff");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">${body.replaceAll("COLOR", tint)}</svg>`;
  return `data:image/svg+xml;base64,${btoa(svg)}`;
}

export function renderBadgeSvg({ label, message, color, labelColor, style, icon }) {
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

export function renderPictureSnippet(lightPath, darkPath, alt, width) {
  const wAttr = width ? ` width="${width}"` : "";
  return [
    "<picture>",
    `  <source media="(prefers-color-scheme: dark)" srcset="${escXml(darkPath)}" />`,
    `  <source media="(prefers-color-scheme: light)" srcset="${escXml(lightPath)}" />`,
    `  <img src="${escXml(lightPath)}" alt="${escXml(alt)}"${wAttr} />`,
    "</picture>",
  ].join("\n");
}

/* ─── SVG Generators: Live Scorer Card & Badge ─── */

function scorerDimShortLabel(dim, lang) {
  const key = `scorer.dimShort.${dim.id}`;
  const dict = I18N[lang] || I18N.en;
  const val = dict[key] || I18N.en[key];
  return val && val !== key ? val : dim.short_label || dim.label || dim.id;
}

export function scorerRenderScoreCardSvg(report, theme, lang = "en") {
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
  const labelFont = lang === "zh" ? FONT_STACK_ZH : FONT_STACK_EN;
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

    const shortLbl = escXml(scorerDimShortLabel(dim, lang));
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

export function scorerRenderScoreBadgeSvg(report) {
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

export const renderBannerSvg = renderCoverSvg;
export const renderMarkSvg = renderIconSvg;
export const renderLockupSvg = renderIconSvg;


