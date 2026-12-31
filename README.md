# SecureBox 홍보 사이트 (실제 정적 웹 구현)

## 무료 웹 도구 (`/app/`)

개인(무료) 사용자는 `app/`에서 가입 없이 비밀번호로 암호화(한 번에 1GB), 받은 파일 복호화, 키 만들기를 쓸 수 있다. 받는 사람 공개키로 잠그기(2026-12-30 결정)와 기존 `.sec` 일괄 업그레이드는 로그인이 필요해 공개 도구에서는 "출시 준비 중"이다. 이 화면은 SecureBox 저장소의 Personal Web 앱(`apps/web`, Rust WASM 코어)을 정적 빌드한 것이며, 파일과 비밀번호는 브라우저 Worker 안에서만 처리되고 서버로 전송되지 않는다. Firebase 등 백엔드 SDK는 포함하지 않는다.

```bash
# SecureBox 저장소에서 한 번: pnpm install && pnpm build:wasm  (Rust + wasm-bindgen-cli 0.2.106 필요)
python scripts/build_free_tool.py --securebox ../SecureBox   # app/index.html, app/assets/ 재생성
# 검증: 상위 폴더를 서빙해 GitHub Pages 하위 경로를 흉내 낸 뒤 실브라우저 왕복 테스트
python -m http.server 8765 --directory ..
node scripts/verify_free_tool.cjs http://127.0.0.1:8765/SecureBox_Web/
```

- GitHub Pages에는 서버 rewrite가 없으므로 해시 경로(`app/#/encrypt`, `#/decrypt`, `#/upgrade`)를 쓴다.
- `app/index.html`은 직접 고치지 말고 `scripts/app_template.html`을 고친 뒤 다시 빌드한다. 헤더·푸터는 `index.html`에서 복사된다.
- 로그인 기능(ADR-0009, 출시 준비 중): 공개 `app/`은 로그인 백엔드 없이 빌드(`--auth-backend none`, 기본값)해 기존처럼 암복호화를 열고 로그인·관리 탭은 "준비 중"으로 안내한다. 화면 확인용 개발 백엔드 빌드는 `python scripts/build_free_tool.py --auth-backend dev --out preview/app` 으로 `preview/app/`에만 만든다(noindex, Firebase 배포 제외). `preview/`는 `.gitignore`에 들어 있어 커밋되지 않는다(GitHub Pages에 올라가지 않게).
- WASM 실행에 `'wasm-unsafe-eval'`과 `connect-src 'self'`가 필요하므로 `/app/`만 별도 CSP를 쓴다(`firebase.json`, 페이지 `<meta>` CSP).

- HTML/CSS/JavaScript 정적 구성. PHP, 백엔드, 외부 CDN, 계정 생성, 결제 호출, 원본 파일 업로드가 **없음**.
- 개인정보 폼/실제 Polar checkout 연결 **미구현**. 앱 다운로드와 유료 기능 또한 아직 정식 출시 전임을 명시.
- 제품 기획·가격: `../PRD.md` (Contract Pass $4.90/전송 1건, Team $12/월 또는 $120/년, Business $24/월 또는 $240/년, 1인 기준). 수신자 무료 복호화. Contract Pass는 출시 전 기획 상품이며 실제 결제 불가.

## 다국어 페이지 (8개 언어)

- 한국어 원본(루트 `*.html`, `app/index.html`)에서 `scripts/build_i18n.py`가 `en/ ja/ zh-CN/ zh-TW/ fil/ th/ ru/` 페이지를 생성하고, 모든 페이지에 hreflang과 언어 전환 메뉴를 넣는다. `build_free_tool.py --out app`은 끝에 자동으로 실행한다.
- 한국어 문구를 바꾼 뒤: `python scripts/build_i18n.py --extract`로 `i18n/source.ko.json`을 갱신하고, 새 id의 번역을 `i18n/<lang>.json`에 채운 다음 `python scripts/build_i18n.py`를 실행한다. 번역 누락이나 생성 페이지에 한글이 남으면 빌드가 실패한다.
- 생성된 언어 폴더는 직접 고치지 않는다(다음 빌드에서 덮어씀). 검사: `python -m pytest tests/test_i18n_site.py`.
- 첫 방문 언어: 모든 페이지 `<head>`의 `lang.js`가 브라우저 언어(`navigator.languages`)에 맞는 같은 페이지로 옮긴다. 지원하지 않는 언어는 영어. 언어 메뉴에서 고르면 `localStorage`(`securebox.lang`)에 기억해 그 언어를 따른다.
- hreflang·canonical·공유 미리보기의 절대 주소는 `CNAME`의 공개 도메인(`https://sec.maccrey.com`) 기준이다.

## 링크 공유 미리보기 (티스토리·카카오톡·페이스북·X 등)

- `build_i18n.py`가 모든 페이지(8개 언어 × 10페이지) `<head>`에 canonical, Open Graph(`og:*`), Twitter 카드(`summary_large_image`)를 넣는다. 제목·설명은 각 페이지의 `<title>`·description을 그대로 쓴다.
- 미리보기 이미지는 언어별 1200×630 JPEG `assets/social/og-<언어>.jpg`(각 100KB 이하). 대부분의 공유 서비스가 SVG·WebP를 카드 이미지로 쓰지 않으므로 JPEG를 쓴다. 이미지를 바꾸려면 `node scripts/build_og_images.cjs <글꼴 node_modules>`(파일 머리말의 설치 명령 참고)로 다시 만들고 `build_i18n.py`의 `OG_IMAGE_VERSION`을 올린 뒤 `python scripts/build_i18n.py`를 실행한다.
- 공유 서비스는 미리보기를 캐시한다. 배포 후 예전 카드가 보이면 카카오 [공유 디버거](https://developers.kakao.com/tool/debugger/sharing), 페이스북 [공유 디버거](https://developers.facebook.com/tools/debug/)에서 캐시를 지우거나, 티스토리 글에서 링크를 지우고 다시 붙여 넣는다.
- 검사: `python -m pytest tests/test_social_preview.py`.

## 미리보기

저장소 루트에서:

```bash
python -m http.server 8000 --directory site
# http://127.0.0.1:8000/
```

또는 `site` 폴더에서:

```bash
python -m http.server 8000
```

## Firebase Hosting 배포 (프로젝트 연결·승인 후)

```bash
npm install -g firebase-tools
firebase login
cd site
firebase use --add  # 실제 프로젝트 선택. 문서에 ID/키를 쓰지 않음.
firebase hosting:channel:deploy preview --expires 7d
# 보안 헤더 / 접근성 / 가격 콘텐츠 QA 완료 후:
firebase deploy --only hosting
```

- 현재 `firebase.json`은 **정적 사이트 전용**. 실제 운영 프로젝트 ID/도메인/Polar 링크가 입력되지 않았으므로 온라인 배포는 아직 하지 않음.
- 운영 시 `Strict-Transport-Security`와 CSP 헤더를 실제 HTTPS 응답에서 검사.
- 사용자 동의 없는 분석 스크립트/쿠키 및 외부 폰트 사용 금지.
- 도메인을 입력하고 크롤링 검수 후 sitemap, canonical URL, OpenGraph 이미지를 추가(현재 미확정이므로 임의 URL 생성 금지).
- JavaScript는 메뉴와 가격 계산 기능만 수행. 비밀번호/키/파일을 입력받지 않는다.

## 접근성 및 보안 확인

```bash
node --check site/script.js
python scripts/validate_site.py
```

- Playwright: 375px/768px/1440px 뷰포트 스크린샷, 메뉴 키보드 접근, 연간 요금/좌석 계산, FAQ `<details>`, 모든 앵커 유효 여부를 검증.
- 웹 보안 모의 점검: 개발자도구 Network에서 외부 요청 0건, 콘솔 오류 0건, Firebase Hosting CSP/기본 헤더 확인.

## 최신 제품 정책 표기

Team/Business 앱 경유 USB·SNS·카카오톡 등 메신저 공유 자동 `.sec` 암호화는 계획 기능입니다. Team은 PC/모바일 중 1대, Business는 PC 1대+모바일 1대 동시 로그인 정책입니다. PC 카카오톡 원본 직접 첨부까지 제어하거나 자동 첨부할 수 있는 기능으로 홍보하지 않습니다. 현재 웹사이트는 데모이며 자동 암호화 앱 및 실결제는 연결되지 않았습니다.


## 고객 중심 콘텐츠와 만화형 사용 시나리오

- 기업 기능 카드에는 내부 서비스 제공자·결제사의 기술명을 쓰지 않고, **팀 보안 관리·승인 이력·접근 시간·기기 슬롯**을 설명한다.
- 만화 10편(모두 가상 시나리오): `site/assets/stories/` 내부 WebP 7개와 각 카드의 상황·해결·효과·제약 표시. 분류 버튼은 전체/개인·학생/직장인·팀/사업가.
- 보안 범위: SecureBox 경유 암호문만 보호. 카카오톡 PC 직접 자동 첨부나 개인 PC의 모든 파일 공유/USB 복사 강제 차단을 주장하지 않는다.
- 내부 기술 공급자명은 이 개발자 README·PRD·보안 문서에서만 다룬다. 정적 공개 `site/index.html`에는 포함하지 않는다.

### TDD 공개 배포 게이트

```bash
# 먼저 실패할 테스트를 만들고 RED를 확인 후 구현
python -m pytest -q tests/site/test_public_marketing.py
node --check site/script.js
python scripts/validate_site.py
python scripts/build_standalone_preview.py && python scripts/verify_site_browser.py  # Playwright + Chromium
```

모든 검증과 접근성·보안 카피 수동 검토를 통과하고 개발 문서를 동기화한 뒤, 반드시 **한국어 Git 커밋 메시지**로 저장한다. 구현된 랜딩 페이지가 암호화·결제 제품의 출시를 의미하지 않음을 페이지에 고지한다.

- 단일 HTML 미리보기 생성: `python scripts/build_standalone_preview.py` (저장소 루트에서 실행). 이 파일은 로컬 시연용이므로 인라인 스타일/스크립트 CSP가 사용되며 **정식 배포는 `site/index.html`과 엄격한 CSP**를 사용한다.


## Business 분실 모바일 보호 (Stage 40, 공개 설명)

- 새 만화 EPISODE 06: 휴대폰 분실 → 등록 PC 분실 신고 → SecureBox 기업 보관함 신규 키 차단 → 회수 후 등록 PC 암호화 키 서명과 MFA로 해제 승인.
- **제공 예정**이며 일반 개인폰을 가로채 잠글 수 있는 OS 전역 기능으로 홍보하지 않는다. 휴대폰 오프라인 시 명령은 지연될 수 있고 이미 저장한 평문 파일은 회수할 수 없음.
- 회사 관리형 Android Enterprise·감독형 iOS의 MDM 기기 분실 모드는 별도 장치 관리 요건과 보안 고지 아래 지원 검토. Android는 관리형 모드에서도 사용자가 기기 암호로 OS 분실 모드를 종료할 수 있다는 점 표시.
- 공개 페이지는 공급업체명, API 주소, 원시 키·복구 토큰 입력 폼 또는 실제 잠금 콘솔을 노출하지 않음.
- 테스트: `python -m pytest -q tests/site/test_public_marketing.py tests/site/test_business_lost_device_marketing.py && python scripts/validate_site.py && python scripts/build_standalone_preview.py && python scripts/verify_site_browser.py`.


## Business 모바일 폴더 사전 암호화 · 텍스트 없는 만화(개정)

- 10편 만화 에피소드 이미지에는 글자를 넣지 않는다. 제목·대사·상황·주의사항은 접근 가능한 HTML `.comic-copy` 텍스트 컨테이너에 배치한다. 자산: `site/assets/stories/*.webp`, 자산 정책: `assets/stories/ARTWORK_NO_TEXT.md`.
- EPISODE 06: 휴대폰 분실 전 지정 폴더 사전 암호화·분실 신고/온라인 접근 차단. EPISODE 07: PC 공개키로 보호 후 검증·백업·사용자 동의 시 논리적 원본 삭제 요청, 등록 PC에서만 해독.
- 일반 스마트폰 OS 전체 잠금, 분실 후 강제 원격 암호화, 완전 소거, 클라우드 외부 사본 자동 삭제는 지원하지 않는다.
- 검증: `python -m pytest -q tests/site/test_protected_folder_marketing.py`; `python scripts/build_standalone_preview.py && python scripts/verify_site_browser.py`.


## 페이지 구조 개편 (2026-10-28)

**최종 결정: 짧은 홈 + 주제별 상세 페이지**. 고객의 핵심 질문에 즉시 답할 수 있도록 `index.html`의 제품 소개와 CTA를 간결하게 하고, 기능·만화 사례·요금제·보안 안내는 `features.html`, `stories.html`, `pricing.html`, `security.html`로 구분한다. 6개 URL은 정적 접근 가능한 `<a href>` 링크로 이동하며 JS 라우팅 의존이 없다.

- 공개 사이트에 내부 인프라/결제사명·운영 구조·개발자 디버깅 API는 노출하지 않는다. 출시 전 구매와 앱 다운로드는 연결하지 않는다.
- 이미지 속 대사/문장 대신 `.comic-copy` HTML 텍스트로 접근 가능한 설명을 제공한다.
- 홈→가격, 홈→사례, 사례→기능, 기능→가격의 구매 의사 결정 경로와 상세 6페이지 SEO/접근성, 가격 토글·모바일 메뉴가 회귀 테스트 대상.
- 업데이트 기능도 '서명 검증된 공식 배포 경로로 안전하게 갱신'하는 고객 혜택만 설명. 실제 업데이트 가능하다는 표현은 개발 상태와 함께 표시한다.

## Business 모바일 분실 후 원격 암호화 기획 (2026-10-29 변경)

- 이전의 '항상 사전 암호화'를 기본 시나리오로 제시하는 문구를 교체했습니다. 사용자는 모바일에서 보호 폴더를 지정하고, 분실 후 등록 PC에서 **조건부 원격 암호화 요청**을 보냅니다.
- 이 기능은 아직 개발·실기기 검증 전이며, 모바일이 원격 명령을 받아 실행할 수 있는 상태에서만 동작합니다. 푸시 전달은 암호화 완료를 뜻하지 않습니다. 특히 iOS 백그라운드 실행은 보장되지 않습니다.
- 원본 삭제는 검증·백업·사전 동의가 필요하고, PC 전용 키 + 관리자 온라인 승인 정책을 유지합니다.
- 내부 설계: [docs/REMOTE_LOSS_ENCRYPTION_CONTRACT.md](docs/REMOTE_LOSS_ENCRYPTION_CONTRACT.md). 공개 웹페이지에는 Firebase·Polar 등 내부 기술명을 노출하지 않습니다.
- TDD 재검증: `python -m unittest discover -s tests -p "test_*.py"` → HTML 구조·가격 계산·링크·모바일 브라우저 회귀 검사 → 한국어 커밋.

## 문서 폴더 파비콘 (2026-10-29)

- `favicon.svg`: 문서 폴더 + 보안 확인 표시를 담은 기본 벡터 파비콘.
- `favicon.ico`: 호환 브라우저용 **16×16 / 32×32 PNG 프레임**을 포함한 ICO 폴백. SVG의 폴더·문서 구성을 작은 크기에 맞게 단순화했다.
- `index.html`, `features.html`, `stories.html`, `pricing.html`, `security.html`의 `<head>`에서 SVG와 ICO를 함께 참조한다. `standalone-preview.html`은 오프라인 단일 HTML을 유지하기 위해 SVG 데이터 URI 아이콘을 사용한다.
- TDD: `python -m unittest discover -s tests -p 'test_*.py' -v`. `tests/test_favicon.py`는 파일 헤더, PNG 프레임, 5개 HTML 참조, 독립 미리보기를 검사한다.
- 배포: GitHub 반영은 사이트 공개 배포와 다르다. Hosting 배포 후 응답 코드·콘텐츠 유형 및 브라우저 캐시/탭 아이콘을 별도로 확인한다.

### 투명 파비콘 배경 (2026-10-29)

- 문서 폴더 아이콘의 전체 캔버스 남색 배경을 제거하고 SVG와 ICO 모두 **알파 투명 배경**으로 제공한다.
- ICO는 16×16, 32×32, 48×48, 64×64 RGBA PNG 프레임을 포함한다. 공개 5개 페이지의 기존 SVG·ICO 참조는 유지한다.
- 단일 HTML 미리보기의 인라인 SVG 파비콘도 동일하게 투명화한다.
- 재발 방지: `python -m unittest discover -s tests -p "test_*.py" -v` 및 `tests/test_favicon_transparency.py` 테스트.
- 브라우저 파비콘은 캐시될 수 있으므로 배포 후 강력 새로고침 또는 시크릿 창에서 확인한다. GitHub 병합만으로 Hosting 배포가 완료되는 것은 아니다.

## 복호화 감사 이력·파비콘 캐시 개선 (2026-10-29)

- 고객용 기능 소개: Team/Business 관리형 복호화 요청·승인·완료·실패 이력은 PC·모바일에서 권한 범위 내 조회하도록 개발 예정. 무료 Personal 오프라인 복호화는 서버 로그 비대상. 실제 구현 전임을 명시.
- 파비콘: ICO 폴백을 SVG 앞에 놓고 `?v=20261029-audit1` 캐시 키를 부여. Hosting favicon 응답에 `no-cache`로 갱신 확인. GitHub 병합만으로 배포된 도메인 아이콘 교체를 보장하지 않으며, 사이트 배포·HTML 캐시·호스팅 루트 경로를 별도 확인할 것.
- TDD: `python -m unittest discover -s tests -p 'test_*.py' -v` 및 `node --check script.js`.

## 활용 사례 10편 확장 (2026-10-29)

- 기존 10편에 복호화 감사 이력 확인, 파일별 자물쇠·검색·일괄 비허용, 가입자 ID 암호문 전송·수신 알림 3편을 추가.
- 고객 요청에 따라 `stories.html` 하단의 삽화 형식·분실 잠금 정책을 길게 설명하는 공통 안내 문단을 제거. 각 만화의 주의사항은 해당 카드 내부에 유지.
- 기능은 아직 출시 예정이며 Android/iOS 백그라운드 알림 즉시 전달을 보장하지 않음. 설명·대사들은 `.comic-copy` 텍스트 컨테이너에 두고 이미지는 텍스트 없는 기존 삽화를 재활용.
- 회귀 검사: `python -m unittest discover -s tests -p 'test_*.py'` 및 신규 `tests/test_latest_stories.py`.

## SEC 파일 수신자 설치 안내 (2026-10-29)

- 수신자 허브: `open-sec.html` (Windows/macOS/Android/iOS 설치 및 열기 안내). 사이트 주요 페이지의 상단·하단 내비게이션과 관련 FAQ/기능/메인에서 연결한다.
- 설치 전에는 `.sec` 파일 클릭만으로 앱을 띄우거나 설치 페이지를 자동으로 열 수 없다. 따라서 발신자가 파일 공유 시 이 가이드의 **검증된 공식 HTTPS 주소**를 함께 제공한다. 도메인·앱 스토어 ID·실제 설치 URL은 출시 후 검증 완료 시 설정하며 가짜 다운로드 링크 금지.
- 예시 파일명은 `SecureBox.md → SecureBox.sec`로 통일하고, 원래 확장자는 암호화된 SEC 메타데이터로 복구한다. 파일명 일부 노출·충돌 리스크를 유지한다.
- 앱 설치 후 OS 파일 연결은 별도 Codex 개발 계획으로 처리하며, Windows/macOS 데스크톱 선출시·Android/iOS 후속 출시 정책을 따른다. 관리형 파일과 무료 오프라인 비밀번호 파일을 구분한다.
- TDD: `python -m unittest discover -s tests -p "test_*.py" -v` + 링크/접근성/모바일 메뉴/파비콘/5+1페이지 검증.

### 오프라인 미리보기 통합

- `standalone-preview.html`은 6개 페이지(홈/기능/활용 사례/요금제/보안 안내/SEC 파일 열기)와 만화 10편을 포함한다. 반복 이미지 데이터는 중복 내장하지 않고 공유하여 미리보기 용량을 절감한다.
- 발신 앱이 암호문 공유 시 붙일 설치 안내 링크는 **출시 후 검증된 HTTPS 공식 도메인**을 사용해야 한다. 실제 설치·스토어 링크가 없으므로 현재 웹에는 임의 다운로드 버튼을 추가하지 않는다.

## 공식 출처 기반 보안 사고 사례 (2026-10-29)

- 신규 `incidents.html`: Microsoft의 2023년 Storm-0558 이메일 데이터 무단 접근(약 25개 조직), 영국 ICO 기록에 나온 North East Lincolnshire Council의 암호화되지 않은 USB 분실(아동 286명), Greater Manchester Police USB 도난(1,000명 이상)의 **실제 과거 사례**를 소개한다.
- 출처: [Microsoft 공식 발표](https://blogs.microsoft.com/on-the-issues/2023/07/11/mitigation-china-based-threat-actor/) · [영국 ICO 암호화·저장소 공식 가이드](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/security/encryption/encryption-and-data-storage/).
- 홈에는 핵심 수치와 CTA를 짧게 두고 상세 설명은 전용 페이지로 이동. 기능·활용 사례·상단 메뉴 및 푸터에 사고 사례 링크 추가.
- 사실/홍보 분리: SecureBox가 사고 당시 사용되었거나 위 사고를 막았다고 주장하지 않는다. 암호화는 계정 침해·피싱·사칭 송금·USB 도난 자체를 막지 못하며, 키를 함께 노출하거나 이미 복호화된 파일은 보호하지 못한다.
- 신규 실패 테스트: `tests/test_verified_incidents.py`; 검증: `python -m unittest discover -s tests -p 'test_*.py' -v`, `node --check script.js`, 브라우저 390/768/1440px 링크·레이아웃 검사.
- 고객용 웹은 앱 출시 전 기획 소개이며 구매/다운로드 가능 상태라고 광고하지 않는다. 인용 출처의 링크와 정확한 수치는 배포 전 재검토한다.

## 헤더 로고 애니메이션 (2026-10-29)

- 첫 프레임: 민트 아이콘 안의 **열린 자물쇠 + SecureBox.**
- 전환: 전체 이름이 짧아지며 **SecBox.sec**가 페이드인되고, .sec 확장자를 민트색으로 강조한다.
- 보안 전환: 아이콘 뒤 민트빛 glow가 켜지는 동안 열린 샤클이 사라지고 닫힌 샤클이 내려온다.
- 마지막 프레임: 텍스트와 방패 선은 사라지고 **민트 아이콘 안의 닫힌 자물쇠만** 남는다.
- CSS-only 7.2초 1회 애니메이션이며 별도 GIF/영상 다운로드가 없다. 페이지가 새로 로드될 때 다시 시작한다.
- `prefers-reduced-motion: reduce`에서는 움직임 없이 최종 잠긴 자물쇠 상태를 표시한다.
- 헤더에만 애니메이션을 적용하고 푸터의 SecureBox 표기는 정적으로 유지해 브랜드 식별성과 접근성을 보존한다.
- 회귀 테스트: `python -m unittest tests.test_animated_brand -v` 또는 전체 `python -m unittest discover -s tests -p "test_*.py" -v`.

## 헤더 보안 로고 애니메이션 (2026-10-29)

- 첫 장면: 민트 사각 아이콘 안의 열린 자물쇠 + `SecureBox.`
- 중간 장면: `SecBox.sec`로 축약되며 `.sec` 확장자를 민트 컬러로 강조하고 뒤쪽 후광이 확산
- 마지막 장면: 방패와 기존 작은 자물쇠가 사라지고 **닫힌 자물쇠가 점점 커져 민트 사각 아이콘 내부를 거의 채운 상태에서 정지**
- 반복 재생하지 않고 1회 실행 후 최종 잠금 상태를 유지한다.
- `prefers-reduced-motion: reduce` 환경에서는 애니메이션 없이 최종 닫힌 자물쇠 상태를 즉시 표시한다.
- 회귀 테스트: `python -m unittest tests.test_animated_brand -v`.

## 로고 잠금 전환 보정 (2026-10-29)

- 시작: 민트 사각형/방패 안의 열린 자물쇠와 `SecureBox.`.
- 중간: `SecBox.sec` 전환과 후광 뒤, 민트 사각형 안에 **검은색 닫힌 자물쇠**가 페이드인한다.
- 종료: 사각형과 검은 자물쇠가 함께 페이드아웃되고 **민트색 닫힌 자물쇠 하나만** 페이드인해 유지된다.
- `prefers-reduced-motion` 환경은 애니메이션 없이 최종 민트 자물쇠만 표시한다.
- 회귀 테스트: `python -m unittest tests.test_animated_brand -v` 및 전체 정적 테스트.

## 로고 애니메이션 상태 겹침 정리 (2026-10-29)

- 단일 6.8초 타임라인: 열린 자물쇠 + SecureBox → 텍스트 완전 퇴장 → SecBox.sec → 텍스트 완전 퇴장 → 후광 → 최종 닫힌 자물쇠 하나.
- 기존 중간 사각 자물쇠, CSS 가상요소 자물쇠, 별도 closed-shackle 애니메이션을 제거하여 같은 프레임에 여러 잠금 아이콘이 겹치지 않도록 함.
- 최종 상태는 `.is-brand-final`에서 텍스트·방패·후광을 `display:none`으로 제거하고 SVG 닫힌 자물쇠만 유지. JS fallback 시간은 CSS `--brand-duration`에서 읽어 동기화.
- 정적 회귀 계약: `tests/test_clean_logo_timeline.py`. 실제 브라우저 시각/E2E 검증은 GitHub Pages 배포 후 추가 확인 필요.

## 헤더 로고 애니메이션 배포 (2026-10-30)

- 시퀀스: 열린 자물쇠 + `SecureBox.` → `SecBox.sec` 페이드 → 민트빛 광원 → 잠긴 자물쇠 단독 유지.
- 생성 이미지의 동작을 SVG/CSS keyframes로 재현해 여러 대형 PNG 프레임을 반복 다운로드하지 않는다.
- `prefers-reduced-motion` 사용자는 애니메이션 대신 최종 잠금 아이콘만 본다.
- GitHub Pages와 브라우저 캐시 갱신을 위해 공개 7개 페이지에서 `styles.css?v=20261030-logo2`, `script.js?v=20261030-logo2`를 사용한다.
- 회귀 테스트: `tests/test_logo_animation_pages.py`, `tests/test_animated_brand.py`, `tests/test_brand_animation.py`, `tests/test_brand_animation_v2.py`, `tests/test_clean_logo_timeline.py`.
