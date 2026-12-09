import glob, io, re
import ftfy

ROOT = r"C:\Shri\Temp\grokking-study"
targets = [
    ROOT + r"\scripts\engine\app.js",
    ROOT + r"\scripts\engine\style.css",
    ROOT + r"\scripts\engine\template.html",
    ROOT + r"\scripts\build.mjs",
]
targets += glob.glob(ROOT + r"\content\**\*.json", recursive=True)

BAD = re.compile(r"Ã|â€|âœ|â˜|Â")
total_fixed = 0
for path in targets:
    try:
        text = io.open(path, encoding="utf-8").read()
    except Exception as e:
        print("SKIP", path, e); continue
    lines = text.split("\n")
    changed = 0
    for i, ln in enumerate(lines):
        if BAD.search(ln):
            fixed = ftfy.fix_text(ln)
            if fixed != ln:
                lines[i] = fixed; changed += 1
    if changed:
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))
        print(path.split("grokking-study\\")[-1], "lines fixed:", changed)
        total_fixed += changed
print("total lines fixed:", total_fixed)
