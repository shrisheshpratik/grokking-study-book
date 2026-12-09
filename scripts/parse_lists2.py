import io, re, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def read_any(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        try: return raw.decode(enc)
        except Exception: continue
    return raw.decode("utf-8", "replace")

# NeetCode150 numbers from th-blitz folder names
t = read_any(r"C:\Shri\Temp\grokking-study\raw\lists\neetcode-tree.txt")
nums = sorted({m.group(1) for m in re.finditer(r"(?:^|/)(\d{1,4})_[a-z0-9_]+", t)}, key=lambda x: int(x))
print("neetcode150 repo numbers:", len(nums))
io.open(r"C:\Shri\Temp\grokking-study\raw\lists\neetcode150-numbers.json", "w", encoding="utf-8").write(json.dumps(nums))

# Grind169 titles from VarshaDas java class names
g = read_any(r"C:\Shri\Temp\grokking-study\raw\lists\grind169-tree.txt")
names = []
for ln in g.splitlines():
    ln = ln.strip()
    if ln.endswith(".java"):
        base = ln.rsplit("/", 1)[-1][:-5]
        words = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", base)
        title = " ".join(words)
        names.append(title)
names = sorted(set(names))
print("grind169 java titles:", len(names))
print(names[:15])
io.open(r"C:\Shri\Temp\grokking-study\raw\lists\grind169-titles.json", "w", encoding="utf-8").write(json.dumps(names, ensure_ascii=False, indent=1))
