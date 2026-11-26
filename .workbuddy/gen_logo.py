# -*- coding: utf-8 -*-
"""新 logo：柔光圆底 + 汉仪蝶语体「悠然小玩 / 乐享清闲」"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
SPR = os.path.join(ROOT, "Assets/Sprites")
FONT = os.path.join(ROOT, "Assets/AdSDK/Font/汉仪蝶语体简 1.TTF")

INK = (56, 82, 66, 255)      # 墨绿
SUB = (170, 116, 82, 255)    # 暖褐
RIM = (138, 170, 145, 225)


def make_logo(S, ss=3):
    W = S * ss
    cx = cy = W / 2
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))

    R = 0.438 * W
    # 圆底用遮罩羽化，避免外发光在四角留下方形残影
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse([cx-R, cy-R, cx+R, cy+R], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.007*W))
    base = Image.new("RGBA", (W, W), (253, 252, 246, 240))
    im.paste(base, (0, 0), mask)

    d = ImageDraw.Draw(im)
    d.ellipse([cx-R, cy-R, cx+R, cy+R], outline=RIM, width=max(2, int(0.0052*W)))
    d.ellipse([cx-R+0.017*W, cy-R+0.017*W, cx+R-0.017*W, cy+R-0.017*W],
              outline=(150, 180, 156, 110), width=max(1, int(0.0026*W)))

    f_main = ImageFont.truetype(FONT, int(0.208*W))
    f_sub = ImageFont.truetype(FONT, int(0.098*W))

    def txt(s, font, pos, fill, anchor="mm"):
        # 柔影
        d.text((pos[0]+0.004*W, pos[1]+0.006*W), s, font=font, fill=(120, 140, 120, 55), anchor=anchor)
        d.text(pos, s, font=font, fill=fill, anchor=anchor)

    txt("悠然小玩", f_main, (cx, cy - 0.105*W), INK)
    # 细分隔
    lw = 0.088*W
    d.line([cx-lw, cy + 0.038*W, cx+lw, cy + 0.038*W], fill=(170, 190, 170, 150), width=max(1, int(0.0028*W)))
    txt("乐享清闲", f_sub, (cx, cy + 0.135*W), SUB)

    return im.resize((S, S), Image.LANCZOS)


def make_icon(S):
    W = S * 2
    cx = cy = W / 2
    # 竹青径向渐变底
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(120, 0, -1):
        r = 0.72 * W * i / 120
        t = i / 120
        c = (int(150 - 46*t), int(186 - 40*t), int(160 - 36*t), 255)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=c)

    # 中央浅圆
    r = 0.335*W
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(252, 251, 244, 246))
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(255, 255, 255, 190), width=int(0.009*W))

    f1 = ImageFont.truetype(FONT, int(0.30*W))
    f2 = ImageFont.truetype(FONT, int(0.105*W))
    d.text((cx, cy - 0.075*W), "悠然", font=f1, fill=INK, anchor="mm")
    d.text((cx, cy + 0.145*W), "乐享清闲", font=f2, fill=SUB, anchor="mm")
    return im.resize((S, S), Image.LANCZOS)


logo = make_logo(575)
logo.save(os.path.join(SPR, "logo.png"), "PNG", optimize=True)
print("logo.png", logo.size)

icon = make_icon(1024)
icon.save(os.path.join(SPR, "AppIcon.png"), "PNG", optimize=True)
print("AppIcon.png", icon.size)

# 预览：叠在新背景上，检查是否清晰且融入
bg = Image.open(os.path.join(SPR, "background_2.png")).convert("RGBA")
bg = bg.resize((620, 1102), Image.LANCZOS)
sheet = bg.copy()
lg = logo.resize((330, 330), Image.LANCZOS)
sheet.paste(lg, ((620-330)//2, 150), lg)
sheet.save(os.path.join(ROOT, ".workbuddy/ai/preview/logo_on_bg.png"))
print("预览已生成")
