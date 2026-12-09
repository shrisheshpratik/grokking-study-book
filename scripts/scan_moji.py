import glob, io, re
ROOT = r"C:\Shri\Temp\grokking-study"
pats = ["Ã", "â€", "âœ", "â˜", "Â©", "Â·"]
targets = [ROOT + r"\site\index.html", ROOT + r"\docs\index.html", ROOT + r"\scripts\engine\app.js"]
targets += glob.glob(ROOT + r"\content\**\*.json", recursive=True)
for path in targets:
    try:
        t = io.open(path, encoding="utf-8").read()
    except Exception as e:
        print("ERR", path, e); continue
    hits = {p: t.count(p) for p in pats if p in t}
    if hits:
        print(path.split("grokking-study\\")[-1], hits)
print("scan done")
