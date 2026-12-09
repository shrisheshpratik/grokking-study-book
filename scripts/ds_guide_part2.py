# -*- coding: utf-8 -*-
# DS Selector guide — part 2 (sections 11-21). Imported by write_ds_guide.py.
SECTIONS_B = [
{
"h": "Trie — the prefix tree",
"md": """**Plain words:** a Trie stores words one letter per edge, sharing every common prefix. Each node is a dict of next letters plus an `end` flag marking "a word finishes here". Lookup walks the word's letters: O(length), independent of how many words are stored.

**Mental picture:** the dictionary vault from the palace — tunnels fork one letter at a time. "car", "card" and "cat" share the c→a tunnel, then fork. A hash set can tell you "card exists"; only a Trie can answer "list everything starting with ca" without scanning.

**Reach for it when:** prefix queries, autocomplete, word-search boards (prune dead prefixes instantly), replace-words-by-root, XOR-maximum tries (bit tries).

**Avoid when:** you only need exact membership (a set is simpler and faster in practice) or the alphabet is huge and words are few.

| Operation | Cost | Note |
|---|---|---|
| insert word | O(L) | L = word length |
| search word | O(L) | needs end flag |
| startsWith prefix | O(L) | no end flag needed |
| space | O(total letters) | shared prefixes save memory |

:::trap search vs startsWith
`search("car")` must check the end flag — "car" may only be a prefix of "card". Walking to the node is not enough; the word must actually terminate there.
:::

**Seen in:** Implement Trie (LC 208), Word Search II (LC 212), Replace Words (LC 648), Maximum XOR of Two Numbers (LC 421 — bit trie), Design Add and Search Words (LC 211).""",
"code": {"title": "Trie — the whole class", "src": """class Trie:
    def __init__(self):
        self.root = {}          # letter -> child node (dict)
        self.END = '#'          # end-of-word marker key

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = True   # a word finishes here

    def _walk(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and self.END in node

    def startsWith(self, prefix):
        return self._walk(prefix) is not None

t = Trie()
t.insert("car"); t.insert("card"); t.insert("cat")
t.search("car")        # True
t.search("ca")         # False — prefix only, no end flag
t.startsWith("ca")     # True

# Word Search II pruning: walk the board AND the trie together;
# if the current board path leaves the trie, stop that branch
# immediately — that is the whole speedup over plain backtracking.
""",
},
},
{
"h": "Graphs — three ways to draw the map",
"md": """**Plain words:** a graph is nodes plus edges. You must choose a representation before any algorithm: **adjacency list** (each node stores its neighbours), **adjacency dict** (same, but nodes can be strings/coordinates), or **adjacency matrix** (an n×n grid of edge weights).

**Mental picture:** the city wall map. An adjacency list is each city's own road sign; a matrix is the full mileage table between every pair. Sparse map (few roads) → signs; dense map (almost every pair connected) → table.

**Reach for it when:**
- **Adjacency list/dict** — default for almost everything: BFS/DFS, Dijkstra, topological sort. Space O(V+E).
- **Matrix** — dense graphs, Floyd–Warshall all-pairs, or when "is there an edge u→v?" must be O(1) and n is small (≤ ~500). Space O(V²).
- **Edge list** — Kruskal MST, Bellman–Ford: you process edges globally, sorted or in rounds.

| Representation | Space | edge check | iterate neighbours | best for |
|---|---|---|---|---|
| adjacency list/dict | O(V+E) | O(deg) | O(deg) | sparse, traversal |
| matrix | O(V²) | O(1) | O(V) | dense, all-pairs |
| edge list | O(E) | O(E) | O(E) | Kruskal, Bellman–Ford |

:::tip Build it right the first time
Undirected edge → add BOTH directions. Weighted → store `(neighbour, weight)` tuples. Grid → the cells are nodes and the 4 (or 8) directions are edges; you often never build the graph at all, just compute neighbours on the fly.
:::

**Seen in:** Number of Islands (LC 200 — implicit grid graph), Clone Graph (LC 133), Course Schedule (LC 207), Network Delay Time (LC 743), Cheapest Flights (LC 787), Critical Connections (LC 1192).""",
"code": {"title": "Graph representations in Python", "src": """from collections import defaultdict

edges = [[0, 1], [0, 2], [1, 2]]

# 1) Adjacency dict of lists — the default:
adj = defaultdict(list)
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)          # undirected: both directions
adj[0]                        # [1, 2]

# Weighted version:
wadj = defaultdict(list)
for u, v, w in [[0, 1, 4], [0, 2, 1], [2, 1, 2]]:
    wadj[u].append((v, w))    # (neighbour, cost)

# 2) Matrix — dense / all-pairs:
n = 3
INF = float('inf')
mat = [[INF] * n for _ in range(n)]
for i in range(n): mat[i][i] = 0
for u, v, w in [[0, 1, 4], [0, 2, 1], [2, 1, 2]]:
    mat[u][v] = w             # directed; add mat[v][u] if undirected

# 3) Edge list — Kruskal / Bellman-Ford:
elist = sorted([[0, 1, 4], [0, 2, 1], [2, 1, 2]], key=lambda e: e[2])

# 4) Grid as an implicit graph — no build step:
grid = [[1, 0], [1, 1]]
R, C = len(grid), len(grid[0])
def neighbours(r, c):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C:
            yield nr, nc
list(neighbours(0, 0))        # [(1, 0), (0, 1)]

# Nodes can be ANY hashable thing — strings, tuples:
g = defaultdict(list)
g["start"].append(("a", 5))
g[(0, 0)].append((0, 1))
""",
},
},
{
"h": "Union-Find — merging groups",
"md": """**Plain words:** Union-Find (disjoint set union) tracks a partition of items into groups with two moves: `union(a, b)` merges the groups containing a and b; `find(a)` returns the group's representative ("leader"). With **path compression** (every find re-points nodes straight at the leader) and **union by rank** (small tree hangs under big tree), both operations are effectively constant — O(α(n)), the inverse Ackermann function, < 5 for any n you will ever see.

**Mental picture:** clubs with presidents. To ask "same club?" you ask each member's president. To merge clubs, one president steps down and points at the other. Path compression means everyone eventually reports directly to the top president, so future questions are one hop.

**Reach for it when:** dynamic connectivity ("are these connected NOW?", edges arriving over time), counting components after merges, Kruskal MST (skip edges whose endpoints already share a leader), detecting redundancy, accounts merging, equivalence classes.

**Avoid when:** you need to enumerate a group's members or split groups (union-find cannot un-merge) — use adjacency + DFS there.

| Operation | Cost |
|---|---|
| find | ~O(1) amortized (α(n)) |
| union | ~O(1) amortized |
| space | O(n) |

:::trap Without the two optimizations it degrades
Naive union (always attach under the first argument) can build a chain → find becomes O(n) and the whole algorithm O(n²). Always compress paths AND union by rank/size.
:::

**Seen in:** Number of Provinces (LC 547), Redundant Connection (LC 684), Accounts Merge (LC 721), Satisfiability of Equality Equations (LC 990), Kruskal MST (LC 1584), Number of Islands II (LC 305).""",
"code": {"title": "Union-Find — the full class", "src": """class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))   # each item is its own leader
        self.rank = [0] * n
        self.count = n                 # number of groups

    def find(self, x):
        # path compression: point every node on the way at the root
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]  # halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False               # already same group
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra            # big tree stays on top
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.count -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

uf = UnionFind(5)
uf.union(0, 1); uf.union(1, 2)
uf.connected(0, 2)     # True
uf.connected(0, 3)     # False
uf.count               # 3 groups: {0,1,2}, {3}, {4}

# Kruskal MST skeleton:
# uf = UnionFind(n); total = 0
# for u, v, w in sorted(edges, key=lambda e: e[2]):
#     if uf.union(u, v): total += w
#     if uf.count == 1: break
""",
},
},
{
"h": "Prefix sums and difference arrays",
"md": """**Plain words:** a **prefix sum** array stores running totals: `P[i]` = sum of the first i items. Then any range sum is one subtraction: `sum(a[l..r]) = P[r+1] − P[l]`. Build once O(n), answer forever O(1) — but only while the array never changes. A **difference array** is the mirror trick for writes: to add v to every cell in [l, r], stamp `+v` at l and `−v` at r+1; one final prefix sweep reconstructs all values. O(1) per stamp, O(n) to read everything once.

**Mental picture:** prefix sums are a odometer reading at every kilometre — distance between any two points is a subtraction. The difference array is turning faucets on and off along a street: each stamp says "from here on, +v" / "from here on, −v"; one walk adds up what is flowing at each house.

**Reach for it when:** many range-sum queries on a static array; subarray-sum-equals-k (prefix + hash map, pattern A11); many range updates read once at the end (difference array, pattern A12); 2D submatrix sums (2D prefix).

**Avoid when:** values change between queries (prefix sums go stale — use Fenwick/segment tree), or you need range min/max (sums subtract; mins do not).

| Operation | prefix sums | difference array |
|---|---|---|
| build | O(n) | O(n) |
| range sum query | O(1) | — |
| range add update | O(n) rebuild | O(1) stamp |
| read all values | O(1) each | O(n) one sweep |

:::tip The subarray-sum-k move
`sum(a[i..j]) == k` ⇔ `P[j+1] − P[i] == k` ⇔ an earlier prefix equal to `P[j+1] − k` exists. Count earlier prefixes with a hash map as you sweep — one pass, negatives included.
:::

**Seen in:** Range Sum Query Immutable (LC 303), Subarray Sum Equals K (LC 560), Contiguous Array (LC 525), Corporate Flight Bookings (LC 1109 — difference array), Matrix Block Sum (LC 1314 — 2D prefix).""",
"code": {"title": "Prefix sums, subarray-k, difference array", "src": """a = [2, 4, 1, 7, 3]

# Prefix sums: P[i] = sum of first i items (P[0] = 0)
P = [0]
for x in a:
    P.append(P[-1] + x)        # P = [0, 2, 6, 7, 14, 17]
def range_sum(l, r):           # inclusive both ends
    return P[r + 1] - P[l]
range_sum(1, 3)                # 4 + 1 + 7 = 12

# Subarray sum equals k — prefix + hash of earlier prefixes:
def subarray_k(a, k):
    seen = {0: 1}              # prefix value -> how many times seen
    run = count = 0
    for x in a:
        run += x
        count += seen.get(run - k, 0)   # earlier prefix completes a k-sum
        seen[run] = seen.get(run, 0) + 1
    return count
# subarray_k([1, 1, 1], 2) -> 2

# Difference array: many range adds, read once:
n = 5
diff = [0] * (n + 1)
def stamp(l, r, v):            # add v to a[l..r]
    diff[l] += v
    diff[r + 1] -= v
stamp(1, 3, 5)
stamp(2, 4, -2)
out, run = [], 0
for i in range(n):
    run += diff[i]             # one sweep reconstructs
    out.append(run)
# out = [0, 5, 3, 3, -2]

# 2D prefix: P[r+1][c+1] = rect sum from (0,0)
# rect(r1,c1,r2,c2) = P[r2+1][c2+1] - P[r1][c2+1]
#                     - P[r2+1][c1] + P[r1][c1]
""",
},
},
{
"h": "Fenwick tree (Binary Indexed Tree)",
"md": """**Plain words:** a Fenwick tree answers **prefix sums with point updates** in O(log n) each, using one flat array and a bit trick. Index i is responsible for a block of length `i & -i` (its lowest set bit). A prefix query walks indices downward by stripping that bit; an update walks upward by adding it. Half the code of a segment tree, same speed for sums.

**Mental picture:** power blocks in the observatory: each block covers a stretch whose length is a power of two, and every position belongs to exactly log n blocks. Reading a prefix stitches a few whole blocks; bumping one value repaints only the blocks that contain it.

**Reach for it when:** point updates + prefix/range sums (range sum = two prefixes), counting inversions / smaller-elements-after-self (over compressed values), dynamic frequency tables.

**Avoid when:** you need range min/max or range updates with lazy propagation (segment tree), or the array is static (plain prefix sums are O(1) per query).

| Operation | Cost |
|---|---|
| build | O(n log n) or O(n) |
| point add | O(log n) |
| prefix sum | O(log n) |
| range sum | O(log n) (two prefixes) |
| space | O(n) |

:::tip 1-indexed is not optional
Fenwick's bit trick relies on indices starting at 1. Keep index 0 unused; map value ranks to 1..m when compressing.
:::

**Seen in:** Range Sum Query Mutable (LC 307), Count of Smaller Numbers After Self (LC 315), Reverse Pairs (LC 493), Create Sorted Array through Instructions (LC 1649).""",
"code": {"title": "Fenwick tree — the whole class", "src": """class Fenwick:
    def __init__(self, n):
        self.n = n
        self.bit = [0] * (n + 1)      # 1-indexed!

    def add(self, i, delta):          # point update, O(log n)
        while i <= self.n:
            self.bit[i] += delta
            i += i & -i               # jump to next responsible block

    def prefix(self, i):              # sum of [1..i], O(log n)
        s = 0
        while i > 0:
            s += self.bit[i]
            i -= i & -i               # strip lowest set bit
        return s

    def range_sum(self, l, r):        # inclusive, 1-indexed
        return self.prefix(r) - self.prefix(l - 1)

fw = Fenwick(5)
for i, x in enumerate([2, 4, 1, 7, 3], start=1):
    fw.add(i, x)
fw.prefix(3)          # 2 + 4 + 1 = 7
fw.range_sum(2, 4)    # 4 + 1 + 7 = 12
fw.add(3, 10)         # a[3] becomes 11
fw.prefix(3)          # 17

# Count smaller-after-self: sweep RIGHT to LEFT over value ranks.
# ranks = sorted unique values mapped to 1..m
# for x reversed: ans = fw.prefix(rank(x) - 1); fw.add(rank(x), 1)
""",
},
},
{
"h": "Segment tree — range queries with updates",
"md": """**Plain words:** a segment tree is a binary tree over the array where each node stores the answer (sum/min/max) for its stretch. A query stitches together O(log n) whole stretches; an update repaints the O(log n) nodes on one leaf-to-root path. Unlike Fenwick it handles **min/max and any associative merge**, and with lazy propagation, range updates too.

**Mental picture:** the brass tree in the observatory dome: every branch signpost shows the total for its whole stretch. Flip one leaf and only its path of signposts repaints; ask about a range and you read a few whole canopy signs instead of every leaf.

**Reach for it when:** range min/max/sum WITH point or range updates, "first position where prefix crosses X", interval stabbing counts. If you only need sums with point updates, Fenwick is shorter; if static, prefix sums win.

**Avoid when:** static data (overkill) or when a heap/deque already answers the question (sliding window max does not need a tree).

| Operation | Cost |
|---|---|
| build | O(n) |
| point update | O(log n) |
| range query | O(log n) |
| range update (lazy) | O(log n) |
| space | O(4n) safe / O(2n) tight |

:::trap Off-by-one in the recursion
Pick ONE convention and keep it: half-open `[lo, hi)` everywhere below. Query fully inside → return node; fully outside → return identity (0 for sum, inf for min); partial → recurse both children and merge. Mixing inclusive/exclusive bounds is the classic bug.
:::

**Seen in:** Range Sum Query Mutable (LC 307), My Calendar I/II/III (LC 729/731/732), Count of Range Sum (LC 327), Falling Squares (LC 699), Rectangle Area II (LC 850).""",
"code": {"title": "Segment tree — sum with point update", "src": """class SegTree:
    def __init__(self, a):
        self.n = len(a)
        self.t = [0] * (4 * self.n)
        if self.n: self._build(1, 0, self.n, a)

    def _build(self, node, lo, hi, a):       # [lo, hi)
        if hi - lo == 1:
            self.t[node] = a[lo]; return
        mid = (lo + hi) // 2
        self._build(2 * node, lo, mid, a)
        self._build(2 * node + 1, mid, hi, a)
        self.t[node] = self.t[2 * node] + self.t[2 * node + 1]

    def update(self, i, val, node=1, lo=0, hi=None):
        if hi is None: hi = self.n
        if hi - lo == 1:
            self.t[node] = val; return
        mid = (lo + hi) // 2
        if i < mid: self.update(i, val, 2 * node, lo, mid)
        else:       self.update(i, val, 2 * node + 1, mid, hi)
        self.t[node] = self.t[2 * node] + self.t[2 * node + 1]

    def query(self, l, r, node=1, lo=0, hi=None):   # [l, r)
        if hi is None: hi = self.n
        if r <= lo or hi <= l: return 0             # outside
        if l <= lo and hi <= r: return self.t[node] # inside
        mid = (lo + hi) // 2
        return (self.query(l, r, 2 * node, lo, mid) +
                self.query(l, r, 2 * node + 1, mid, hi))

st = SegTree([2, 4, 1, 7, 3])
st.query(1, 4)       # 4 + 1 + 7 = 12
st.update(2, 10)     # a[2] = 10
st.query(1, 4)       # 21
# For range MIN: identity = float('inf'), merge = min, same shape.
# Lazy range-add: keep a lazy[] tag; push it to children before
# recursing, apply to node total as tag * (hi - lo).
""",
},
},
{
"h": "bisect and SortedList — keeping order alive",
"md": """**Plain words:** `bisect` finds where a value belongs in a SORTED list in O(log n) — but inserting there is still O(n) because the list shifts. `sortedcontainers.SortedList` (pip install sortedcontainers) keeps a sorted sequence with O(log n)-ish insert/delete AND indexed access, using a clever list-of-lists. On LeetCode it is available; in interviews say "a balanced BST / order-statistic structure" and use SortedList as the Python stand-in.

**Mental picture:** bisect is a librarian who instantly points at the right shelf slot but then makes everyone shuffle down. SortedList is a self-organizing shelf that absorbs the newcomer without the shuffle.

**Reach for it when:** binary search on a sorted array (bisect), "first/last position of target", floor/ceiling/kth in a changing collection (SortedList), greedy pairing with ordered removal, calendar overlap checks.

**Avoid when:** the data is static and you only search (plain bisect on a list is perfect), or you need prefix sums with updates (Fenwick).

| Operation | bisect on list | SortedList |
|---|---|---|
| find position | O(log n) | O(log n) |
| insert | O(n) shift | ~O(log n) amortized |
| delete by value | O(n) | ~O(log n) |
| k-th element | O(1) | O(log n) |
| floor / ceiling | O(log n) | O(log n) |

:::tip left vs right
`bisect_left(a, x)` = first slot where x could go keeping order (first ≥ x). `bisect_right` = first slot AFTER any existing x (first > x). Count of x in a sorted list = right − left. `insort` = bisect + insert.
:::

**Seen in:** Binary Search (LC 704), First/Last Position (LC 34), Search Insert Position (LC 35), My Calendar I (LC 729), Sliding Window Median (LC 480), Count of Smaller After Self (LC 315 — SortedList variant).""",
"code": {"title": "bisect + SortedList", "src": """import bisect

a = [1, 3, 3, 5, 7]
bisect.bisect_left(a, 3)     # 1 — first >= 3
bisect.bisect_right(a, 3)    # 3 — first > 3
a.count(3)                   # same as right - left = 2
bisect.insort(a, 4)          # a = [1, 3, 3, 4, 5, 7] (O(n) shift!)

# First position where condition becomes True (binary search on answer):
def first_true(lo, hi, ok):  # ok is monotone False...False True...True
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid): hi = mid
        else:       lo = mid + 1
    return lo

# SortedList — order statistics on LIVE data:
from sortedcontainers import SortedList
sl = SortedList([5, 1, 4])
sl.add(2)                    # [1, 2, 4, 5]
sl[0], sl[-1]                # min 1, max 5
sl.bisect_left(4)            # 2 — floor/ceiling positions
sl.pop(0)                    # remove smallest
sl.remove(4)                 # remove by value
sl[1]                        # k-th element, ~O(log n)

# Sliding window median with two SortedLists (lo, hi halves)
# or one SortedList + index arithmetic: window sorted, median = sl[k//2].
""",
},
},
{
"h": "int as bitset — 64 flags per machine word",
"md": """**Plain words:** a Python `int` is an arbitrary-length row of bits. One integer can therefore BE a set of small non-negative integers: bit i set ⇔ i is in the set. Union = `|`, intersection = `&`, difference = `& ~`, membership = `>> i & 1`, add = `| 1 << i`. All of it runs at machine speed on whole words at once.

**Mental picture:** the light-switch laboratory wall: one switch per item, and the whole wall's state is a single number. Flipping, comparing and combining walls is one operation, not a loop.

**Reach for it when:** subsets of a small universe (n ≤ ~20–64) in DP (bitmask DP: TSP, assignment), visited sets in grid BFS where states are (r, c) → encode as r*C+c, sieve of Eratosthenes, parity tricks (XOR cancels pairs), counting set bits (`int.bit_count()`).

**Avoid when:** the universe is large or sparse (a set is clearer and memory-honest), or you need to iterate members often (bit extraction loops are slower than set iteration).

| Operation | Syntax | Cost |
|---|---|---|
| add i | `m |= 1 << i` | O(1) words |
| contains i | `m >> i & 1` | O(1) |
| union / intersect | `a | b`, `a & b` | O(words) |
| remove i | `m &= ~(1 << i)` | O(1) |
| count members | `m.bit_count()` | O(words) |
| lowest set bit | `m & -m` | O(1) |
| clear lowest bit | `m &= m - 1` | O(1) |

:::idea XOR cancels pairs
`x ^ x == 0` and `x ^ 0 == x`, so XOR-ing a whole array leaves exactly the value that appears an odd number of times — Single Number (LC 136) in O(1) space. The same "flip twice = back to start" rule powers the J-family patterns.
:::

**Seen in:** Single Number (LC 136/137), Subsets (LC 78 — bitmask enumeration), Counting Bits (LC 338), Sieve (LC 204), Traveling Salesman-style bitmask DP, Word Search visited masks.""",
"code": {"title": "Bitset tricks", "src": """m = 0
m |= 1 << 3          # add 3      -> 0b1000
m |= 1 << 5          # add 5      -> 0b101000
(m >> 3) & 1         # 1 — contains 3
m &= ~(1 << 3)       # remove 3   -> 0b100000
m.bit_count()        # 1 member
m & -m               # lowest set bit (32 here)
m &= m - 1           # clear lowest set bit -> 0

a, b = 0b1010, 0b0110
a | b    # 0b1110 union
a & b    # 0b0010 intersection
a ^ b    # 0b1100 symmetric difference

# XOR cancels pairs — the odd-one-out:
def single_number(nums):
    x = 0
    for v in nums: x ^= v
    return x
# single_number([4, 1, 2, 1, 2]) -> 4

# Enumerate ALL subsets of n items (n small):
n = 3
for mask in range(1 << n):          # 0 .. 2^n - 1
    subset = [i for i in range(n) if mask >> i & 1]
    # mask IS the subset; DP over masks uses this directly

# Enumerate submasks of a mask (bitmask DP move):
mask = 0b1010
sub = mask
while sub:
    # ... process sub ...
    sub = (sub - 1) & mask

# Sieve with a bytearray (memory-light bitset):
def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0] = sieve[1] = 0
    for p in range(2, int(n ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p::p] = bytearray(len(sieve[p * p::p]))
    return [i for i in range(n + 1) if sieve[i]]
""",
},
},
{
"h": "Grids and matrices — 2D as a first-class structure",
"md": """**Plain words:** a matrix is a list of equal-length rows. Most grid problems are graph problems in disguise: cells are nodes, 4/8 directions are edges. You rarely build an explicit graph — you compute neighbours on the fly and mark visited **in place** (change the cell's value) or with a parallel set/mask.

**Mental picture:** the city map again, but drawn as graph paper. Walking is stepping to adjacent squares; "visited" is a chalk cross on the square itself — no extra notebook needed if you are allowed to deface the map.

**Reach for it when:** islands/regions (flood fill), shortest path in a maze (BFS), DP on grids (unique paths, min path sum), rotation/transformation puzzles, spiral order, game-of-life style simultaneous updates.

**Avoid when:** the grid is huge and sparse (store only live cells in a dict/set), or updates must not touch the input (use a visited set or a copy).

| Operation | Cost | Note |
|---|---|---|
| `g[r][c]` | O(1) | |
| 4-neighbour walk | O(1) per step | bounds check first |
| flood fill / BFS | O(R·C) | each cell once |
| rotate 90° in place | O(R·C) | transpose + reverse rows |
| copy | O(R·C) | `[row[:] for row in g]` |

:::trap Aliased rows and simultaneous updates
`[[0]*C]*R` makes R references to ONE row — writing one cell writes them all. Build with a comprehension. And Game-of-Life style rules need the OLD state for every cell: compute into a new grid or encode old+new in two bits per cell.
:::

**Seen in:** Number of Islands (LC 200), Rotting Oranges (LC 994), Unique Paths (LC 62), Minimum Path Sum (LC 64), Rotate Image (LC 48), Spiral Matrix (LC 54), Set Matrix Zeroes (LC 73), Game of Life (LC 289).""",
"code": {"title": "Grid patterns", "src": """g = [[1, 1, 0],
     [0, 1, 0],
     [0, 0, 1]]
R, C = len(g), len(g[0])

# Safe 4-direction walk:
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
def neighbours(r, c):
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C:
            yield nr, nc

# Flood fill (islands) — mark visited IN PLACE:
def islands(g):
    R, C = len(g), len(g[0])
    def sink(r, c):
        if not (0 <= r < R and 0 <= c < C) or g[r][c] != 1:
            return
        g[r][c] = 0                    # chalk cross on the map
        for dr, dc in DIRS:
            sink(r + dr, c + dc)
    count = 0
    for r in range(R):
        for c in range(C):
            if g[r][c] == 1:
                count += 1
                sink(r, c)
    return count

# BFS shortest path in a maze (0 = walkable):
from collections import deque
def shortest(maze, start, goal):
    q = deque([(start, 0)])
    seen = {start}
    while q:
        (r, c), d = q.popleft()
        if (r, c) == goal: return d
        for nr, nc in neighbours(r, c):
            if maze[nr][nc] == 0 and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append(((nr, nc), d + 1))
    return -1

# Rotate 90 degrees clockwise, in place: transpose + reverse rows
def rotate(g):
    n = len(g)
    for r in range(n):
        for c in range(r + 1, n):
            g[r][c], g[c][r] = g[c][r], g[r][c]
    for row in g:
        row.reverse()

# Deep copy (rows must NOT alias):
copy = [row[:] for row in g]
""",
},
},
{
"h": "Master complexity table + phrase-to-structure cheat sheet",
"md": """**Every structure in this guide, one table.** "avg" = average case for hash structures; assume balanced where a tree can degenerate.

| Structure | access | search | insert | delete | notes |
|---|---|---|---|---|---|
| list (dynamic array) | O(1) | O(n) | O(1) end / O(n) front | O(1) end / O(n) front | slicing copies |
| str / tuple | O(1) | O(n) | immutable | immutable | hashable |
| dict / set | — | O(1) avg | O(1) avg | O(1) avg | insertion order (dict) |
| Counter / defaultdict | — | O(1) avg | O(1) avg | O(1) avg | dict specializations |
| stack (list) | O(1) top | O(n) | O(1) | O(1) | LIFO |
| deque | O(1) ends | O(n) | O(1) ends | O(1) ends | middle O(n) |
| linked list | O(n) | O(n) | O(1) at known node | O(1) at known node | pointer rewiring |
| heap (heapq) | O(1) min | O(n) | O(log n) | O(log n) min | no delete-by-value |
| OrderedDict | — | O(1) avg | O(1) avg | O(1) avg | + move_to_end O(1) |
| balanced BST / SortedList | O(log n) | O(log n) | O(log n) | O(log n) | ordered |
| Trie | — | O(L) | O(L) | O(L) | L = word length |
| Union-Find | — | ~O(1) | ~O(1) union | — | no splits |
| prefix sums | O(1) query | — | O(n) rebuild | — | static only |
| difference array | O(n) sweep | — | O(1) stamp | — | read once at end |
| Fenwick | — | O(log n) prefix | O(log n) | — | sums only |
| segment tree | — | O(log n) range | O(log n) | O(log n) | any associative merge |
| adjacency list | — | O(deg) | O(1) edge | O(deg) | space O(V+E) |
| matrix | O(1) edge | O(1) edge | O(1) | O(1) | space O(V²) |
| int bitset | O(1) bit | O(1) bit | O(1) | O(1) | small universes |

### Interview phrase → structure
- "in O(1)" / "constant time" → hash map, hash set, or arithmetic/bit trick.
- "sorted" + "pair/triplet" → two pointers (A1), not hashing.
- "contiguous subarray / substring" + sum/count → sliding window (A6–A8) or prefix+hash (A11).
- "next greater / previous smaller / histogram" → monotonic stack (A9/A10).
- "kth / top-k / median of stream" → heap(s) (C1–C3).
- "shortest path, unweighted" → BFS deque; "weighted, non-negative" → Dijkstra heap; "negative edges" → Bellman–Ford rounds.
- "all orderings / subsets / combinations" → backtracking (D), bitmask if n small.
- "prefix / autocomplete / word board" → Trie.
- "connected / merge / same group" → Union-Find or DFS.
- "range query + updates" → Fenwick (sums) / segment tree (min/max/lazy).
- "range query, no updates" → prefix sums.
- "cache / evict oldest / LRU" → OrderedDict or dict + doubly linked list.
- "undo / nesting / matching brackets" → stack.
- "level by level / nearest first" → deque BFS.
- "duplicate / missing in 1..n" → cyclic sort (A13) or XOR / math.

:::idea The meta-rule
The structure is chosen by the **operations the question demands**, never by the shape of the input. Write down the three operations you need (e.g. "insert, delete-min, peek-min") BEFORE choosing — the table then picks the structure for you. That sentence is the whole skill this guide trains.
:::""",
},
]
