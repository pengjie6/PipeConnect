import re, sys, os, glob

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect"
ASSETS = os.path.join(ROOT, "Assets")

guid2name = {}
for meta in glob.glob(os.path.join(ASSETS, "**", "*.cs.meta"), recursive=True):
    txt = open(meta, encoding="utf-8", errors="ignore").read()
    m = re.search(r"guid:\s*([0-9a-f]+)", txt)
    if m:
        guid2name[m.group(1)] = os.path.basename(meta)[:-8]

def fileid(ref):
    m = re.search(r"fileID:\s*(-?\d+)", ref or "")
    return m.group(1) if m else None

def go_names(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    # map every object's fileID to owning GameObject name (walk parents not needed; use component->go then go name)
    objs = {}
    for m in re.finditer(r"^--- !u!(\d+) &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", txt, flags=re.M):
        objs[m.group(2)] = (m.group(1), m.group(3))
    # go id -> name
    goname = {}
    for fid, (cid, body) in objs.items():
        if cid == "1":
            nm = re.search(r"m_Name:\s*(.*)", body)
            goname[fid] = nm.group(1).strip().strip('"') if nm else "?"
    comp2go = {}
    for fid, (cid, body) in objs.items():
        g = re.search(r"m_GameObject:\s*\{fileID:\s*(-?\d+)", body)
        if g:
            comp2go[fid] = g.group(1)
    # find MonoBehaviours with m_OnClick
    print("\n=== " + os.path.basename(path) + " ===")
    for fid, (cid, body) in objs.items():
        if "m_OnClick:" not in body:
            continue
        owner = comp2go.get(fid)
        oname = goname.get(owner, owner)
        script = re.search(r"m_Script:\s*\{fileID:\s*11500000,\s*guid:\s*([0-9a-f]+)", body)
        sc = guid2name.get(script.group(1), "?") if script else "?"
        calls = re.findall(r"m_Target:\s*\{fileID:\s*(-?\d+)\}\s*\n\s*m_MethodName:\s*(\S*)", body)
        print(f"[{oname}] ({sc})")
        for tgt, meth in calls:
            tn = goname.get(comp2go.get(tgt, ""), "") or goname.get(tgt, "")
            print(f"    -> {meth.strip()}  on {tn or '(missing)'}")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        go_names(p)
