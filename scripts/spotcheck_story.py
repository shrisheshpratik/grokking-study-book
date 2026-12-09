import io, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study\content\atlas"
def get(f, pid):
    d = json.load(io.open(R + "\\" + f + ".json", encoding="utf-8"))
    return next(p for p in d["patterns"] if p["id"] == pid)
for f, pid in [("A", "A1"), ("B", "B3"), ("E", "E1"), ("H", "H9"), ("J", "J10")]:
    p = get(f, pid)
    print(f"=== {pid} {p['name']}")
    print("CUE:", p.get("cue"))
    print("PALACE:", (p.get("palace") or "")[:340])
    print()
# cue stats across all
import glob
lens = []
for path in glob.glob(R + r"\*.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["patterns"]:
        lens.append((p["id"], len((p.get("cue") or "").split())))
lens.sort(key=lambda x: -x[1])
print("longest cues:", lens[:5])
print("cues >18 words:", sum(1 for _, n in lens if n > 18), "/", len(lens))
