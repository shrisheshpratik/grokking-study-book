import os, glob
from pypdf import PdfReader

DL = r"C:\Users\user\Downloads"
OUT = r"C:\Shri\Temp\grokking-study\books\extracted"
os.makedirs(OUT, exist_ok=True)
WANT = ["CLRS", "Cracking the Coding", "Elements of Programming", "Algorithm Design Manual", "Grokking Algorithms", "Competitive Programming 4"]
files = []
for f in glob.glob(os.path.join(DL, "*.pdf")):
    if any(w.lower() in os.path.basename(f).lower() for w in WANT):
        files.append(f)
for path in sorted(files):
    name = os.path.basename(path).rsplit(".", 1)[0][:40].replace(" ", "_")
    out = os.path.join(OUT, name + ".txt")
    if os.path.exists(out):
        print("skip", name); continue
    try:
        r = PdfReader(path)
        txt = "\n".join((p.extract_text() or "") for p in r.pages)
        open(out, "w", encoding="utf-8").write(txt)
        print("done", name, "pages:", len(r.pages), "chars:", len(txt))
    except Exception as e:
        print("FAIL", name, e)
print("ALL DONE")
