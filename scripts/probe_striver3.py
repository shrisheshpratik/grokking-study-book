import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
h = io.open(r"C:\Shri\Temp\grokking-study\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
i = h.find("aggressive-cows")
print(h[i-200:i+900].replace("\n", " "))
items = re.findall(r'\["([a-z0-9-]+)","item","practice","([^"]+)"', h)
print("\nitems parsed:", len(items))
print(items[:10])
