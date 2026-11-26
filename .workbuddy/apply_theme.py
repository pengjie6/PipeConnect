# -*- coding: utf-8 -*-
"""悠然主题：深色 UI -> 浅色宣纸系，文字/图标改墨绿保证可读"""
import re, os

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"
DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)( stripped)?\n((?:(?!^--- ).*\n)*)", re.M)

INK = "0.238, 0.318, 0.267, 1"
CREAM = "0.965, 0.955, 0.918"
JADE = "0.443, 0.667, 0.549"
CLAY = "0.824, 0.545, 0.443"
MOSS = "0.561, 0.635, 0.545"
MIST = "0.580, 0.706, 0.788"
WARM = "0.855, 0.553, 0.286"

# 顺序敏感：更具体的放前面
RULES = {
    "Scenes/MainMenu.unity": [
        ("img", "CategoriesPanel", CREAM + ", 0.94"),
        ("img", "LevelPanel", CREAM + ", 0.94"),
        ("img", "MainMenuPanel", "1, 0.996, 0.976, 0.5"),
        ("img", "Button - Play", JADE + ", 1"),
        ("img", "Button - Exit", CLAY + ", 1"),
        ("img", "Button-Back", INK),
        ("img", "Button - rate", INK), ("img", "Button - favourite", INK),
        ("img", "Button - Sound", INK), ("img", "Button - NoAds", INK),
        ("img", "Button - Restore", INK), ("img", "cebianBtn", INK), ("img", "jiliBtn", INK),
        ("txt", "关卡包", INK), ("txt", "选择关卡", INK),
        ("txt", "开始游戏", "1, 1, 1, 1"), ("txt", "退出游戏", "1, 1, 1, 1"),
    ],
    "Scenes/Main.unity": [
        ("img", "GamePlayPanel", "1, 0.996, 0.976, 0.5"),
        ("img", "BottomPanel", "1, 0.996, 0.976, 0.5"),
        ("img", "LevelCompletePanel", "1, 0.996, 0.976, 0.52"),
        ("img", "Content", "0.992, 0.984, 0.957, 1"),
        ("img", "Button (1)", CLAY + ", 1"),
        ("img", "Button", JADE + ", 1"),
        ("img", "Button - Menu", INK), ("img", "Button - Restart", INK),
        ("img", "Button - Undo", INK), ("img", "Button - Skip", INK),
        ("txt", "第 1 关", INK), ("txt", "返回主菜单", "1, 1, 1, 1"),
        ("txt", "下一关", "1, 1, 1, 1"), ("txt", "过关！", WARM + ", 1"),
        ("txt", "点击屏幕继续", INK), ("txt", "太棒了！", WARM + ", 1"),
        ("txt", "已完成！", INK),
    ],
    "Scenes/Splash.unity": [
        ("img", "Content", "0.988, 0.979, 0.949, 0.97"),
        ("img", "Button - Yes", JADE + ", 1"),
        ("img", "Button - No", MIST + ", 1"),
        ("img", "Button - Rate", MOSS + ", 1"),
        ("img", "Button - Private Policy", MOSS + ", 1"),
        ("img", "Button", CLAY + ", 1"),
        ("txt", "同意", "1, 1, 1, 1"), ("txt", "不同意", "1, 1, 1, 1"),
        ("txt", "确定", "1, 1, 1, 1"), ("txt", "取消", "1, 1, 1, 1"),
        ("txt", "去评分", "1, 1, 1, 1"), ("txt", "隐私政策", "1, 1, 1, 1"),
        ("txt", "稍后再说", "1, 1, 1, 1"),
    ],
    "Prefabs/CategoryTileUI.prefab": [
        ("img", "CategoryTileUI", "0.985, 0.975, 0.945, 0.88"),
        ("txt", "关卡组", INK), ("txt", "3/100", INK),
    ],
    "Prefabs/LevelTileUI.prefab": [
        ("img", "LevelTileUI", "0.945, 0.905, 0.815, 1"),
        ("img", "Image", "0.878, 0.855, 0.780, 1"),
        ("img", "LockMark", "0.420, 0.470, 0.430, 1"),
        ("tname", "Text", INK),
    ],
}

SR_RULES = {"Prefabs/GridTile.prefab": [("Square", "0.905, 0.925, 0.888, 0.55")]}
HIDE_TEXTS = {"Scenes/MainMenu.unity": ["连接", "水管"]}

total = 0
for rel, rules in RULES.items():
    path = os.path.join(ROOT, rel)
    txt = open(path, encoding="utf-8").read()
    docs = list(DOC.finditer(txt))
    goname = {}
    for m in docs:
        if m.group(1) == "1":
            nm = re.search(r"m_Name: (.*)", m.group(4))
            goname[m.group(2)] = nm.group(1).strip() if nm else ""

    edits, hits = [], {}
    for m in docs:
        cid, body = m.group(1), m.group(4)
        if cid != "114" or "m_Color:" not in body:
            continue
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        name = goname.get(g.group(1), "") if g else ""
        is_text = "m_FontData:" in body
        tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", body, re.S)
        text = (tm.group(1).strip().strip('"') if tm else "") if is_text else ""
        for kind, key, newc in rules:
            if kind == "img" and (is_text or name != key):
                continue
            if kind == "tname" and (not is_text or name != key):
                continue
            if kind == "txt" and (not is_text or not key or key not in text):
                continue
            old = re.search(r"  m_Color: \{[^}]*\}", body)
            if not old:
                continue
            r, g_, b, a = [x.strip() for x in newc.split(",")]
            nb = body.replace(old.group(0), f"  m_Color: {{r: {r}, g: {g_}, b: {b}, a: {a}}}", 1)
            edits.append((m.start(4), m.start(4) + len(body), nb))
            hits[f"{kind}:{key or name}"] = hits.get(f"{kind}:{key or name}", 0) + 1
            print(f"  {rel.split('/')[-1]:<22}{name or text[:10]:<20}-> {newc}")
            break

    for kind, key, _ in rules:
        if f"{kind}:{key}" not in hits:
            print(f"  !! 未命中 {rel} {kind}:{key}")

    for s, e, nb in sorted(edits, key=lambda x: -x[0]):
        txt = txt[:s] + nb + txt[e:]

    # SpriteRenderer
    for sname, newc in SR_RULES.get(rel, []):
        for m in list(DOC.finditer(txt)):
            if m.group(1) != "212":
                continue
            body = m.group(4)
            gg = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            if not gg or goname.get(gg.group(1)) != sname:
                continue
            old = re.search(r"  m_Color: \{[^}]*\}", body)
            if old:
                r, g_, b, a = [x.strip() for x in newc.split(",")]
                nb = body.replace(old.group(0), f"  m_Color: {{r: {r}, g: {g_}, b: {b}, a: {a}}}", 1)
                txt = txt[:m.start(4)] + nb + txt[m.start(4)+len(body):]
                print(f"  {rel.split('/')[-1]:<22}SR:{sname:<18}-> {newc}")
                break

    # 隐藏旧 logo 副标题
    for t in HIDE_TEXTS.get(rel, []):
        for m in list(DOC.finditer(txt)):
            if m.group(1) != "114":
                continue
            tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", m.group(4), re.S)
            if not tm or tm.group(1).strip().strip('"') != t:
                continue
            gg = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", m.group(4))
            gid = gg.group(1)
            gd = re.search(r"^--- !u!1 &%s\n((?:(?!^--- ).*\n)*)" % gid, txt, flags=re.M)
            if gd and "m_IsActive: 1" in gd.group(1):
                txt = txt[:gd.start(1)] + gd.group(1).replace("m_IsActive: 1", "m_IsActive: 0") + txt[gd.end(1):]
                print(f"  {rel.split('/')[-1]:<22}隐藏旧标题 '{t}'")

    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    total += len(edits)

print(f"\n共修改 {total} 处颜色")
