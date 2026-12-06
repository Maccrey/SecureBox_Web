# SecureBox_Web — 에이전트 작업 규칙

> 자동 에이전트(Claude·Codex 등)가 이 저장소에서 먼저 읽는 규칙이다. 응답·문서·커밋 메시지는 한국어로 쓴다.
> 제품·보안 규칙 원본은 `Maccrey/SecureBox` 저장소의 `AGENTS.md`이며, 이 문서와 충돌하면 더 엄격한 쪽을 따른다.

## Git 작업 방식 (2026-12-06 사용자 결정)

- **Pull Request를 쓰지 않는다.** 1인 작업이므로 PR 생성·리뷰 요청·PR 승인 단계를 만들지 않는다.
- 기능별로 한국어 커밋한다. 제목은 무엇을 왜 바꿨는지 드러낸다(`update`, `fix`, `modify`, `작업`, `수정` 금지).
- **작업 순서(매 기능 필수):**
  1. **기능 구현을 시작하기 전에** 최신 `main`에서 작업 브랜치를 만든다: `git checkout main && git pull origin main && git checkout -b feat/<기능-이름>`(에이전트 환경이 브랜치 이름을 지정하면 그 이름을 쓴다). `main`에서 바로 구현하지 않는다.
  2. 구현이 끝나고 아래 테스트가 통과하면 **기능별로 한국어 커밋**한다(서로 다른 기능을 한 커밋에 섞지 않음). 제목 끝에 `[skip ci]`를 붙인다.
  3. `git checkout main && git pull origin main && git merge --no-ff feat/<기능-이름>`으로 기능별 커밋을 남긴 채 병합한다.
  4. `git push origin main`으로 푸시한다. 사용자가 기능 구현을 요청했다면 이 커밋·병합·푸시까지가 요청 범위에 포함된다.
- force push 등 공개 이력 재작성 금지. 병합 충돌이나 테스트 실패가 있으면 푸시하지 않고 사용자에게 알린다.
- `main`은 공개 사이트로 배포될 수 있으므로, 병합 전에 `python -m pytest -q tests/test_i18n_site.py tests/test_free_web_tool.py`가 통과해야 한다. 개발용 미리보기 `preview/`는 커밋하지 않는다(`.gitignore`).

## CI (2026-12-06 사용자 결정)

- **CI를 사용하지 않는다.** `.github/workflows`(GitHub Actions)나 외부 CI 설정을 만들지 않는다. 테스트·빌드 검사는 커밋 전에 로컬에서 실행한다.

## 빌드

- 무료 웹 도구와 언어별 페이지 생성: README의 "무료 웹 도구"·"다국어 페이지" 절을 따른다.
