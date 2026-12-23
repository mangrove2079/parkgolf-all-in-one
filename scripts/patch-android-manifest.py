#!/usr/bin/env python3
"""npx cap add android 가 만든 AndroidManifest.xml 에
   위치(ACCESS_FINE_LOCATION / ACCESS_COARSE_LOCATION) · 인터넷(INTERNET) 권한과
   선택적 GPS 기능 선언(android:required="false")을 중복 없이 추가한다.

   사용법:  python3 scripts/patch-android-manifest.py [AndroidManifest.xml 경로]
   기본 경로: android/app/src/main/AndroidManifest.xml
"""
import re
import sys
from pathlib import Path

PERMISSIONS = [
    "android.permission.INTERNET",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
]

FEATURES = [
    # GPS가 없는 태블릿·와이파이 기기에서도 설치 가능하도록 '필수 아님'으로 선언
    ("android.hardware.location.gps", "false"),
]

DEFAULT_PATH = "android/app/src/main/AndroidManifest.xml"


def insert_before_application(text: str, block: str) -> str:
    """<application 줄의 시작(줄 앞 들여쓰기 포함) 바로 앞에 block 을 삽입."""
    m = re.search(r"^[ \t]*<application\b", text, re.M)
    if not m:
        raise SystemExit("AndroidManifest.xml 에 <application> 태그가 없습니다.")
    return text[: m.start()] + block + text[m.start() :]


def patch(manifest_path: Path) -> bool:
    text = manifest_path.read_text(encoding="utf-8")

    added = []
    missing_perms = [p for p in PERMISSIONS if f'android:name="{p}"' not in text]
    if missing_perms:
        block = "".join(f'    <uses-permission android:name="{p}" />\n' for p in missing_perms) + "\n"
        text = insert_before_application(text, block)
        added.extend(missing_perms)

    missing_features = [f for f in FEATURES if f'android:name="{f[0]}"' not in text]
    if missing_features:
        block = "".join(
            f'    <uses-feature android:name="{name}" android:required="{req}" />\n'
            for name, req in missing_features
        ) + "\n"
        text = insert_before_application(text, block)
        added.extend(name for name, _ in missing_features)

    if added:
        manifest_path.write_text(text, encoding="utf-8")
        print("[patch] 추가됨: " + ", ".join(added))
    else:
        print("[patch] 이미 모든 권한·기능 선언이 있습니다. 변경 없음.")
    return bool(added)


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH)
    if not path.exists():
        raise SystemExit(f"파일을 찾을 수 없습니다: {path} (먼저 npx cap add android 를 실행하세요)")
    patch(path)

    # 결과 확인 출력
    text = path.read_text(encoding="utf-8")
    for token in (
        "android.permission.INTERNET",
        "android.permission.ACCESS_FINE_LOCATION",
        "android.permission.ACCESS_COARSE_LOCATION",
    ):
        count = text.count(f'android:name="{token}"')
        print(f"[check] {token}: {count}회")
        if count != 1:
            raise SystemExit(f"권한 선언이 정확히 1회가 아닙니다: {token} ({count}회)")


if __name__ == "__main__":
    main()
