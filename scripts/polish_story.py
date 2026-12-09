import io, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
hp = r"C:\Shri\Temp\grokking-study\content\atlas\H.json"
h = json.load(io.open(hp, encoding="utf-8"))
p = next(x for x in h["patterns"] if x["id"] == "H9")
p["palace"] = ("Pip always walks into the cheapest city Pip knows next, writing its toll on the map in pencil. "
               "Once a city is circled, Pip never changes its toll again. If a cheaper road shows up later, Pip crosses out the old number and writes the better one. "
               "A warning sign reads: tolls must never be negative, or this stops working. Pip heads to the next district with the parcel glowing brighter.")
io.open(hp, "w", encoding="utf-8", newline="\n").write(json.dumps(h, indent=2, ensure_ascii=False))
bp = r"C:\Shri\Temp\grokking-study\content\atlas\B.json"
b = json.load(io.open(bp, encoding="utf-8"))
b3 = next(x for x in b["patterns"] if x["id"] == "B3")
b3["palace"] = b3["palace"].replace("for her lantern, runs the job to see if it fits, and if it fits she tries smaller, if it fails she tries bigger",
                                   "for the lantern, runs the job to see if it fits, and if it fits Pip tries smaller; if it fails, Pip tries bigger")
io.open(bp, "w", encoding="utf-8", newline="\n").write(json.dumps(b, indent=2, ensure_ascii=False))
print("polished H9 + B3")
