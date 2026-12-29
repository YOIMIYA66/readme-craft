import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";

const ROOT = process.cwd();
const STUDIO_PATH = path.resolve(ROOT, "site", "studio.js");
const INDEX_PATH = path.resolve(ROOT, "site", "index.html");
const STYLES_PATH = path.resolve(ROOT, "site", "styles.css");
const GOLDEN_PATH = path.resolve(ROOT, "tests", "fixtures", "scorer_golden.json");

function loadStudio() {
  const source = fs.readFileSync(STUDIO_PATH, "utf8");
  const store = new Map();
  let fetchCalls = 0;
  const documentStub = {
    documentElement: { lang: "en" },
    querySelector: () => null,
    querySelectorAll: () => [],
    getElementById: () => null,
    addEventListener: () => {},
    createElement: () => ({
      style: { setProperty() {} },
      setAttribute() {},
      removeAttribute() {},
      appendChild() {},
      append() {},
      addEventListener() {},
      classList: { add() {}, remove() {}, toggle() {} },
    }),
    body: { appendChild() {}, removeChild() {} },
  };
  const windowStub = {
    addEventListener: () => {},
    location: { search: "" },
    document: documentStub,
  };
  const sandbox = {
    console,
    document: documentStub,
    window: windowStub,
    localStorage: {
      getItem: (key) => (store.has(key) ? store.get(key) : null),
      setItem: (key, value) => store.set(key, String(value)),
      removeItem: (key) => store.delete(key),
    },
    sessionStorage: {
      getItem: () => null,
      setItem: () => {},
      removeItem: () => {},
    },
    navigator: { clipboard: { writeText: async () => {} } },
    Blob: class Blob {
      constructor(parts, options) {
        this.parts = parts;
        this.type = options ? options.type : "";
      }
    },
    URL: {
      createObjectURL: () => "blob:stub",
      revokeObjectURL: () => {},
    },
    URLSearchParams,
    TextEncoder,
    setTimeout: () => 0,
    clearTimeout: () => {},
    fetch: async () => {
      fetchCalls += 1;
      throw new Error("network disabled in unit tests");
    },
  };
  sandbox.globalThis = sandbox;
  const context = vm.createContext(sandbox);
  vm.runInContext(source, context, { filename: STUDIO_PATH });
  const exported = vm.runInContext(
    `({
      state,
      I18N,
      FONT_STACK_ZH,
      scorerParseSlug,
      scorerScoreSnapshot,
      scorerBuildDraftSnapshot,
      scorerDraftSampleText,
      scorerExtractRefs,
      scorerZeroDeps,
      scorerRenderScoreCardSvg,
      scorerRenderScoreBadgeSvg,
      scorerFixStudioTarget,
      scorerBuildPrMarkdown,
      scorerBuildCompareMarkdown,
      scorerCompareReports,
      scorerCompareDeltaText,
      scorerFormatStars,
      scorerGradeForScore
    })`,
    context
  );
  return { ...exported, getFetchCalls: () => fetchCalls };
}

const studio = loadStudio();

const EN_README = [
  "# Rocket",
  "",
  "Rocket ships blazing-fast offline README banners, diagrams, and CI linting for open source teams.",
  "",
  "[中文](README.zh-CN.md)",
  "",
  "<picture>",
  '  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg" />',
  '  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg" />',
  '  <img src="docs/assets/cover-light.svg" alt="Rocket dual-theme cover banner" />',
  "</picture>",
  "",
  "## Quickstart",
  "",
  "Install Rocket in one command:",
  "",
  "```bash",
  "pip install rocket-cli",
  "```",
  "",
  "## Feature Matrix",
  "",
  "| Feature | Status |",
  "| --- | --- |",
  "| Offline SVG | Stable |",
  "",
  "## Verification",
  "",
  "Run `pytest` and `readme-craft lint .` in CI.",
  "",
  "## License",
  "",
  "MIT © Rocket Contributors",
].join("\n");

const ZH_README = [
  "# Rocket",
  "",
  "Rocket 为开源团队打造极速离线 README 封面、架构图与 CI 校验工具，纯前端运行。",
  "",
  "[English](README.md)",
  "",
  "<picture>",
  '  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg" />',
  '  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg" />',
  '  <img src="docs/assets/cover-light.svg" alt="Rocket 双主题封面横幅" />',
  "</picture>",
  "",
  "## 快速开始",
  "",
  "一条命令安装 Rocket：",
  "",
  "```bash",
  "pip install rocket-cli",
  "```",
  "",
  "## 功能矩阵",
  "",
  "| 功能 | 状态 |",
  "| --- | --- |",
  "| 离线 SVG | 稳定 |",
  "",
  "## 验证",
  "",
  "在 CI 中运行 `pytest` 与 `readme-craft lint .`。",
  "",
  "## 许可证",
  "",
  "MIT © Rocket Contributors",
].join("\n");

const DEGRADED_README = [
  "# Broken README",
  "",
  "![](docs/hero.png)",
  "",
  '<img src="docs/hero.png">',
  '<img src="docs/chart.png">',
  "",
  "https://img.shields.io/badge/build-passing-brightgreen",
  "https://img.shields.io/badge/license-MIT-blue",
  "https://img.shields.io/badge/version-1.0.0-orange",
  "",
  "Leaked token: ghp_1234567890abcdefghijklmnop",
].join("\n");

function makeHighSnapshot() {
  return {
    slug: "acme/rocket",
    repo: "acme/rocket",
    name: "rocket",
    branch: "main",
    description: "Offline README toolkit",
    license: "MIT",
    stars: 12400,
    htmlUrl: "https://github.com/acme/rocket",
    treePaths: new Set([
      "README.md",
      "README.zh-CN.md",
      "LICENSE",
      "llms.txt",
      "docs/assets/cover-dark.svg",
      "docs/assets/cover-light.svg",
      ".github/workflows/ci.yml",
    ]),
    treeDirs: new Set(["docs", "docs/assets", ".github", ".github/workflows"]),
    treeSizes: new Map(),
    treeTruncated: false,
    readmes: [
      { path: "README.md", text: EN_README },
      { path: "README.zh-CN.md", text: ZH_README },
    ],
    svgTexts: [],
    manifestTexts: new Map(),
    zeroDeps: true,
  };
}

function makeDegradedSnapshot() {
  return {
    slug: "acme/broken",
    repo: "acme/broken",
    name: "broken",
    branch: "main",
    description: "Degraded README fixture",
    license: "MIT",
    stars: null,
    htmlUrl: "https://github.com/acme/broken",
    treePaths: new Set(["README.md", "docs/hero.png", "docs/chart.png"]),
    treeDirs: new Set(["docs"]),
    treeSizes: new Map(),
    treeTruncated: false,
    readmes: [{ path: "README.md", text: DEGRADED_README }],
    svgTexts: [],
    manifestTexts: new Map(),
    zeroDeps: false,
  };
}

function snapshotFromGoldenCase(testCase) {
  const files = testCase.files || {};
  const treePaths = new Set();
  const treeDirs = new Set();
  const treeSizes = new Map();
  for (const [rel, text] of Object.entries(files)) {
    treePaths.add(rel);
    treeSizes.set(rel, new TextEncoder().encode(text).length);
    const parts = rel.split("/");
    for (let i = 1; i < parts.length; i += 1) treeDirs.add(parts.slice(0, i).join("/"));
  }
  const rootNames = Object.keys(files).filter((p) => !p.includes("/"));
  const rootLookup = new Map(rootNames.map((p) => [p.toLowerCase(), p]));
  const readmePaths = rootNames
    .filter((p) => /^README(?:\.[A-Za-z0-9_-]+)?\.md$/i.test(p))
    .sort();
  const readmes = readmePaths.map((p) => ({ path: p, text: files[p] }));
  const manifestTexts = new Map();
  for (const fn of ["pyproject.toml", "package.json", "Cargo.toml", "go.mod"]) {
    const real = rootLookup.get(fn.toLowerCase());
    if (real) manifestTexts.set(fn, files[real]);
  }
  const svgPaths = new Set();
  for (const rm of readmes) {
    for (const raw of studio.scorerExtractRefs(rm.text).local) {
      const clean = raw.split("#")[0].split("?")[0].trim();
      if (clean.toLowerCase().endsWith(".svg") && files[clean] !== undefined) svgPaths.add(clean);
    }
  }
  const svgTexts = [...svgPaths].sort().map((p) => ({ path: p, text: files[p] }));
  return {
    slug: testCase.repo,
    repo: testCase.repo,
    name: testCase.repo.split("/")[1],
    branch: testCase.defaultBranch || "main",
    description: null,
    license: testCase.licenseSpdx ?? null,
    stars: null,
    htmlUrl: `https://github.com/${testCase.repo}`,
    treePaths,
    treeDirs,
    treeSizes,
    treeTruncated: false,
    readmes,
    svgTexts,
    manifestTexts,
    zeroDeps: studio.scorerZeroDeps(manifestTexts),
  };
}

test("scorerParseSlug accepts owner/repo and GitHub URLs, rejects unsafe input", () => {
  const valid = [
    ["owner/repo", "owner/repo"],
    ["astral-sh/uv", "astral-sh/uv"],
    ["vercel/next.js", "vercel/next.js"],
    ["  YOIMIYA66/readme-craft  ", "YOIMIYA66/readme-craft"],
    ["owner/repo.git", "owner/repo"],
    ["https://github.com/owner/repo", "owner/repo"],
    ["https://github.com/owner/repo.git", "owner/repo"],
    ["https://github.com/owner/repo?tab=readme#top", "owner/repo"],
    ["https://www.github.com/owner/repo/tree/main?x=1#hash", "owner/repo"],
    ["http://github.com/owner/repo/", "owner/repo"],
  ];
  for (const [input, expected] of valid) {
    assert.equal(studio.scorerParseSlug(input), expected, `input: ${input}`);
  }
  const invalid = [
    "",
    "   ",
    "owner",
    "/repo",
    "owner/",
    "../etc/passwd",
    "owner/..",
    "owner/../repo",
    "owner/repo/extra",
    "owner//repo",
    "owner/repo with space",
    "https://example.com/owner/repo",
    "javascript:alert(1)",
    "a".repeat(40) + "/repo",
  ];
  for (const input of invalid) {
    assert.equal(studio.scorerParseSlug(input), null, `input: ${input}`);
  }
});

test("scorerScoreSnapshot scores a bilingual flagship snapshot as Grade S (>= 95)", () => {
  const report = studio.scorerScoreSnapshot(makeHighSnapshot());
  assert.equal(report.dimensions.length, 6);
  assert.ok(report.score >= 95, `expected >= 95, got ${report.score}`);
  assert.equal(report.grade, "S");
  assert.equal(report.score_cap, null);
  assert.equal(report.recommendations.length, 0);

  for (const dim of report.dimensions) {
    const checkSum = dim.checks.reduce((acc, check) => acc + check.earned, 0);
    assert.equal(dim.score, checkSum, `dimension ${dim.id} score matches checks`);
    assert.ok(dim.score <= dim.max, `dimension ${dim.id} within max`);
  }
  const total = report.dimensions.reduce((acc, dim) => acc + dim.score, 0);
  assert.equal(report.raw_score, total);
  assert.equal(report.score, Math.min(100, total));
});

test("scorerScoreSnapshot caps a leaked-secret degraded snapshot at <= 50 and ranks fixes", () => {
  const report = studio.scorerScoreSnapshot(makeDegradedSnapshot());
  assert.equal(report.dimensions.length, 6);
  assert.equal(report.score_cap, 50);
  assert.ok(report.score <= 50, `expected capped score <= 50, got ${report.score}`);
  assert.ok(report.raw_score > report.score, "cap should reduce the raw score");

  for (const dim of report.dimensions) {
    const checkSum = dim.checks.reduce((acc, check) => acc + check.earned, 0);
    assert.equal(dim.score, checkSum, `dimension ${dim.id} score matches checks`);
  }
  const total = report.dimensions.reduce((acc, dim) => acc + dim.score, 0);
  assert.equal(report.raw_score, total);

  const findCheck = (dimId, checkId) => {
    const dim = report.dimensions.find((d) => d.id === dimId);
    assert.ok(dim, `missing dimension ${dimId}`);
    return dim.checks.find((check) => check.id === checkId);
  };
  assert.equal(findCheck("camo_media", "no_static_shields").earned, 0);
  const altCheck = findCheck("visual_craft", "alt_and_reduced_motion");
  assert.equal(altCheck.earned, 2, "alt text fails while reduced-motion guard stays neutral");
  assert.ok(altCheck.detail.includes("missing alts: 3"));
  assert.equal(findCheck("ground_truth", "sanitization_clean").earned, 0);

  const ids = report.recommendations.map((rec) => rec.id);
  assert.ok(ids.includes("migrate-static-shields"));
  assert.ok(ids.includes("redact-sanitization-leaks"));
  assert.ok(ids.includes("add-alt-text"));

  for (let i = 1; i < report.recommendations.length; i += 1) {
    const prev = report.recommendations[i - 1];
    const curr = report.recommendations[i];
    assert.ok(prev.gain >= curr.gain, "recommendations are ranked by descending gain");
    if (prev.gain === curr.gain) {
      assert.ok(!(!prev.auto_fixable && curr.auto_fixable), "auto-fixable wins ties at equal gain");
    }
  }
});

test("scorerBuildDraftSnapshot scores raw markdown offline with working context toggles", () => {
  assert.equal(studio.scorerBuildDraftSnapshot(""), null);
  assert.equal(studio.scorerBuildDraftSnapshot("   \n\t  "), null);

  const sampleText = studio.scorerDraftSampleText();
  const beforeFetches = studio.getFetchCalls();
  const snapshot = studio.scorerBuildDraftSnapshot(sampleText, { name: "draft/my-project" });
  assert.ok(snapshot);
  assert.equal(snapshot.source, "draft");
  assert.equal(snapshot.repo, "draft/my-project");
  assert.equal(snapshot.slug, "draft/my-project");
  assert.equal(snapshot.readmeText, sampleText);
  assert.equal(snapshot.zhReadmeText, null);
  assert.equal(snapshot.license, "MIT");
  assert.equal(snapshot.readmes.length, 1);
  assert.equal(snapshot.svgTexts.length, 0);
  assert.equal(snapshot.treePaths.has("README.md"), true);
  assert.equal(snapshot.treePaths.has("LICENSE"), true);
  assert.equal(snapshot.treePaths.has("pyproject.toml"), true);
  assert.equal(snapshot.treePaths.has("llms.txt"), false);
  assert.equal(snapshot.manifestTexts.has("pyproject.toml"), true);
  assert.equal(snapshot.zeroDeps, true);

  const report = studio.scorerScoreSnapshot(snapshot);
  assert.equal(report.source, "draft");
  assert.equal(report.remote, false);
  assert.equal(report.dimensions.length, 6);
  assert.ok(report.score >= 95, `expected sample draft >= 95, got ${report.score}`);
  assert.equal(report.grade, "S");
  assert.equal(studio.getFetchCalls(), beforeFetches, "draft scoring must never call fetch");

  const noLicense = studio.scorerBuildDraftSnapshot(sampleText, {
    name: "draft/my-project",
    hasLicense: false,
  });
  assert.equal(noLicense.treePaths.has("LICENSE"), false);
  assert.equal(noLicense.license, null);
  const noLicenseReport = studio.scorerScoreSnapshot(noLicense);
  assert.ok(noLicenseReport.score < report.score, "missing LICENSE lowers the score");

  const withLlms = studio.scorerBuildDraftSnapshot(sampleText, {
    name: "draft/my-project",
    hasLlms: true,
  });
  assert.equal(withLlms.treePaths.has("llms.txt"), true);
  const llmsReport = studio.scorerScoreSnapshot(withLlms);
  const agentDim = (r) => r.dimensions.find((d) => d.id === "agent_readiness").score;
  assert.equal(agentDim(llmsReport), agentDim(report) + 4, "llms.txt unlocks AI index points");

  const bilingual = studio.scorerBuildDraftSnapshot(sampleText, {
    name: "draft/my-project",
    hasBilingual: true,
  });
  assert.equal(bilingual.readmes.length, 2);
  assert.equal(bilingual.readmes[1].path, "README.zh-CN.md");
  assert.ok(bilingual.zhReadmeText.includes("README.md"));
  assert.equal(bilingual.treePaths.has("README.zh-CN.md"), true);
  const bilingualReport = studio.scorerScoreSnapshot(bilingual);
  const maintDim = (r) => r.dimensions.find((d) => d.id === "maintainer_hygiene").score;
  assert.ok(maintDim(bilingualReport) <= maintDim(report), "bilingual stub never inflates maintenance score");

  const noManifest = studio.scorerBuildDraftSnapshot(sampleText, {
    name: "draft/my-project",
    hasManifest: false,
  });
  assert.equal(noManifest.treePaths.has("pyproject.toml"), false);
  assert.equal(noManifest.manifestTexts.size, 0);
  assert.equal(noManifest.zeroDeps, false);

  const depManifest = studio.scorerBuildDraftSnapshot(sampleText, {
    name: "draft/my-project",
    manifestText: '[project]\nname = "draft-project"\ndependencies = ["rich>=13"]\n',
  });
  const depReport = studio.scorerScoreSnapshot(depManifest);
  const truthDim = (r) => r.dimensions.find((d) => d.id === "ground_truth");
  const truthCheck = (r) => truthDim(r).checks.find((c) => c.id === "truthful_metadata");
  assert.equal(truthCheck(depReport).earned, 2, "false zero-deps claim penalized");
  assert.ok(truthCheck(depReport).earned < truthCheck(report).earned);

  const customLabel = studio.scorerBuildDraftSnapshot("# Hello\n\nA short offline draft.", {
    name: "My Local Project",
  });
  assert.equal(customLabel.repo, "My Local Project");
  assert.equal(customLabel.slug, "draft/my-local-project");
  assert.equal(studio.getFetchCalls(), beforeFetches, "all draft scoring stays offline");
});

test("scorerScoreSnapshot matches shared Python golden fixtures across all 6 dimensions", () => {
  const golden = JSON.parse(fs.readFileSync(GOLDEN_PATH, "utf8"));
  assert.equal(Array.isArray(golden.cases), true);
  assert.equal(golden.cases.length, 3);
  const caseIds = new Set(golden.cases.map((c) => c.id));
  for (const expectedId of ["flagship_clean", "mid_tier_shields", "secret_leak_cap"]) {
    assert.ok(caseIds.has(expectedId), `missing golden case ${expectedId}`);
  }
  const beforeFetches = studio.getFetchCalls();
  for (const testCase of golden.cases) {
    assert.ok(testCase.expected, `${testCase.id} missing expected block`);
    const report = studio.scorerScoreSnapshot(snapshotFromGoldenCase(testCase));
    const exp = testCase.expected;
    assert.equal(report.score, exp.score, `${testCase.id}: score`);
    assert.equal(report.grade, exp.grade, `${testCase.id}: grade`);
    assert.equal(report.score_cap, exp.score_cap, `${testCase.id}: score_cap`);
    assert.equal(report.dimensions.length, 6, `${testCase.id}: 6 dimensions`);
    const actualDimIds = [...report.dimensions].map((d) => d.id).sort();
    assert.equal(
      actualDimIds.join(","),
      Object.keys(exp.dimensions).sort().join(","),
      `${testCase.id}: dimension ids`
    );
    for (const dim of report.dimensions) {
      assert.equal(dim.score, exp.dimensions[dim.id], `${testCase.id}: ${dim.id} score`);
    }
  }
  assert.equal(studio.getFetchCalls(), beforeFetches, "golden parity must never call fetch");
});

test("scorerRenderScoreCardSvg renders compact safe dark/light SVGs with localized fonts", () => {
  try {
    studio.state.lang = "en";
    const report = studio.scorerScoreSnapshot(makeHighSnapshot());
    report.repo = "<script>&Rocket";

    const dark = studio.scorerRenderScoreCardSvg(report, "dark");
    const light = studio.scorerRenderScoreCardSvg(report, "light");
    for (const [theme, svg, background] of [
      ["dark", dark, "#0d1117"],
      ["light", light, "#ffffff"],
    ]) {
      assert.match(svg, /^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 0 560 230"/);
      assert.ok(svg.trimEnd().endsWith("</svg>"), `${theme} SVG closes properly`);
      const bytes = new TextEncoder().encode(svg).length;
      assert.ok(bytes < 6500, `${theme} SVG is ${bytes} bytes, expected < 6500`);
      assert.equal(/<script/i.test(svg), false, `${theme} SVG must not contain raw <script>`);
      assert.ok(svg.includes("&lt;script&gt;"), `${theme} SVG escapes script tags in repo name`);
      assert.ok(svg.includes("&amp;"), `${theme} SVG escapes & in repo name`);
      assert.ok(svg.includes(background), `${theme} SVG uses ${background} surface`);
    }
    assert.notEqual(dark, light);

    studio.state.lang = "zh";
    const zhSvg = studio.scorerRenderScoreCardSvg(report, "dark");
    assert.ok(zhSvg.includes(studio.FONT_STACK_ZH), "ZH card uses FONT_STACK_ZH");
    assert.ok(zhSvg.includes("PingFang SC"));

    studio.state.lang = "en";
    const enSvg = studio.scorerRenderScoreCardSvg(report, "dark");
    assert.equal(enSvg.includes(studio.FONT_STACK_ZH), false, "EN card does not use FONT_STACK_ZH");

    assert.throws(() => studio.scorerRenderScoreCardSvg(report, "sepia"), /theme must be dark or light/);
  } finally {
    studio.state.lang = "en";
  }
});

test("scorerRenderScoreBadgeSvg emits a Camo-safe flat-square score badge", () => {
  const svg = studio.scorerRenderScoreBadgeSvg({
    score: 92,
    grade: "S",
    grade_color: "#2ea44f",
  });
  assert.match(svg, /^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg"/);
  assert.ok(svg.trimEnd().endsWith("</svg>"), "badge SVG closes properly");
  assert.ok(svg.includes("README Score"));
  assert.ok(svg.includes("92/100"));
  assert.ok(svg.includes("S"));
  assert.ok(svg.includes("#2ea44f"));
  assert.ok(svg.includes('shape-rendering="crispEdges"'));
  assert.equal(/<script/i.test(svg), false);
  assert.equal(/<(?:image|foreignObject)\b/i.test(svg), false);
  assert.equal(/\bon\w+\s*=/i.test(svg), false);

  const derived = studio.scorerRenderScoreBadgeSvg({ score: 88 });
  const derivedGrade = studio.scorerGradeForScore(88);
  assert.ok(derived.includes("88/100"));
  assert.ok(derived.includes(derivedGrade));

  const tricky = studio.scorerRenderScoreBadgeSvg({
    score: 70,
    grade: 'A<script>&"',
    grade_color: "#0969da",
  });
  assert.equal(tricky.includes("<script"), false);
  assert.ok(tricky.includes("70/100"));
  assert.ok(tricky.includes("A&lt;script&gt;&amp;&quot;"));
});

test("scorerFixStudioTarget maps top fixes to Studio tabs and clean project names", () => {
  const badge = studio.scorerFixStudioTarget(
    {
      summary: "Migrate 2 static shields.io badge(s) to offline self-hosted SVGs.",
      command: "readme-craft fix --only shields",
    },
    { repo: "acme/rocket-kit" }
  );
  assert.equal(badge.tabId, "tab-badge");
  assert.equal(badge.labelKey, "scorer.craftBadge");
  assert.equal(badge.prefill.label, "rocket-kit");
  assert.equal(badge.prefill.message, "verified");

  const banner = studio.scorerFixStudioTarget(
    {
      summary: "Wrap hero banners and diagrams in dual-theme <picture> blocks.",
      command: "readme-craft banner --mode cover --theme both",
    },
    { name: "rocket-kit" }
  );
  assert.equal(banner.tabId, "tab-banner");
  assert.equal(banner.labelKey, "scorer.craftBanner");
  assert.equal(banner.prefill.title, "rocket-kit");

  const pictureOnly = studio.scorerFixStudioTarget(
    {
      summary: "Wrap the hero in a <picture> dark/light pair.",
      command: "readme-craft lint .",
    },
    { slug: "acme/rocket-kit" }
  );
  assert.equal(pictureOnly.tabId, "tab-banner");
  assert.equal(pictureOnly.prefill.title, "rocket-kit");

  const mark = studio.scorerFixStudioTarget(
    {
      summary: "Add a crisp brand mark logo to the README header.",
      command: "readme-craft icon --preset orbit --out docs/assets/brand-mark",
    },
    { name: "acme/rocket-kit" }
  );
  assert.equal(mark.tabId, "tab-mark");
  assert.equal(mark.labelKey, "scorer.craftMark");
  assert.equal(mark.prefill.label, "rocket-kit");

  const llms = studio.scorerFixStudioTarget(
    {
      summary: "Add a concise starter llms.txt so AI coding agents and crawlers can index your repo cleanly.",
      command: "readme-craft fix --with-llms-txt",
    },
    { name: "rocket-kit" }
  );
  assert.equal(llms, null);

  const fallback = studio.scorerFixStudioTarget(
    {
      summary: "Replace static badge hosts.",
      command: "readme-craft fix --only badges",
    },
    {}
  );
  assert.equal(fallback.prefill.label, "MyProject");
  assert.equal(studio.scorerFixStudioTarget(null, { name: "rocket-kit" }), null);
});

test("scorerBuildPrMarkdown and comparison helpers compute accurate deltas and winners", () => {
  const high = studio.scorerScoreSnapshot(makeHighSnapshot());
  const low = studio.scorerScoreSnapshot(makeDegradedSnapshot());

  const cmp = studio.scorerCompareReports(high, low);
  assert.equal(cmp.delta, high.score - low.score);
  assert.ok(cmp.delta > 0);
  assert.equal(cmp.winner, "a");
  assert.equal(cmp.rows.length, 6);
  assert.ok(cmp.rows.every((row) => row.winner === "a"));

  const reversed = studio.scorerCompareReports(low, high);
  assert.equal(reversed.delta, low.score - high.score);
  assert.ok(reversed.delta < 0);
  assert.equal(reversed.winner, "b");
  assert.ok(reversed.rows.every((row) => row.winner === "b"));

  const tied = studio.scorerCompareReports(high, high);
  assert.equal(tied.delta, 0);
  assert.equal(tied.winner, "tie");
  assert.ok(tied.rows.every((row) => row.winner === "tie"));

  const makeReport = (repo, score, grade, dimensions) => ({
    repo,
    slug: repo,
    score,
    grade,
    dimensions,
  });
  const mixedA = makeReport("x/a", 60, "C", [
    { id: "first_screen", label: "First-Screen Conversion", score: 10, max: 20 },
    { id: "visual_craft", label: "Dark/Light & Visual Craft", score: 15, max: 15 },
  ]);
  const mixedB = makeReport("x/b", 65, "C", [
    { id: "first_screen", label: "First-Screen Conversion", score: 20, max: 20 },
    { id: "visual_craft", label: "Dark/Light & Visual Craft", score: 6, max: 15 },
  ]);
  const mixed = studio.scorerCompareReports(mixedA, mixedB);
  assert.equal(mixed.delta, -5);
  assert.equal(mixed.winner, "b");
  assert.equal(mixed.rows.find((row) => row.id === "first_screen").winner, "b");
  assert.equal(mixed.rows.find((row) => row.id === "visual_craft").winner, "a");

  const compareMd = studio.scorerBuildCompareMarkdown(cmp);
  assert.ok(compareMd.includes("acme/rocket"));
  assert.ok(compareMd.includes("acme/broken"));
  assert.ok(compareMd.includes(`${high.score}/100`));
  assert.ok(compareMd.includes(`${low.score}/100`));
  assert.ok(compareMd.includes(studio.scorerCompareDeltaText(cmp.delta)));
  assert.ok(compareMd.includes("| Dimension | A | B | Winner |"));
  const rowLines = compareMd.match(/^\| .+ \| \d+\/\d+ \| \d+\/\d+ \| (?:A|B|Tie) \|$/gm) || [];
  assert.equal(rowLines.length, 6);

  const prHigh = studio.scorerBuildPrMarkdown(high);
  assert.ok(prHigh.includes("## README Health Audit — `acme/rocket`"));
  assert.ok(prHigh.includes(`**${high.score}/100** (Grade **${high.grade}**)`));
  assert.ok(prHigh.includes("All README health checks passed."));
  assert.ok(prHigh.includes("?tab=score&repo=acme/rocket"));

  const prLow = studio.scorerBuildPrMarkdown(low);
  assert.ok(prLow.includes("Top Recommended Fixes"));
  assert.ok(prLow.includes("Capped at 50 due to leaked credential/token prefix"));
  assert.ok(prLow.includes("readme-craft fix --only shields"));
  assert.ok(prLow.includes("readme-craft fix --with-llms-txt"));

  assert.equal(studio.scorerFormatStars(12400), "12.4k");
  assert.equal(studio.scorerFormatStars(1000), "1k");
  assert.equal(studio.scorerFormatStars(999), "999");
  assert.equal(studio.scorerFormatStars(1200000), "1.2M");
  assert.equal(studio.scorerFormatStars(null), "");
  assert.equal(studio.scorerFormatStars(undefined), "");
});

test("I18N provides EN and ZH translations for all scorer and HTML labels", () => {
  const en = studio.I18N.en;
  const zh = studio.I18N.zh;
  const html = fs.readFileSync(INDEX_PATH, "utf8");
  const htmlKeys = [...html.matchAll(/data-i18n="([^"]+)"/g)].map((match) => match[1]);
  const newKeys = [
    "scorer.copyCmd",
    "scorer.comparing",
    "scorer.compareToggle",
    "scorer.compareRepoLabel",
    "scorer.compareRun",
    "scorer.compareTitle",
    "scorer.compareSubtitle",
    "scorer.copyCompare",
    "scorer.compareDimension",
    "scorer.compareSideA",
    "scorer.compareSideB",
    "scorer.compareWinnerA",
    "scorer.compareWinnerB",
    "scorer.compareTie",
    "scorer.compareWinLabel",
    "scorer.compareDeltaCaption",
    "scorer.compareDeltaLabel",
    "scorer.statusCompared",
    "scorer.stageMeta",
    "scorer.stageTree",
    "scorer.stageAudit",
    "scorer.modeLive",
    "scorer.modePreview",
    "scorer.metaStars",
    "scorer.metaLicense",
    "scorer.metaBranch",
    "scorer.metaReadmes",
    "scorer.metaSvgs",
    "scorer.heroRingLabel",
    "scorer.verdictFlagship",
    "scorer.verdictStrong",
    "scorer.verdictSolid",
    "scorer.verdictNeedsWork",
    "scorer.verdictLeak",
    "scorer.verdictCapped",
    "scorer.expandAll",
    "scorer.collapseAll",
    "scorer.allPassedTitle",
    "scorer.allPassedBody",
    "scorer.sourceLabel",
    "scorer.sourceGithub",
    "scorer.sourceDraft",
    "scorer.draftNameLabel",
    "scorer.draftDropTitle",
    "scorer.draftDropHint",
    "scorer.draftTextLabel",
    "scorer.draftPlaceholder",
    "scorer.draftContextLabel",
    "scorer.draftHasLicense",
    "scorer.draftHasManifest",
    "scorer.draftHasLlms",
    "scorer.draftHasBilingual",
    "scorer.draftRun",
    "scorer.draftSample",
    "scorer.draftHint",
    "scorer.modeDraft",
    "scorer.statusDraft",
    "scorer.errDraftEmpty",
    "scorer.errDraftFile",
    "scorer.draftLoaded",
    "scorer.dlBadge",
    "scorer.craftBanner",
    "scorer.craftMark",
    "scorer.craftBadge",
    "scorer.toastCraftPrefilled",
  ];
  for (const key of [...new Set([...htmlKeys, ...newKeys])]) {
    assert.equal(typeof en[key], "string", `missing EN translation for ${key}`);
    assert.ok(en[key].trim().length > 0, `empty EN translation for ${key}`);
    assert.equal(typeof zh[key], "string", `missing ZH translation for ${key}`);
    assert.ok(zh[key].trim().length > 0, `empty ZH translation for ${key}`);
  }
  for (const key of Object.keys(en)) {
    assert.equal(typeof zh[key], "string", `missing ZH translation for ${key}`);
  }
});

test("studio.js has zero unsafe HTML sinks and only touches color-scheme in localStorage", () => {
  const source = fs.readFileSync(STUDIO_PATH, "utf8");
  assert.equal(/\b(?:innerHTML|outerHTML|insertAdjacentHTML)\b/.test(source), false);
  assert.equal(/\bdocument\.write\b/.test(source), false);
  assert.equal(/\bsessionStorage\b/.test(source), false);

  const lsLines = source.split(/\r?\n/).filter((line) => /localStorage/.test(line));
  assert.ok(lsLines.length >= 3, "expected localStorage color-scheme reads/writes");
  for (const line of lsLines) {
    assert.ok(/color-scheme/.test(line), `unexpected localStorage usage: ${line.trim()}`);
  }
  const lsCalls = [...source.matchAll(/localStorage\.(getItem|setItem|removeItem)\(([^)]*)\)/g)];
  assert.ok(lsCalls.length >= 3);
  for (const call of lsCalls) {
    assert.match(call[2], /^\s*["']color-scheme["']/);
  }
});

test("site markup and styles expose OG metadata, scorer controls, and motion tokens", () => {
  const html = fs.readFileSync(INDEX_PATH, "utf8");
  const css = fs.readFileSync(STYLES_PATH, "utf8");

  for (const needle of [
    'property="og:type" content="website"',
    'property="og:url" content="https://yoimiya66.github.io/readme-craft/"',
    'property="og:title"',
    'property="og:description"',
    'property="og:image" content="https://yoimiya66.github.io/readme-craft/social-preview.png"',
    'property="og:image:width" content="1280"',
    'property="og:image:height" content="640"',
    'name="twitter:card" content="summary_large_image"',
    'name="twitter:image" content="https://yoimiya66.github.io/readme-craft/social-preview.png"',
  ]) {
    assert.ok(html.includes(needle), `index.html missing ${needle}`);
  }

  for (const id of [
    'id="scorer-hero"',
    'id="scorer-hero-ring"',
    'id="scorer-hero-repo"',
    'id="scorer-hero-mode"',
    'id="scorer-meta-stars"',
    'id="scorer-progress"',
    'id="scorer-compare-toggle"',
    'id="scorer-repo-b-input"',
    'id="scorer-compare-run"',
    'id="scorer-compare-card"',
    'id="scorer-compare-copy"',
    'id="scorer-dims-toggle"',
    'id="scorer-source-github"',
    'id="scorer-source-draft"',
    'id="scorer-github-pane"',
    'id="scorer-draft-pane"',
    'id="scorer-draft-name"',
    'id="scorer-draft-dropzone"',
    'id="scorer-draft-file"',
    'id="scorer-draft-text"',
    'id="scorer-draft-has-license"',
    'id="scorer-draft-has-manifest"',
    'id="scorer-draft-has-llms"',
    'id="scorer-draft-has-bilingual"',
    'id="scorer-draft-run"',
    'id="scorer-draft-sample"',
    'id="scorer-dl-badge"',
  ]) {
    assert.ok(html.includes(id), `index.html missing ${id}`);
  }
  for (const repo of [
    "YOIMIYA66/readme-craft",
    "astral-sh/uv",
    "biomejs/biome",
    "langgenius/dify",
    "charmbracelet/vhs",
    "vercel/next.js",
  ]) {
    assert.ok(html.includes(`data-repo="${repo}"`), `index.html missing sample pill ${repo}`);
  }

  const tablistStart = html.indexOf('id="studio-tablist"');
  assert.ok(tablistStart >= 0, "index.html missing studio-tablist");
  const tablistEnd = html.indexOf("</div>", tablistStart);
  const tablistHtml = html.slice(tablistStart, tablistEnd);
  const firstTab = /<button\b[^>]*\bid="([^"]+)"/.exec(tablistHtml);
  assert.ok(firstTab, "studio-tablist has no tab buttons");
  assert.equal(firstTab[1], "tab-scorer", "Live Scorer must be the first tab");
  const tabScorerTag = /<button\b[^>]*\bid="tab-scorer"[^>]*>/.exec(html);
  assert.ok(tabScorerTag, "missing tab-scorer button");
  assert.match(tabScorerTag[0], /aria-selected="true"/);
  assert.match(tabScorerTag[0], /tabindex="0"/);
  const tabBannerTag = /<button\b[^>]*\bid="tab-banner"[^>]*>/.exec(html);
  assert.ok(tabBannerTag, "missing tab-banner button");
  assert.match(tabBannerTag[0], /aria-selected="false"/);
  assert.match(tabBannerTag[0], /tabindex="-1"/);
  assert.equal(/<section\b[^>]*\bid="panel-scorer"[^>]*hidden/.test(html), false, "panel-scorer must be visible by default");
  assert.match(html, /<section\b[^>]*\bid="panel-banner"[^>]*hidden="until-found"/);
  assert.match(html, /id="scorer-draft-pane"[^>]*\bhidden\b/);
  assert.match(html, /<input[^>]*\bid="scorer-draft-has-license"[^>]*\bchecked\b/);
  assert.match(html, /<input[^>]*\bid="scorer-draft-has-manifest"[^>]*\bchecked\b/);
  assert.equal(/<input[^>]*\bid="scorer-draft-has-llms"[^>]*\bchecked\b/.test(html), false);
  assert.equal(/<input[^>]*\bid="scorer-draft-has-bilingual"[^>]*\bchecked\b/.test(html), false);
  assert.match(html, /<input[^>]*\bid="scorer-draft-file"[^>]*accept="\.md,\.markdown,\.txt"/);
  assert.ok(css.includes(".scorer-dropzone"));
  assert.ok(css.includes(".hero-mode-pill.is-draft"));

  assert.ok(css.includes("--ease-out: cubic-bezier(0.23, 1, 0.32, 1);"));
  assert.equal(/transition\s*:\s*all/.test(css), false);
  assert.ok(css.includes("@media (hover: hover) and (pointer: fine)"));
  assert.match(css, /\.btn:active,\s*\.mini-chip:active,\s*\.chip:active\s*\{\s*transform:\s*scale\(0\.97\);/);
  assert.ok(css.includes("@media (prefers-reduced-motion: reduce)"));
});
