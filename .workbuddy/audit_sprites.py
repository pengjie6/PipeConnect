# -*- coding: utf-8 -*-
"""盘点 Sprites 与材质的实际引用情况"""
import re, os, glob, json
from collections import defaultdict

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"

# guid -> 资源路径
guid2path = {}
for meta in glob.glob(os.path.join(ROOT, "**", "*.meta"), recursive=True):
    try:
        head = open(meta, encoding="utf-8", errors="ignore").read(400)
    except Exception:
        continue
    m = re.search(r"^guid: ([0-9a-f]{32})", head, flags=re.M)
    if not m:
        continue
    asset = meta[:-5]
    if not os.path.exists(asset):
        continue
    guid2path[m.group(1)] = os.path.relpath(asset, ROOT).replace("\\", "/")

# 扫描引用
refs = defaultdict(list)   # guid -> [(文件, 类型, 细节)]
FILES = (glob.glob(os.path.join(ROOT, "Scenes", "**", "*.unity"), recursive=True) +
         glob.glob(os.path.join(ROOT, "Prefabs", "**", "*.prefab"), recursive=True) +
         glob.glob(os.path.join(ROOT, "Materials", "*.mat"), recursive=True))

DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", re.M)

for f in FILES:
    rel = os.path.relpath(f, ROOT).replace("\\", "/")
    txt = open(f, encoding="utf-8", errors="ignore").read()
    docs = [(m.group(1), m.group(2), m.group(3)) for m in DOC.finditer(txt)]
    goname = {}
    for cid, fid, body in docs:
        if cid == "1":
            nm = re.search(r"m_Name: (.*)", body)
            goname[fid] = nm.group(1).strip() if nm else "?"

    for cid, fid, body in docs:
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        gname = goname.get(g.group(1), "?") if g else "?"
        # Sprite
        for m in re.finditer(r"m_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]{32}), type: (\d)\}", body):
            gid = m.group(2)
            if gid in guid2path and guid2path[gid].startswith(("Sprites/", "Resources/", "Materials/")):
                extra = ""
                if "m_Type:" in body:
                    extra = "type=" + re.search(r"m_Type: (\d)", body).group(1)
                    pa = re.search(r"m_PreserveAspect: (\d)", body)
                    col = re.search(r"m_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", body)
                    extra += f" preserve={pa.group(1) if pa else '?'}"
                    if col:
                        extra += f" tint=({col.group(1)},{col.group(2)},{col.group(3)},{col.group(4)})"
                elif "SpriteRenderer" in body:
                    col = re.search(r"m_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", body)
                    extra = "SpriteRenderer" + (f" tint=({col.group(1)},{col.group(2)},{col.group(3)},{col.group(4)})" if col else "")
                refs[guid2path[gid]].append((rel, gname, extra))
        # 材质贴图 / 其它 Object 引用
        for m in re.finditer(r"m_Texture: \{fileID: \d+, guid: ([0-9a-f]{32}), type: \d\}", body):
            gid = m.group(1)
            if gid in guid2path:
                refs[guid2path[gid]].append((rel, gname, "材质贴图"))

all_sprites = sorted(p for p in guid2path.values() if p.startswith("Sprites/"))
print(f"Sprites 目录共 {len(all_sprites)} 个\n")
print("=== 被引用的 ===")
used = 0
for p in all_sprites:
    if p in refs:
        used += 1
        locs = {}
        for rel, gn, ex in refs[p]:
            locs.setdefault(f"{rel.split('/')[-1]}::{gn}", ex)
        print(f"\n{p}   引用 {len(refs[p])} 次")
        for k, v in list(locs.items())[:6]:
            print(f"    {k}  [{v}]")
print(f"\n引用到的 sprite: {used}/{len(all_sprites)}")
print("\n=== 未被引用的 ===")
for p in all_sprites:
    if p not in refs:
        print("   ", p)
