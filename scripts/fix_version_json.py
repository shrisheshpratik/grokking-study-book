import json
p = r"C:\Shri\Temp\grokking-study\docs\version.json"
d = json.load(open(p, encoding="utf-8-sig"))
open(p, "w", encoding="utf-8").write(json.dumps(d, indent=2))
print("rewritten no BOM:", d["versionName"], d["versionCode"])
