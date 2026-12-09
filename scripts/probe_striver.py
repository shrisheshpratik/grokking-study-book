import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
h = io.open(r"C:\Shri\Temp\grokking-study\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
for probe in ["geeksforgeeks", "codeforces", "practice.geeksforgeeks", "problem"]:
    idxs = [m.start() for m in re.finditer(probe, h)]
    print(probe, "count:", len(idxs))
    if idxs:
        i = idxs[0]
        print("  ctx:", h[max(0, i-140):i+160].replace("\n", " ")[:300])
