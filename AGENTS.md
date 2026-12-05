# SecureBox_Web — 에이전트 작업 규칙

> 자동 에이전트(Claude·Codex 등)가 이 저장소에서 먼저 읽는 규칙이다. 응답·문서·커밋 메시지는 한국어로 쓴다.
> 제품·보안 규칙 원본은 `Maccrey/SecureBox` 저장소의 `AGENTS.md`이며, 이 문서와 충돌하면 더 엄격한 쪽을 따른다.

## Git 작업 방식 (2026-12-06 사용자 결정)

- **Pull Request를 쓰지 않는다.** 1인 작업이므로 PR 생성·리뷰 요청·PR 승인 단계를 만들지 않는다.
- 기능별로 한국어 커밋한다. 제목은 무엇을 왜 바꿨는지 드러낸다(`update`, `fix`, `modify`, `작업`, `수정` 금지).
- 커밋한 뒤 `main`에 직접 병합하고 `git push origin main`한다. 작업 브랜치를 써야 하는 환경이면 `git checkout main && git merge --no-ff <작업 브랜치>`로 기능별 커밋을 남긴 채 병합해 푸시한다.
- 커밋·푸시는 사용자가 요청했을 때만 한다. force push 등 공개 이력 재작성 금지.
- `main`은 공개 사이트로 배포될 수 있으므로, 병합 전에 `python -m pytest -q tests/test_i18n_site.py tests/test_free_web_tool.py`가 통과해야 한다. 개발용 미리보기 `preview/`는 커밋하지 않는다(`.gitignore`).

## CI (2026-12-06 사용자 결정)

- **CI를 사용하지 않는다.** `.github/workflows`(GitHub Actions)나 외부 CI 설정을 만들지 않는다. 테스트·빌드 검사는 커밋 전에 로컬에서 실행한다.

## 빌드

- 무료 웹 도구와 언어별 페이지 생성: README의 "무료 웹 도구"·"다국어 페이지" 절을 따른다.
