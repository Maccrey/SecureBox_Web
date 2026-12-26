"""사용 방법 애니메이션 페이지(guide.html) 계약.

비밀번호 방식 암호화, 받는 사람 공개키(양자내성) 암호화, 복호화를 단계별 애니메이션으로 보여 주고
8개 언어로 생성된다. 애니메이션 문구는 HTML 텍스트로 두어 번역 빌드가 처리하게 한다(스크립트에 문구 없음).
"""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_i18n  # noqa: E402

LANGS = ["en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]
GUIDES = ("guide-password", "guide-recipient", "guide-decrypt", "guide-physical", "guide-nfc", "guide-phone")
NAV_PAGES = ("index.html", "incidents.html", "features.html", "stories.html", "pricing.html",
             "security.html", "encryption.html", "open-sec.html", "guide.html")
BANNED = ("군사급", "해킹 불가능", "완벽한 보안", "절대 뚫리지", "100% 안전")


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def section(html, sid):
    m = re.search(r'<section[^>]*id="%s"[\s\S]*?</section>' % sid, html)
    return m.group(0) if m else None


class GuidePage(unittest.TestCase):
    def setUp(self):
        self.html = read("guide.html")

    def test_part_of_multilingual_build(self):
        self.assertIn("guide.html", build_i18n.PAGES)
        for code in LANGS:
            page = read(f"{code}/guide.html")
            for sid in GUIDES:
                self.assertIsNotNone(section(page, sid), f"{code}:{sid}")

    def test_animated_guides_have_matching_frames_and_steps(self):
        for sid in GUIDES:
            with self.subTest(guide=sid):
                body = section(self.html, sid)
                self.assertIsNotNone(body, sid)
                self.assertIn("data-howto", body)
                frames = re.findall(r'class="howto-frame[^"]*" data-frame="(\d+)"', body)
                steps = re.findall(r'data-howto-go="(\d+)"', body)
                self.assertGreaterEqual(len(frames), 4)
                self.assertEqual(frames, [str(i) for i in range(1, len(frames) + 1)])
                self.assertEqual(steps, frames)
                for ctl in ("data-howto-prev", "data-howto-toggle", "data-howto-next"):
                    self.assertIn(ctl, body)

    def test_describes_real_flows(self):
        pw = section(self.html, "guide-password")
        for term in ("비밀번호 방식", "암호화하기", ".zip", "전화·문자"):
            self.assertIn(term, pw)
        rc = section(self.html, "guide-recipient")
        for term in ("키 만들기[양자내성]", "새 키 만들기", ".seckey", "SBPK1-", "받는 사람 공개키(양자내성)", "비밀번호를 따로 알려 줄 필요가 없습니다"):
            self.assertIn(term, rc)
        dc = section(self.html, "guide-decrypt")
        for term in ("복호화하기", ".sec 파일", "키 파일 비밀번호", "바뀌지 않았는지"):
            self.assertIn(term, dc)

    def test_links_to_real_tool_tabs(self):
        for href in ("./app/#/encrypt", "./app/#/decrypt", "./app/#/keys"):
            self.assertIn(f'href="{href}"', self.html)

    def test_strict_csp_without_inline_code_or_external_assets(self):
        self.assertIn("connect-src 'none'", self.html)
        self.assertIn("script-src 'self'", self.html)
        self.assertNotRegex(self.html, r'\sstyle="')
        self.assertIsNone(re.search(r"<style\b", self.html))
        for tag in re.findall(r"<script\b[^>]*>", self.html):
            self.assertIn("src=", tag)
        self.assertIsNone(re.search(r'src="https?://', self.html))
        self.assertIsNone(re.search(r'<link[^>]+rel="stylesheet"[^>]*href="https?://', self.html))

    def test_no_exaggerated_copy(self):
        for word in BANNED:
            self.assertNotIn(word, self.html)

    def test_script_drives_animation_without_hardcoded_copy(self):
        js = read("script.js")
        self.assertIn("[data-howto]", js)
        self.assertIn("prefers-reduced-motion", js)
        block = js[js.index("howto-guide:start"):js.index("howto-guide:end")]
        self.assertIsNone(re.search(r"[가-힣]", block), "애니메이션 문구는 HTML에 둡니다")


class GuideNavigation(unittest.TestCase):
    def test_every_page_menu_links_guide_before_open_sec(self):
        for page in NAV_PAGES:
            with self.subTest(page=page):
                nav = re.search(r'<nav aria-label="주 메뉴" class="nav-links" id="nav-links">([\s\S]*?)</nav>', read(page)).group(1)
                self.assertIn('href="./guide.html"', nav)
                self.assertLess(nav.index("사용 방법"), nav.index("SEC 파일 열기"))
        self.assertRegex(read("guide.html"), r'aria-current="page"[^>]*href="\./guide\.html"')

    def test_free_tool_menu_links_guide(self):
        self.assertIn('href="../guide.html"', read("app/index.html"))

    def test_entry_points(self):
        self.assertIn('href="./guide.html"', read("index.html"))
        self.assertIn('href="./guide.html#guide-decrypt"', read("open-sec.html"))




class GuideFollowUp(unittest.TestCase):
    """2026-12-09 사용자 요청: 상단 메뉴 유지(햄버거로 접지 않음), 눈에 띄는 사용 방법 버튼, 재생을 눌러야만 움직임."""

    def test_menu_is_not_collapsed_into_hamburger(self):
        css = read("styles.css")
        js = read("script.js")
        self.assertNotIn("nav-compact", css + js)
        self.assertIn("nav-two-row", css + js)

    def test_guide_menu_item_is_highlighted_button(self):
        for page in NAV_PAGES:
            with self.subTest(page=page):
                nav = re.search(r'<nav aria-label="주 메뉴" class="nav-links" id="nav-links">([\s\S]*?)</nav>', read(page)).group(1)
                self.assertRegex(nav, r'<a (aria-current="page" )?class="nav-guide" href="\./guide\.html">')
        self.assertIn(".nav-guide", read("styles.css"))

    def test_free_tool_has_prominent_guide_buttons(self):
        for path in ("app/index.html", "scripts/app_template.html"):
            html = read(path)
            hero = re.search(r'<section class="subhero tool-hero">[\s\S]*?</section>', html).group(0)
            self.assertIn('class="btn btn-guide" href="../guide.html"', hero, path)
            self.assertIn('class="tool-guide-bar"', html, path)

    def test_animation_waits_for_play(self):
        js = read("script.js")
        block = js[js.index("howto-guide:start"):js.index("howto-guide:end")]
        self.assertIn("let playing = false", block)
        self.assertNotIn("reduceMotion", block)
        self.assertIn(".howto.is-still", read("styles.css"))


class GuidePicker(unittest.TestCase):
    """2026-12-09 사용자 요청: 한 페이지에 다 보이지 않고 선택한 애니메이션만, 기본은 비밀번호 방식."""

    def test_picker_lists_all_guides_with_password_default(self):
        html = read("guide.html")
        picker = re.search(r'<div class="guide-picker"[\s\S]*?</div>', html)
        self.assertIsNotNone(picker)
        tabs = re.findall(r'data-guide-tab="([\w-]+)"', picker.group(0))
        self.assertEqual(tabs, list(GUIDES))
        self.assertRegex(picker.group(0), r'aria-selected="true"[^>]*data-guide-tab="guide-password"')
        for sid in GUIDES:
            self.assertRegex(section(html, sid), r'data-guide-panel')
        for code in LANGS:
            self.assertIn('class="guide-picker"', read(f"{code}/guide.html"), code)

    def test_script_shows_only_selected_guide(self):
        js = read("script.js")
        block = js[js.index("howto-guide:start"):js.index("howto-guide:end")]
        self.assertIn("[data-guide-tab]", block)
        self.assertIn("hidden", block)
        self.assertIn("guide-password", block)


if __name__ == "__main__":
    unittest.main()
