# -*- coding: utf-8 -*-
"""按钮/面板底板：保持纯白可染色，改成更柔和的圆角与微体积感；严格遵守九宫格安全区"""
from PIL import Image, ImageDraw, ImageFilter
import os

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
SPR = os.path.join(ROOT, "Assets/Sprites")
SS = 4


def vgrad(size, top, bottom):
    """竖向渐变（水平方向纯色，九宫格横拉安全）"""
    w, h = size
    im = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        im.putpixel((0, y), tuple(int(top[i] + (bottom[i]-top[i])*t) for i in range(4)))
    return im.resize((w, h), Image.NEAREST)


def solid_round(w, h, radius, top=(255,255,255,255), bottom=(252,252,250,255), rim=None):
    W, H = w*SS, h*SS
    r = radius*SS
    grad = vgrad((W, H), top, bottom)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W-1, H-1], radius=r, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)
    if rim:
        d = ImageDraw.Draw(out)
        d.rounded_rectangle([0, 0, W-1, H-1], radius=r, outline=rim, width=max(1, int(1.2*SS)))
    return out.resize((w, h), Image.LANCZOS)


def save(im, name):
    im.save(os.path.join(SPR, name), "PNG", optimize=True)
    print(f"  {name:<26}{im.size}")


# --- 胶囊按钮：774x176，border 100/92，四角在 border 内，中段纯色可横拉 ---
for name in ("button_border.png", "button_border_sm.png", "button_border_sm_2.png"):
    save(solid_round(774, 176, 84, (255,255,255,255), (250,250,247,255),
                     rim=(255,255,255,255)), name)

# --- 面板：512x512 border 66 ---
save(solid_round(512, 512, 62, (255,255,255,255), (253,253,251,255)), "corner_box.png")

# --- 关卡格底：226x226 ---
save(solid_round(226, 226, 56, (255,255,255,255), (252,252,250,255)), "rounded_rect.png")

# --- 全息面板：226x226，内发光边 ---
im = solid_round(226, 226, 50, (255,255,255,255), (250,251,250,255))
d = ImageDraw.Draw(im)
d.rounded_rectangle([2, 2, 223, 223], radius=48, outline=(255,255,255,255), width=3)
d.rounded_rectangle([6, 6, 219, 219], radius=45, outline=(255,255,255,140), width=2)
save(im, "holo_rounded_rect.png")

# --- 粒子圆：径向柔边 ---
S = 518
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
cx = cy = S/2
for i in range(60, 0, -1):
    r = S/2 * i/60
    a = int(255 * (1 - (i/60)**2.2) ** 0.55)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 255, 255, a))
save(im, "Circle.png")

# --- 纸屑粒子：保留原内容框（细长条） ---
im = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle([17, 4, 31, 44], radius=7, fill=(255, 255, 255, 235))
im = im.filter(ImageFilter.GaussianBlur(0.6))
im = im.resize((48, 48), Image.LANCZOS)
save(im, "paper_partical.png")

# --- 评分小星 36x36 ---
import math
S = 36*SS
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
pts = []
for i in range(10):
    r = S*0.47 if i % 2 == 0 else S*0.20
    a = math.radians(-90 + i*36)
    pts.append((S/2 + r*math.cos(a), S/2 + r*math.sin(a)))
d.polygon(pts, fill=(255,255,255,255))
d.line(pts + [pts[0]], fill=(255,255,255,255), width=int(S*0.07), joint="curve")
save(im.resize((36, 36), Image.LANCZOS), "baseline_star_white_18dp.png")
print("面板底板完成")
