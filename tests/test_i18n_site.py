"""8개 언어 홈페이지(/en/, /ja/ ...)와 언어 선택 메뉴 검증."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_i18n  # noqa: E402

LANGS = ["ko", "en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]
TARGETS = LANGS[1:]
PAGES = build_i18n.PAGES + [build_i18n.APP_PAGE]
HANGUL = re.compile(r"[가-힣]")
SWITCH = re.compile(r"<!--lang-switch-->.*?<!--/lang-switch-->", re.S)


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def page_path(code, page):
    return page if code == "ko" else f"{code}/{page}"


class TestI18nSite(unittest.TestCase):
    def test_catalogs_complete_and_source_current(self):
        src = json.loads(read("i18n/source.ko.json"))
        self.assertEqual(set(build_i18n.extract()), set(src), "원문이 바뀌면 --extract 후 번역을 채워야 합니다")
        for code in TARGETS:
            tr = json.loads(read(f"i18n/{code}.json"))
            missing = [k for k in src if not tr.get(k, "").strip()]
            self.assertEqual(missing, [], code)

    def test_every_language_has_every_page(self):
        for code in TARGETS:
            for page in PAGES:
                html = read(page_path(code, page))
                self.assertIn(f'<html lang="{code}"', html, f"{code}/{page}")
                self.assertIsNone(HANGUL.search(SWITCH.sub("", html)), f"{code}/{page}에 한국어가 남음")

    def test_hreflang_and_switch_on_all_pages(self):
        for code in LANGS:
            for page in PAGES:
                rel = page_path(code, page)
                html = read(rel)
                for hl in LANGS + ["x-default"]:
                    self.assertIn(f'hreflang="{hl}"', html, rel)
                block = SWITCH.search(html)
                self.assertIsNotNone(block, rel)
                links = re.findall(r'<a href="([^"]+)" hreflang="([^"]+)"', block.group(0))
                self.assertEqual([hl for _, hl in links], LANGS, rel)
                self.assertEqual(block.group(0).count('aria-current="true"'), 1, rel)
                for href, _ in links:
                    target = (ROOT / rel).parent / href
                    if href.endswith("/"):
                        target = target / "index.html"
                    self.assertTrue(target.resolve().is_file(), f"{rel} → {href}")

    def test_relative_assets_resolve(self):
        for code in TARGETS:
            for page in PAGES:
                rel = page_path(code, page)
                html = read(rel)
                for ref in re.findall(r'(?:href|src)="(\.[^"#?]*)', html):
                    target = (ROOT / rel).parent / ref
                    if ref.endswith("/"):
                        target = target / "index.html"
                    self.assertTrue(target.resolve().exists(), f"{rel} → {ref}")

    def test_language_app_pages_share_one_build(self):
        ko_assets = set(re.findall(r'app/assets/[^"]+', read("app/index.html").replace("./assets/", "app/assets/")))
        for code in TARGETS:
            html = read(f"{code}/app/index.html")
            self.assertTrue(ko_assets <= set(re.findall(r'app/assets/[^"]+', html)), code)
            self.assertIn("wasm-unsafe-eval", html)

    def test_script_has_strings_for_every_language(self):
        js = read("script.js")
        for code in LANGS:
            key = f"'{code}'" if "-" in code else code
            self.assertRegex(js, rf"\n\s+{re.escape(key)}: {{ menuOpen:", code)

    def test_hosting_headers_cover_language_folders(self):
        cfg = json.loads(read("firebase.json"))["hosting"]["headers"]
        regexes = [h.get("regex", "") for h in cfg]
        self.assertTrue(any("zh-TW" in r and "/app/" in r for r in regexes))
        self.assertTrue(any("zh-TW" in r and "/app/" not in r for r in regexes))


if __name__ == "__main__":
    unittest.main()


class TestBrowserLanguageRedirect(unittest.TestCase):
    """첫 방문 시 브라우저 언어 페이지로 이동(미지원 언어는 영어), 메뉴에서 고른 언어는 기억."""

    def test_lang_script_exists_and_falls_back_to_english(self):
        js = read("lang.js")
        self.assertIn("navigator.languages", js)
        self.assertIn('"en"', js)
        self.assertIn("localStorage", js)

    def test_every_page_loads_lang_script_in_head_with_all_alternates(self):
        for code in LANGS:
            for page in PAGES:
                html = read(page_path(code, page))
                head = html.split("</head>", 1)[0]
                m = re.search(r'<script src="([^"]*lang\.js)" data-alt=\'([^\']*)\'></script>', head)
                self.assertIsNotNone(m, f"{code}/{page}")
                depth = page_path(code, page).count("/")
                self.assertEqual(m.group(1), "../" * depth + "lang.js", f"{code}/{page}")
                alt = json.loads(m.group(2))
                self.assertEqual(sorted(alt), sorted(LANGS), f"{code}/{page}")
                for target, href in alt.items():
                    resolved = (ROOT / page_path(code, page)).parent / href
                    if href.endswith("/"):
                        resolved = resolved / "index.html"
                    self.assertTrue(resolved.resolve().is_file(), f"{code}/{page} -> {target}: {href}")
