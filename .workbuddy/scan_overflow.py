# -*- coding: utf-8 -*-
"""扫描所有旧版 UGUI Text，判断换成 DroidSansFallback 后是否因行高变大被截断"""
import re, os, glob, math

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"
LH = 1.3086  # DroidSansFallback hhea lineHeight / fontSize
LH_OLD = 1.1572

DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", re.M)


def num(pat, body, default=0.0):
    m = re.search(pat, body)
    return float(m.group(1)) if m else default


def vec(pat, body, d=(0.0, 0.0)):
    m = re.search(pat, body)
    if not m:
        return d
    return (float(m.group(1)), float(m.group(2)))


def parse(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    docs = [(m.group(1), m.group(2), m.group(3)) for m in DOC.finditer(txt)]
    go_name, go_comps = {}, {}
    tr = {}          # trid -> dict
    go_tr = {}
    texts = []       # (trid, go, dict)
    canvas_ref = (1920.0, 1080.0)
    for cid, fid, body in docs:
        if cid == "1":
            nm = re.search(r"m_Name: (.*)", body)
            go_name[fid] = nm.group(1).strip() if nm else "?"
            go_comps[fid] = re.findall(r"component: \{fileID: (-?\d+)\}", body)
        elif cid in ("4", "224"):
            g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            f = re.search(r"m_Father: \{fileID: (-?\d+)\}", body)
            rec = dict(
                go=g.group(1) if g else None,
                father=f.group(1) if f else "0",
                amin=vec(r"m_AnchorMin: \{x: ([-\d.e]+), y: ([-\d.e]+)", body),
                amax=vec(r"m_AnchorMax: \{x: ([-\d.e]+), y: ([-\d.e]+)", body),
                sd=vec(r"m_SizeDelta: \{x: ([-\d.e]+), y: ([-\d.e]+)", body),
            )
            tr[fid] = rec
            if rec["go"]:
                go_tr[rec["go"]] = fid
        elif cid == "114" and "m_FontData:" in body:
            g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", body, re.S)
            t = (tm.group(1) if tm else "").strip()
            if len(t) >= 2 and t[0] == '"' and t[-1] == '"':
                t = t[1:-1]
            t = t.replace("\\n", "\n")
            texts.append((go_tr.get(g.group(1)) if g else None, g.group(1) if g else None, dict(
                fs=num(r"m_FontSize: ([-\d.]+)", body, 14),
                best=int(num(r"m_BestFit: (\d)", body, 0)),
                mns=num(r"m_MinSize: ([-\d.]+)", body, 1),
                mxs=num(r"m_MaxSize: ([-\d.]+)", body, 40),
                align=int(num(r"m_Alignment: (\d)", body, 0)),
                hov=int(num(r"m_HorizontalOverflow: (\d)", body, 0)),
                vov=int(num(r"m_VerticalOverflow: (\d)", body, 0)),
                ls=num(r"m_LineSpacing: ([-\d.]+)", body, 1),
                txt=t,
            )))
        elif cid == "114" and "m_FontData:" not in body and "m_ReferenceResolution" in body:
            canvas_ref = vec(r"m_ReferenceResolution: \{x: ([-\d.]+), y: ([-\d.]+)", body, canvas_ref)
    return go_name, go_tr, tr, texts, canvas_ref


def size_of(trid, tr, cache, depth=0):
    if trid in cache:
        return cache[trid]
    if trid not in tr or depth > 40:
        return (0.0, 0.0)
    r = tr[trid]
    pw, ph = size_of(r["father"], tr, cache, depth + 1)
    if r["father"] in ("0", None):
        pw, ph = canvas_ref_holder[0], canvas_ref_holder[1]
    dx, dy = r["amax"][0] - r["amin"][0], r["amax"][1] - r["amin"][1]
    w = dx * pw + r["sd"][0] if dx > 0.0001 else r["sd"][0]
    h = dy * ph + r["sd"][1] if dy > 0.0001 else r["sd"][1]
    cache[trid] = (w, h)
    return (w, h)


def char_w(ch, fs):
    o = ord(ch)
    if o < 128:
        if ch in " ":
            return fs * 0.28
        if ch in "il.,:;'|!":
            return fs * 0.28
        if ch.isupper() or ch.isdigit():
            return fs * 0.62
        return fs * 0.52
    return fs * 1.0


def lines_needed(text, fs, width):
    lines = 0
    for seg in text.split("\n"):
        if width <= 0:
            lines += 1
            continue
        w = sum(char_w(c, fs) for c in seg)
        lines += max(1, math.ceil(w / width))
    return lines


canvas_ref_holder = [1920.0, 1080.0]
ROWS = []
files = sorted(glob.glob(os.path.join(ROOT, "**", "*.unity"), recursive=True) +
               glob.glob(os.path.join(ROOT, "**", "*.prefab"), recursive=True))
for f in files:
    try:
        go_name, go_tr, tr, texts, cref = parse(f)
    except Exception as e:
        print("解析失败", f, e)
        continue
    canvas_ref_holder[0], canvas_ref_holder[1] = cref
    cache = {}
    tr2go = {v: k for k, v in go_tr.items()}
    for trid, go, t in texts:
        if not t["txt"].strip():
            continue
        w, h = size_of(trid, tr, cache) if trid else (0, 0)
        fs = t["mxs"] if t["best"] else t["fs"]
        if t["best"]:
            # BestFit 会自动缩到 MinSize，最小字号是否放得下才算溢出
            fs = t["mxs"]
        nl = lines_needed(t["txt"], fs, w if t["hov"] == 0 else 1e9)
        need = nl * fs * LH * t["ls"]
        need_best = lines_needed(t["txt"], t["mns"], w if t["hov"] == 0 else 1e9) * t["mns"] * LH * t["ls"]
        old_need = nl * fs * LH_OLD * t["ls"]
        over = (need_best > h + 1.0) if t["best"] else (need > h + 1.0)
        over = over and t["vov"] == 0  # 已设为 Overflow 的不再截断
        ROWS.append(dict(
            f=os.path.relpath(f, ROOT), go=go_name.get(go, "?"), w=w, h=h, fs=fs,
            nl=nl, need=need, old=old_need, over=over, vov=t["vov"], best=t["best"],
            txt=t["txt"].replace("\n", "⏎")[:26],
            was_ok=old_need <= h + 1.0,
        ))

over = [r for r in ROWS if r["over"] and r["was_ok"]]
print(f"文本总数={len(ROWS)}  换字体后新溢出={len(over)}\n")
print(f"{'文件':<34}{'对象':<22}{'字号':>5}{'框':>12}{'需高':>7}{'原高':>7}  文本")
print("-" * 118)
for r in sorted(over, key=lambda x: (x["f"], x["go"])):
    print(f"{r['f']:<34}{r['go']:<22}{r['fs']:>5.0f}{r['w']:>6.0f}x{r['h']:<5.0f}{r['need']:>7.1f}{r['old']:>7.1f}  {r['txt']}")
print("\n注：这些项在原字体下放得下（was_ok），换 Droid 后才溢出。")
