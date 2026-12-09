import io, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
guide = json.load(io.open(R + r"\content\ds-guide.json", encoding="utf-8"))
fpath = R + r"\content\foundations.json"
founds = json.load(io.open(fpath, encoding="utf-8"))
ids = [f["id"] for f in founds]
print("foundations before:", ids)
if "ds-selector" not in ids:
    idx = ids.index("python-toolkit") + 1
    founds.insert(idx, guide)
    io.open(fpath, "w", encoding="utf-8", newline="\n").write(json.dumps(founds, ensure_ascii=False, indent=1))
    print("inserted ds-selector at", idx)
ppath = R + r"\content\plan.json"
plan = json.load(io.open(ppath, encoding="utf-8"))
items = plan["phases"][0]["items"]
if not any(i.get("r") == "/foundations/ds-selector" for i in items):
    pos = next(i for i, x in enumerate(items) if x.get("r") == "/foundations/python-toolkit") + 1
    items.insert(pos, {"t": "Choosing a Data Structure", "r": "/foundations/ds-selector"})
    io.open(ppath, "w", encoding="utf-8", newline="\n").write(json.dumps(plan, ensure_ascii=False, indent=1))
    print("plan link added")
print("foundations after:", [f["id"] for f in json.load(io.open(fpath, encoding="utf-8"))])
