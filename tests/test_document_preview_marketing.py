"""문서 미리보기 안내: 웹에서 되는 미리보기와 출시 전인 ‘미리보기만 허용’을 구분하고 한계를 함께 적는다."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ["en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class DocumentPreviewCopy(unittest.TestCase):
    def test_features_card_states_release_status_and_limit(self):
        card = re.search(r'<article class="detail-card" id="document-preview">.*?</article>', read("features.html"), re.S)
        self.assertIsNotNone(card)
        text = card.group(0)
        self.assertIn("출시 준비 중", text)
        self.assertIn("미리보기만 허용", text)
        self.assertIn("화면 캡처", text)
        self.assertIn("이미지(PNG·JPG", text)

    def test_pricing_separates_free_preview_from_upcoming(self):
        page = read("pricing.html")
        self.assertEqual(page.count("<li>미리보기만 허용(다운로드 없음, 출시 예정)</li>"), 3)
        self.assertIn("<li>복호화한 문서·이미지 미리보기</li>", page)

    def test_faq_does_not_promise_copy_protection(self):
        page = read("security.html")
        self.assertIn("받는 사람이 문서를 내려받지 못하게 할 수 있나요?", page)
        self.assertIn("화면 캡처나 촬영", page)
        for banned in ("유출 불가", "복사 불가능", "완벽하게 차단"):
            self.assertNotIn(banned, page)

    def test_every_language_has_the_card(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                self.assertIn('id="document-preview"', read(f"{lang}/features.html"))

    def test_public_tool_really_has_the_preview(self):
        # 안내에 "웹에서 무료"라고 적었으므로 공개 도구에도 그 기능이 들어 있어야 한다.
        tool = "".join(js.read_text(encoding="utf-8") for js in (ROOT / "app" / "assets").glob("index-*.js"))
        self.assertIn("preview.open", tool)


if __name__ == "__main__":
    unittest.main()
