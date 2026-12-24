#!/usr/bin/env python3
"""npx cap add android 가 만든 Android 프로젝트를 보정한다 (GitHub Actions 7단계에서 실행).

1) AndroidManifest.xml —
   위치(ACCESS_FINE_LOCATION / ACCESS_COARSE_LOCATION) · 인터넷(INTERNET) 권한과
   선택적 GPS 기능 선언(android:required="false")을 중복 없이 추가한다.
2) 런처 아이콘 교체 —
   resources/icon.png (1024x1024 3D 에메랄드 아이콘) · resources/icon-foreground.png ·
   resources/icon-background.png 를 읽어 Capacitor 기본 아이콘을 실제 앱 아이콘으로 덮어쓴다.
     - mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png        (48, 72, 96, 144, 192 — 둥근 사각 마스크)
     - mipmap-*/ic_launcher_round.png                                 (원형 알파 마스크)
     - mipmap-*/ic_launcher_foreground.png                            (108, 162, 216, 324, 432 — 적응형 전경)
     - drawable/ic_launcher_background.xml                            (딥 에메랄드 #0D4A30 → #073120 그라데이션)
     - values/ic_launcher_background.xml                              (#0D4A30 단색)
     - mipmap-anydpi-v26/ic_launcher.xml · ic_launcher_round.xml      (위 배경·전경에 연결)
   Pillow 가 없으면 `python -m pip install pillow` 를 시도하고(권한/환경에 따라 옵션을 바꿔 재시도),
   그래도 없으면 순수 Python PNG 리사이저로 같은 아이콘을 만든다.

   사용법:  python3 scripts/patch-android-manifest.py [AndroidManifest.xml 경로]
   기본 경로: android/app/src/main/AndroidManifest.xml (저장소 루트 기준)
"""
import os
import re
import struct
import subprocess
import sys
import zlib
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
LAUNCHER_LABEL = "파크올인원"  # 폰 홈 화면 아이콘 밑 이름 (v18.2 · 5자)

# v18.6 — MainActivity.java 에 onPause()/onStop() 오버라이드를 넣어 앱이 백그라운드로 갈 때
#          WebView JS 의 window.stopSpeakKo() 를 호출한다(읽어주기 TTS 즉시 정지).
MAIN_ACTIVITY_TEMPLATE = """package __PACKAGE__;

import android.webkit.ValueCallback;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    // v18.6: 앱이 백그라운드로 갈 때(홈 버튼·전원 끄기·다른 앱 전환) 읽어주기(TTS)를 즉시 정지한다.
    private void pgStopTtsInWebView() {
        try {
            if (bridge != null) {
                bridge.eval("(function(){try{if(window.stopSpeakKo)window.stopSpeakKo();}catch(e){}})();", (ValueCallback<String>) null);
            }
        } catch (Exception ignored) {}
    }

    @Override
    public void onPause() {
        pgStopTtsInWebView();
        super.onPause();
    }

    @Override
    public void onStop() {
        pgStopTtsInWebView();
        super.onStop();
    }
}
"""


def patch_main_activity(root: Path) -> None:
    """npx cap add android 가 만든 MainActivity.java 에 TTS 자동 정지(onPause/onStop)를 넣는다."""
    java_dir = root / "android" / "app" / "src" / "main" / "java"
    candidates = sorted(java_dir.glob("**/MainActivity.java")) if java_dir.is_dir() else []
    if not candidates:
        print(f"[patch] MainActivity.java 없음({java_dir}) — 건너뜀")
        return
    path = candidates[0]
    text = path.read_text(encoding="utf-8")
    if "pgStopTtsInWebView" in text and "public void onPause()" in text and "public void onStop()" in text:
        print(f"[patch] MainActivity.java 이미 TTS 자동 정지 패치됨: {path}")
        return
    m = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.M)
    pkg = m.group(1) if m else "com.khslab.parkgolf"
    path.write_text(MAIN_ACTIVITY_TEMPLATE.replace("__PACKAGE__", pkg), encoding="utf-8")
    chk = path.read_text(encoding="utf-8")
    for token in ("pgStopTtsInWebView", "public void onPause()", "public void onStop()", "window.stopSpeakKo"):
        if token not in chk:
            raise SystemExit(f"[patch] MainActivity.java TTS 정지 패치 확인 실패: {token}")
    print(f"[patch] MainActivity.java onPause()/onStop() → window.stopSpeakKo() 연동 완료: {path}")


def patch_app_name(manifest_path: Path) -> None:
    """런처 이름(android:label · strings.xml app_name)을 '파크올인원'으로 고정한다.

    스토어 공식 이름·앱 내부 헤더는 「파크올인원 · 파크골프의 모든 것」이지만,
    갤럭시 런처에서 '...' 없이 한 줄로 보이도록 런처 label 만 5자로 줄인다.
    """
    text = manifest_path.read_text(encoding="utf-8")
    # <application ... android:label="..."> 값을 LAUNCHER_LABEL 로 교체
    def _label_sub(m):
        return m.group(1) + f'android:label="{LAUNCHER_LABEL}"'
    new_text, n = re.subn(r'(<application\b[^>]*?\s)android:label="[^"]*"', _label_sub, text)
    if n == 0:
        # label 속성이 없으면 <application 여는 태그에 추가
        new_text, n = re.subn(r'<application\b', f'<application android:label="{LAUNCHER_LABEL}"', text, count=1)
    if n == 0:
        raise SystemExit("AndroidManifest.xml 에 <application> 태그가 없습니다.")
    if new_text != text:
        manifest_path.write_text(new_text, encoding="utf-8")
    print(f"[patch] 런처 이름 android:label = {LAUNCHER_LABEL} ({n}곳)")

    strings_path = manifest_path.resolve().parent / "res" / "values" / "strings.xml"
    if strings_path.is_file():
        sx = strings_path.read_text(encoding="utf-8")
        new_sx, sn = re.subn(
            r'(<string\s+name="app_name"[^>]*>)[^<]*(</string>)',
            lambda mm: mm.group(1) + LAUNCHER_LABEL + mm.group(2),
            sx,
        )
        if sn == 0:
            if "</resources>" in sx:
                new_sx = sx.replace("</resources>", f'    <string name="app_name">{LAUNCHER_LABEL}</string>\n</resources>')
            else:
                raise SystemExit("strings.xml 에 </resources> 가 없습니다.")
        if new_sx != sx:
            strings_path.write_text(new_sx, encoding="utf-8")
        print(f"[patch] strings.xml app_name = {LAUNCHER_LABEL}")
    else:
        print(f"[patch] strings.xml 없음({strings_path}) — AndroidManifest android:label 로 적용됨")

    chk = manifest_path.read_text(encoding="utf-8")
    if f'android:label="{LAUNCHER_LABEL}"' not in chk:
        raise SystemExit("런처 이름(android:label) 적용을 확인하지 못했습니다.")

# ---------------------------------------------------------------------------
# 런처 아이콘 설정
# ---------------------------------------------------------------------------
ICON_DENSITIES = [
    ("mdpi", 48),
    ("hdpi", 72),
    ("xhdpi", 96),
    ("xxhdpi", 144),
    ("xxxhdpi", 192),
]  # 적응형 전경은 108dp 기준 → 108, 162, 216, 324, 432 px (= size * 108 / 48)
ROUND_CORNER_FRAC = 0.22  # 레거시 ic_launcher.png 둥근 모서리 비율
BG_TOP_HEX = "#0D4A30"
BG_BOTTOM_HEX = "#073120"
BG_COLOR_HEX = "#0D4A30"

ADAPTIVE_ICON_XML = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
"""

BACKGROUND_SHAPE_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <gradient
        android:angle="270"
        android:startColor="{BG_TOP_HEX}"
        android:endColor="{BG_BOTTOM_HEX}"
        android:type="linear" />
</shape>
"""

BACKGROUND_COLOR_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">{BG_COLOR_HEX}</color>
</resources>
"""


# ---------------------------------------------------------------------------
# 1) AndroidManifest.xml 보정
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# 2) 런처 아이콘 교체
# ---------------------------------------------------------------------------
def load_pillow():
    """Pillow 를 가져오거나 설치한다. 실패하면 (None, None)."""
    if os.environ.get("PATCH_ICONS_PURE_PYTHON"):
        return None, None  # 테스트용: 순수 Python 경로 강제
    try:
        from PIL import Image, ImageDraw

        return Image, ImageDraw
    except ImportError:
        pass

    attempts = [
        [sys.executable, "-m", "pip", "install", "--quiet", "--break-system-packages", "pillow"],
        [sys.executable, "-m", "pip", "install", "--quiet", "--user", "pillow"],
        [sys.executable, "-m", "pip", "install", "--quiet", "pillow"],
    ]
    for cmd in attempts:
        try:
            print("[icon] Pillow 설치 시도: " + " ".join(cmd[3:]))
            subprocess.check_call(cmd)
        except Exception as exc:  # 설치 실패 → 다음 옵션
            print(f"[icon] Pillow 설치 옵션 실패 ({exc.__class__.__name__})")
            continue
        try:
            from PIL import Image, ImageDraw

            return Image, ImageDraw
        except ImportError:
            continue
    return None, None


def _write_adaptive_xml(res_dir: Path) -> None:
    """적응형 아이콘 배경(그라데이션·단색) 과 anydpi-v26 연결 XML 을 기록."""
    drawable_dir = res_dir / "drawable"
    drawable_dir.mkdir(parents=True, exist_ok=True)
    (drawable_dir / "ic_launcher_background.xml").write_text(BACKGROUND_SHAPE_XML, encoding="utf-8")

    values_dir = res_dir / "values"
    values_dir.mkdir(parents=True, exist_ok=True)
    (values_dir / "ic_launcher_background.xml").write_text(BACKGROUND_COLOR_XML, encoding="utf-8")

    anydpi_dir = res_dir / "mipmap-anydpi-v26"
    anydpi_dir.mkdir(parents=True, exist_ok=True)
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        (anydpi_dir / name).write_text(ADAPTIVE_ICON_XML, encoding="utf-8")


def _patch_icons_pillow(Image, ImageDraw, res_dir: Path, icon_path: Path, fg_path: Path) -> list:
    written = []

    def mask(kind: str, size: int, scale: int = 4):
        big = size * scale
        m = Image.new("L", (big, big), 0)
        d = ImageDraw.Draw(m)
        if kind == "circle":
            d.ellipse([0, 0, big - 1, big - 1], fill=255)
        else:
            d.rounded_rectangle([0, 0, big - 1, big - 1], radius=int(round(big * ROUND_CORNER_FRAC)), fill=255)
        return m.resize((size, size), Image.LANCZOS)

    src = Image.open(icon_path).convert("RGBA")
    fg = Image.open(fg_path).convert("RGBA")

    for dens, size in ICON_DENSITIES:
        mdir = res_dir / f"mipmap-{dens}"
        mdir.mkdir(parents=True, exist_ok=True)

        legacy = src.resize((size, size), Image.LANCZOS)
        legacy.putalpha(mask("roundrect", size))
        legacy.save(mdir / "ic_launcher.png", format="PNG", optimize=True)

        rnd = src.resize((size, size), Image.LANCZOS)
        rnd.putalpha(mask("circle", size))
        rnd.save(mdir / "ic_launcher_round.png", format="PNG", optimize=True)

        fsize = int(round(size * 108 / 48))  # 108, 162, 216, 324, 432
        fg.resize((fsize, fsize), Image.LANCZOS).save(
            mdir / "ic_launcher_foreground.png", format="PNG", optimize=True
        )
        written.append(f"mipmap-{dens} (ic_launcher {size}px · round {size}px · foreground {fsize}px)")
    return written


# ---- Pillow 가 없을 때를 위한 순수 Python PNG 디코드/리사이즈/마스크/인코드 ----
def _png_read_rgba(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"[icon] PNG 가 아닙니다: {path}")
    pos, idat = 8, bytearray()
    width = height = colortype = None
    while pos < len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        ctype = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bitdepth, colortype, _comp, _filt, interlace = struct.unpack(">IIBBBBB", chunk)
            if bitdepth != 8 or colortype not in (2, 6) or interlace != 0:
                raise SystemExit(f"[icon] 지원하지 않는 PNG 형식(bitdepth={bitdepth}, colortype={colortype})")
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    bpp = 3 if colortype == 2 else 4
    stride = width * bpp
    out = bytearray(width * height * 4)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        ft = raw[p]
        p += 1
        line = bytearray(raw[p : p + stride])
        p += stride
        if ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        prev = line
        base = y * width * 4
        if bpp == 4:
            out[base : base + width * 4] = line
        else:
            for x in range(width):
                out[base + x * 4 : base + x * 4 + 3] = line[x * 3 : x * 3 + 3]
                out[base + x * 4 + 3] = 255
    return width, height, out


def _png_resize_rgba(width, height, px, dw, dh):
    """영역 평균(박스 필터) 다운스케일."""
    out = bytearray(dw * dh * 4)
    for y in range(dh):
        sy0 = (y * height) // dh
        sy1 = max(sy0 + 1, -(-((y + 1) * height) // dh))
        for x in range(dw):
            sx0 = (x * width) // dw
            sx1 = max(sx0 + 1, -(-((x + 1) * width) // dw))
            r = g = b = a = n = 0
            for yy in range(sy0, min(sy1, height)):
                row = yy * width * 4
                for xx in range(sx0, min(sx1, width)):
                    i = row + xx * 4
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
                    a += px[i + 3]
                    n += 1
            o = (y * dw + x) * 4
            out[o] = r // n
            out[o + 1] = g // n
            out[o + 2] = b // n
            out[o + 3] = a // n
    return dw, dh, out


def _apply_mask_rgba(px, w, h, kind: str, samples: int = 4) -> None:
    """원형 / 둥근 사각형 알파 마스크를 표본화(안티에일리어싱)로 적용."""
    rad = w * ROUND_CORNER_FRAC / 2.0
    half = w / 2.0
    for y in range(h):
        for x in range(w):
            hits = 0
            for sy in range(samples):
                fy = y + (sy + 0.5) / samples - half
                for sx in range(samples):
                    fx = x + (sx + 0.5) / samples - half
                    if kind == "circle":
                        inside = fx * fx + fy * fy <= half * half
                    else:
                        ax, ay = abs(fx), abs(fy)
                        if ax <= half - rad or ay <= half - rad or (ax - (half - rad)) ** 2 + (ay - (half - rad)) ** 2 <= rad * rad:
                            inside = True
                        else:
                            inside = False
                    if inside:
                        hits += 1
            i = (y * w + x) * 4
            px[i + 3] = (px[i + 3] * hits) // (samples * samples)


def _png_write_rgba(path: Path, w, h, px) -> None:
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw += px[y * stride : (y + 1) * stride]

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def _patch_icons_pure_python(res_dir: Path, icon_path: Path, fg_path: Path) -> list:
    print("[icon] Pillow 없이 순수 Python PNG 경로로 아이콘을 생성합니다.")
    written = []
    iw, ih, ipx = _png_read_rgba(icon_path)
    fw, fh, fpx = _png_read_rgba(fg_path)

    for dens, size in ICON_DENSITIES:
        mdir = res_dir / f"mipmap-{dens}"
        mdir.mkdir(parents=True, exist_ok=True)

        w, h, px = _png_resize_rgba(iw, ih, ipx, size, size)
        _apply_mask_rgba(px, w, h, "roundrect")
        _png_write_rgba(mdir / "ic_launcher.png", w, h, px)

        w, h, px = _png_resize_rgba(iw, ih, ipx, size, size)
        _apply_mask_rgba(px, w, h, "circle")
        _png_write_rgba(mdir / "ic_launcher_round.png", w, h, px)

        fsize = int(round(size * 108 / 48))
        w, h, px = _png_resize_rgba(fw, fh, fpx, fsize, fsize)
        _png_write_rgba(mdir / "ic_launcher_foreground.png", w, h, px)
        written.append(f"mipmap-{dens} (ic_launcher {size}px · round {size}px · foreground {fsize}px)")
    return written


def patch_launcher_icons(res_dir: Path, root: Path) -> None:
    """resources/icon*.png 로 Android 런처 아이콘(mipmap-*)을 실제 교체한다."""
    icon_path = root / "resources" / "icon.png"
    fg_path = root / "resources" / "icon-foreground.png"
    bg_path = root / "resources" / "icon-background.png"
    for p in (icon_path, fg_path, bg_path):
        if not p.exists():
            raise SystemExit(f"[icon] 아이콘 원본이 없습니다: {p}")
    if not res_dir.is_dir():
        raise SystemExit(f"[icon] Android res 폴더가 없습니다: {res_dir} (먼저 npx cap add android 를 실행하세요)")

    Image, ImageDraw = load_pillow()
    if Image is not None:
        written = _patch_icons_pillow(Image, ImageDraw, res_dir, icon_path, fg_path)
    else:
        written = _patch_icons_pure_python(res_dir, icon_path, fg_path)

    _write_adaptive_xml(res_dir)
    for line in written:
        print("[icon] 교체: " + line)
    print(f"[icon] 적응형 배경 {BG_TOP_HEX}→{BG_BOTTOM_HEX} · anydpi-v26 연결 완료")

    # 결과 확인: 파일 크기·PNG 서명 검증
    expected = []
    for dens, size in ICON_DENSITIES:
        expected += [
            (res_dir / f"mipmap-{dens}" / "ic_launcher.png", size),
            (res_dir / f"mipmap-{dens}" / "ic_launcher_round.png", size),
            (res_dir / f"mipmap-{dens}" / "ic_launcher_foreground.png", int(round(size * 108 / 48))),
        ]
    for path, size in expected:
        if not path.is_file():
            raise SystemExit(f"[icon] 생성 실패 — 파일 없음: {path}")
        blob = path.read_bytes()
        if blob[:8] != b"\x89PNG\r\n\x1a\n":
            raise SystemExit(f"[icon] 생성 실패 — PNG 서명 아님: {path}")
        pw, ph = struct.unpack(">II", blob[16:24])
        if (pw, ph) != (size, size):
            raise SystemExit(f"[icon] 생성 실패 — 크기 불일치: {path} {pw}x{ph} (기대 {size}x{size})")
    for rel in (
        "drawable/ic_launcher_background.xml",
        "values/ic_launcher_background.xml",
        "mipmap-anydpi-v26/ic_launcher.xml",
        "mipmap-anydpi-v26/ic_launcher_round.xml",
    ):
        if not (res_dir / rel).is_file():
            raise SystemExit(f"[icon] 생성 실패 — XML 없음: {res_dir / rel}")
    print(f"[icon] 검증 완료: {len(expected)}개 PNG + 적응형 XML 4개")


def main() -> None:
    manifest_path = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH)
    if not manifest_path.exists():
        raise SystemExit(f"파일을 찾을 수 없습니다: {manifest_path} (먼저 npx cap add android 를 실행하세요)")
    patch(manifest_path)
    patch_app_name(manifest_path)

    # 결과 확인 출력
    text = manifest_path.read_text(encoding="utf-8")
    for token in (
        "android.permission.INTERNET",
        "android.permission.ACCESS_FINE_LOCATION",
        "android.permission.ACCESS_COARSE_LOCATION",
    ):
        count = text.count(f'android:name="{token}"')
        print(f"[check] {token}: {count}회")
        if count != 1:
            raise SystemExit(f"권한 선언이 정확히 1회가 아닙니다: {token} ({count}회)")

    # 런처 아이콘 교체 (android/app/src/main/res)
    root = Path(__file__).resolve().parent.parent
    patch_main_activity(root)
    res_dir = manifest_path.resolve().parent / "res"
    patch_launcher_icons(res_dir, root)


if __name__ == "__main__":
    main()
