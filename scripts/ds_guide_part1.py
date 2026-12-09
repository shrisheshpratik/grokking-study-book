# -*- coding: utf-8 -*-
# DS Selector guide — part 1 (sections 0-10). Imported by write_ds_guide.py.
SECTIONS_A = [
{
"h": "The 10-second decision guide",
"md": """Read the problem's needs in this order — the **first matching row wins**. Then jump to that structure's section below for the full picture and copy-ready syntax.

| If the problem needs… | Use | Why it fits |
|---|---|---|
| Look up a value by key, count frequencies, store last-seen positions | `dict` / `set` | average constant-time lookup |
| A queue: take items in arrival order, both ends matter | `collections.deque` | both ends are constant-time (a list is not) |
| A stack: last opened, first closed (nesting, undo, next-greater) | `list` as stack | append/pop at the end are constant-time |
| Repeatedly take the smallest (or largest) next | `heapq` | log-time per take, constant-time peek |
| Only the best k items, or the k-th best | size-k `heapq` (or `nlargest`) | never sort everything |
| The middle value of a growing stream | two heaps (max-heap low half + min-heap high half) | middle sits at the roots |
| Prefixes, autocomplete, word dictionaries | Trie | walks letters; hash sets can't list completions |
| Range sum/min/max queries **with** updates | Segment tree (or Fenwick for prefix sums) | log-time per query/update |
| Range sums on a **static** array | Prefix sums | build once, answer in constant time |
| Many range updates, read everything once at the end | Difference array | O(1) per stamp, one sweep to read |
| Order statistics on dynamic data (floor/ceiling/kth) | `SortedList`, or Fenwick over compressed values | keeps order while updating |
| Group connections / merge groups / same-group checks | Union-Find | near-constant merge and check |
| Graph traversal | adjacency dict of lists | sparse graphs, linear in nodes+edges |
| "Have I seen this state before?" | `set` of tuples | states must be hashable |
| Cache with eviction (LRU) | `OrderedDict` or dict + doubly linked list | O(1) get/put with order |
| Small universe of integers, membership + counts | `int` as bitset / counting array | one machine word per 64 flags |

:::idea How to read each section
Every structure below follows the same shape: **what it is in plain words → the mental picture → reach for it when / avoid when → what each operation costs → exact Python syntax with a worked example → the trap that bites people → where you have seen it in this book.** Read the decision table first; read a structure's section the first time you meet it in a problem.
:::

:::warn The cost model in one breath
"Constant time" O(1) means the work does not grow with n. "Log time" O(log n) means each step halves the remaining work (a million items ≈ 20 steps). "Linear" O(n) touches each item once. Hash structures are O(1) **average** — say "average" out loud in interviews. Everything below is Python-specific: other languages have different constants and different built-ins.
:::""",
"code": {"title": "The whole decision in one screen", "src": """from collections import deque, defaultdict, Counter, OrderedDict
import heapq, bisect

d = {}                      # key -> value, last-seen, memo      O(1) avg
s = set()                   # membership, dedup, visited         O(1) avg
cnt = Counter()             # frequencies, most_common(k)        O(1) avg
groups = defaultdict(list)  # grouping, adjacency lists          O(1) avg
q = deque()                 # BFS queue, sliding window          O(1) both ends
stack = []                  # LIFO: append / pop                 O(1)
heap = []                   # smallest-first: heappush/heappop   O(log n)
# Trie / Union-Find / Fenwick / Segment tree: small classes, below.
# Static range sums: prefix = [0]; for x in a: prefix.append(prefix[-1] + x)
"""},
},
{
"h": "list — the dynamic array",
"md": """**Plain words:** a `list` is a row of numbered slots that grows automatically. Under the hood Python keeps one contiguous block of pointers; when it fills up, it allocates a bigger block (about 1.125×) and copies everything over. That occasional copy is why `append` is called **amortized O(1)**: most appends are instant, the rare expensive one is paid for by all the cheap ones.

**Mental picture:** a shelf of numbered boxes. Reading box #i is instant because you jump straight to it. Inserting at the front means shifting every box one slot right — that is O(n), and it is the single most common accidental quadratic in interview code.

**Reach for it when:** you need indexed access `a[i]`, a stack (`append`/`pop` at the end), iteration in order, or a small buffer you build once and read many times.

**Avoid when:** you need fast inserts/removes at the front (use `deque`), membership tests in a loop (use `set`), or key→value lookup (use `dict`).

| Operation | Cost | Note |
|---|---|---|
| `a[i]`, `a[i] = x` | O(1) | direct slot jump |
| `a.append(x)`, `a.pop()` | O(1) amortized | end of the shelf |
| `a.insert(0, x)`, `a.pop(0)` | O(n) | shifts everything — use deque |
| `x in a` | O(n) | scans; convert to set once if repeated |
| `a[i:j]` | O(j−i) | **copies** — slicing in a loop can hide O(n²) |
| `a.sort()` | O(n log n) | Timsort, in place, stable |
| `len(a)` | O(1) | stored, not counted |

:::trap The hidden quadratic
`while q: node = q.pop(0)` in BFS is O(n²) — every pop shifts the whole queue. Same for building a string with `s += ch` in a loop (strings are immutable; each += copies). Use `deque.popleft()` and `"".join(parts)`.
:::

**Seen in:** nearly everything; the in-place patterns A2/A3/A13 live here (Remove Duplicates, Sort Colors, Cyclic Sort).""",
"code": {"title": "list — the operations you actually use", "src": """a = [3, 1, 4, 1, 5]
a.append(9)          # [3, 1, 4, 1, 5, 9]      O(1) amortized
a.pop()              # returns 9               O(1)
a[0]                 # 3                       O(1)
a[-1]                # 5 (last)                O(1)
a[1:3]               # [1, 4] — a COPY         O(k)
a[::-1]              # [5, 1, 4, 1, 3] reversed copy
a.sort()             # [1, 1, 3, 4, 5] in place, stable
a.sort(key=lambda x: -x)          # descending
a.sort(key=lambda x: (x % 2, x))  # multi-key: evens first, then value
len(a), sum(a), min(a), max(a)    # O(1), O(n), O(n), O(n)
a.index(4)           # 2 — first position, O(n)
a.count(1)           # 2 — O(n)
b = a.copy()         # shallow copy; b = a would ALIAS the same list
grid = [[0] * 3 for _ in range(2)]   # 2x3 zeros
# WRONG: [[0] * 3] * 2  -> both rows are the SAME list object
stack = []
stack.append(1); stack.append(2)
top = stack[-1]      # peek 2, O(1)
stack.pop()          # 2, O(1)
""",
},
},
{
"h": "str and tuple — the immutable cousins",
"md": """**Plain words:** a `str` is an immutable sequence of characters; a `tuple` is an immutable sequence of anything. Immutable means every "change" actually builds a new object — which is exactly why they can be hashed and used as dict keys and set members, while lists cannot.

**Mental picture:** a printed ticket. You can read any character instantly, you can compare two tickets, you can file them by their exact content — but you cannot edit one in place. To "edit", you print a new ticket.

**Reach for it when:** compound dict keys (`seen[(r, c)]`), returning multiple values, fixed records, string building via `join`, palindrome/two-pointer work on characters.

**Avoid when:** you need many in-place edits (build a list of chars, edit, `"".join` at the end).

| Operation | Cost | Note |
|---|---|---|
| `s[i]`, `len(s)` | O(1) | |
| `s + t`, `s += ch` | O(len) | copies — never in a loop |
| `"".join(parts)` | O(total) | the right way to build strings |
| `s[a:b]`, `s[::-1]` | O(k) | copies |
| `x in s` (substring) | O(n·m) worst | fine for short needles |
| tuple as dict key | O(len) hash | hash computed once, cached |

:::tip The char-list trick
For in-place string problems (reverse, remove, partition): `chars = list(s)` → work on `chars` with array patterns → `return "".join(chars)`. You get O(1) slot writes instead of O(n) copies.
:::

**Seen in:** Valid Palindrome (LC 125), Reverse String (LC 344), Group Anagrams keys (LC 49 — sorted-string or count-tuple keys), Longest Common Prefix (LC 14).""",
"code": {"title": "str / tuple syntax that matters", "src": """s = "interview"
s[0], s[-1]          # 'i', 'w'
s[2:5]               # 'ter'
s[::-1]              # 'weivretni'
s.split("e")         # ['int', 'rvi', 'w']
"-".join(["a", "b"]) # 'a-b'
s.replace("e", "3")  # 'int3rvi3w' — NEW string
s.find("ter")        # 2 (-1 if absent)
s.startswith("in"), s.endswith("ew")   # True, True
ord('a'), chr(97)    # 97, 'a'  — letter <-> number
"".join(list("abc")[::-1])   # 'cba'

t = (1, "a", 2)      # immutable record
d = {}
d[(0, 1)] = "cell"   # tuple key: hashable, unlike [0, 1]
x, y, z = t          # unpacking
first, *rest = [1, 2, 3, 4]   # first=1, rest=[2,3,4]
a, b = 1, 2
a, b = b, a          # swap via tuple — no temp variable (a=2, b=1)
# Building strings the RIGHT way:
parts = []
for ch in "hello":
    parts.append(ch.upper())
out = "".join(parts)   # 'HELLO' — one allocation, O(n)
""",
},
},
{
"h": "dict and set — hashing",
"md": """**Plain words:** a `dict` maps keys to values; a `set` stores keys with no values. Both use a **hash table**: the key is run through a hash function that jumps straight to a bucket, so lookup does not scan. Average O(1); worst case O(n) if many keys collide (adversarial inputs — mention "average" in interviews). Since Python 3.7 dicts preserve insertion order.

**Mental picture:** a coat check. You hand over a coat (key), get a ticket number (hash) that points at one hook. Retrieval is one jump, not a search through every coat. A set is the same room where the coat IS the ticket — you only ask "is it here?"

**Reach for it when:** "have I seen X?", counting, last-seen index, two-sum complements, grouping, memoization, visited states, dedup.

**Avoid when:** you need sorted order (dict is insertion-ordered, not sorted), range queries, or keys that are unhashable (lists — convert to tuples).

| Operation | dict | set |
|---|---|---|
| put / add | O(1) avg | O(1) avg |
| get / contains | O(1) avg | O(1) avg |
| delete | O(1) avg | O(1) avg |
| iterate | O(n) insertion order | O(n) arbitrary order |

:::trap KeyError and the mutable-key trap
`d[key]` raises KeyError when missing — use `d.get(key, default)` or `key in d` first. Lists/dicts/sets cannot be keys (unhashable); tuples and frozensets can. And `d.get(k, [])` does NOT insert the default — for auto-creating groups use `defaultdict` or `setdefault`.
:::

**Seen in:** Two Sum (LC 1), Contains Duplicate (LC 217), Valid Anagram (LC 242), Longest Consecutive Sequence (LC 128), every memoized DP.""",
"code": {"title": "dict / set — the interview workhorses", "src": """d = {}
d['a'] = 1                 # put            O(1) avg
d.get('missing', 0)        # safe get       O(1) avg
'a' in d                   # contains       O(1) avg
d.pop('a', None)           # remove         O(1) avg
for k, v in d.items(): ... # iterate pairs
list(d.keys()), list(d.values())

s = set()
s.add(3); s.add(3)         # {3} — duplicates vanish
s.discard(9)               # remove if present, no error
s.remove(3)                # raises KeyError if absent
3 in s                     # O(1) avg
a = {1, 2, 3}; b = {2, 3, 4}
a & b    # {2, 3} intersection
a | b    # {1, 2, 3, 4} union
a - b    # {1} difference

# Two Sum in one pass — the canonical hash move:
def two_sum(nums, target):
    seen = {}                      # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:     # complement already here?
            return [seen[target - x], i]
        seen[x] = i
    return []
# two_sum([2, 7, 11, 15], 9) -> [0, 1]

# Dedup preserving order:
list(dict.fromkeys([3, 1, 3, 2]))   # [3, 1, 2]
""",
},
},
{
"h": "Counter and defaultdict — frequency and grouping",
"md": """**Plain words:** `Counter` is a dict specialised for counting: feed it any iterable and it tallies. `defaultdict(list)` is a dict that auto-creates a missing key's value with a factory you choose — so grouping never needs an `if key not in d` check.

**Mental picture:** Counter is a tally clerk with one clicker per label. defaultdict is a mailbox wall where every possible address already has an empty box waiting — you just drop letters in.

**Reach for it when:** anagram/frequency checks, top-k frequent, "group by" (anagrams by signature, nodes by depth, intervals by start), adjacency lists (`defaultdict(list)`).

**Avoid when:** you need plain membership (set is lighter) or ordered eviction (Counter keeps insertion order but has no eviction policy).

| Operation | Cost | Note |
|---|---|---|
| `Counter(iterable)` | O(n) | one pass tally |
| `c[x] += 1` / `c[x]` | O(1) avg | missing keys read as 0 |
| `c.most_common(k)` | O(n log k) | heap under the hood |
| `c1 == c2`, `c1 - c2` | O(distinct) | multiset compare / subtract |
| `defaultdict[f][k].append` | O(1) avg | auto-creates on first touch |

:::tip The anagram signature
Two strings are anagrams iff their Counters are equal — or iff their sorted strings are equal, or iff their 26-letter count tuples are equal. The tuple version is a hashable key for Group Anagrams.
:::

**Seen in:** Valid Anagram (LC 242), Group Anagrams (LC 49), Top K Frequent Elements (LC 347), Sort Characters By Frequency (LC 451), Find All Anagrams in a String (LC 438).""",
"code": {"title": "Counter / defaultdict patterns", "src": """from collections import Counter, defaultdict

c = Counter("abracadabra")
c['a']                 # 5
c.most_common(2)       # [('a', 5), ('b', 2)]
c['z']                 # 0 — missing reads as zero, no KeyError
c.update("aa")         # c['a'] becomes 7
Counter("abc") == Counter("bca")    # True — anagram test

# Top-k frequent in O(n log k):
nums = [1, 1, 1, 2, 2, 3]
k = 2
top = [x for x, _ in Counter(nums).most_common(k)]   # [1, 2]

# Group anagrams by a hashable signature:
groups = defaultdict(list)
for w in ["eat", "tea", "tan", "ate", "nat", "bat"]:
    sig = tuple(sorted(w))          # or a 26-count tuple
    groups[sig].append(w)
list(groups.values())
# [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]

# Adjacency list from an edge list — no existence checks:
adj = defaultdict(list)
for u, v in [[0, 1], [0, 2], [1, 2]]:
    adj[u].append(v)
    adj[v].append(u)      # undirected: add both directions
adj[0]                    # [1, 2]

# Sliding-window frequency (find all anagrams of p in s):
need, window = Counter("abc"), Counter()
# ... slide: window[ch] += 1; if window[ch] == 0: del window[ch]
# match when window == need
""",
},
},
{
"h": "Stack — last in, first out",
"md": """**Plain words:** a stack is a pile where you only touch the top: push adds on top, pop removes the top. In Python a plain `list` IS a stack — `append` and `pop()` at the end are O(1). No special class needed.

**Mental picture:** a stack of plates, or the "back" button history: the most recently opened thing is the first one you close. Anything with **nesting** (parentheses, tags, folders) or **undo** is a stack.

**Reach for it when:** matching open/close pairs, evaluating expressions, DFS without recursion, "next greater element" (monotonic stack), decoding nested strings, asteroid collisions, daily temperatures.

**Avoid when:** you need first-in-first-out (that is a queue/deque) or random access to the middle.

| Operation | Cost |
|---|---|
| push `st.append(x)` | O(1) |
| pop `st.pop()` | O(1) |
| peek `st[-1]` | O(1) |
| search | O(n) — not what stacks are for |

:::idea The monotonic stack — the interview's favourite trick
Keep the stack sorted (increasing or decreasing). When a new item breaks the order, pop until order is restored — **each popped item just found its answer** (its next greater / previous smaller). Every item is pushed once and popped once: O(n) total, not O(n²). This is patterns A9/A10.
:::

**Seen in:** Valid Parentheses (LC 20), Daily Temperatures (LC 739), Next Greater Element (LC 496), Decode String (LC 394), Evaluate Reverse Polish Notation (LC 150), Largest Rectangle in Histogram (LC 84).""",
"code": {"title": "Stack — plain, monotonic, and DFS", "src": """st = []
st.append(1); st.append(2)
st[-1]        # peek 2
st.pop()      # 2
bool(st)      # non-empty?

# Valid parentheses — the nesting classic:
def valid(s):
    pairs = {')': '(', ']': '[', '}': '{'}
    st = []
    for ch in s:
        if ch in pairs:
            if not st or st.pop() != pairs[ch]:
                return False
        else:
            st.append(ch)
    return not st
# valid("()[]{}") -> True ; valid("(]") -> False

# Monotonic stack: next greater element for each position:
def next_greater(a):
    res = [-1] * len(a)
    st = []                       # indices, values decreasing
    for i, x in enumerate(a):
        while st and a[st[-1]] < x:
            res[st.pop()] = x     # x is the answer for the popped one
        st.append(i)
    return res
# next_greater([2, 1, 3]) -> [3, 3, -1]

# Iterative DFS (no recursion limit):
def dfs(adj, start):
    seen, st = {start}, [start]
    order = []
    while st:
        u = st.pop()
        order.append(u)
        for v in adj[u]:
            if v not in seen:
                seen.add(v); st.append(v)
    return order
""",
},
},
{
"h": "deque — the double-ended queue",
"md": """**Plain words:** `collections.deque` (deck) is a row you can push/pop at **both ends in O(1)**. Internally it is a chain of fixed-size blocks, so neither end ever shifts the whole structure — unlike a list, where `pop(0)` is O(n).

**Mental picture:** a subway turnstile line: people join at the back and leave at the front, but the conductor can also open the front door. BFS lives here; so does the sliding-window maximum.

**Reach for it when:** BFS queues, sliding windows (monotonic deque), recent-history buffers (`maxlen`), rotating (`rotate(k)`), any place you wrote `list.pop(0)`.

**Avoid when:** you need indexed access in the middle (deque indexing is O(n) near the middle) or heap ordering.

| Operation | Cost | Note |
|---|---|---|
| `append` / `appendleft` | O(1) | both ends |
| `pop` / `popleft` | O(1) | both ends |
| `d[0]`, `d[-1]` | O(1) | ends only |
| `d[i]` middle | O(n) | block walk |
| `rotate(k)` | O(k) | |
| `maxlen=k` auto-evict | O(1) | oldest falls off |

:::trap BFS with a list is a silent O(n²)
`q.pop(0)` shifts every remaining element. On a 10⁵-node graph that is 10¹⁰ operations — a timeout that looks like "my algorithm is wrong" when only the container is wrong.
:::

**Seen in:** every BFS (LC 102 level order, LC 994 rotting oranges, LC 127 word ladder), Sliding Window Maximum (LC 239 — monotonic deque), Design Circular Queue (LC 622).""",
"code": {"title": "deque — BFS and the monotonic window", "src": """from collections import deque

q = deque([1, 2, 3])
q.append(4)        # [1, 2, 3, 4]
q.appendleft(0)    # [0, 1, 2, 3, 4]
q.popleft()        # 0  — O(1), the BFS move
q.pop()            # 4
q.rotate(1)        # [3, 1, 2]
recent = deque(maxlen=3)   # auto-evicts oldest
for x in [1, 2, 3, 4]: recent.append(x)
list(recent)       # [2, 3, 4]

# BFS level order on a tree:
def level_order(root):
    if not root: return []
    out, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):      # snapshot this floor
            node = q.popleft()
            level.append(node.val)
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
        out.append(level)
    return out

# Sliding window maximum — monotonic deque of indices:
def max_window(a, k):
    dq, res = deque(), []
    for i, x in enumerate(a):
        while dq and dq[0] <= i - k:   # expired front
            dq.popleft()
        while dq and a[dq[-1]] <= x:   # weaker backs can never win
            dq.pop()
        dq.append(i)
        if i >= k - 1:
            res.append(a[dq[0]])       # front is the window max
    return res
# max_window([1, 3, -1, -3, 5, 3], 3) -> [3, 3, 5, 5]
""",
},
},
{
"h": "Linked list — pointers you rewire by hand",
"md": """**Plain words:** a linked list is a chain of nodes; each node holds a value and a pointer to the next node (doubly linked: also to the previous). There is no indexing — to reach node #i you walk i steps. Insert/remove at a known node is O(1) because you rewire two pointers instead of shifting anything.

**Mental picture:** a treasure hunt where each clue says where the next clue is. You cannot jump to clue #7; you follow the chain. But swapping one clue for another is just rewriting one note.

**Reach for it when:** the problem IS a linked list (interviews love them because pointer bugs reveal carefulness), or you need O(1) splicing at a known position (LRU cache pairs a dict with a doubly linked list).

**Avoid when:** you just need a queue or a growable array in Python — list/deque beat a hand-rolled list on every practical axis.

| Operation | Cost | Note |
|---|---|---|
| access by index | O(n) | walk the chain |
| insert/remove at head | O(1) | rewire one/two pointers |
| insert/remove at known node | O(1) | given the predecessor |
| search | O(n) | |

:::tip The three moves that solve 90% of list problems
1) **Dummy head** (`dummy = ListNode(0, head)`) — removes every "what if it's the first node" special case. 2) **Save next before flipping** (`nxt = cur.next; cur.next = prev; prev, cur = cur, nxt`) — reversal. 3) **Fast/slow runners** — middle, cycle, kth-from-end in one pass.
:::

**Seen in:** Reverse Linked List (LC 206), Merge Two Sorted Lists (LC 21), Linked List Cycle (LC 141/142), Remove Nth From End (LC 19), Reorder List (LC 143), LRU Cache (LC 146).""",
"code": {"title": "Linked list — node, reversal, fast/slow", "src": """class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

# Build 1 -> 2 -> 3 from a Python list (head first):
def build(vals):
    dummy = ListNode()
    cur = dummy
    for v in vals:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next

# Reverse — save next BEFORE flipping (pattern A14):
def reverse(head):
    prev, cur = None, head
    while cur:
        nxt = cur.next      # save the rest of the chain
        cur.next = prev     # flip this link
        prev, cur = cur, nxt
    return prev             # new head

# Middle node — fast moves 2, slow moves 1:
def middle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow

# Cycle detection + entry (Floyd):
def cycle_entry(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:            # they met: cycle exists
            slow = head             # reset one runner to head
            while slow is not fast:
                slow, fast = slow.next, fast.next
            return slow             # both walk 1: meet at entry
    return None

# Merge two sorted lists with a dummy head:
def merge(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val: tail.next, a = a, a.next
        else:              tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
""",
},
},
{
"h": "heapq — the priority queue",
"md": """**Plain words:** a heap is a binary tree stored in a plain list where every parent is ≤ its children (min-heap). The smallest item is always at index 0. Push and pop are O(log n) because they bubble along one root-to-leaf path; peek is O(1). Python's `heapq` is a **min-heap only** — for a max-heap, push negated values (or negated keys).

**Mental picture:** a tournament bracket where the weakest player always floats to the top match. You never sort the whole crowd; you only keep the bracket honest along one path per operation.

**Reach for it when:** "repeatedly take the smallest/largest next" — Dijkstra, merge k sorted lists, top-k, scheduling by deadline, streaming median (two heaps), kth largest.

**Avoid when:** you need full sorted order once (just `sort`, O(n log n) once beats n heap pops), or arbitrary removals (heap has no O(log n) delete-by-value — use lazy deletion).

| Operation | Cost | Note |
|---|---|---|
| `heappush` | O(log n) | |
| `heappop` | O(log n) | removes smallest |
| `h[0]` peek | O(1) | |
| `heapify(list)` | O(n) | build in place, linear! |
| `nlargest(k, it)` / `nsmallest` | O(n log k) | |
| `heappushpop` / `heapreplace` | O(log n) | one combined step |

:::trap Max-heap and custom keys
Python has no max-heap: push `(-value, item)`. For objects, push tuples `(priority, tiebreak, obj)` — the tiebreak avoids comparing unorderable objects. **Lazy deletion:** mark entries dead in a dict/set and skip them when they surface at the top; never scan the heap to remove.
:::

**Seen in:** Kth Largest (LC 215), Top K Frequent (LC 347), Merge k Sorted Lists (LC 23), Find Median from Data Stream (LC 295), Dijkstra (LC 743), Task Scheduler (LC 621), Course Schedule III (LC 630).""",
"code": {"title": "heapq — top-k, max-heap, two-heap median", "src": """import heapq

h = [5, 1, 4]
heapq.heapify(h)          # O(n) — h[0] is now 1
heapq.heappush(h, 2)      # O(log n)
smallest = heapq.heappop(h)   # 1
peek = h[0]               # O(1)

# Top-k largest with a SIZE-K MIN-heap (never sort everything):
def top_k(nums, k):
    h = []
    for x in nums:
        heapq.heappush(h, x)
        if len(h) > k:
            heapq.heappop(h)     # evict the smallest of the k+1
    return h                     # the k largest, unordered
# top_k([3, 1, 5, 2, 4], 2) -> [4, 5]

# Max-heap via negation:
mx = []
heapq.heappush(mx, -7); heapq.heappush(mx, -3)
largest = -heapq.heappop(mx)     # 7

# Custom priority: (cost, tiebreak, node)
pq = [(5, 0, 'a'), (1, 1, 'b')]
heapq.heapify(pq)
cost, _, node = heapq.heappop(pq)   # (1, 1, 'b')

# Streaming median — two heaps, roots hold the middle:
class Median:
    def __init__(self):
        self.lo = []   # max-heap (negated): lower half
        self.hi = []   # min-heap: upper half
    def add(self, x):
        heapq.heappush(self.lo, -x)
        heapq.heappush(self.hi, -heapq.heappop(self.lo))
        if len(self.hi) > len(self.lo):
            heapq.heappush(self.lo, -heapq.heappop(self.hi))
    def median(self):
        if len(self.lo) > len(self.hi):
            return -self.lo[0]
        return (-self.lo[0] + self.hi[0]) / 2
""",
},
},
{
"h": "OrderedDict and LRU — hash plus order",
"md": """**Plain words:** `OrderedDict` is a dict that remembers insertion order AND lets you move a key to either end in O(1) (`move_to_end`). That combination — O(1) lookup plus O(1) reordering — is exactly what an LRU cache needs: every access marks the key "newest", and eviction takes the oldest end.

**Mental picture:** the coat-check from the hashing section, but the hooks are also a conveyor belt: touching a coat slides it to the front; when the room is full, the coat at the far end leaves.

**Reach for it when:** LRU/LFU-style caches, "first unique character" queues, any design problem combining a hash map with recency order. Plain dict preserves insertion order but cannot move a key to the end in O(1) — that is the difference.

**Avoid when:** you only need insertion order (plain dict is enough) or sorted-by-key order (use bisect/SortedList).

| Operation | Cost |
|---|---|
| get / put | O(1) avg |
| `move_to_end(k)` | O(1) |
| `popitem(last=False)` | O(1) — evicts oldest |

:::tip The from-scratch version
Interviews may ban OrderedDict: pair a `dict` (key → node) with a **doubly linked list** (recency order). get = dict lookup + splice node to head; put = insert at head, evict tail when over capacity, delete its dict entry. Same O(1), and it shows you understand WHY the order lives in a list.
:::

**Seen in:** LRU Cache (LC 146), First Unique Character (LC 387), Design Twitter (LC 355 — recency feeds), LFU Cache (LC 460 — one step further).""",
"code": {"title": "LRU cache in 20 lines", "src": """from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.od = OrderedDict()      # oldest -> newest

    def get(self, key):
        if key not in self.od:
            return -1
        self.od.move_to_end(key)     # touched = newest
        return self.od[key]

    def put(self, key, value):
        if key in self.od:
            self.od.move_to_end(key)
        self.od[key] = value
        if len(self.od) > self.cap:
            self.od.popitem(last=False)   # evict OLDEST

# get/put both O(1) average.
c = LRUCache(2)
c.put(1, 'a'); c.put(2, 'b')
c.get(1)          # 'a' — 1 becomes newest
c.put(3, 'c')     # evicts 2 (oldest)
c.get(2)          # -1

# Without OrderedDict: dict + doubly linked list.
# dict: key -> node; list: head=newest, tail=oldest.
# get: splice node to head. put: new node at head;
# over capacity: unlink tail, del dict[tail.key].
""",
},
},
{
"h": "Binary trees and BSTs",
"md": """**Plain words:** a binary tree is nodes with at most two children (left/right). A **binary search tree** adds one rule: everything in the left subtree is smaller than the node, everything in the right is larger — recursively. That rule turns search/insert into "go left or right" halves: O(h), where h is the height (log n if balanced, n if degenerate).

**Mental picture:** a family tree where every parent has at most two kids. A BST is the same tree with a seating rule: smaller descendants always sit to the left, larger to the right — so finding anyone is a sequence of left/right turns.

**Reach for it when:** the input IS a tree (traversals, depth, paths, views), or you need ordered operations with a hand-rolled structure (BST iterator, validate BST, kth smallest). In Python, prefer `SortedList`/`bisect` over hand-rolled BSTs unless the problem demands a tree.

**Avoid when:** you only need sorted storage (SortedList is simpler and balanced by construction) or prefix queries (Trie).

| Operation (balanced BST) | Cost |
|---|---|
| search / insert / delete | O(log n) |
| inorder walk (sorted output) | O(n) |
| height of degenerate tree | O(n) — the trap |

:::idea The four walks, in one line each
**Preorder** node→left→right (copy/serialize). **Inorder** left→node→right (BST = sorted!). **Postorder** left→right→node (delete/aggregate up). **Level order** = BFS with a deque. Recursive DFS is three lines; iterative uses an explicit stack.
:::

**Seen in:** Maximum Depth (LC 104), Validate BST (LC 98), Kth Smallest in BST (LC 230), Lowest Common Ancestor (LC 236/235), Binary Tree Level Order (LC 102), Serialize/Deserialize (LC 297), BST Iterator (LC 173).""",
"code": {"title": "Tree node, walks, and the BST rule", "src": """class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def inorder(root):                 # left, node, right
    if not root: return []
    return inorder(root.left) + [root.val] + inorder(root.right)

def preorder(root):                # node, left, right
    if not root: return []
    return [root.val] + preorder(root.left) + preorder(root.right)

def postorder(root):               # left, right, node
    if not root: return []
    return postorder(root.left) + postorder(root.right) + [root.val]

def depth(root):
    if not root: return 0
    return 1 + max(depth(root.left), depth(root.right))

# Validate BST — carry (min, max) bounds DOWN, not just parent checks:
def is_bst(root, lo=float('-inf'), hi=float('inf')):
    if not root: return True
    if not lo < root.val < hi: return False
    return (is_bst(root.left, lo, root.val) and
            is_bst(root.right, root.val, hi))

# Kth smallest in BST — inorder walk, stop at k:
def kth_smallest(root, k):
    st, cur = [], root
    while cur or st:
        while cur:
            st.append(cur); cur = cur.left
        cur = st.pop()
        k -= 1
        if k == 0: return cur.val
        cur = cur.right

# Search in a BST — one turn per level:
def bst_search(root, target):
    while root and root.val != target:
        root = root.left if target < root.val else root.right
    return root
""",
},
},
]
