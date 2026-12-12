# -*- coding: utf-8 -*-
# Out-of-schema example fixes: H4 true bidirectional BFS, J10 collision-safe hash, J2 complexity label.
import io, json, ast, sys, random, itertools
from collections import deque
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study\content\atlas"

H4_CODE = '''from collections import deque

def ladderLength(beginWord, endWord, wordList):
    wordSet = set(wordList)
    if endWord not in wordSet:
        return 0
    distF = {beginWord: 1}          # word -> path-node count from begin
    distB = {endWord: 1}            # word -> path-node count from end
    frontF, frontB = [beginWord], [endWord]
    dF = dB = 1                     # completed level depths
    best = None
    while frontF and frontB:
        if len(frontF) <= len(frontB):
            front, dist, other, side = frontF, distF, distB, "F"
        else:
            front, dist, other, side = frontB, distB, distF, "B"
        new = []
        for word in front:          # expand ONE whole level of the smaller side
            d = dist[word] + 1
            for i in range(len(word)):
                for ch in "abcdefghijklmnopqrstuvwxyz":
                    nxt = word[:i] + ch + word[i + 1:]
                    if nxt not in wordSet or nxt in dist:
                        continue
                    dist[nxt] = d
                    new.append(nxt)
                    if nxt in other:            # meeting at this level boundary
                        meet = d + other[nxt] - 1
                        best = meet if best is None else min(best, meet)
        if side == "F":
            frontF, dF = new, dF + 1
        else:
            frontB, dB = new, dB + 1
        # any future meeting sums to >= dF + dB + 1, so best is final once beaten
        if best is not None and dF + dB + 1 > best:
            return best
    return best if best is not None else 0
'''

J10_OLD = '''        seen = {h: 0}
        pow_base = pow(base, L - 1, mod)
        for i in range(1, n - L + 1):
            h = (h - (ord(s[i - 1]) - 97) * pow_base) % mod
            h = (h * base + (ord(s[i + L - 1]) - 97)) % mod
            if h in seen:
                j = seen[h]
                if s[j:j + L] == s[i:i + L]:
                    return s[i:i + L]
            else:
                seen[h] = i
        return ""'''
J10_NEW = '''        seen = {h: [0]}         # hash -> EVERY start index (collisions kept)
        pow_base = pow(base, L - 1, mod)
        for i in range(1, n - L + 1):
            h = (h - (ord(s[i - 1]) - 97) * pow_base) % mod
            h = (h * base + (ord(s[i + L - 1]) - 97)) % mod
            if h in seen:
                for j in seen[h]:
                    if s[j:j + L] == s[i:i + L]:
                        return s[i:i + L]
                seen[h].append(i)   # keep i even when verification failed
            else:
                seen[h] = [i]
        return ""'''

def load(p): return json.load(io.open(p, encoding="utf-8"))
def save(p, d): io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1))

# --- H4 ---
h = load(R + r"\H.json")
p = next(x for x in h["patterns"] if x["id"] == "H4")
ast.parse(H4_CODE)
p["examples"][0]["code"] = H4_CODE
save(R + r"\H.json", h)
print("H4 example replaced with true bidirectional BFS")

# --- J10 + J2 ---
j = load(R + r"\J.json")
p = next(x for x in j["patterns"] if x["id"] == "J10")
assert J10_OLD in p["examples"][1]["code"], "J10 anchor missing"
p["examples"][1]["code"] = p["examples"][1]["code"].replace(J10_OLD, J10_NEW)
ast.parse(p["examples"][1]["code"])
p2 = next(x for x in j["patterns"] if x["id"] == "J2")
p2["examples"][1]["complexity"] = "Exponential backtracking; worst case exceeds k*2^n on duplicate-heavy false instances (that bound belongs to bitmask DP); O(n) space"
save(R + r"\J.json", j)
print("J10 collision-safe + J2 complexity label fixed")

# --- verify H4 against plain BFS on random instances ---
ns = {}
exec(H4_CODE, ns)
bi = ns["ladderLength"]
def plain(b, e, wl):
    ws = set(wl)
    if e not in ws: return 0
    q = deque([(b, 1)]); seen = {b}
    while q:
        w, s = q.popleft()
        if w == e: return s
        for i in range(len(w)):
            for ch in "abcdefghijklmnopqrstuvwxyz":
                nx = w[:i] + ch + w[i+1:]
                if nx in ws and nx not in seen:
                    seen.add(nx); q.append((nx, s + 1))
    return 0
random.seed(7)
alpha = "abc"
fails = 0
for t in range(300):
    L = random.randint(2, 4)
    words = ["".join(random.choice(alpha) for _ in range(L)) for _ in range(random.randint(3, 14))]
    b, e = random.choice(words), random.choice(words)
    wl = [w for w in words if w != b]
    r1, r2 = bi(b, e, wl), plain(b, e, wl)
    if r1 != r2:
        fails += 1; print("H4 MISMATCH", b, e, wl, r1, r2)
print("H4 randomized check: 300 cases, mismatches:", fails)

# --- verify J10 against brute force ---
nj = {}
exec(next(x for x in load(R + r"\J.json")["patterns"] if x["id"] == "J10")["examples"][1]["code"], nj)
lds = nj["longest_dup_substring"]
def brute(s):
    best = ""
    for L in range(len(s) - 1, 0, -1):
        seen = set()
        for i in range(len(s) - L + 1):
            sub = s[i:i+L]
            if sub in seen: return sub
            seen.add(sub)
    return best
fails = 0
for t in range(200):
    s = "".join(random.choice("ab") for _ in range(random.randint(2, 14)))
    r1, r2 = lds(s), brute(s)
    if len(r1) != len(r2):
        fails += 1; print("J10 MISMATCH", s, r1, r2)
print("J10 randomized check: 200 cases, mismatches:", fails)
