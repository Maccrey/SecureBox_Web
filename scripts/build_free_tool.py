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
APP = ROOT / "app"


def relink(html: str) -> str:
    # 사이트 루트 기준 "./x" 링크를 /app/ 기준 "../x"로 바꾼다.
    return re.sub(r'href="\./', 'href="../', html)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--securebox", default=str(ROOT.parent / "SecureBox"), help="SecureBox 저장소 경로")
    args = ap.parse_args()
    web = Path(args.securebox).resolve() / "apps" / "web"
    if not (web / "package.json").exists():
        sys.exit(f"apps/web을 찾을 수 없습니다: {web}")
    if not (web.parents[1] / "packages/sec-sdk/wasm/sec_wasm.js").exists():
        sys.exit("WASM 바인딩이 없습니다. SecureBox 저장소에서 `pnpm build:wasm`을 먼저 실행하세요.")

    with tempfile.TemporaryDirectory() as out:
        env = dict(os.environ, VITE_ROUTER="hash")
        subprocess.run(["pnpm", "exec", "vite", "build", "--base", "./", "--outDir", out, "--emptyOutDir"],
                       cwd=web, env=env, check=True)
        built = (Path(out) / "index.html").read_text(encoding="utf-8")
        head = "\n".join(re.findall(r'<(?:script|link)[^>]*\./assets/[^>]*>(?:</script>)?', built))
        if "./assets/" not in head:
            sys.exit("빌드 결과에서 자산 태그를 찾지 못했습니다.")
        shutil.rmtree(APP / "assets", ignore_errors=True)
        shutil.copytree(Path(out) / "assets", APP / "assets")

    site = (ROOT / "index.html").read_text(encoding="utf-8")
    header = re.search(r'<header class="site-header"[\s\S]*?</header>', site).group(0)
    header = header.replace(' aria-current="page"', "")
    header = header.replace('<a class="nav-cta" href="./app/">', '<a aria-current="page" class="nav-cta" href="./app/">')
    footer = re.search(r'<footer class="footer"[\s\S]*?</footer>', site).group(0)
    build_id = hashlib.sha256(head.encode()).hexdigest()[:10]

    tpl = (ROOT / "scripts" / "app_template.html").read_text(encoding="utf-8")
    page = (tpl.replace("{{HEADER}}", relink(header)).replace("{{FOOTER}}", relink(footer))
               .replace("{{APP_HEAD}}", head).replace("{{BUILD_ID}}", build_id))
    (APP / "index.html").write_text(page, encoding="utf-8")
    print("무료 도구 생성:", APP / "index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
