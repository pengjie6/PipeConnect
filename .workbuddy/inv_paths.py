import re, sys, os, glob

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"

def parse(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    docs = []
    for mm in re.finditer(r"^--- !u!(\d+) &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", txt, flags=re.M):
        docs.append((mm.group(1), mm.group(2), mm.group(3)))
    return txt, docs

def paths_of(path):
    txt, docs = parse(path)
    goname, gofather = {}, {}
    tr_go, tr_father = {}, {}
    for cid, fid, body in docs:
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
        chain = []
        t = go2tr.get(go)
        while t and t != "0":
            g = tr_go.get(t)
            if g is None: break
            chain.append(goname.get(g, "?"))
            t = tr_father.get(t)
        return "/".join(reversed(chain))
    out = []
    for cid, fid, body in docs:
        if cid != "114" or "m_FontData:" not in body:
            continue
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)", body)
        go = g.group(1) if g else None
        tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", body, flags=re.S)
        raw = tm.group(1).strip("\n").strip() if tm else "<none>"
        out.append((full(go), fid, raw, len(body)))
    return out

for p in sys.argv[1:]:
    for f in glob.glob(p):
        print("\n#### " + os.path.relpath(f, ROOT))
        for path, fid, raw, _ in paths_of(f):
            oneline = raw.replace("\n", "\\n")
            print(f"  {path}  ::  {oneline[:90]}")
