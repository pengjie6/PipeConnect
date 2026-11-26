# -*- coding: utf-8 -*-
"""把 AI 生成的背景裁掉水印带、精确缩放回原尺寸"""
from PIL import Image, ImageFilter, ImageEnhance
import os

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
SRC = os.path.join(ROOT, ".workbuddy/ai/menu_bg_raw.jpg")
SPR = os.path.join(ROOT, "Assets/Sprites")

# 原尺寸必须严格一致，否则 SpriteRenderer 的世界尺寸会变
JOBS = [
    ("background_2.png", (1242, 2208), 0.0),
    ("background_blur.png", (1268, 2234), 9.0),
]

src = Image.open(SRC).convert("RGB")
w, h = src.size
crop_h = int(h * 0.92)          # 裁掉底部 8%，彻底去掉 pollinations 水印
src = src.crop((0, 0, w, crop_h))
print(f"源图 {w}x{h} -> 裁水印后 {src.size}")

for name, target, blur in JOBS:
    tw, th = target
    sw, sh = src.size
    # cover：等比放大到覆盖目标框，再居中裁切
    scale = max(tw / sw, th / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = src.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    im = im.crop((left, top, left + tw, top + th))

    # 轻微柔化 + 提高亮度，让上层 UI 与文字更清晰
    im = ImageEnhance.Color(im).enhance(0.88)
    im = ImageEnhance.Brightness(im).enhance(1.06)
    im = ImageEnhance.Contrast(im).enhance(0.92)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))

    out = os.path.join(SPR, name)
    im.convert("RGBA").save(out, "PNG", optimize=True)
    print(f"  {name} -> {im.size}  {'(blur %.0f)' % blur if blur else ''}")

# 校验水印区域（右下角）是否干净：取底部 6% 有无高对比文字像素
chk = Image.open(os.path.join(SPR, "background_2.png")).convert("RGB")
cw, ch = chk.size
pix = chk.load()
mx = 0
for x in range(int(cw*0.75), cw, 2):
    for y in range(int(ch*0.94), ch, 2):
        r, g, b = pix[x, y]
        mx = max(mx, abs(r-g)+abs(g-b))
print("右下角最大色差:", mx, "(水印为白色文字，若有会明显偏高)")
