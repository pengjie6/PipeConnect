# -*- coding: utf-8 -*-
"""圆润线条图标集 v2：统一内容占比 0.78，箭头用几何三角保证可见"""
from PIL import Image, ImageDraw
import math, os

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
SPR = os.path.join(ROOT, "Assets/Sprites")
SS = 4
W = (255, 255, 255, 255)


def render(fn, w, h):
    """在 SS 倍画布上绘制，再降采样，坐标按放大后的尺寸计算"""
    W_, H_ = w * SS, h * SS
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    fn(im, W_, H_)
    return im.resize((w, h), Image.LANCZOS)


def stroke(d, pts, width, color=W):
    w = max(1, int(round(width)))
    d.line(pts, fill=color, width=w, joint="curve")
    r = w / 2.0
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=color)


def dot(d, p, width, color=W):
    r = width / 2.0
    d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=color)


def arc(d, box, a0, a1, width, color=W, caps=True):
    w = max(1, int(round(width)))
    d.arc(box, a0, a1, fill=color, width=w)
    if caps:
        cx, cy = (box[0]+box[2])/2.0, (box[1]+box[3])/2.0
        rx, ry = (box[2]-box[0])/2.0, (box[3]-box[1])/2.0
        for a in (a0, a1):
            t = math.radians(a)
            dot(d, (cx+rx*math.cos(t), cy+ry*math.sin(t)), w, color)


def arrow(d, tip, tangent_deg, length, halfw, color=W):
    """在 tip 处画沿 tangent_deg 方向的实心箭头（尖端指向 tangent 方向）"""
    t = math.radians(tangent_deg)
    tx, ty = math.cos(t), math.sin(t)
    nx, ny = -ty, tx
    bx, by = tip[0] - tx*length, tip[1] - ty*length
    d.polygon([tip,
               (bx + nx*halfw, by + ny*halfw),
               (bx - nx*halfw, by - ny*halfw)], fill=color)


def heart_pts(cx, cy, s, n=220):
    pts = []
    for i in range(n):
        t = 2*math.pi*i/n
        x = 16*math.sin(t)**3
        y = 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)
        pts.append((cx + x*s/32.0, cy - y*s/32.0))
    return pts


def star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for i in range(n*2):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i*180.0/n)
        pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts


# ---------------- 图标 ----------------

def i_back(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    lw = S*0.135
    stroke(d, [(cx+S*0.20, cy-S*0.31), (cx-S*0.19, cy), (cx+S*0.20, cy+S*0.31)], lw)


def i_menu(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    lw = S*0.115
    g = S*0.215
    stroke(d, [(cx-S*0.31, cy-g), (cx+S*0.31, cy-g)], lw)
    stroke(d, [(cx-S*0.31, cy),   (cx+S*0.31, cy)],   lw)
    stroke(d, [(cx-S*0.31, cy+g), (cx+S*0.12, cy+g)], lw)


def i_rating(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2 + S*0.02
    pts = star_pts(cx, cy, S*0.40, S*0.172)
    d.polygon(pts, fill=W)
    d.line(pts + [pts[0]], fill=W, width=int(S*0.062), joint="curve")


def i_fav(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2 + S*0.03
    pts = heart_pts(cx, cy, S*0.80)
    d.polygon(pts, fill=W)
    d.line(pts + [pts[0]], fill=W, width=int(S*0.055), joint="curve")


def i_noads(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    lw = S*0.095
    half = S*0.365
    top = cy - S*0.375
    shoulder = cy + S*0.075
    bot = cy + S*0.375
    shield = [(cx-half, top), (cx+half, top), (cx+half, shoulder), (cx, bot), (cx-half, shoulder)]
    d.line(shield + [shield[0]], fill=W, width=int(lw), joint="curve")
    for px in (cx-half, cx+half):
        dot(d, (px, top), lw)
    o = S*0.365
    stroke(d, [(cx-o, cy-o), (cx+o, cy+o)], lw*1.25)


def i_restore(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    r = S*0.325
    lw = S*0.115
    a0, a1 = 48, 312
    arc(d, [cx-r, cy-r, cx+r, cy+r], a0, a1, lw)
    t = math.radians(a1)
    tip = (cx + r*math.cos(t), cy + r*math.sin(t))
    arrow(d, tip, a1 + 90, S*0.30, S*0.175)


def i_lock(im, w, h):
    d = ImageDraw.Draw(im)
    cx, cy = w/2, h/2
    S = min(w, h)
    body_w = S*0.62
    body_h = S*0.42
    body_top = cy + S*0.02
    d.rounded_rectangle([cx-body_w/2, body_top, cx+body_w/2, body_top+body_h],
                        radius=body_w*0.22, fill=W)
    # 锁梁
    lw = S*0.115
    rr = body_w*0.27
    sh_box = [cx-rr, body_top - rr*1.62, cx+rr, body_top - rr*1.62 + rr*2]
    d.arc(sh_box, 180, 360, fill=W, width=int(lw))
    for sx in (cx-rr+lw*0.10, cx+rr-lw*0.10):
        stroke(d, [(sx, body_top-rr*0.62), (sx, body_top+1)], lw)
    # 钥匙孔
    d.ellipse([cx-S*0.045, body_top+body_h*0.28, cx+S*0.045, body_top+body_h*0.28+S*0.09], fill=(0,0,0,0))


def i_check(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    lw = S*0.145
    stroke(d, [(cx-S*0.27, cy+S*0.02), (cx-S*0.06, cy+S*0.22), (cx+S*0.28, cy-S*0.22)], lw)


def i_undo(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    r = S*0.305
    lw = S*0.105
    a0, a1 = 222, 360
    arc(d, [cx-r, cy-r, cx+r, cy+r], a0, a1, lw, caps=False)
    t = math.radians(a0)
    tip = (cx + r*math.cos(t), cy + r*math.sin(t))
    arrow(d, tip, a0 - 90, S*0.29, S*0.165)


def i_restart(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    r = S*0.305
    lw = S*0.105
    a0, a1 = 30, 330
    arc(d, [cx-r, cy-r, cx+r, cy+r], a0, a1, lw, caps=False)
    t = math.radians(a1)
    tip = (cx + r*math.cos(t), cy + r*math.sin(t))
    arrow(d, tip, a1 + 90, S*0.29, S*0.165)


def i_skip(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2, h/2
    lw = S*0.115
    d.polygon([(cx-S*0.32, cy-S*0.27), (cx-S*0.32, cy+S*0.27), (cx-S*0.02, cy)], fill=W)
    d.polygon([(cx-S*0.00, cy-S*0.27), (cx-S*0.00, cy+S*0.27), (cx+S*0.30, cy)], fill=W)
    stroke(d, [(cx+S*0.315, cy-S*0.27), (cx+S*0.315, cy+S*0.27)], lw)


def i_video(im, w, h):
    d = ImageDraw.Draw(im)
    pad = h*0.075
    d.rounded_rectangle([pad, pad, w-pad, h-pad], radius=h*0.17,
                        outline=W, width=int(h*0.055))
    cx, cy = w/2, h/2
    s = h*0.155
    d.polygon([(cx-s*0.62, cy-s), (cx-s*0.62, cy+s), (cx+s*1.05, cy)], fill=W)


def _speaker(d, S, cx, cy):
    d.rectangle([cx-S*0.300, cy-S*0.105, cx-S*0.150, cy+S*0.105], fill=W)
    d.polygon([(cx-S*0.160, cy-S*0.105),
               (cx-S*0.005, cy-S*0.280),
               (cx-S*0.005, cy+S*0.280),
               (cx-S*0.160, cy+S*0.105)], fill=W)


def i_sound_on(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2 - S*0.045, h/2
    _speaker(d, S, cx, cy)
    lw = S*0.088
    fx = cx + S*0.030
    for rr in (S*0.150, S*0.265):
        arc(d, [fx-rr, cy-rr, fx+rr, cy+rr], -55, 55, lw)


def i_sound_off(im, w, h):
    d = ImageDraw.Draw(im)
    S = min(w, h)*0.845
    cx, cy = w/2 - S*0.075, h/2
    _speaker(d, S, cx, cy)
    lw = S*0.100
    ox = S*0.115
    gx = cx + S*0.285
    stroke(d, [(gx-ox, cy-ox), (gx+ox, cy+ox)], lw)
    stroke(d, [(gx+ox, cy-ox), (gx-ox, cy+ox)], lw)


JOBS = [
    ("back_btn.png", i_back, (173, 172)),
    ("menu_btn.png", i_menu, (172, 172)),
    ("rating_icon.png", i_rating, (171, 171)),
    ("favourite_icon.png", i_fav, (171, 171)),
    ("no_ads_icon.png", i_noads, (246, 194)),
    ("restore_icon.png", i_restore, (246, 194)),
    ("lock_icon.png", i_lock, (63, 82)),
    ("right_mark.png", i_check, (105, 105)),
    ("undo_btn.png", i_undo, (171, 171)),
    ("restart_btn.png", i_restart, (170, 171)),
    ("skip_btn.png", i_skip, (171, 171)),
    ("video_icon.png", i_video, (1180, 833)),
    ("sound_on_icon.png", i_sound_on, (176, 174)),
    ("sound_off_icon.png", i_sound_off, (177, 176)),
]

if __name__ == "__main__":
    for name, fn, (w, h) in JOBS:
        render(fn, w, h).save(os.path.join(SPR, name), "PNG", optimize=True)
        print(f"  {name:<24}{w}x{h}")
    print("图标完成")
