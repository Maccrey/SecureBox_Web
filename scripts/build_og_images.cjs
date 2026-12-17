#!/usr/bin/env node
/*
 * 링크 공유 미리보기 이미지(og:image) 생성기.
 *
 * 티스토리·카카오톡·페이스북·X·슬랙·디스코드·텔레그램 등은 링크를 붙여 넣으면 페이지의
 * og:image를 읽어 카드 이미지로 쓴다. 대부분이 SVG·WebP를 지원하지 않으므로 1200x630 JPEG를
 * 카드가 정사각형·세로로 잘려도 자물쇠 로고와 브랜드가 보이도록 가운데 정렬한다.
 * 언어별로 만든다(assets/social/og-<언어>.jpg). 문구는 i18n 카탈로그의 기존 번역만 쓴다.
 *
 * 사용(이미지가 바뀔 때만, 결과 JPEG는 커밋한다 — 사이트 빌드에는 필요 없음):
 *   mkdir -p /tmp/ogfonts && cd /tmp/ogfonts && npm init -y && \
 *     npm i @fontsource/noto-sans @fontsource/noto-sans-kr @fontsource/noto-sans-jp \
 *           @fontsource/noto-sans-sc @fontsource/noto-sans-tc @fontsource/noto-sans-thai
 *   node scripts/build_og_images.cjs /tmp/ogfonts/node_modules
 * 그 뒤 scripts/build_i18n.py 의 OG_IMAGE_VERSION 을 올려 공유 서비스 캐시를 갱신한다.
 */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");
const crypto = require("crypto");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "assets", "social");
const fontsDir = path.resolve(process.argv[2] || "/tmp/ogfonts/node_modules");

const LANGS = ["ko", "en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"];
const FONT = {
  ko: "noto-sans-kr",
  ja: "noto-sans-jp",
  "zh-CN": "noto-sans-sc",
  "zh-TW": "noto-sans-tc",
  th: "noto-sans-thai",
};
const FAMILY = {
  "noto-sans": "Noto Sans",
  "noto-sans-kr": "Noto Sans KR",
  "noto-sans-jp": "Noto Sans JP",
  "noto-sans-sc": "Noto Sans SC",
  "noto-sans-tc": "Noto Sans TC",
  "noto-sans-thai": "Noto Sans Thai",
};
// 한국어 원문(사이트에 이미 있는 문장) → 언어별 번역은 i18n/<언어>.json 에서 찾는다.
const TEXT = {
  line1: "중요한 파일은,",
  line2: "보내기 전에 잠그세요.",
  pills: ["파일은 내 기기에서 처리", "수신자는 무료 복호화", "가입 없이 웹에서 무료"],
};

const sid = (t) => crypto.createHash("sha1").update(t, "utf8").digest("hex").slice(0, 10);
function catalog(code) {
  if (code === "ko") return (t) => t;
  const tr = JSON.parse(fs.readFileSync(path.join(ROOT, "i18n", `${code}.json`), "utf8"));
  return (t) => {
    const v = tr[sid(t)];
    if (!v) throw new Error(`${code}: 번역 없음 ${t}`);
    return v;
  };
}
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function fontLinks(code) {
  const pkgs = ["noto-sans"].concat(FONT[code] ? [FONT[code]] : []);
  return pkgs
    .flatMap((p) => ["500", "800"].map((w) => path.join(fontsDir, "@fontsource", p, `${w}.css`)))
    .map((f) => {
      if (!fs.existsSync(f)) throw new Error(`글꼴 CSS 없음: ${f}`);
      return `<link rel="stylesheet" href="file://${f}">`;
    })
    .join("");
}

function page(code) {
  const t = catalog(code);
  const fam = (FONT[code] ? `"${FAMILY[FONT[code]]}", ` : "") + '"Noto Sans", sans-serif';
  const pills = TEXT.pills.map((p) => `<span class="pill"><i></i>${esc(t(p))}</span>`).join("");
  return `<!DOCTYPE html><html lang="${code}"><head><meta charset="utf-8">${fontLinks(code)}<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{font-family:${fam};color:#f7f7f3;background:#071721;position:relative}
.glow{position:absolute;inset:0;background:
  radial-gradient(460px 340px at 50% 28%,rgba(122,229,173,.30),transparent 70%),
  radial-gradient(600px 420px at 8% 100%,rgba(13,40,48,1),transparent 70%),
  linear-gradient(135deg,#071721 0%,#0d2830 100%)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(187,246,212,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(187,246,212,.05) 1px,transparent 1px);background-size:48px 48px}
.wrap{position:absolute;inset:0;padding:36px 60px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.brand{margin-top:14px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:34px;letter-spacing:-.5px}
.brand svg{width:46px;height:46px;color:#bbf6d4}
.brand b{color:#7ae5ad}
.sec{margin-left:14px;padding:6px 14px;border:2px solid rgba(187,246,212,.45);border-radius:999px;font-size:22px;color:#bbf6d4;font-weight:500}
h1{margin-top:22px;font-weight:800;font-size:${code === "th" ? 54 : 58}px;line-height:1.18;letter-spacing:-1px;max-width:1080px}
h1 span{color:#bbf6d4;display:block}
.pills{margin-top:26px;display:flex;flex-wrap:wrap;justify-content:center;gap:12px;max-width:1080px}
.pill{display:inline-flex;align-items:center;gap:10px;padding:10px 18px;border-radius:999px;background:rgba(187,246,212,.10);border:1px solid rgba(187,246,212,.28);font-size:20px;font-weight:500;color:#e8fff1}
.pill i{width:10px;height:10px;border-radius:50%;background:#7ae5ad}
.lock{flex:none;width:190px;height:190px;color:#bbf6d4;opacity:.95}
</style></head><body><div class="glow"></div><div class="grid"></div>
<div class="wrap">
<svg class="lock" viewBox="0 0 40 40" fill="none" aria-hidden="true"><path d="M20 3L34 9V19C34 27.7 28.3 33 20 37C11.7 33 6 27.7 6 19V9L20 3Z" stroke="currentColor" stroke-width="1.6" opacity=".55"/><rect x="13" y="18.5" width="14" height="11" rx="2.6" fill="currentColor"/><path d="M15.6 18.5V15.4A4.4 4.4 0 0 1 24.4 15.4V18.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><circle cx="20" cy="23.2" r="1.5" fill="#071721"/><path d="M20 24.4V26.6" stroke="#071721" stroke-width="1.6" stroke-linecap="round"/></svg>
<div class="brand"><svg viewBox="0 0 40 40" fill="none" aria-hidden="true"><path d="M20 3L34 9V19C34 27.7 28.3 33 20 37C11.7 33 6 27.7 6 19V9L20 3Z" stroke="currentColor" stroke-width="2.8"/><rect x="15.5" y="18" width="9" height="8.5" rx="2" stroke="currentColor" stroke-width="2"/><path d="M17.5 18V15.8A2.5 2.5 0 0 1 22.5 15.8V18" stroke="currentColor" stroke-width="2"/></svg><span>SecureBox<b>.</b></span><span class="sec">.sec</span></div>
<h1>${esc(t(TEXT.line1))}<span>${esc(t(TEXT.line2))}</span></h1>
<div class="pills">${pills}</div>
</div></body></html>`;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "og-"));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  for (const code of LANGS) {
    const file = path.join(tmp, `${code}.html`);
    fs.writeFileSync(file, page(code));
    await p.goto(`file://${file}`);
    await p.evaluate(() => document.fonts.ready);
    const out = path.join(OUT, `og-${code}.jpg`);
    await p.screenshot({ path: out, type: "jpeg", quality: 88 });
    console.log(out, fs.statSync(out).size, "bytes");
  }
  await browser.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
