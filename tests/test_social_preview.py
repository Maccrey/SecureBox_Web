"""링크 공유 미리보기(Open Graph·Twitter 카드) 검사.

티스토리·카카오톡·네이버 블로그·페이스북·X·슬랙·디스코드·텔레그램·라인은 링크를 붙여 넣으면
JavaScript를 실행하지 않고 HTML의 og:* 메타 태그만 읽는다. 이미지가 없거나 상대 주소·WebP·SVG면
카드에 이미지가 나오지 않는다.
"""
from __future__ import annotations

import re
import struct
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["ko", "en", "ja", "zh-CN", "zh-TW", "fil", "th", "ru"]
PAGES = [
    "index.html", "incidents.html", "features.html", "stories.html", "pricing.html",
    "security.html", "encryption.html", "open-sec.html", "guide.html", "app/index.html",
]
SITE = "https://" + (ROOT / "CNAME").read_text(encoding="utf-8").strip()


def page_path(code: str, page: str) -> Path:
    return ROOT / page if code == "ko" else ROOT / code / page


def head(code: str, page: str) -> str:
    src = page_path(code, page).read_text(encoding="utf-8")
    return src.split("</head>", 1)[0]


def meta(h: str, key: str) -> list[str]:
    attr = "name" if key.startswith("twitter:") else "property"
    return re.findall(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)"/>', h)


def jpeg_size(data: bytes) -> tuple[int, int]:
    assert data[:2] == b"\xff\xd8", "JPEG가 아님"
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + length
    raise AssertionError("SOF 없음")


CASES = [(c, p) for c in LANGS for p in PAGES]


@pytest.mark.parametrize("code,page", CASES)
def test_every_page_has_complete_open_graph(code: str, page: str) -> None:
    h = head(code, page)
    for key in ["og:type", "og:site_name", "og:url", "og:title", "og:description", "og:image",
                "og:image:width", "og:image:height", "og:image:type", "og:locale",
                "twitter:card", "twitter:image"]:
        values = meta(h, key)
        assert len(values) == 1 and values[0].strip(), f"{code}/{page}: {key} 없음 또는 중복"
    assert meta(h, "twitter:card") == ["summary_large_image"]
    assert meta(h, "og:image:width") == ["1200"] and meta(h, "og:image:height") == ["630"]
    assert meta(h, "og:image:type") == ["image/jpeg"]


@pytest.mark.parametrize("code,page", CASES)
def test_share_urls_are_absolute_on_real_domain(code: str, page: str) -> None:
    h = head(code, page)
    url = meta(h, "og:url")[0]
    image = meta(h, "og:image")[0]
    assert url.startswith(SITE + "/") and image.startswith(SITE + "/")
    assert re.search(rf'<link rel="canonical" href="{re.escape(url)}"/>', h)
    assert re.search(r"/assets/social/og-[A-Za-z-]+\.jpg\?v=\d+$", image)
    # hreflang도 실제 도메인을 가리켜야 한다(다른 도메인이면 검색·공유 서비스가 페이지를 혼동).
    for href in re.findall(r'hreflang="[^"]+" href="([^"]+)"', h):
        assert href.startswith(SITE + "/"), href


@pytest.mark.parametrize("code,page", CASES)
def test_share_text_matches_page_language(code: str, page: str) -> None:
    h = head(code, page)
    title = re.search(r"<title>(.*?)</title>", h, re.S).group(1).strip()
    assert meta(h, "og:title") == [title]
    assert meta(h, "og:image")[0].split("?")[0].endswith(f"/og-{code}.jpg")
    if code != "ko":
        assert not re.search(r"[가-힣]", meta(h, "og:title")[0] + meta(h, "og:description")[0])


@pytest.mark.parametrize("code", LANGS)
def test_share_image_file_is_small_1200x630_jpeg(code: str) -> None:
    f = ROOT / "assets" / "social" / f"og-{code}.jpg"
    data = f.read_bytes()
    assert jpeg_size(data) == (1200, 630)
    # 왓츠앱·카카오톡 등은 큰 이미지를 건너뛰므로 300KB 아래로 유지한다.
    assert len(data) < 300 * 1024
