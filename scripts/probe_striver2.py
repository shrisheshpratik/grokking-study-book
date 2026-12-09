import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
h = io.open(r"C:\Shri\Temp\grokking-study\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
low = h.lower()
for probe in ["aggressive", "geeks", "gfg", "codeforces", "codechef", "ninja and", "takeuforward.org/problems", "\"title\""]:
    idxs = [m.start() for m in re.finditer(re.escape(probe), low)]
    print(probe, "count:", len(idxs))
    if idxs:
        i = idxs[0]
        print("  ctx:", h[max(0, i-120):i+180].replace("\n", " ")[:300])
