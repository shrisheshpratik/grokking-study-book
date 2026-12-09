import io, glob, sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"C:\Shri\Temp\grokking-study"
site = io.open(ROOT + r"\site\index.html", encoding="utf-8").read()
seen = set()
for m in re.finditer(r"â", site):
    ctx = site[max(0, m.start()-45):m.start()+45].replace("\n", " ")
    if ctx not in seen:
        seen.add(ctx)
        print("SITE:", ctx)
print("--- ő contexts ---")
for m in re.finditer(r"ő", site):
    print("SITE:", site[max(0, m.start()-45):m.start()+45].replace("\n", " "))
print("--- source files containing â€ or ő ---")
for path in glob.glob(ROOT + r"\content\**\*.json", recursive=True) + [ROOT + r"\scripts\engine\app.js"]:
    t = io.open(path, encoding="utf-8").read()
    n = t.count("â€") + t.count("ő")
    if n:
        print(path.split("grokking-study\\")[-1], n)
