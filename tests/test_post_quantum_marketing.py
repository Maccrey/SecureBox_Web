"""양자내성암호(PQC) 소개 계약: 실제 구현 범위·플랫폼 상태를 과장 없이 알린다.

기준: Maccrey/SecureBox docs/security/PQC_PLATFORM_STATUS.md (2026-12-08).
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LANGS = ["en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]
BANNED = (
    "양자 해킹 불가능", "양자컴퓨터도 절대", "절대 해킹 불가능", "100% 완벽", "완벽한 보안",
    "NIST 인증 제품", "NIST 인증", "미래에도 영원히 안전", "모든 양자 공격 차단", "군사급",
)


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def section(html, sid):
    m = re.search(r'<section[^>]*id="%s"[\s\S]*?</section>' % sid, html)
    return m.group(0) if m else None


class PostQuantumDetail(unittest.TestCase):
    def setUp(self):
        self.body = section(read("encryption.html"), "post-quantum")

    def test_section_exists_and_names_real_algorithms(self):
        self.assertIsNotNone(self.body, "encryption.html에 post-quantum 섹션이 필요합니다")
        for term in ("ML-KEM-768", "FIPS 203", "X25519", "X-Wing", "AES-256-GCM"):
            self.assertIn(term, self.body)

    def test_cites_official_fips_203(self):
        self.assertIn('href="https://csrc.nist.gov/pubs/fips/203/final"', self.body)

    def test_platform_status_matches_status_document(self):
        rows = dict(re.findall(r'<th scope="row">([^<]+)</th><td>([^<]+)</td>', self.body))
        self.assertEqual(rows.get("Web"), "적용 완료 · 추가 검증 중 (Chrome에서 확인)")
        self.assertEqual(rows.get("Windows"), "개발 중")
        for name in ("macOS", "Android"):
            self.assertEqual(rows.get(name), "개발 중", name)
        for name in ("iOS", "iPadOS"):
            self.assertEqual(rows.get(name), "지원 예정", name)

    def test_public_tool_gate_matches_user_decision(self):
        # 2026-12-08 사용자 결정: Chrome에서 동작하면 공개 도구에 노출(다른 브라우저 미확인 명시)
        self.assertIn("Chrome 기준으로 확인을 마쳤고, 다른 브라우저는 아직 확인하지 않았습니다", self.body)
        self.assertNotIn("독립 보안 검토를 마친 뒤", self.body)

    def test_public_tool_ships_recipient_mode(self):
        # 공개 무료 도구(app/) 빌드에 양자내성 공개키 화면이 들어 있어야 상태표의 "적용 완료"가 사실이 된다
        import glob
        js = "".join(Path(f).read_text(encoding="utf-8") for f in glob.glob(str(ROOT / "app/assets/index-*.js")))
        self.assertIn("SBPK1", js)

    def test_existing_files_keep_opening(self):
        self.assertIn("기존 .sec 파일", self.body)
        self.assertIn("그대로 열", self.body)

    def test_no_exaggerated_claims(self):
        for page in ["encryption.html", "security.html"] + [f"{c}/encryption.html" for c in LANGS]:
            text = read(page)
            for word in BANNED:
                self.assertNotIn(word, text, page)


class PostQuantumSummary(unittest.TestCase):
    def test_security_summary_mentions_hybrid_and_links_detail(self):
        body = section(read("security.html"), "encryption-summary")
        self.assertIn("ML-KEM-768", body)
        self.assertIn('href="./encryption.html#post-quantum"', body)

    def test_language_pages_carry_the_section(self):
        for code in LANGS:
            html = read(f"{code}/encryption.html")
            body = section(html, "post-quantum")
            self.assertIsNotNone(body, code)
            self.assertIn("ML-KEM-768", body, code)
            self.assertIn("FIPS 203", body, code)


if __name__ == "__main__":
    unittest.main()
