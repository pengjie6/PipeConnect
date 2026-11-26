import re, sys, os, json, glob

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
ASSETS = os.path.join(ROOT, "Assets")

# build guid -> script name map from all .cs.meta (Assets/Scripts)
guid2name = {}
for meta in glob.glob(os.path.join(ASSETS, "**", "*.cs.meta"), recursive=True):
    try:
        txt = open(meta, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    m = re.search(r"guid:\s*([0-9a-f]+)", txt)
    if m:
        guid2name[m.group(1)] = os.path.basename(meta)[:-8]  # strip .cs.meta

UGUI = {
 "4e29b1a8efbd4b44bb3f3716e73f07ff": "UI.Button",
 "fe87c0e1cc204ed48ad3b37840f39efc": "UI.Image",
 "5f7201a12d95ffc409449d95f23cf332": "UI.Text",
 "76c392e42b5098c458856cdf6ecaaaa1": "UI.EventSystem",
 "4f231c4fb786f3946a6b90b886c48677": "UI.StandaloneInputModule",
 "0cd44c1031e13a943bb63640046fad76": "UI.CanvasScaler",
 "dc42784cf147c0c48a680349fa168899": "UI.GraphicRaycaster",
 "1aa08ab6e0800fa44ae55d278d1423e3": "UI.ScrollRect",
 "9085046f02f69544eb97fd06b6048fe2": "UI.Toggle",
 "67db9e8f0e2ae9c40bc1e2b64352a6b4": "UI.Slider",
 "30649d3a9faa99c48a7b1166b86bf2a0": "UI.HorizontalLayoutGroup",
 "59f8146938fff824cb5fd77236b75775": "UI.VerticalLayoutGroup",
 "8a8695521f0d02e499659fee002a26c2": "UI.GridLayoutGroup",
 "31a19414c41e5ae4aae2af33fee712f6": "UI.Mask",
 "3312d7739989d2b4e91e6319e9a96d76": "UI.RectMask2D",
 "3245ec927659c4140ac4f8d17403cc18": "UI.ContentSizeFitter",
 "86710e43de46f6f4bac7c8e50813a599": "UI.AspectRatioFitter",
}
guid2name.update(UGUI)

def parse(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    docs = re.split(r"^--- ", txt, flags=re.M)[1:]
    objs = {}
    classes = {}
    for d in docs:
        lines = d.split("\n")
        head = lines[0]
        m = re.match(r"!u!(\d+) &(\d+)", head)
        if not m:
            continue
        cid, fid = m.group(1), m.group(2)
        classes[fid] = cid
        body = {}
        for ln in lines[1:]:
            mm = re.match(r"^  (\w+):\s*(.*)$", ln)
            if mm:
                body[mm.group(1)] = mm.group(2)
        objs[fid] = (cid, body, d)
    return objs, classes

GO_CID = "1"
TRANSFORM_CIDS = {"4", "224"}   # Transform, RectTransform
MONO_CID = "114"

NATIVE = {"20": "Camera", "81": "AudioListener", "82": "AudioSource", "95": "Animator",
          "212": "SpriteRenderer", "222": "CanvasRenderer", "223": "Canvas", "225": "CanvasGroup",
          "33": "MeshRenderer", "114": "MonoBehaviour", "1001": "PrefabInstance",
          "64": "MeshCollider", "61": "BoxCollider2D", "50": "Rigidbody2D", "58": "CircleCollider2D",
          "196": "Sprite", "21": "Material", "23": "MeshRenderer", "137": "SkinnedMeshRenderer"}

def get_go_name(objs, fid):
    if fid not in objs: return None
    return objs[fid][1].get("m_Name", "?").strip('"') if objs[fid][1].get("m_Name") else "<?>"

def fileid(ref):
    m = re.search(r"fileID:\s*(-?\d+)", ref or "")
    return m.group(1) if m else None

def build(path):
    objs, classes = parse(path)
    # gameobjects
    gos = {}
    for fid, (cid, body, raw) in objs.items():
        if cid == GO_CID:
            gos[fid] = {"id": fid, "name": body.get("m_Name", "?").strip('"'),
                        "components": re.findall(r"component:\s*\{fileID:\s*(\d+)\}", body.get("m_Component", "") ) or [],
                        "raw": raw}
            # m_Component is a list; need raw scan
    # component list requires raw scan for "- component: {fileID: x}"
    for fid, g in gos.items():
        g["components"] = re.findall(r"- component:\s*\{fileID:\s*(\d+)\}", g["raw"])
        g["active"] = g["raw"].split("m_IsActive:")[1].split("\n")[0].strip() if "m_IsActive:" in g["raw"] else "1"
    # transforms: go id + father
    tr = {}
    for fid, (cid, body, raw) in objs.items():
        if cid in TRANSFORM_CIDS:
            goid = fileid(body.get("m_GameObject"))
            father = fileid(body.get("m_Father"))
            children = re.findall(r"- \{fileID:\s*(\d+)\}", raw.split("m_Children:")[1].split("m_Father")[0]) if "m_Children:" in raw else []
            tr[fid] = {"go": goid, "father": father, "children": children}
    go2tr = {t["go"]: fid for fid, t in tr.items()}
    # component -> owner go
    comp2go = {}
    for fid, g in gos.items():
        for c in g["components"]:
            comp2go[c] = fid
    root_ids = [fid for fid, t in tr.items() if t["father"] == "0"]

    def label(fid, depth):
        g = gos.get(fid)
        if not g: return
        comps = []
        for c in g["components"]:
            if c not in objs: continue
            cid, body, raw = objs[c]
            if cid == MONO_CID:
                guid = re.search(r"m_Script:\s*\{fileID:\s*\d+,\s*guid:\s*([0-9a-f]+)", body.get("m_Script", "") + raw)
                nm = guid2name.get(guid.group(1), "Missing?") if guid else "?"
                src = re.search(r"m_SourcePrefab:\s*\{fileID:\s*\d+,\s*guid:\s*([0-9a-f]+)", body.get("m_SourcePrefab","") + raw)
                extra = ""
                # capture some serialized fields
                fields = []
                for key in ("_worldSize", "_mode", "_levelTileUIPrefab", "_gridIF", "_categoryDropDown", "_titleTxt"):
                    mm = re.search(r"^\s+" + key + r":\s*(.*)$", raw, flags=re.M)
                    if mm: fields.append(key + "=" + mm.group(1).strip())
                comps.append(nm + ("(" + ",".join(fields) + ")" if fields else ""))
            elif cid in NATIVE and cid != "114":
                comps.append(NATIVE[cid])
        print("  " * depth + "- " + g["name"] + ("  [inactive]" if g["active"] == "0" else "") + ("  {" + ", ".join(comps) + "}" if comps else ""))
        for c in tr.get(go2tr.get(fid), {}).get("children", []):
            childgo = tr[c]["go"]
            label(childgo, depth + 1)

    print("=" * 70)
    print(os.path.basename(path))
    print("=" * 70)
    for r in root_ids:
        label(tr[r]["go"], 0)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        build(p)
