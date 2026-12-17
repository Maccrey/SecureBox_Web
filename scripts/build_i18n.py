#!/usr/bin/env python3
"""한국어 원본 페이지에서 언어별 페이지(/en/, /ja/ ...)를 만든다.

- 원본: 루트의 8개 페이지 + app/index.html(무료 웹 도구 페이지, build_free_tool.py 결과)
- 번역: i18n/<lang>.json  {"<id>": "번역문"}  (id = 한국어 문장의 sha1 앞 10자리)
- 원문 목록: i18n/source.ko.json  {"<id>": "한국어 원문"}  (--extract 로 갱신)
- 번역이 하나라도 빠지면 실패한다(한국어가 섞인 페이지를 내보내지 않음).
- 모든 페이지(한국어 포함)에 hreflang 대체 링크와 언어 선택 메뉴를 넣는다.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I18N = ROOT / "i18n"
PAGES = ["index.html", "incidents.html", "features.html", "stories.html", "pricing.html", "security.html", "encryption.html", "open-sec.html", "guide.html"]
APP_PAGE = "app/index.html"
# 공개 주소: GitHub Pages 사용자 도메인(CNAME)과 같아야 hreflang·canonical·og:url·og:image가 실제 사이트를 가리킨다.
SITE = "https://" + (ROOT / "CNAME").read_text(encoding="utf-8").strip()
# 링크 공유 미리보기 이미지(scripts/build_og_images.cjs). 이미지를 바꾸면 값을 올려 카카오·페이스북 등 캐시를 갱신한다.
OG_IMAGE_VERSION = "20261217"
OG_LOCALE = {"ko": "ko_KR", "en": "en_US", "ja": "ja_JP", "zh-CN": "zh_CN", "zh-TW": "zh_TW", "fil": "fil_PH", "th": "th_TH", "ru": "ru_RU"}

# (폴더/코드, html lang, 언어 이름)
LANGS = [
    ("ko", "ko", "한국어"),
    ("en", "en", "English"),
    ("ja", "ja", "日本語"),
    ("zh-CN", "zh-CN", "简体中文"),
    ("zh-TW", "zh-TW", "繁體中文"),
    ("fil", "fil", "Filipino"),
    ("th", "th", "ไทย"),
    ("ru", "ru", "Русский"),
]
TARGETS = [code for code, _, _ in LANGS if code != "ko"]

HANGUL = re.compile(r"[가-힣]")
TOKEN = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)", re.S | re.I)
ATTR = re.compile(r'\b(content|aria-label|alt|title|placeholder|data-i18n-text)="([^"]*)"')
SWITCH_START = "<!--lang-switch-->"
SWITCH_END = "<!--/lang-switch-->"
ALT_START = "<!--hreflang-->"
ALT_END = "<!--/hreflang-->"
SOCIAL_START = "<!--social-->"
SOCIAL_END = "<!--/social-->"


def sid(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


def strip_generated(src: str) -> str:
    src = re.sub(re.escape(SWITCH_START) + r".*?" + re.escape(SWITCH_END), "", src, flags=re.S)
    src = re.sub(re.escape(ALT_START) + r".*?" + re.escape(ALT_END), "", src, flags=re.S)
    src = re.sub(re.escape(SOCIAL_START) + r".*?" + re.escape(SOCIAL_END), "", src, flags=re.S)
    return src


INLINE_CLOSE = re.compile(r"</(?:strong|b|em|a|span)>$|<br\s*/?>$", re.I)
INLINE_OPEN = re.compile(r"^<(?:strong|b|em|a|span)\b", re.I)
# 단어를 공백으로 띄우는 언어. 한국어 원문이 태그에 붙어 있어도(예: </strong>하고) 번역문은 띄운다.
SPACED = {"en", "fil", "ru", "th"}


def walk(src: str, fn, spaced: bool = False) -> str:
    """텍스트 노드와 번역 대상 속성에 fn(원문)->번역문 을 적용한다."""
    parts: list[tuple[bool, str]] = []  # (태그 여부, 내용)
    pos = 0
    for m in TOKEN.finditer(src):
        parts.append((False, src[pos:m.start()]))
        tok = m.group(0)
        if tok.startswith("<") and not tok.startswith(("<script", "<style", "<!--", "<SCRIPT", "<STYLE")):
            tok = ATTR.sub(lambda a: f'{a.group(1)}="{_attr(a.group(2), fn)}"', tok)
        parts.append((True, tok))
        pos = m.end()
    parts.append((False, src[pos:]))
    out = []
    for i, (is_tag, seg) in enumerate(parts):
        if is_tag:
            out.append(seg)
            continue
        text = _text(seg, fn)
        if spaced and text is not seg and text.strip():
            prev = parts[i - 1][1] if i > 0 else ""
            nxt = parts[i + 1][1] if i + 1 < len(parts) else ""
            if INLINE_CLOSE.search(prev) and not text[0].isspace() and text[0] not in ",.;:!?)»”":
                text = " " + text
            if INLINE_OPEN.search(nxt) and not text[-1].isspace() and text[-1] not in "(«“":
                text = text + " "
        out.append(text)
    return "".join(out)


def _text(seg: str, fn) -> str:
    if not HANGUL.search(seg):
        return seg
    lead = seg[: len(seg) - len(seg.lstrip())]
    trail = seg[len(seg.rstrip()):]
    core = html.unescape(seg.strip())
    return lead + html.escape(fn(core), quote=False) + trail


def _attr(val: str, fn) -> str:
    if not HANGUL.search(val):
        return val
    return html.escape(fn(html.unescape(val)), quote=True)


def sources() -> list[tuple[str, str]]:
    pages = [(p, (ROOT / p).read_text(encoding="utf-8")) for p in PAGES]
    pages.append((APP_PAGE, (ROOT / APP_PAGE).read_text(encoding="utf-8")))
    return [(p, strip_generated(s)) for p, s in pages]


def extract() -> dict[str, str]:
    found: dict[str, str] = {}

    def collect(text: str) -> str:
        found.setdefault(sid(text), text)
        return text

    for _, src in sources():
        walk(src, collect)
    return found


def rel_prefix(page: str) -> str:
    return "../" * page.count("/")


def page_url(code: str, page: str) -> str:
    base = "" if code == "ko" else f"{code}/"
    path = page.replace("index.html", "")
    return f"{SITE}/{base}{path}"


def lang_href(from_code: str, to_code: str, page: str) -> str:
    """현재 페이지(언어 from_code)에서 같은 페이지의 to_code 버전으로 가는 상대 경로."""
    depth = page.count("/") + (0 if from_code == "ko" else 1)
    up = "../" * depth
    target = page if to_code == "ko" else f"{to_code}/{page}"
    if target.endswith("app/index.html"):
        target = target[: -len("index.html")]
    return (up or "./") + target


def og_image_url(code: str) -> str:
    return f"{SITE}/assets/social/og-{code}.jpg?v={OG_IMAGE_VERSION}"


def social_meta(src: str, code: str, page: str) -> str:
    """링크 공유 미리보기(Open Graph·Twitter 카드)와 canonical 태그.

    티스토리·카카오톡·네이버·페이스북·X·슬랙·디스코드·텔레그램·라인은 og:* 를 읽는다.
    크롤러는 JavaScript를 실행하지 않으므로 절대 주소의 JPEG 이미지와 크기를 정적으로 적는다.
    """
    title_m = re.search(r"<title>(.*?)</title>", src, re.S)
    desc_m = re.search(r'<meta\s+content="([^"]*)"\s+name="description"', src) or re.search(
        r'<meta\s+name="description"\s+content="([^"]*)"', src
    )
    if not title_m or not desc_m:
        raise SystemExit(f"{code}/{page}: <title> 또는 description 메타 태그가 없습니다")
    title, desc = title_m.group(1).strip(), desc_m.group(1)
    url, image = page_url(code, page), og_image_url(code)
    others = "".join(
        f'<meta property="og:locale:alternate" content="{OG_LOCALE[c]}"/>' for c, _, _ in LANGS if c != code
    )
    return (
        f'{SOCIAL_START}<link rel="canonical" href="{url}"/>'
        f'<meta property="og:type" content="website"/>'
        f'<meta property="og:site_name" content="SecureBox"/>'
        f'<meta property="og:locale" content="{OG_LOCALE[code]}"/>{others}'
        f'<meta property="og:url" content="{url}"/>'
        f'<meta property="og:title" content="{title}"/>'
        f'<meta property="og:description" content="{desc}"/>'
        f'<meta property="og:image" content="{image}"/>'
        f'<meta property="og:image:secure_url" content="{image}"/>'
        f'<meta property="og:image:type" content="image/jpeg"/>'
        f'<meta property="og:image:width" content="1200"/>'
        f'<meta property="og:image:height" content="630"/>'
        f'<meta property="og:image:alt" content="{title}"/>'
        f'<meta name="twitter:card" content="summary_large_image"/>'
        f'<meta name="twitter:title" content="{title}"/>'
        f'<meta name="twitter:description" content="{desc}"/>'
        f'<meta name="twitter:image" content="{image}"/>'
        f'<meta name="twitter:image:alt" content="{title}"/>{SOCIAL_END}'
    )


def decorate(src: str, code: str, page: str) -> str:
    """hreflang 대체 링크·공유 미리보기 메타 태그·언어 선택 메뉴를 넣는다(모든 언어 공통)."""
    alts = "".join(
        f'<link rel="alternate" hreflang="{hl}" href="{page_url(c, page)}"/>' for c, hl, _ in LANGS
    ) + f'<link rel="alternate" hreflang="x-default" href="{page_url("ko", page)}"/>'
    depth = page.count("/") + (0 if code == "ko" else 1)
    alt_map = json.dumps({c: lang_href(code, c, page) for c, _, _ in LANGS}, ensure_ascii=False, separators=(",", ":"))
    redirect = f"<script src=\"{'../' * depth}lang.js\" data-alt='{alt_map}'></script>"
    social = social_meta(src, code, page)
    src = src.replace("</head>", f"{social}{ALT_START}{alts}{redirect}{ALT_END}</head>", 1)
    current = next(name for c, _, name in LANGS if c == code)
    items = "".join(
        f'<li><a href="{lang_href(code, c, page)}" hreflang="{hl}" lang="{hl}"'
        + (' aria-current="true"' if c == code else "")
        + f">{name}</a></li>"
        for c, hl, name in LANGS
    )
    label = {"ko": "언어", "en": "Language", "ja": "言語", "zh-CN": "语言", "zh-TW": "語言", "fil": "Wika", "th": "ภาษา", "ru": "Язык"}[code]
    switch = (
        f'{SWITCH_START}<details class="lang-switch"><summary aria-label="{label}: {current}">'
        f'<span aria-hidden="true">🌐</span> {current}</summary><ul>{items}</ul></details>{SWITCH_END}'
    )
    # 헤더의 메뉴 버튼 앞(없으면 nav-wrap 끝)에 둔다. 주 메뉴(nav) 밖이라 헤더 흐름 테스트에 영향이 없다.
    m = re.search(r'<button[^>]*class="[^"]*menu-toggle', src)
    if m:
        return src[: m.start()] + switch + src[m.start():]
    return src.replace('<div class="nav-wrap container">', '<div class="nav-wrap container">' + switch, 1)


def relink(src: str, page: str) -> str:
    """한 단계 깊어진 언어 폴더에 맞게 공용 자원 경로를 고친다(페이지 링크는 같은 언어 폴더 안에 그대로)."""
    shared = r"(?:styles\.css|script\.js|favicon\.(?:ico|svg)|assets/)"
    if page == APP_PAGE:
        src = re.sub(r'(href|src)="\.\./(' + shared + ")", r'\1="../../\2', src)
        src = re.sub(r'(href|src)="\./(assets/|tool-theme\.css)', r'\1="../../app/\2', src)
    else:
        src = re.sub(r'(href|src)="\./(' + shared + ")", r'\1="../\2', src)
    return src


def build(strict: bool = True) -> None:
    catalog_src = json.loads((I18N / "source.ko.json").read_text(encoding="utf-8"))
    current = extract()
    stale = sorted(set(current) - set(catalog_src))
    if stale:
        sys.exit(f"원문이 바뀌었습니다. --extract 후 번역을 채우세요: {len(stale)}개 (예: {current[stale[0]]!r})")
    for code in TARGETS:
        shutil.rmtree(ROOT / code, ignore_errors=True)
    for code in TARGETS:
        tr = json.loads((I18N / f"{code}.json").read_text(encoding="utf-8"))
        missing = [k for k in current if not tr.get(k, "").strip()]
        if missing and strict:
            sys.exit(f"{code}: 번역 누락 {len(missing)}개 (예: {current[missing[0]]!r})")

        def translate(text: str, tr=tr) -> str:
            return tr[sid(text)]

        for page, src in sources():
            out = walk(src, translate, spaced=code in SPACED)
            out = re.sub(r'<html lang="ko"', f'<html lang="{code}"', out, count=1)
            out = relink(out, page)
            out = decorate(out, code, page)
            dest = ROOT / code / page
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(out, encoding="utf-8")
            if HANGUL.search(re.sub(re.escape(SWITCH_START) + r".*?" + re.escape(SWITCH_END), "", out, flags=re.S)):
                sys.exit(f"{code}/{page}: 한국어가 남아 있습니다")
    # 한국어 원본에도 대체 링크·언어 메뉴를 넣는다(다시 실행해도 같은 결과).
    for page, src in sources():
        (ROOT / page).write_text(decorate(src, "ko", page), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract", action="store_true", help="i18n/source.ko.json 갱신")
    args = ap.parse_args()
    if args.extract:
        I18N.mkdir(exist_ok=True)
        (I18N / "source.ko.json").write_text(json.dumps(extract(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"원문 {len(extract())}개")
        return
    build()
    print("언어별 페이지 생성 완료:", ", ".join(TARGETS))


if __name__ == "__main__":
    main()
