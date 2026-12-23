#!/usr/bin/env python3
"""「파크골프의 모든 것」 앱 아이콘 생성 스크립트 (딥그린 + 화이트 골프공 + 골드 깃발)

산출물 (프로젝트 루트 기준):
  resources/icon.png            1024x1024  (@capacitor/assets easy mode / Android Studio Image Asset 원본)
  resources/icon-foreground.png 1024x1024  적응형 아이콘 전경(투명 배경, 엠블럼만)
  resources/icon-background.png 1024x1024  적응형 아이콘 배경(딥그린 그라데이션)
  www/icon-512.png              512x512    PWA manifest
  www/icon-192.png              192x192    PWA manifest / apple-touch-icon
  www/icon-maskable-512.png     512x512    Android 적응형 아이콘용(안전 영역 80% 안에 축소 배치)

실행: python3 scripts/make-icons.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
S = 4           # 슈퍼샘플링 배율 (1024 * 4 = 4096 렌더 후 축소)
BASE = 1024
W = BASE * S


def lerp(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def vgrad(w, h, top, bottom):
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = lerp(top, bottom, y / max(1, h - 1))
    return img.resize((w, h))


def scaled_pts(pts):
    return [(x * S, y * S) for x, y in pts]


def draw_emblem(img, scale=1.0, center=(512, 512)):
    """1024 기준 좌표의 엠블럼을 img 위에 합성. scale 로 마스커블용 축소 지원."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))

    def P(x, y):
        """엠블럼 로컬 좌표(1024 기준) -> 축소·이동 반영 좌표"""
        return (int(((x - center[0]) * scale + center[0]) * S),
                int(((y - center[1]) * scale + center[1]) * S))

    def R(r):
        return int(r * scale * S)

    d = ImageDraw.Draw(layer)

    # ---- 잔디 그린(언덕) ----
    cx, cy = P(512, 812)
    rx, ry = R(400), R(158)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(64, 160, 118, 255))
    cx2, cy2 = P(512, 800)
    rx2, ry2 = R(330), R(112)
    d.ellipse([cx2 - rx2, cy2 - ry2, cx2 + rx2, cy2 + ry2], fill=(86, 186, 140, 255))

    # ---- 홀 컵 ----
    hx, hy = P(438, 760)
    d.ellipse([hx - R(66), hy - R(17), hx + R(66), hy + R(17)], fill=(10, 46, 32, 255))

    # ---- 깃대(흰색) ----
    px, py_top = P(438, 300)
    _, py_bot = P(438, 766)
    pole_w = R(13)
    d.rounded_rectangle([px - pole_w, py_top, px + pole_w, py_bot], radius=pole_w, fill=(255, 255, 255, 255))
    # 깃대 끝 장식(골드 구슬)
    d.ellipse([px - R(24), py_top - R(24), px + R(24), py_top + R(24)], fill=(255, 216, 107, 255))

    # ---- 골드 깃발(물결 페넌트) ----
    flag_pts = [
        (451, 318), (560, 322), (666, 350), (612, 400),
        (676, 462), (566, 470), (451, 480),
    ]
    fp = [P(x, y) for x, y in flag_pts]
    flag_mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(flag_mask).polygon(fp, fill=255)
    gold_top = vgrad(W, W, (255, 222, 122), (226, 164, 40))
    layer.paste(gold_top, (0, 0), flag_mask)

    # 깃발 물결 하이라이트(밝은 골드 띠)
    d = ImageDraw.Draw(layer)
    stripe = [P(451, 372), P(566, 360), P(630, 380), P(566, 392), P(451, 400)]
    d.polygon(stripe, fill=(255, 236, 160, 150))

    # ---- 화이트 골프공(딤플) ----
    bx, by = P(647, 694)
    br = R(122)
    # 그림자
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(
        [bx - R(118) + R(8), by + br - R(22), bx + R(118) + R(8), by + br + R(28)],
        fill=(8, 40, 27, 120),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(R(14)))
    layer = Image.alpha_composite(layer, sh)
    d = ImageDraw.Draw(layer)
    # 공 몸체(살짝 푸른 기 있는 흰색) + 하이라이트
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=(233, 243, 237, 255))
    d.ellipse([bx - br + R(16), by - br + R(16), bx + br - R(26), by + br - R(26)], fill=(255, 255, 255, 255))
    # 딤플(육각 격자)
    dimple_r = R(10.5)
    step_x = R(38)
    step_y = R(33)
    grid = []
    row = 0
    y = by - br + R(4)
    while y <= by + br - R(4):
        x = bx - br + R(4) + (step_x / 2 if row % 2 else 0)
        while x <= bx + br - R(4):
            dx, dy = x - bx, y - by
            if dx * dx + dy * dy <= (br - R(16)) ** 2:
                grid.append((x, y))
            x += step_x
        y += step_y
        row += 1
    for (x, y) in grid:
        d.ellipse([x - dimple_r, y - dimple_r, x + dimple_r, y + dimple_r], fill=(203, 222, 212, 255))
        # 딤플 안쪽 그림자 포인트
        hr = int(dimple_r * 0.55)
        d.ellipse([x - hr, y - hr + int(dimple_r * 0.25), x + hr, y + hr + int(dimple_r * 0.25)], fill=(226, 239, 232, 255))

    return Image.alpha_composite(img, layer)


def make_background() -> Image.Image:
    """딥그린 세로 그라데이션 + 은은한 상단 하이라이트 (1024 렌더)."""
    bg = vgrad(W, W, (44, 141, 100), (19, 80, 57)).convert("RGBA")
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([int(W * 0.10), int(-W * 0.22), int(W * 0.90), int(W * 0.55)], fill=(96, 196, 148, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(int(W * 0.06)))
    return Image.alpha_composite(bg, glow)


def make_icon(maskable: bool = False) -> Image.Image:
    bg = make_background()
    if maskable:
        # 마스커블: 원형 마스크 안전 영역(지름 80%) 안에 들어오도록 축소
        out = draw_emblem(bg, scale=0.74)
    else:
        out = draw_emblem(bg, scale=0.94)
    return out.convert("RGB")


def make_foreground() -> Image.Image:
    """@capacitor/assets 커스텀 모드용 투명 배경 전경(엠블럼만)."""
    transparent = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    return draw_emblem(transparent, scale=0.94)


def main():
    icon1024 = make_icon(False).resize((1024, 1024), Image.LANCZOS)
    icon512 = icon1024.resize((512, 512), Image.LANCZOS)
    icon192 = icon1024.resize((192, 192), Image.LANCZOS)
    maskable = make_icon(True).resize((512, 512), Image.LANCZOS)
    foreground = make_foreground().resize((1024, 1024), Image.LANCZOS)
    background = make_background().convert("RGB").resize((1024, 1024), Image.LANCZOS)

    (ROOT / "resources").mkdir(exist_ok=True)
    (ROOT / "www").mkdir(exist_ok=True)
    icon1024.save(ROOT / "resources" / "icon.png", optimize=True)
    foreground.save(ROOT / "resources" / "icon-foreground.png", optimize=True)
    background.save(ROOT / "resources" / "icon-background.png", optimize=True)
    icon512.save(ROOT / "www" / "icon-512.png", optimize=True)
    icon192.save(ROOT / "www" / "icon-192.png", optimize=True)
    maskable.save(ROOT / "www" / "icon-maskable-512.png", optimize=True)

    for rel in ["resources/icon.png", "resources/icon-foreground.png", "resources/icon-background.png",
                "www/icon-512.png", "www/icon-192.png", "www/icon-maskable-512.png"]:
        p = ROOT / rel
        with Image.open(p) as im:
            print(f"{rel}: {im.size[0]}x{im.size[1]} {im.mode} {p.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
