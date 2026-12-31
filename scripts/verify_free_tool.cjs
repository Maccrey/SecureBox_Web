// 무료 웹 도구(/app/) 실브라우저 검증: GitHub Pages처럼 하위 경로(/SecureBox_Web/)에서 서빙한 뒤
// 암호화→다운로드→복호화 왕복, 외부·비GET 요청 0건, 콘솔 오류(CSP 위반 포함) 0건을 확인한다.
// 사용법: python -m http.server 8765 --directory <상위 폴더>  (이 저장소가 <상위>/SecureBox_Web 에 있어야 함)
//         node scripts/verify_free_tool.cjs http://127.0.0.1:8765/SecureBox_Web/ [스크린샷 폴더]
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const BASE = process.argv[2] || "http://127.0.0.1:8765/SecureBox_Web/";
const SHOTS = process.argv[3];
const PASSWORD = "vivid-otter-mango-lantern-73";
const SECRET = "합성 테스트 계약서 내용 2026";

(async () => {
  const browser = await chromium.launch();
  const failures = [];
  for (const vp of [{ width: 1440, height: 900 }, { width: 375, height: 812 }]) {
    const page = await browser.newPage({ viewport: vp, acceptDownloads: true, locale: "ko-KR" });
    page.setDefaultTimeout(15000);
    const errors = [];
    const reqs = [];
    page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("request", (r) => reqs.push(r));

    await page.goto(BASE + "app/#/encrypt");
    await page.getByLabel("파일 선택").setInputFiles({ name: "계약서.txt", mimeType: "text/plain", buffer: Buffer.from(SECRET) });
    const next = page.getByRole("button", { name: "다음", exact: true });
    await next.click();
    await page.getByLabel("비밀번호", { exact: true }).fill(PASSWORD);
    await page.getByLabel("비밀번호 확인").fill(PASSWORD);
    await next.click();
    await page.getByRole("button", { name: "암호화하기" }).click();
    let dl = page.waitForEvent("download", { timeout: 20000 });
    await page.getByRole("button", { name: /다운로드 · / }).click({ timeout: 60000 });
    // 기본은 .sec와 설명서를 묶은 .zip이다. 받는 사람처럼 풀지 않고 그대로 연다.
    const pack = await dl;
    const sec = fs.readFileSync(await pack.path());
    if (!pack.suggestedFilename().endsWith(".zip")) failures.push(`${vp.width}: 전달 패키지가 .zip이 아님`);
    if (!sec.includes(Buffer.from("SECBOX\r\n", "latin1"))) failures.push(`${vp.width}: .sec 매직 불일치`);
    if (sec.includes(Buffer.from(SECRET))) failures.push(`${vp.width}: 평문 노출`);
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `encrypt-${vp.width}.png`), fullPage: true });

    await page.goto(BASE + "app/#/decrypt");
    await page.getByLabel(".sec 파일 선택").setInputFiles({ name: "계약서.zip", mimeType: "application/zip", buffer: sec });
    await page.getByLabel("비밀번호", { exact: true }).fill(PASSWORD);
    await page.getByRole("button", { name: "복호화하기" }).click();
    await page.getByText("인증이 끝난 파일 1개를 복원했습니다.").waitFor({ timeout: 60000 });
    dl = page.waitForEvent("download", { timeout: 20000 });
    await page.getByRole("button", { name: "다운로드: 계약서.txt" }).click();
    const plain = fs.readFileSync(await (await dl).path()).toString("utf8");
    if (plain !== SECRET) failures.push(`${vp.width}: 복호화 결과 불일치`);

    const origin = new URL(BASE).origin;
    for (const r of reqs) {
      const u = new URL(r.url());
      if (u.protocol === "blob:" || u.protocol === "data:") continue;
      if (u.origin !== origin || r.method() !== "GET" || r.postData() || r.url().includes(PASSWORD))
        failures.push(`${vp.width}: 허용되지 않은 요청 ${r.method()} ${r.url()}`);
    }
    for (const e of errors) failures.push(`${vp.width}: 콘솔 오류 ${e}`);

    // 홈·SEC 열기 페이지에서 무료 도구로 가는 링크가 동작하는지
    await page.goto(BASE + "index.html");
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `home-${vp.width}.png`), fullPage: true });
    await page.goto(BASE + "open-sec.html");
    await page.locator('a[href="./app/#/decrypt"]').first().click();
    await page.getByText(".sec 파일 고르기").first().waitFor({ timeout: 10000 });
    await page.close();
    console.log(`viewport ${vp.width}: 요청 ${reqs.length}건 검사`);
  }
  await browser.close();
  if (failures.length) { console.error("실패:\n" + failures.join("\n")); process.exit(1); }
  console.log("무료 웹 도구 검증 통과");
})().catch((e) => { console.error(e); process.exit(1); });
