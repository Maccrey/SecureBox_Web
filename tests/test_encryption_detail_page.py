"""보안 안내의 암호화 요약과 별도 상세 페이지(encryption.html) 계약."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_i18n  # noqa: E402

LANGS = ["en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]
BANNED = ("군사급", "해킹 불가능", "완벽한 보안", "절대 뚫리지", "100% 안전")


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


class EncryptionSummaryOnSecurityPage(unittest.TestCase):
    def test_security_page_shows_key_points_and_detail_button(self):
        html = read("security.html")
        block = re.search(r'<section[^>]*id="encryption-summary"[\s\S]*?</section>', html)
        self.assertIsNotNone(block, "보안 안내에 암호화 요약 섹션이 필요합니다")
        body = block.group(0)
        for term in ("AES-256-GCM", "Argon2id"):
            self.assertIn(term, body)
        self.assertRegex(body, r'<a class="btn btn-primary" href="\./encryption\.html">')

    def test_language_pages_link_to_their_own_detail_page(self):
        for code in LANGS:
            self.assertIn('href="./encryption.html"', read(f"{code}/security.html"), code)
            self.assertTrue((ROOT / code / "encryption.html").is_file(), code)


class EncryptionDetailPage(unittest.TestCase):
    def setUp(self):
        self.html = read("encryption.html")

    def test_page_is_part_of_multilingual_build(self):
        self.assertIn("encryption.html", build_i18n.PAGES)

    def test_describes_actual_algorithms(self):
        for term in ("AES-256-GCM", "ChaCha20-Poly1305", "Argon2id", "HKDF-SHA-256", "HMAC-SHA-256", "128 MiB"):
            self.assertIn(term, self.html)

    def test_adopters_have_official_sources_and_no_endorsement_claim(self):
        sources = re.findall(r'<a href="(https://[^"]+)" target="_blank" rel="noopener noreferrer" class="incident-source">', self.html)
        self.assertGreaterEqual(len(sources), 8)
        for host in ("nist.gov", "defense.gov", "google.com", "amazon.com", "apple.com", "rfc-editor.org", "owasp.org", "bitwarden.com"):
            self.assertTrue(any(host in s for s in sources), host)
        self.assertIn("SecureBox를 사용하거나 보증한다는 뜻이 아닙니다", self.html)

    def test_no_exaggerated_copy_and_no_external_assets(self):
        for word in BANNED:
            self.assertNotIn(word, self.html)
        self.assertIsNone(re.search(r'<script[^>]+src="https?://', self.html))
        self.assertIsNone(re.search(r'<link[^>]+rel="stylesheet"[^>]*href="https?://|<link[^>]+href="https?://[^"]*"[^>]*rel="stylesheet"', self.html))
        self.assertIn("connect-src 'none'", self.html)

    def test_calls_to_action(self):
        self.assertIn('href="./app/#/encrypt"', self.html)
        self.assertIn('href="./security.html"', self.html)


if __name__ == "__main__":
    unittest.main()
