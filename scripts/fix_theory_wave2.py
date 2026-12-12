# -*- coding: utf-8 -*-
# Out-of-schema wave-2 fixes: ds-selector grids section code + complexity growth-ladder viz rows.
import io, json, sys, ast
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
fpath = R + r"\content\foundations.json"
founds = json.load(io.open(fpath, encoding="utf-8"))
patch = json.load(io.open(R + r"\content\theory-patches\found.json", encoding="utf-8"))

# 1) ds-selector: place corrected Grid patterns code into the grids section
ds = next(f for f in founds if f["id"] == "ds-selector")
sec = next(s for s in ds["sections"] if s["h"].startswith("Grids and matrices"))
src = patch["ds-selector"]["template"]["src"]
ast.parse(src)
sec["code"] = {"title": "Grid patterns", "src": src}
print("ds-selector grids code replaced")

# 2) complexity: correct growth-ladder rows in EVERY viz frame
CORRECT = {
    1: ["4", "10", "17", "20"],                      # O(log n): log2 of 10 / 1e3 / 1e5 / 1e6
    3: ["33", "10,000", "1.7M", "20M"],              # O(n log n)
    4: ["100", "10,000", "10^10", "10^12"],          # O(n^2)
    5: ["1,000", "10^9", "10^15", "10^18"],          # O(n^3)
}
c = next(f for f in founds if f["id"] == "complexity")
vs = next(s for s in c["sections"] if s.get("viz"))
frames = vs["viz"]["frames"]
for fi, fr in enumerate(frames):
    for ri, vals in CORRECT.items():
        row = fr["rows"][ri]
        for ci, v in enumerate(vals):
            if isinstance(row[ci], dict):
                row[ci]["v"] = v
            else:
                row[ci] = v
    # frame 2 highlights the n^2 row: ok at 10/1,000; dead at 100,000/1,000,000
    if fi == 1:
        fr["rows"][4] = [{"v": "100", "s": "ok"}, {"v": "10,000", "s": "ok"},
                         {"v": "10^10", "s": "bad"}, {"v": "10^12", "s": "bad"}]
print("growth ladder corrected in", len(frames), "frames")
io.open(fpath, "w", encoding="utf-8", newline="\n").write(json.dumps(founds, ensure_ascii=False, indent=1))
