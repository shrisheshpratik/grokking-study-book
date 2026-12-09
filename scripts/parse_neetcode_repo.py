import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
lines = io.open(r"C:\Shri\Temp\grokking-study\raw\lists\neetcode-tree.txt", encoding="utf-8", errors="replace").read().splitlines()
nums = set()
for ln in lines:
    m = re.search(r"(?:^|/)(\d{1,4})_[a-z0-9_]+", ln.strip())
    if m and ("/" in ln or "_" in ln):
        # folder segment like 198_house_robber
        seg = ln.strip().split("/")[0] if "/" in ln.strip() else ln.strip()
        m2 = re.search(r"(?:^|/)(\d{1,4})_", ln.strip())
        if m2: nums.add(m2.group(1))
print("neetcode150 numbers from repo folders:", len(nums))
print(sorted(nums, key=lambda x: int(x))[:20])
io.open(r"C:\Shri\Temp\grokking-study\raw\lists\neetcode150-numbers.json", "w", encoding="utf-8").write(repr(sorted(nums, key=lambda x: int(x))))
