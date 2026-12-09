import io, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"C:\Shri\Temp\grokking-study\content\ds-guide.json"
lines = io.open(p, encoding="utf-8").read().split("\n")
# line 59 (index 58) should be stray '    }' before '  ]'
assert lines[58].strip() == "}" and lines[59].strip() == "]", (lines[58], lines[59])
del lines[58]
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
d = json.load(io.open(p, encoding="utf-8"))
print("JSON valid, sections:", len(d["sections"]), "| titles:", [s["h"] for s in d["sections"]])
