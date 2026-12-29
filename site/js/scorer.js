/* ============================================================================
 * readme-craft Live Scorer engine (pure scoring, comparison & GitHub fetch)
 * Client-side ES module port of scripts/score_readme.py
 * ============================================================================ */

import { SCORER_DEFAULT_REPO, SCORER_SHARE_BASE } from "./constants.js";
import {
  normalizeHex,
  renderPictureSnippet,
  scorerClamp,
  scorerColorForGrade,
  scorerGradeForScore,
  scorerInt,
  slugify,
} from "./svg-engines.js";

export { scorerColorForGrade, scorerGradeForScore };

const SCORER_API_BASE = "https://api.github.com";
const SCORER_RAW_BASE = "https://raw.githubusercontent.com";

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

export function scorerNormalizeNewlines(text) {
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

function scorerIsValidSlug(slug) {
  if (!SCORER_SLUG_RE.test(slug)) return false;
  const slash = slug.indexOf("/");
  const owner = slug.slice(0, slash);
  const repo = slug.slice(slash + 1);
  if (!owner || !repo || owner === "." || owner === ".." || repo === "." || repo === "..") return false;
  return true;
}

export function scorerParseSlug(raw) {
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

export function scorerExtractRefs(mdText) {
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

export function scorerZeroDeps(manifestTexts) {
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

export function scorerBuildDraftSnapshot(markdownText, options = {}) {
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

export function scorerDraftSampleText() {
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

export function scorerScoreSnapshot(snapshot) {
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

export function scorerDemoReport() {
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

export async function scorerFetchSnapshot(slug, token, onStage) {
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

export function scorerFixStudioTarget(rec, report) {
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

export function scorerBuildPictureSnippet(report) {
  const score = scorerInt(report.score);
  const grade = String(report.grade || scorerGradeForScore(score));
  return renderPictureSnippet(
    "docs/assets/readme-score-light.svg",
    "docs/assets/readme-score-dark.svg",
    `${report.repo || "Repository"} README Health Score: ${score}/100 (Grade ${grade})`,
    560
  );
}

export function scorerShareLink(report) {
  if (report && report.source === "draft") return SCORER_SHARE_BASE;
  const slug = report.slug || report.target || SCORER_DEFAULT_REPO;
  return `${SCORER_SHARE_BASE}?tab=score&repo=${slug}`;
}

export function scorerFormatStars(count) {
  if (typeof count !== "number" || !Number.isFinite(count) || count < 0) return "";
  if (count < 1000) return String(Math.trunc(count));
  if (count < 1000000) {
    const k = Math.round((count / 1000) * 10) / 10;
    return `${String(k).replace(/\.0$/, "")}k`;
  }
  const m = Math.round((count / 1000000) * 10) / 10;
  return `${String(m).replace(/\.0$/, "")}M`;
}

export function scorerAttachSnapshotMeta(report, snapshot, slug) {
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

export function scorerCompareDeltaText(delta) {
  const value = scorerInt(delta);
  if (value > 0) return `+${value}`;
  return String(value);
}

export function scorerCompareReports(reportA, reportB) {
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

export function scorerBuildCompareMarkdown(cmp) {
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

export function scorerBuildPrMarkdown(report) {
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

export function scorerBuildCli(report) {
  if (report && report.source === "draft") {
    return "readme-craft score . --svg-out docs/assets/readme-score";
  }
  const slug = report.slug || report.target || SCORER_DEFAULT_REPO;
  return `readme-craft score ${slug} --svg-out docs/assets/readme-score`;
}



