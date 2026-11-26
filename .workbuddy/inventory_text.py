import re, sys, os, glob

ROOT = r"D:/unitystudy/project/Unity2022_PipeConnect/Unity2022_PipeConnect/Assets"

def docs(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    parts = re.split(r"^--- ", txt, flags=re.M)
    return parts

def go_map(txt):
    # go fileID -> name
    m = {}
    for mm in re.finditer(r"^--- !u!1 &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", txt, flags=re.M):
        nm = re.search(r"m_Name: (.*)", mm.group(2))
        m[mm.group(1)] = nm.group(1).strip().strip('"') if nm else "?"
    return m

def report(path):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    goname = go_map(txt)
    print("\n#### " + os.path.relpath(path, ROOT))
    for mm in re.finditer(r"^--- !u!114 &(-?\d+)(?: stripped)?\n((?:(?!^--- ).*\n)*)", txt, flags=re.M):
        body = mm.group(2)
        if "m_FontData:" not in body:
            continue
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)", body)
        name = goname.get(g.group(1), "?") if g else "?"
        tm = re.search(r"\n  m_Text:(.*?)(?=\n  [a-zA-Z_]+:|\Z)", body, flags=re.S)
        raw = tm.group(1) if tm else "<none>"
        raw = raw.strip("\n")
        print(f"[{name}] >>>{raw}<<<")

for p in sys.argv[1:]:
    for f in glob.glob(p):
        report(f)
