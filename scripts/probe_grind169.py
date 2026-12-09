import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
h = io.open(r"C:\Shri\Temp\grokking-study\raw\lists\grind169.html", encoding="utf-8").read()
for probe in ["two-sum", "problems/", "slug", "grind169", "Two Sum"]:
    i = h.find(probe)
    print(probe, "->", h[max(0, i-70):i+110].replace("\n", " ") if i >= 0 else "NOT FOUND")
print("leetCode occurrences:", h.lower().count("leetcode"))
print("total chars:", len(h))
