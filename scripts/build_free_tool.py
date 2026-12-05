#!/usr/bin/env python3
"""SecureBox 저장소의 Personal Web 앱(apps/web)을 정적 빌드해 이 사이트의 /app/ 무료 도구로 넣는다.

사용법(이 저장소 루트에서):
    python scripts/build_free_tool.py --securebox ../SecureBox

전제: SecureBox 저장소에서 `pnpm install`과 `pnpm build:wasm`(Rust + wasm-bindgen-cli)이 끝나 있어야 한다.
GitHub Pages에는 서버 rewrite가 없으므로 `VITE_ROUTER=hash`(#/encrypt 등)와 상대 경로(--base ./)로 빌드한다.
헤더·푸터는 index.html에서 복사해 메뉴가 항상 사이트와 같도록 한다.
"""
import argparse, hashlib, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def relink(html: str, up: str) -> str:
    # 사이트 루트 기준 "./x" 링크를 출력 폴더 기준 상대 경로("../x" 등)로 바꾼다.
    return re.sub(r'(href|src)="\./', lambda m: f'{m.group(1)}="{up}', html)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--securebox", default=str(ROOT.parent / "SecureBox"), help="SecureBox 저장소 경로")
    ap.add_argument("--auth-backend", choices=("none", "dev"), default="none",
                    help="none: 로그인 '준비 중'(공개용 기본값). dev: 화면 확인용 개발 백엔드(공개 배포 금지)")
    ap.add_argument("--out", default="app", help="출력 폴더(저장소 루트 기준)")
    args = ap.parse_args()
    APP = ROOT / args.out
    up = "../" * len(Path(args.out).parts)
    if args.auth_backend == "dev" and not args.out.startswith("preview"):
        sys.exit("개발 백엔드 빌드는 preview/ 아래에만 만들 수 있습니다.")
    web = Path(args.securebox).resolve() / "apps" / "web"
    if not (web / "package.json").exists():
        sys.exit(f"apps/web을 찾을 수 없습니다: {web}")
    if not (web.parents[1] / "packages/sec-sdk/wasm/sec_wasm.js").exists():
        sys.exit("WASM 바인딩이 없습니다. SecureBox 저장소에서 `pnpm build:wasm`을 먼저 실행하세요.")

    with tempfile.TemporaryDirectory() as out:
        env = dict(os.environ, VITE_ROUTER="hash", VITE_AUTH_BACKEND=args.auth_backend)
        subprocess.run(["pnpm", "exec", "vite", "build", "--base", "./", "--outDir", out, "--emptyOutDir"],
                       cwd=web, env=env, check=True)
        built = (Path(out) / "index.html").read_text(encoding="utf-8")
        head = "\n".join(re.findall(r'<(?:script|link)[^>]*\./assets/[^>]*>(?:</script>)?', built))
        if "./assets/" not in head:
            sys.exit("빌드 결과에서 자산 태그를 찾지 못했습니다.")
        APP.mkdir(parents=True, exist_ok=True)
        shutil.rmtree(APP / "assets", ignore_errors=True)
        shutil.copytree(Path(out) / "assets", APP / "assets")

    site = (ROOT / "index.html").read_text(encoding="utf-8")
    header = re.search(r'<header class="site-header"[\s\S]*?</header>', site).group(0)
    header = header.replace(' aria-current="page"', "")
    header = header.replace('<a class="nav-cta" href="./app/">', '<a aria-current="page" class="nav-cta" href="./app/">')
    if args.auth_backend == "dev":
        header = header.replace('href="./app/"', 'href="./preview/app/"')
    footer = re.search(r'<footer class="footer"[\s\S]*?</footer>', site).group(0)
    build_id = hashlib.sha256(head.encode()).hexdigest()[:10]

    tpl = (ROOT / "scripts" / "app_template.html").read_text(encoding="utf-8")
    tpl = re.sub(r'(href|src)="\.\./', lambda m: f'{m.group(1)}="{up}', tpl)
    page = (tpl.replace("{{HEADER}}", relink(header, up)).replace("{{FOOTER}}", relink(footer, up))
               .replace("{{APP_HEAD}}", head).replace("{{BUILD_ID}}", build_id))
    if args.auth_backend == "dev":
        page = page.replace('<meta name="robots" content="index, follow"/>', '<meta name="robots" content="noindex, nofollow"/>')
        page = page.replace('href="./tool-theme.css', f'href="{up}app/tool-theme.css')
    (APP / "index.html").write_text(page, encoding="utf-8")
    print("무료 도구 생성:", APP / "index.html")
    if args.out == "app":
        # 공개 도구 페이지가 바뀌었으니 언어별 페이지(/en/app/ 등)도 다시 만든다.
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_i18n

        build_i18n.build()
        print("언어별 페이지 갱신 완료")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
