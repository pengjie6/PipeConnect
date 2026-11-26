# -*- coding: utf-8 -*-
"""把因换字体后行高变大而被截断的 Text 由 Truncate(0) 改为 Overflow(1)"""
import re, os

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"
DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)( stripped)?\n((?:(?!^--- ).*\n)*)", re.M)

# (文件, GameObject 名, 字号, 文本首几个字) 四元组唯一定位
TARGETS = [
    ("Prefabs/CategoryTileUI.prefab", "Text - Name", "67", "关卡组"),
    ("Prefabs/CategoryTileUI.prefab", "Text - Progress", "67", "3/100"),
    ("Scenes/LevelEditor.unity", "Item Label", "25", "选项 A"),
    ("Scenes/Main.unity", "Text", "82", "第 1 关"),
    ("Scenes/Main.unity", "Text", "111", "第 1 关"),
    ("Scenes/Splash.unity", "Text - Message", "25", "我们重视"),
]

by_file = {}
for f, go, fs, head in TARGETS:
    by_file.setdefault(f, []).append((go, fs, head))

for rel, wants in by_file.items():
    path = os.path.join(ROOT, rel)
    txt = open(path, encoding="utf-8").read()
    docs = list(DOC.finditer(txt))

    goname = {}
    for m in docs:
        if m.group(1) == "1":
            nm = re.search(r"m_Name: (.*)", m.group(4))
            goname[m.group(2)] = nm.group(1).strip() if nm else "?"

    patches = []  # (start, end, new_text)
    done = set()
    for m in docs:
        cid, body = m.group(1), m.group(4)
        if cid != "114" or "m_FontData:" not in body or "m_VerticalOverflow: 0" not in body:
            continue
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        name = goname.get(g.group(1), "") if g else ""
        fsm = re.search(r"m_FontSize: (\d+)", body)
        fs = fsm.group(1) if fsm else ""
        tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", body, re.S)
        cur = tm.group(1).strip() if tm else ""
        for i, (go, wfs, head) in enumerate(wants):
            if i in done:
                continue
            if name == go and fs == wfs and head in cur:
                start = m.start(4)
                patches.append((start, start + len(body),
                                body.replace("m_VerticalOverflow: 0", "m_VerticalOverflow: 1", 1)))
                done.add(i)
                print(f"  ok  {rel} :: {name} fs={fs} -> Overflow")
                break

    for i, w in enumerate(wants):
        if i not in done:
            print(f"  !! 未命中 {rel} :: {w}")

    if patches:
        patches.sort(key=lambda x: -x[0])
        for s, e, nb in patches:
            txt = txt[:s] + nb + txt[e:]
        open(path, "w", encoding="utf-8", newline="\n").write(txt)

print("\n完成")
