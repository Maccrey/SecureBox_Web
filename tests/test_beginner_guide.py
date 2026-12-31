"""초보자용 사용 방법과 새 기능 안내 계약.

- 사용 방법은 쉬운 말 풀이, 5가지 상황별 안내, 막힐 때 해결 방법을 함께 준다.
- 화면 단추 이름은 실제 앱 문구와 같아야 그대로 따라 할 수 있다.
- 출시 전 기능(NFC·휴대폰 승인·주소록)은 '출시 준비 중'으로만 적고, 한계를 함께 적는다.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ["en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]
BANNED = ("군사급", "해킹 불가능", "완벽한 보안", "복제 불가", "복제할 수 없", "하드월렛과 같은 보안", "100% 안전")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def block(html, tag, eid):
    m = re.search(r'<%s\b[^>]*id="%s"[\s\S]*?</%s>' % (tag, eid, tag), html)
    return m.group(0) if m else ""


class BeginnerGuide(unittest.TestCase):
    def setUp(self):
        self.html = read("guide.html")

    def test_plain_words_come_before_the_steps(self):
        start = block(self.html, "section", "guide-start")
        for word in (".sec 파일", ".zip 파일", "비밀번호", "공개키", "키 파일(.seckey)"):
            self.assertIn(f"<dt>{word}</dt>", start)
        self.assertLess(self.html.index('id="guide-start"'), self.html.index('class="guide-picker"'))

    def test_every_guide_says_how_to_know_it_worked(self):
        for sid in ("guide-password", "guide-recipient", "guide-decrypt", "guide-physical", "guide-nfc", "guide-phone"):
            self.assertIn('class="howto-ok"', block(self.html, "section", sid), sid)

    def test_zip_can_be_opened_without_unpacking(self):
        self.assertIn("압축을 풀지 않아도", block(self.html, "section", "guide-decrypt"))

    def test_unreleased_parts_are_marked(self):
        self.assertIn("출시 준비 중", block(self.html, "section", "guide-phone"))
        self.assertIn("출시 준비 중", block(self.html, "section", "guide-nfc"))

    def test_usb_and_nfc_keys_have_separate_manuals(self):
        # 2026-12-26 사용자 요청: USB와 NFC 설명서를 나누고 NFC 카드 구매 사양을 정확히 적는다.
        usb, nfc = block(self.html, "section", "guide-physical"), block(self.html, "section", "guide-nfc")
        self.assertNotIn("NFC", usb)
        for term in ("exFAT", "FAT32", "98바이트", "두 개", "예비 열쇠"):
            self.assertIn(term, usb)
        for page in ["guide.html"] + [f"{c}/guide.html" for c in LANGS]:
            body = block(read(page), "section", "guide-nfc")
            for term in ("NTAG215", "NTAG213", "NTAG216", "128", "137", "492", "868", "13.56 MHz", "ISO/IEC 14443 Type A",
                         "EM4100", "T5577", "MIFARE Classic", "Android 8.0", "25"):
                self.assertIn(term, body, page)
        # 실제 카드 시험 전이므로 확인된 제품처럼 적지 않는다.
        for term in ("실제 카드로 하는 시험은 아직 마치지 않았습니다", "지금 많이 사 두지 마세요", "복사할 수 있습니다", "되돌릴 수 없"):
            self.assertIn(term, nfc)

    def test_remembered_devices_keep_the_checks(self):
        # 자동 연결은 설치형 앱에서만 되고, 파일마다의 확인과 해제 방법을 함께 적는다.
        phone = block(self.html, "section", "guide-phone")
        for term in ("QR 코드와 열쇠, 비밀번호는 파일마다 다시 확인", "‘설정’에서", "‘연결 해제’", "웹 브라우저에서는 매번", "카메라를 쓸 수 없으면"):
            self.assertIn(term, phone)
        path = ROOT.parent / "SecureBox" / "apps/web/src/i18n"
        if not path.exists():
            self.skipTest("SecureBox 저장소 없음")
        for code in LANGS:
            words, html = json.loads((path / f"{code}.json").read_text(encoding="utf-8")), block(read(f"{code}/guide.html"), "section", "guide-phone")
            for k in ("nav.settings", "paired.forget"):
                self.assertIn(words[k], html, code)

    def test_common_problems_have_answers(self):
        help_ = block(self.html, "section", "guide-help")
        self.assertGreaterEqual(help_.count("<details>"), 6)
        for term in ("12자", "다운로드 폴더", "복구할 수 없습니다", "안전한 비밀번호 만들어 주기"):
            self.assertIn(term, help_)

    def test_button_names_match_the_tool(self):
        # 앱 저장소가 옆에 있을 때만 확인한다(이 저장소만 받은 곳에서는 건너뛴다).
        path = ROOT.parent / "SecureBox" / "apps/web/src/i18n"
        if not path.exists():
            self.skipTest("SecureBox 저장소 없음")
        keys = {
            "guide-password": ["encrypt.run", "pw.generate", "encrypt.step.files", "encrypt.step.run", "steps.next"],
            "guide-recipient": ["nav.keys", "keys.generate", "keys.copy", "encrypt.method.recipient"],
            "guide-decrypt": ["decrypt.run", "nav.decrypt", "preview.open"],
            "guide-physical": ["physical.usbWrite", "decrypt.selectKey"],
            "guide-nfc": ["nav.keys", "keys.generate", "physical.nfcWrite", "physical.nfcRead", "decrypt.run"],
            "guide-phone": ["phone.heading", "phone.viaBluetooth", "nav.approve", "approve.listen", "approve.scan", "approve.run"],
        }
        for code, page in [("ko", "guide.html")] + [(c, f"{c}/guide.html") for c in LANGS]:
            words, html = json.loads((path / f"{code}.json").read_text(encoding="utf-8")), read(page)
            for sid, names in keys.items():
                steps = re.search(r'<ol class="howto-steps">[\s\S]*?</ol>', block(html, "section", sid)).group(0)
                steps = steps.replace("&amp;", "&")
                for k in names:
                    with self.subTest(lang=code, key=k):
                        self.assertIn(words[k], steps)


class NewFeatureCopy(unittest.TestCase):
    def test_feature_cards_state_release_status(self):
        page = read("features.html")
        for eid in ("physical-key", "phone-approval", "key-contacts", "my-public-key", "phone-wallet", "folder-autolock", "large-files", "app-language"):
            card = block(page, "article", eid)
            self.assertIn("출시 준비 중", card, eid)
            self.assertIn('class="detail-limit"', card, eid)
        for lang in LANGS:
            self.assertIn('id="phone-approval"', read(f"{lang}/features.html"))

    def test_new_cards_tell_the_plan_and_the_limits(self):
        # 2026-12-31: 하드월렛, 지정 폴더 자동 암호화, 큰 파일의 범위와 한계를 앱과 같게 적는다.
        page = read("features.html")
        for eid, terms in {
            "phone-wallet": ("하드월렛", "로그인", "Pro 이상", "20MB", "Wi-Fi", "개인키는 휴대폰을 떠나지 않습니다"),
            "folder-autolock": ("Pro 이상", "원본을 지웁니다", "500MB", "앱이 닫혀 있는 동안", "누구도"),
            "large-files": ("1GB", "20GB", "빈 공간"),
            "app-language": ("8개 언어",),
        }.items():
            card = block(page, "article", eid)
            for term in terms:
                self.assertIn(term, card, eid)
            for lang in LANGS:
                self.assertIn(f'id="{eid}"', read(f"{lang}/features.html"))

    def test_public_key_locking_waits_for_login(self):
        # 2026-12-30 사용자 결정: 받는 사람 공개키로 잠그기는 로그인 사용자만. 공개 도구에는 아직 로그인이 없다.
        recipient = block(read("guide.html"), "section", "guide-recipient")
        self.assertIn("출시 준비 중", recipient)
        self.assertNotIn('href="./app/#/encrypt"', recipient)
        self.assertIn('href="./app/#/keys"', recipient)
        for text in (block(read("encryption.html"), "section", "post-quantum"), block(read("guide.html"), "section", "guide-physical"),
                     block(read("features.html"), "article", "physical-key"), read("app/index.html")):
            self.assertRegex(text, r"공개키로 잠그[^.]*로그인[^.]*출시 준비 중")

    def test_layers_are_explained_with_limits(self):
        layers = block(read("security.html"), "section", "security-layers")
        for term in ("가진 것", "아는 것", "QR 코드", "2단계", "3단계", "복사할 수 있", "악성코드"):
            self.assertIn(term, layers)

    def test_home_introduces_new_features(self):
        news = block(read("index.html"), "section", "whats-new")
        self.assertIn('href="./guide.html"', news)
        self.assertIn("출시 준비 중", news)
        for eid in ("phone-wallet", "folder-autolock", "large-files"):
            self.assertIn(f'href="./features.html#{eid}"', news)

    def test_no_exaggeration(self):
        for page in ("guide.html", "features.html", "security.html", "index.html"):
            for word in BANNED:
                self.assertNotIn(word, read(page), page)


if __name__ == "__main__":
    unittest.main()
