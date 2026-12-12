# -*- coding: utf-8 -*-
# Final theory fixes: executable two-pointers template, combination_sum reuse variant,
# accounts_merge restored, self-contained foundation snippets.
import io, json, sys, ast, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
def load(p): return json.load(io.open(p, encoding="utf-8"))
def save(p, d): io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1))
mods = {}
for f in glob.glob(R + r"\content\modules\*.json"):
    m = load(f); mods[m["num"]] = (f, m)

TP = '''def two_sum_sorted(a, target):
    """Converging pointers on a SORTED array: each step discards one end for good."""
    l, r = 0, len(a) - 1
    while l < r:
        s = a[l] + a[r]
        if s == target: return (l, r)
        if s < target: l += 1      # smallest left can never reach target
        else: r -= 1               # largest right overshoots with everyone
    return None

def inplace_filter(a, keep):
    """Read/write pointers: scout reads ahead, placer writes kept items behind."""
    w = 0
    for r in range(len(a)):
        if keep(a[r], a, w):
            a[w] = a[r]; w += 1
    return w

def sort_colors(a):
    """Dutch flag: reds left, blues right, scanner freezes after a blue swap."""
    low = mid = 0; high = len(a) - 1
    while mid <= high:
        if a[mid] == 0:
            a[low], a[mid] = a[mid], a[low]; low += 1; mid += 1
        elif a[mid] == 1:
            mid += 1
        else:
            a[mid], a[high] = a[high], a[mid]; high -= 1   # replacement unexamined
'''
f, m = mods[1]; ast.parse(TP); m["template"] = {"title": "The three pointer moves", "src": TP}; save(f, m)
print("two-pointers template wrapped into functions")

f, m = mods[12]
REUSE = '''
def combination_sum(cands, target):
    """Reuse allowed — Combination Sum I: recurse with dfs(i, ...) (same index again)."""
    cands = sorted(cands)
    res, path = [], []
    def dfs(start, rem):
        if rem == 0:
            res.append(path[:]); return
        for i in range(start, len(cands)):
            if cands[i] > rem: break          # prune (sorted)
            path.append(cands[i])
            dfs(i, rem - cands[i])            # i = reuse the same candidate
            path.pop()
    dfs(0, target)
    return res
'''
assert "def combination_sum(" not in m["template"]["src"]
m["template"]["src"] += REUSE
ast.parse(m["template"]["src"]); save(f, m)
print("combination_sum (reuse) added")

f, m = mods[23]
AM = '''
def accounts_merge(accounts):
    """Union-Find over emails; each group reports its owner name + sorted emails."""
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[rb] = ra
    owner = {}
    for acc in accounts:
        name = acc[0]
        for email in acc[1:]:
            owner[email] = name
            union(acc[1], email)
    groups = {}
    for email in owner:
        groups.setdefault(find(email), []).append(email)
    return [[owner[emails[0]]] + sorted(emails) for emails in groups.values()]
'''
assert "def accounts_merge(" not in m["template"]["src"]
m["template"]["src"] += AM
ast.parse(m["template"]["src"]); save(f, m)
print("accounts_merge restored (name lookup included)")

fnd = load(R + r"\content\foundations.json")
c = next(x for x in fnd if x["id"] == "complexity")
s = next(x for x in c["sections"] if x["h"] == "Counting loops correctly")
s["code"]["src"] = "a = [2, 1, 5, 2, 3]; target = 7\nn = len(a)\n" + s["code"]["src"]
pt = next(x for x in fnd if x["id"] == "python-toolkit")
s = next(x for x in pt["sections"] if x["h"] == "The core containers")
s["code"]["src"] = "nums = [5, 1, 4, 2, 7]\nlists = [[1, 4], [2, 5], [3, 6]]\n" + s["code"]["src"]
s = next(x for x in pt["sections"] if x["h"] == "Sorting & searching")
s["code"]["src"] = 'words = ["bb", "a", "ccc"]\npairs = [(1, 9), (2, 3)]\nintervals = [[3, 4], [1, 2]]\na = [1, 3, 3, 5]; x = 3\n' + s["code"]["src"]
for x in fnd:
    for sec in x.get("sections", []):
        if sec.get("code"): ast.parse(sec["code"]["src"])
save(R + r"\content\foundations.json", fnd)
print("foundation snippets made self-contained")
