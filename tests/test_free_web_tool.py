"""무료 웹 도구(/app/) 통합 계약: 메뉴·홈·SEC 열기에서 진입, 브라우저 안 처리 CSP, 빌드 산출물 존재."""
from pathlib import Path
import json, re, unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("index.html", "incidents.html", "features.html", "stories.html", "pricing.html", "security.html", "open-sec.html")
def read(p): return (ROOT / p).read_text(encoding="utf-8")

class FreeWebToolContract(unittest.TestCase):
    def test_every_page_links_free_tool(self):
        for page in PAGES:
            with self.subTest(page=page):
                html = read(page)
                self.assertIn('<a class="nav-cta" href="./app/">무료로 암호화하기', html)
                self.assertIn('<a href="./app/">무료 웹 암호화</a>', html)

    def test_home_and_recipient_entry(self):
        self.assertIn('href="./app/#/encrypt"', read("index.html"))
        self.assertIn('href="./app/#/decrypt"', read("index.html"))
        self.assertIn('href="./app/#/decrypt"', read("open-sec.html"))
        self.assertIn('href="./app/"', read("pricing.html"))

    def test_tool_page_is_built_and_local_only(self):
        html = read("app/index.html")
        self.assertIn('<div id="root">', html)
        self.assertRegex(html, r'<script type="module" crossorigin src="\./assets/index-[\w-]+\.js"></script>')
        for asset in re.findall(r'\./assets/([\w.-]+)', html):
            self.assertTrue((ROOT / "app/assets" / asset).exists(), asset)
        self.assertTrue(list((ROOT / "app/assets").glob("*.wasm")))
        csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html).group(1)
        self.assertIn("'wasm-unsafe-eval'", csp)
        self.assertIn("connect-src 'self'", csp)
        self.assertNotIn("http", csp)
        self.assertIn("서버로 전송되지 않습니다", html)
        for name in ("Firebase", "Firestore", "Polar", "googleapis"):
            self.assertNotIn(name, html)
        for js in (ROOT / "app/assets").glob("*.js"):
            body = js.read_text(encoding="utf-8")
            self.assertNotIn("firebase", body.lower(), js.name)

    def test_hosting_headers_split(self):
        cfg = json.loads(read("firebase.json"))["hosting"]["headers"]
        app = [h for h in cfg if h.get("source") == "/app/**"][0]
        csp = [h["value"] for h in app["headers"] if h["key"] == "Content-Security-Policy"][0]
        self.assertIn("'wasm-unsafe-eval'", csp)
        wildcard = [h for h in cfg if h.get("source") == "**"][0]
        self.assertFalse(any(h["key"] == "Content-Security-Policy" for h in wildcard["headers"]))


    def test_public_build_has_no_dev_backend(self):
        # 공개 app/에는 개발용 로그인 백엔드(합성 계정·데모 데이터)가 없어야 한다.
        for js in (ROOT / "app/assets").glob("*.js"):
            body = js.read_text(encoding="utf-8")
            self.assertNotIn("demo.google@example.com", body, js.name)
            self.assertNotIn("f_7k2a9q", body, js.name)

    def test_dev_preview_is_marked_and_hidden(self):
        # 개발용 미리보기는 커밋하지 않는다(.gitignore). 로컬에 만들어 두었다면 검색 제외 표시가 있어야 한다.
        self.assertIn("preview/", read(".gitignore").splitlines())
        if (ROOT / "preview/app/index.html").exists():
            self.assertIn("noindex, nofollow", read("preview/app/index.html"))
        cfg = json.loads(read("firebase.json"))["hosting"]["ignore"]
        self.assertIn("preview/**", cfg)

if __name__ == "__main__": unittest.main()
