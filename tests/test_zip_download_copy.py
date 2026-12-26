"""무료 웹 도구가 .sec 대신 .zip(.sec + 복호화 설명서)으로 내려받는 현재 동작과 홈페이지 문구가 맞는지 검사한다."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class ZipDownloadCopy(unittest.TestCase):
    def test_home_steps_attach_zip(self):
        page = read("index.html")
        self.assertNotIn("메일에는 .sec만 넣고", page)
        self.assertNotIn("<h3>암호문만 첨부</h3>", page)
        self.assertIn("<h3>.zip 파일 첨부</h3>", page)
        self.assertIn(".zip 안의 설명서", page)
        self.assertIn("계약서_최종.zip", page)

    def test_free_tool_page_explains_zip(self):
        for path in ("scripts/app_template.html", "app/index.html"):
            with self.subTest(path=path):
                page = read(path)
                self.assertNotIn(".sec 다운로드 후 첨부", page)
                self.assertNotIn("만들어진 .sec 파일만", page)
                self.assertIn(".zip 다운로드 후 첨부", page)
                self.assertIn("설명서", page)

    def test_recipient_guide_takes_zip_as_is(self):
        page = read("open-sec.html")
        self.assertIn("압축을 풀지 않아도", page)
        self.assertIn("복호화 설명서", page)

    def test_faq_and_pricing_mention_zip(self):
        self.assertIn(".zip", read("security.html"))
        self.assertNotIn("이메일 .sec 첨부 준비", read("pricing.html"))
        self.assertNotIn("이메일 .sec 첨부는 무료", read("security.html"))

    def test_all_platforms_deliver_zip(self):
        feat = read("features.html")
        self.assertNotIn("암호화가 끝난 .sec만 저장합니다", feat)
        self.assertNotIn("지원되는 공유 대상에는 .sec만 전달합니다", feat)
        self.assertNotIn("<li>.sec 파일 첨부</li>", feat)
        self.assertIn("USB에 암호문 .zip만 저장", feat)
        stories = read("stories.html")
        self.assertNotIn("원본 대신 .sec 준비", stories)
        self.assertNotIn("암호화한 .sec 파일을 채팅에 첨부", stories)
        guide = read("open-sec.html")
        for os_name_hint in ("받은 .zip을 SecureBox 복호화 화면에", "받은 .zip을 SecureBox 창에", ".zip이나 .sec 파일을 가져와", "받은 .zip이나 .sec를"):
            self.assertIn(os_name_hint, guide)
        self.assertNotIn("향후 SecureBox에서 .sec 파일을 이메일·메신저로 전송할 때", guide)
        self.assertNotIn("사용자가 완성된 .sec 파일을 채팅에 첨부", read("security.html"))

    def test_translations_follow(self):
        for lang in ("en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"):
            with self.subTest(lang=lang):
                self.assertIn(".zip", read(f"{lang}/index.html"))
                self.assertIn(".zip", read(f"{lang}/open-sec.html"))
                self.assertIn(".zip", read(f"{lang}/app/index.html"))


if __name__ == "__main__":
    unittest.main()
