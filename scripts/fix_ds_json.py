import io, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"C:\Shri\Temp\grokking-study\content\ds-guide.json"
t = io.open(p, encoding="utf-8").read()
old = '"\n      },\n      "code":'
n = t.count(old)
t = t.replace(old, '",\n      "code":')
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("fixed occurrences:", n)
try:
    d = json.load(io.open(p, encoding="utf-8"))
    print("JSON valid, sections:", len(d["sections"]))
except json.JSONDecodeError as e:
    print("STILL INVALID:", e)
    lines = t.split("\n")
    print("line:", e.lineno, "col:", e.colno)
    if e.lineno <= len(lines):
        print(repr(lines[e.lineno - 1][:200]))
