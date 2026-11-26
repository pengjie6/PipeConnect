import re, os, io

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"
DROID = "4b55cb2df6c16834786823b918fe5b7f"   # AdSDK/Font/DroidSansFallback.ttf

def parse_docs(txt):
    return list(re.finditer(r"^--- !u!(\d+) &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", txt, flags=re.M))

def paths_map(txt, docs):
    goname, tr_go, tr_father = {}, {}, {}
    for m in docs:
        cid, fid, body = m.group(1), m.group(2), m.group(3)
        if cid == "1":
            nm = re.search(r"m_Name: (.*)", body)
            goname[fid] = nm.group(1).strip() if nm else "?"
        elif cid in ("4", "224"):
            g = re.search(r"m_GameObject: \{fileID: (-?\d+)", body)
            f = re.search(r"m_Father: \{fileID: (-?\d+)", body)
            if g: tr_go[fid] = g.group(1)
            if f: tr_father[fid] = f.group(1)
    go2tr = {g: t for t, g in tr_go.items()}
    def full(go):
        chain, t = [], go2tr.get(go)
        while t and t != "0":
            g = tr_go.get(t)
            if g is None: break
            chain.append(goname.get(g, "?"))
            t = tr_father.get(t)
        return "/".join(reversed(chain))
    return full

def set_text(body, text):
    i = body.find("  m_Text:")
    head = body[:i] if i >= 0 else body
    esc = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return head + '  m_Text: "' + esc + '"\n'

def apply(file_rel, mapping):
    path = os.path.join(ROOT, file_rel)
    txt = open(path, encoding="utf-8").read()
    docs = parse_docs(txt)
    full = paths_map(txt, docs)
    used = {k: 0 for k in mapping}

    def repl(m):
        cid, fid, body = m.group(1), m.group(2), m.group(3)
        newbody = body
        if cid == "114" and "m_FontData:" in body:
            g = re.search(r"m_GameObject: \{fileID: (-?\d+)", body)
            p = full(g.group(1)) if g else ""
            tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", body, flags=re.S)
            cur = tm.group(1).strip("\n").strip().strip("'\"") if tm else ""
            for (mpath, mold, mnew) in mapping:
                cur_first = cur.strip().split("\n")[0].strip("'\"")
                old_first = mold.strip().split("\n")[0].strip("'\"")
                if mpath == p and cur_first.startswith(old_first):
                    newbody = set_text(body, mnew)
                    used[(mpath, mold, mnew)] += 1
                    break
            newbody = re.sub(r"m_Font: \{fileID: 12800000, guid: [0-9a-f]+, type: 3\}",
                             "m_Font: {fileID: 12800000, guid: %s, type: 3}" % DROID, newbody)
        elif cid == "224":
            newbody = re.sub(r"m_Font: \{fileID: 12800000, guid: [0-9a-f]+, type: 3\}",
                             "m_Font: {fileID: 12800000, guid: %s, type: 3}" % DROID, newbody)
        return "--- !u!" + cid + " &" + fid + "\n" + newbody

    out = re.sub(r"^--- !u!(\d+) &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", repl, txt, flags=re.M)
    open(path, "w", encoding="utf-8", newline="\n").write(out)
    miss = [k for k, v in used.items() if v == 0]
    print(f"[{file_rel}] 完成；未命中 {len(miss)} 条")
    for k in miss:
        print("   未命中:", k[0], "|", k[1][:40])

# ---------------- 映射表 ----------------
SPLASH = [
 ("SharedUIManager/PopUpPanel/Content/ButtonPanel/Button/Text", "No", "取消"),
 ("SharedUIManager/PopUpPanel/Content/ButtonPanel/Button/Text", "Ok", "确定"),
 ("SharedUIManager/PopUpPanel/Content/Text - Title", "Enjoying the Game?", "喜欢这款游戏吗？"),
 ("SharedUIManager/PopUpPanel/Content/Text - Message", "'Would you mind", "愿意花一点时间给我们评分吗？\n\n只需不到一分钟\n\n感谢您的支持！"),
 ("SharedUIManager/RatingPopUp/Content/Text - Title", "Enjoying the Game?", "喜欢这款游戏吗？"),
 ("SharedUIManager/RatingPopUp/Content/Text - Message", "'Would you mind", "愿意花一点时间给我们评分吗？\n\n只需不到一分钟\n\n感谢您的支持！"),
 ("SharedUIManager/RatingPopUp/Content/Buttons/Button - Later/Text", "Later", "稍后再说"),
 ("SharedUIManager/RatingPopUp/Content/Buttons/Button - Rate/Text", "Rate", "去评分"),
 ("SharedUIManager/ConsentPanel/Content/Text - Title", "GDPR CONSENT NOTICE", "隐私与数据使用声明"),
 ("SharedUIManager/ConsentPanel/Content/Text - Message", "We care about privacy", "我们重视您的隐私与数据安全。本应用通过展示广告来保持免费，因此需要您的授权。"),
 ("SharedUIManager/ConsentPanel/Content/Button - Private Policy/Text", "Private Policy", "隐私政策"),
 ("SharedUIManager/ConsentPanel/Content/Panel/Button - No/Text", "No", "不同意"),
 ("SharedUIManager/ConsentPanel/Content/Panel/Button - Yes/Text", "Yes", "同意"),
 ("SharedUIManager/ConsentPanel/Content/Text - Message (1)", "Can we continue use your data", "是否允许我们继续使用您的数据，为您展示更相关的广告？"),
]

MAINMENU = [
 ("Canvas/MainMenuPanel/Button - Exit/Text", "Exit", "退出游戏"),
 ("Canvas/CategoriesPanel/Text", "Level Packs", "关卡包"),
 ("Canvas/MainMenuPanel/Button - Play/Text", "Play", "开始游戏"),
 ("Canvas/MainMenuPanel/Image/Text (1)", "Connect", "连接"),
 ("Canvas/MainMenuPanel/Image/Text", "Pipe", "水管"),
 ("Canvas/LevelPanel/Text", "Levels", "选择关卡"),
]

MAIN = [
 ("Canvas/GamePlayPanel/Text", "Level 12", "第 1 关"),
 ("Canvas/LevelCompletePanel/Content/Text", "Level 10", "第 1 关"),
 ("Canvas/LevelCompletePanel/Content/Button (1)/Text", "Main Menu", "返回主菜单"),
 ("Canvas/LevelCompletePanel/Title", "LEVEL COMPLETED", "过关！"),
 ("Canvas/LevelCompletePanel/Content/Button/Text", "Next", "下一关"),
 ("Canvas/LevelCompletePanel/TapToContinue/Text", "Tap to contine!", "点击屏幕继续"),
 ("Canvas/LevelCompletePanel/ToastGroup/Text", "Awasome!", "太棒了！"),
 ("Canvas/LevelCompletePanel/Content/Text (1)", "Completed!", "已完成！"),
]

LEVELEDITOR = [
 ("Canvas/SetupPanel/InputField - Level/Placeholder", "Level", "关卡号"),
 ("Canvas/SetupPanel/InputField - GridSize/Placeholder", "Grid", "网格数"),
 ("Canvas/SetupPanel/Dropdown/Template/Viewport/Content/Item/Item Label", "Option A", "选项 A"),
 ("Canvas/SetupPanel/Dropdown/Label", "Option A", "选项 A"),
 ("Canvas/SetupPanel/Button - Save/Text", "Save", "保存"),
 ("Canvas/SetupPanel/Button - SetUpGrid/Text", "Set Up Grid", "生成网格"),
 ("Canvas/SetupPanel/Button - Load/Text", "Load", "读取"),
]

CATEGORY = [
 ("CategoryTileUI/Text - Name", "New Text", "关卡组"),
]

for f, mp in [("Scenes/Splash.unity", SPLASH), ("Scenes/MainMenu.unity", MAINMENU),
              ("Scenes/Main.unity", MAIN), ("Scenes/LevelEditor.unity", LEVELEDITOR),
              ("Prefabs/CategoryTileUI.prefab", CATEGORY)]:
    apply(f, mp)
