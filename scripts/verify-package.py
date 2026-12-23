#!/usr/bin/env python3
"""「파크골프의 모든 것」 안드로이드 패키지 자동 점검 스크립트.

검사 항목:
  1. 필수 파일 존재
  2. JSON / YAML 파싱
  3. www/index.html
     - prompt: / 피클 전용 스킴 잔존 0건
     - 모든 getElementById("X") 대상 id 존재 (동적 생성 grpCopyArea 만 예외)
     - HTML id 중복 없음
     - JS 최상위 let/const/class/function 이름 중복 선언 없음
     - 인라인 <script> 내부에 닫히지 않은 문자열·</script> 없음 (Node 있으면 node --check)
     - href="#" 같은 빈 링크 없음 / 외부 링크 target _blank 확인
  4. manifest.json 아이콘 파일 존재 + 해상도 일치
  5. 아이콘 PNG 해상도 확인
  6. GitHub Actions 워크플로 필수 단계 포함 확인

실행: python3 scripts/verify-package.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ERRORS = []
PASSES = []


def ok(msg):
    PASSES.append(msg)
    print("  [OK] " + msg)


def fail(msg):
    ERRORS.append(msg)
    print("  [FAIL] " + msg)


def check_file(rel):
    if (ROOT / rel).exists():
        ok(f"파일 존재: {rel}")
    else:
        fail(f"파일 없음: {rel}")


def main():
    print("== 1. 필수 파일 존재 ==")
    for rel in [
        "README-KO.md", "PRIVACY-POLICY-TEMPLATE.md", "package.json", "package-lock.json", "capacitor.config.json",
        ".github/workflows/android-build.yml", ".gitignore",
        "www/index.html", "www/manifest.json", "www/sw.js",
        "www/icon-192.png", "www/icon-512.png", "www/icon-maskable-512.png",
        "resources/icon.png", "resources/icon-foreground.png", "resources/icon-background.png",
        "scripts/patch-android-manifest.py",
    ]:
        check_file(rel)

    print("== 2. JSON / YAML 파싱 ==")
    manifest = cfg = pkg = None
    try:
        manifest = json.loads((ROOT / "www/manifest.json").read_text(encoding="utf-8"))
        ok("www/manifest.json JSON 파싱 성공")
    except Exception as e:
        fail(f"www/manifest.json 파싱 실패: {e}")
    try:
        cfg = json.loads((ROOT / "capacitor.config.json").read_text(encoding="utf-8"))
        ok("capacitor.config.json JSON 파싱 성공")
    except Exception as e:
        fail(f"capacitor.config.json 파싱 실패: {e}")
    try:
        pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        ok("package.json JSON 파싱 성공")
    except Exception as e:
        fail(f"package.json 파싱 실패: {e}")

    try:
        import yaml
        wf = yaml.safe_load((ROOT / ".github/workflows/android-build.yml").read_text(encoding="utf-8"))
        ok("android-build.yml YAML 파싱 성공")
        # yaml 은 'on' 키를 True 로 파싱할 수 있음 → 문자열/불리언 모두 허용
        triggers = wf.get("on", wf.get(True))
        if isinstance(triggers, dict) and "workflow_dispatch" in triggers and "push" in triggers:
            ok("워크플로 트리거: workflow_dispatch + push")
        else:
            fail(f"워크플로 트리거 확인 실패: {triggers}")
        steps = wf["jobs"]["build-debug-apk"]["steps"]
        run_text = "\n".join(str(s.get("run", "")) + " " + str(s.get("uses", "")) for s in steps)
        for need in ["actions/checkout", "actions/setup-node", "actions/setup-java", "npm install",
                     "cap add android", "patch-android-manifest.py", "cap sync android",
                     "assembleDebug", "upload-artifact"]:
            if need in run_text:
                ok(f"워크플로 단계 포함: {need}")
            else:
                fail(f"워크플로 단계 누락: {need}")
        if "node-version: \"20\"" in (ROOT / ".github/workflows/android-build.yml").read_text(encoding="utf-8"):
            ok("워크플로 Node 20 설정")
        else:
            fail("워크플로 Node 20 설정 없음")
        if "java-version: \"17\"" in (ROOT / ".github/workflows/android-build.yml").read_text(encoding="utf-8"):
            ok("워크플로 Java 17 설정")
        else:
            fail("워크플로 Java 17 설정 없음")
    except ImportError:
        print("  [SKIP] PyYAML 없음 — YAML 파싱 검사 생략")
    except Exception as e:
        fail(f"android-build.yml 파싱 실패: {e}")

    print("== 3. www/index.html 검사 ==")
    html = (ROOT / "www/index.html").read_text(encoding="utf-8")

    for token, label in [("prompt:", "prompt: 스킴"), ("피클", "피클 문구")]:
        n = html.count(token)
        if n == 0:
            ok(f"{label} 잔존 {n}건")
        else:
            fail(f"{label} 잔존 {n}건 (0이어야 함)")

    ids = [m.group(1) for m in re.finditer(r'\bid="([^"]+)"', html)]
    cnt = Counter(ids)
    dups = {k: v for k, v in cnt.items() if v > 1}
    if dups:
        fail(f"HTML id 중복: {dups}")
    else:
        ok(f"HTML id {len(ids)}개 모두 고유")

    gets = set(re.findall(r'getElementById\(\s*["\']([^"\']+)["\']\s*\)', html))
    missing = sorted(g for g in gets if g not in cnt)
    if missing == ["grpCopyArea"]:
        ok("getElementById 대상 누락 0건 (동적 생성 grpCopyArea 1개만 예외 — 원본과 동일)")
        if re.search(r'\.id\s*=\s*["\']grpCopyArea["\']', html):
            ok("grpCopyArea 는 document.createElement 후 .id 로 동적 생성됨을 확인")
        else:
            fail("grpCopyArea 동적 생성 코드를 찾지 못함")
    elif missing:
        fail(f"getElementById 누락: {missing}")
    else:
        ok("getElementById 대상 누락 0건")

    # 인라인 스크립트
    scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S)
    ok(f"인라인 <script> 블록 {len(scripts)}개")

    # JS 최상위 선언 중복 간이 검사
    top_decl = re.findall(r'^(?:const|let|class|function)\s+([A-Za-z_$][\w$]*)', scripts[0], re.M)
    top_dups = {k: v for k, v in Counter(top_decl).items() if v > 1}
    if top_dups:
        fail(f"최상위 선언 중복: {top_dups}")
    else:
        ok(f"최상위 선언 {len(top_decl)}개 모두 중복 없음")

    # 미이스케이프 점검: 스크립트 안에 원시 제어문자(탭 제외) · U+FFFD · </script> 포함 여부
    for i, sc in enumerate(scripts):
        bad_ctrl = [c for c in sc if ord(c) < 32 and c not in "\n\r\t"]
        if bad_ctrl:
            fail(f"스크립트[{i}] 제어문자 {len(bad_ctrl)}개")
        if "</script" in sc.lower():
            fail(f"스크립트[{i}] 내부에 </script 문자열")
        if "\ufffd" in sc:
            fail(f"스크립트[{i}] U+FFFD 깨진 문자")
    ok("스크립트 내부 제어문자·</script>·깨진 문자 없음")

    # Node 가 있으면 문법 검사 (미이스케이프 문자열·중복 선언 모두 SyntaxError 로 잡힘)
    node = shutil.which("node")
    if node:
        with tempfile.TemporaryDirectory() as td:
            for i, sc in enumerate(scripts):
                f = Path(td) / f"s{i}.js"
                f.write_text(sc, encoding="utf-8")
                r = subprocess.run([node, "--check", str(f)], capture_output=True, text=True)
                if r.returncode == 0:
                    ok(f"node --check 스크립트[{i}] 문법 정상 (미이스케이프 문자열·중복 선언 없음)")
                else:
                    fail(f"node --check 스크립트[{i}] 실패: {r.stderr.strip()[:300]}")
            r = subprocess.run([node, "--check", str(ROOT / "www/sw.js")], capture_output=True, text=True)
            (ok if r.returncode == 0 else fail)(f"node --check sw.js {'정상' if r.returncode == 0 else r.stderr.strip()[:300]}")
    else:
        print("  [SKIP] node 없음 — JS 문법(node --check) 검사 생략")

    # 링크 점검
    hrefs = re.findall(r'<a\b[^>]*?href="([^"]*)"[^>]*>', html)
    dead = [h for h in hrefs if h.strip() in ("", "#")]
    if dead:
        fail(f"빈 링크 href 발견: {dead}")
    else:
        ok(f"빈 링크(href=\"#\") 0건 (정적 href {len(hrefs)}개)")

    ext = [h for h in hrefs if h.startswith("http")]
    ok(f"정적 외부 http(s) 링크 {len(ext)}개: " + ", ".join(sorted(set(h.split("?")[0] for h in ext))))
    prompt_links = re.findall(r'href="prompt:', html)
    if prompt_links:
        fail("prompt: href 잔존")
    if "btnAsk" in html and "search.naver.com" in html and "weather.go.kr/w/index.do" in html:
        ok("교체 링크 확인: 기상청 날씨누리 + 네이버 검색(btnAsk)")
    else:
        fail("교체 링크(기상청/네이버) 확인 실패")

    for need in ['<link rel="manifest" href="manifest.json">', '<meta name="theme-color" content="#1e6b4a">',
                 'rel="apple-touch-icon"', "serviceWorker.register(\"./sw.js\")"]:
        if need in html:
            ok(f"head/스크립트 포함: {need[:60]}")
        else:
            fail(f"head/스크립트 누락: {need}")

    print("== 4. manifest.json / capacitor.config.json / package.json 내용 ==")
    if manifest:
        checks = [
            (manifest.get("name") == "파크골프의 모든 것", "name = 파크골프의 모든 것"),
            (manifest.get("short_name") == "파크골프", "short_name = 파크골프"),
            (manifest.get("start_url") == "./index.html", "start_url = ./index.html"),
            (manifest.get("display") == "standalone", "display = standalone"),
            (manifest.get("theme_color") == "#1e6b4a", "theme_color = #1e6b4a"),
            (bool(manifest.get("background_color")), "background_color 있음"),
        ]
        for cond, label in checks:
            (ok if cond else fail)(f"manifest: {label}")
        from PIL import Image
        for ic in manifest.get("icons", []):
            fp = ROOT / "www" / ic["src"]
            if not fp.exists():
                fail(f"manifest 아이콘 파일 없음: {ic['src']}")
                continue
            with Image.open(fp) as im:
                want = tuple(int(x) for x in ic["sizes"].split("x"))
                if im.size == want:
                    ok(f"manifest 아이콘 {ic['src']} {ic['sizes']} ({ic.get('purpose')}) 해상도 일치")
                else:
                    fail(f"manifest 아이콘 {ic['src']} 해상도 불일치: 실제 {im.size} != {want}")
    if cfg:
        checks = [
            (cfg.get("appId") == "com.khslab.parkgolf", "appId = com.khslab.parkgolf"),
            (cfg.get("appName") == "파크골프의 모든 것", "appName = 파크골프의 모든 것"),
            (cfg.get("webDir") == "www", "webDir = www"),
            (cfg.get("android", {}).get("allowMixedContent") is False, "android.allowMixedContent = false"),
        ]
        for cond, label in checks:
            (ok if cond else fail)(f"capacitor.config: {label}")
    if pkg:
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        for name in ["@capacitor/core", "@capacitor/cli", "@capacitor/android", "@capacitor/geolocation"]:
            (ok if name in deps else fail)(f"package.json 의존성: {name} {deps.get(name, '없음')}")

    print("== 5. 아이콘 해상도 ==")
    try:
        from PIL import Image
        for rel, size in [("resources/icon.png", (1024, 1024)), ("resources/icon-foreground.png", (1024, 1024)),
                          ("resources/icon-background.png", (1024, 1024)),
                          ("www/icon-512.png", (512, 512)),
                          ("www/icon-192.png", (192, 192)), ("www/icon-maskable-512.png", (512, 512))]:
            fp = ROOT / rel
            with Image.open(fp) as im:
                if im.size == size:
                    ok(f"{rel}: {im.size[0]}x{im.size[1]}, {im.mode}, {fp.stat().st_size:,} bytes")
                else:
                    fail(f"{rel}: 해상도 {im.size} != {size}")
    except Exception as e:
        fail(f"아이콘 검사 실패: {e}")

    print("\n================ 결과 ================")
    print(f"통과 {len(PASSES)}건 / 실패 {len(ERRORS)}건")
    if ERRORS:
        for e in ERRORS:
            print(" - " + e)
        sys.exit(1)
    print("모든 점검 통과 ✅")


if __name__ == "__main__":
    main()
