import json, random, itertools, math, collections, heapq, bisect, sys, signal, traceback, copy
from functools import lru_cache
sys.setrecursionlimit(20000)
SRCS = dict(json.load(open(sys.argv[1])))
random.seed(7)

class ListNode:
    def __init__(self, val=0, next=None): self.val = val; self.next = next
class TreeNode:
    def __init__(self, val=0, left=None, right=None): self.val = val; self.left = left; self.right = right

def mk_list(a):
    d = ListNode(); c = d
    for x in a: c.next = ListNode(x); c = c.next
    return d.next
def to_list(h, lim=10000):
    out = []
    while h and lim: out.append(h.val); h = h.next; lim -= 1
    return out
def mk_tree(vals):  # level order with None
    if not vals or vals[0] is None: return None
    it = iter(vals); root = TreeNode(next(it)); q = collections.deque([root])
    while q:
        n = q.popleft()
        for side in ('left', 'right'):
            try: v = next(it)
            except StopIteration: return root
            if v is not None: c = TreeNode(v); setattr(n, side, c); q.append(c)
    return root
def rand_tree(n, lo=-10, hi=10):
    if n == 0: return None
    vals = [random.randint(lo, hi) for _ in range(n)]
    root = TreeNode(vals[0]); nodes = [root]
    for v in vals[1:]:
        while True:
            p = random.choice(nodes); side = random.choice(('left', 'right'))
            if getattr(p, side) is None: c = TreeNode(v); setattr(p, side, c); nodes.append(c); break
    return root
def inorder(t): return inorder(t.left) + [t.val] + inorder(t.right) if t else []
def preorder(t): return [t.val] + preorder(t.left) + preorder(t.right) if t else []
def nodes_of(t): return nodes_of(t.left) + [t] + nodes_of(t.right) if t else []
def tree_eq(a, b):
    if not a or not b: return a is b
    return a.val == b.val and tree_eq(a.left, b.left) and tree_eq(a.right, b.right)

RESULTS = []
class Timeout(Exception): pass
def _alarm(*_): raise Timeout()
if hasattr(signal, "SIGALRM"):
    signal.signal(signal.SIGALRM, _alarm)
    def _set_alarm(s): signal.alarm(s)
else:  # Windows: SIGALRM unavailable; no hard timeout, tests still run
    def _set_alarm(s): pass

def load(key, extra=None):
    ns = {'ListNode': ListNode, 'TreeNode': TreeNode, '__name__': 'snip'}
    if extra: ns.update(extra)
    exec(compile(SRCS[key], key, 'exec'), ns)
    return ns

def run(key, fn, note=''):
    """fn(ns) -> None or raise AssertionError(msg)"""
    if key not in SRCS: RESULTS.append((key, 'MISSING', '')); return
    _set_alarm(20)
    try:
        ns = load(key)
        fn(ns)
        RESULTS.append((key, 'PASS', note))
    except AssertionError as e:
        RESULTS.append((key, 'FAIL', str(e)[:400]))
    except Timeout:
        RESULTS.append((key, 'TIMEOUT', ''))
    except Exception as e:
        RESULTS.append((key, 'ERROR', type(e).__name__ + ': ' + str(e)[:300] + ' @' + traceback.format_exc().strip().splitlines()[-3][:150]))
    finally:
        _set_alarm(0)

def eq(got, exp, ctx):
    if got != exp: raise AssertionError(f'{ctx}: got {got!r} expected {exp!r}')
def close(got, exp, ctx, tol=1e-6):
    if got is None or abs(got - exp) > tol: raise AssertionError(f'{ctx}: got {got!r} expected {exp!r}')
def diff(f, gen, ref, n=300, cmp=None, name=''):
    for _ in range(n):
        args = gen()
        exp = ref(*copy.deepcopy(args))
        got = f(*copy.deepcopy(args))
        ok = cmp(got, exp, args) if cmp else got == exp
        if not ok: raise AssertionError(f'{name}{args!r}: got {got!r} expected {exp!r}')
ri = random.randint
def arr(n=8, lo=-5, hi=5, mn=0): return [ri(lo, hi) for _ in range(ri(mn, n))]


# ---- examples added or replaced in the 2026-12 review (brute-force references) ----
def t_me(ns):
    f = ns['maxEvents']
    def ref(ev):
        match = {}
        def aug(i, seen):
            for d in range(ev[i][0], ev[i][1] + 1):
                if d not in seen:
                    seen.add(d)
                    if d not in match or aug(match[d], seen): match[d] = i; return True
            return False
        return sum(aug(i, set()) for i in range(len(ev)))
    for _ in range(400):
        ev = [(lambda s: [s, ri(s, s + 3)])(ri(1, 8)) for _ in range(ri(1, 8))]
        eq(f(copy.deepcopy(ev)), ref(ev), f'maxEvents {ev}')
def t_sd(ns):
    f = ns['sumOfDistancesInTree']
    for _ in range(300):
        n = ri(1, 12); edges = [[i, ri(0, i - 1)] for i in range(1, n)]; random.shuffle(edges)
        adj = collections.defaultdict(list)
        for u, v in edges: adj[u].append(v); adj[v].append(u)
        exp = []
        for s0 in range(n):
            d = {s0: 0}; q = collections.deque([s0])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if v not in d: d[v] = d[u] + 1; q.append(v)
            exp.append(sum(d.values()))
        eq(f(n, edges), exp, f'sumDist {n} {edges}')
def t_cs(ns):
    f = ns['countSpecialNumbers']; acc = 0
    for x in range(1, 3001):
        acc += len(set(str(x))) == len(str(x)); eq(f(x), acc, f'countSpecial {x}')
def t_cw(ns):
    f = ns['find_all_concatenated_words']
    def ref(words):
        S = set(words); out = []
        for w in words:
            def can(s, k):
                if not s: return k >= 2
                return any(s[:i] in S and not (k == 0 and i == len(w)) and can(s[i:], k + 1) for i in range(1, len(s) + 1))
            if w and can(w, 0): out.append(w)
        return sorted(out)
    for _ in range(300):
        words = list({''.join(random.choice('ab') for _ in range(ri(1, 6))) for _ in range(ri(1, 8))})
        eq(sorted(f(words)), ref(words), f'concat {words}')
def t_sm(ns):
    f = ns['sum_of_multiples']
    for n in range(1, 1500): eq(f(n), sum(x for x in range(1, n + 1) if x % 3 == 0 or x % 5 == 0 or x % 7 == 0), f'summult {n}')
def t_ra(ns):
    f = ns['rectangleArea']
    for _ in range(300):
        rs_ = [(lambda x, y: [x, y, x + ri(0, 4), y + ri(0, 4)])(ri(0, 6), ri(0, 6)) for _ in range(ri(1, 5))]
        eq(f(rs_), len({(x, y) for x1, y1, x2, y2 in rs_ for x in range(x1, x2) for y in range(y1, y2)}), f'rect {rs_}')
def t_ph(ns):
    f = ns['minCostII']
    for _ in range(300):
        n, k = ri(1, 5), ri(2, 4); c = [[ri(1, 9) for _ in range(k)] for _ in range(n)]
        eq(f(c), min(sum(c[i][x] for i, x in enumerate(cols)) for cols in itertools.product(range(k), repeat=n) if all(a != b for a, b in zip(cols, cols[1:]))), f'paint {c}')
def t_cp(ns):
    f = ns['is_convex']
    for _ in range(300):
        pts = sorted({(ri(0, 20), ri(0, 20)) for _ in range(ri(3, 12))}); cr = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
        lo, up = [], []
        for p in pts:
            while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
            lo.append(p)
        for p in reversed(pts):
            while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
            up.append(p)
        h = lo[:-1] + up[:-1]
        if len(h) < 3: continue
        eq(f(h), True, f'convex {h}')
        cx_, cy_ = sum(x for x, _ in h) / len(h), sum(y for _, y in h) / len(h)
        eq(f(h[:1] + [(cx_, cy_)] + h[1:]), False, f'dented {h}')
def valid_ref2(s0):
    while any(p in s0 for p in ('()', '[]', '{}')):
        for p in ('()', '[]', '{}'): s0 = s0.replace(p, '')
    return s0 == ''
def t_decode(ns):
    import re as _re
    f = ns['decode_string']
    def gen(d=0):
        out = ''
        for _ in range(ri(1, 3)):
            out += (str(ri(1, 12)) + '[' + gen(d + 1) + ']') if d < 3 and random.random() < .4 else random.choice('abc') * ri(1, 2)
        return out
    for _ in range(500):
        s0 = gen(); r = s0
        while '[' in r: r = _re.sub(r'(\d+)\[([a-z]*)\]', lambda m: m.group(2) * int(m.group(1)), r)
        eq(f(s0), r, f'decode {s0}')
def t_calc(ns):
    import re as _re
    f = ns['calculate']
    for _ in range(2000):
        parts = [str(ri(0, 300))]
        for _ in range(ri(0, 5)):
            op = random.choice('+-*/'); parts += [op, str(ri(1, 50) if op == '/' else ri(0, 300))]
        s0 = ''.join(p + ' ' * ri(0, 2) for p in parts)
        toks = _re.findall(r'\d+|[-+*/]', s0); terms = [int(toks[0])]
        for i in range(1, len(toks), 2):
            op, v = toks[i], int(toks[i + 1])
            if op == '+': terms.append(v)
            elif op == '-': terms.append(-v)
            elif op == '*': terms[-1] *= v
            else: terms[-1] = int(terms[-1] / v)
        eq(f(s0), sum(terms), f'calc {s0}')
def t_spiral(ns):
    f = ns['spiral_order']
    for _ in range(300):
        m = [[ri(0, 9) for _ in range(ri(1, 5))]] ; m = [[ri(0, 9) for _ in range(len(m[0]))] for _ in range(ri(1, 5))]
        exp, mm = [], [r[:] for r in m]
        while mm and mm[0]: exp += mm.pop(0); mm = [list(r) for r in zip(*mm)][::-1]
        eq(f(m), exp, f'spiral {m}')
def t_rot(ns):
    for _ in range(200):
        n = ri(1, 6); m = [[ri(0, 9) for _ in range(n)] for _ in range(n)]; b = [r[:] for r in m]; ns['rotate'](b)
        eq(b, [list(r) for r in zip(*m[::-1])], f'rotate {m}')
def t_sz(ns):
    for _ in range(500):
        R_, C_ = ri(1, 5), ri(1, 5); m = [[random.choice([0, 1, 2, 3]) for _ in range(C_)] for _ in range(R_)]
        zr = {r for r in range(R_) for c in range(C_) if m[r][c] == 0}; zc = {c for r in range(R_) for c in range(C_) if m[r][c] == 0}
        b = [r[:] for r in m]; ns['set_zeroes'](b)
        eq(b, [[0 if r in zr or c in zc else m[r][c] for c in range(C_)] for r in range(R_)], f'zeroes {m}')

# ---------------- A ----------------
def two_sum_ref(a, t):
    return any(a[i] + a[j] == t for i in range(len(a)) for j in range(i + 1, len(a)))
def gen_sorted_t(): a = sorted(arr(9)); return (a, ri(-10, 10))
def chk_pair(base):
    def c(got, exp, args):
        a, t = args
        if not exp: return got == []
        return len(got) == 2 and got[0] < got[1] and a[got[0] - base] + a[got[1] - base] == t
    return c
run('A1/T', lambda ns: diff(ns['two_sum_sorted'], gen_sorted_t, two_sum_ref, cmp=lambda g, e, a: chk_pair(0)(g, e, a)))
run('A1/e0', lambda ns: diff(ns['two_sum_ii'], gen_sorted_t, two_sum_ref, cmp=lambda g, e, a: (chk_pair(1)(g, e, a)) if not e else (len(g) == 2 and a[0][g[0]-1] + a[0][g[1]-1] == a[1] and g[0] < g[1])))
def pal_ref(s): t = [c.lower() for c in s if c.isalnum()]; return t == t[::-1]
run('A1/e1', lambda ns: diff(ns['is_palindrome'], lambda: (''.join(random.choice('aAb, 1') for _ in range(ri(0, 8))),), pal_ref))
def dedupe_chk(fname):
    def f(ns):
        for _ in range(300):
            a = sorted(arr(10, 0, 4)); b = a[:]; k = ns[fname](b); exp = sorted(set(a))
            eq(b[:k], exp, f'{fname}({a})')
    return f
run('A2/T', dedupe_chk('dedupe')); run('A2/e0', dedupe_chk('remove_duplicates'))
def mz(ns):
    for _ in range(300):
        a = arr(9, 0, 3); b = a[:]; ns['move_zeroes'](b)
        eq(b, [x for x in a if x] + [0] * a.count(0), f'move_zeroes({a})')
run('A2/e1', mz)
def sc(ns):
    for _ in range(300):
        a = arr(10, 0, 2); b = a[:]; ns['sort_colors'](b); eq(b, sorted(a), f'sort_colors({a})')
run('A3/e0', sc)
def twp(ns):
    for _ in range(300):
        a = arr(10, 0, 6); p = ri(0, 6); b = a[:]; ns['three_way_partition'](b, p)
        exp = [x for x in a if x < p] + [x for x in a if x == p]
        ok = sorted(b) == sorted(a) and all((x < p) for x in b[:len([x for x in a if x < p])]) and b[len([x for x in a if x < p]):len(exp)] == [p] * a.count(p)
        if not ok: raise AssertionError(f'{a},{p}->{b}')
run('A3/e1', twp)
def mk_cycle(n, pos):
    nodes = [ListNode(i) for i in range(n)]
    for i in range(n - 1): nodes[i].next = nodes[i + 1]
    if pos >= 0 and n: nodes[-1].next = nodes[pos]
    return (nodes[0] if n else None), (nodes[pos] if pos >= 0 and n else None)
def cyc(fname):
    def f(ns):
        for n in range(0, 9):
            for pos in range(-1, n):
                h, e = mk_cycle(n, pos)
                if ns[fname](h) is not e: raise AssertionError(f'n={n} pos={pos}')
    return f
run('A4/T', cyc('cycle_entry')); run('A4/e0', cyc('detect_cycle'))
def fd(ns):
    for _ in range(300):
        n = ri(1, 8); d = ri(1, n); a = list(range(1, n + 1)) + [d] * ri(1, 3)
        a = a[:n + 1] if len(a) > n + 1 else a
        # LC: n+1 numbers in [1,n], one repeated (possibly several times)
        a = [x for x in range(1, n + 1)]; k = ri(1, n); a.append(k)
        for _ in range(ri(0, 2)):
            idx = ri(0, len(a) - 1)
            if a[idx] != k and a.count(a[idx]) == 1: a[idx] = k
        random.shuffle(a); eq(ns['find_duplicate'](a[:]), k, f'find_duplicate({a})')
run('A4/e1', fd)
run('A5/e0', lambda ns: [eq(ns['middle_node'](mk_list(list(range(n)))).val, n // 2, f'middle n={n}') for n in range(1, 10)])
def rnfe(ns):
    for n in range(1, 9):
        for k in range(1, n + 1):
            a = list(range(n)); exp = a[:n - k] + a[n - k + 1:]
            eq(to_list(ns['remove_nth_from_end'](mk_list(a), k)), exp, f'remove {k} from {a}')
run('A5/e1', rnfe)
run('A6/e0', lambda ns: diff(ns['find_max_average'], lambda: (lambda a: (a, ri(1, len(a))))(arr(8, -5, 5, 1)), lambda a, k: max(sum(a[i:i + k]) / k for i in range(len(a) - k + 1)), cmp=lambda g, e, a: abs(g - e) < 1e-9))
run('A6/e1', lambda ns: diff(ns['first_negative'], lambda: (lambda a: (a, ri(1, len(a))))(arr(8, -5, 5, 1)), lambda a, k: [next((x for x in a[i:i + k] if x < 0), 0) for i in range(len(a) - k + 1)]))
def lls_ref(s):
    return max([j - i for i in range(len(s) + 1) for j in range(i, len(s) + 1) if len(set(s[i:j])) == j - i] or [0])
run('A7/e0', lambda ns: diff(ns['length_of_longest_substring'], lambda: (''.join(random.choice('abcd ') for _ in range(ri(0, 10))),), lls_ref))
def msl_ref(t, a):
    best = [j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if sum(a[i:j]) >= t]
    return min(best) if best else 0
run('A7/e1', lambda ns: diff(ns['min_subarray_len'], lambda: (ri(1, 15), arr(8, 1, 5)), msl_ref))
def mw_ref(s, t):
    need = collections.Counter(t); best = ''
    if not t: return ''
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if not (need - collections.Counter(s[i:j])):
                if not best or j - i < len(best): best = s[i:j]
                break
    return best
run('A8/e0', lambda ns: diff(ns['min_window'], lambda: (''.join(random.choice('abc') for _ in range(ri(0, 9))), ''.join(random.choice('abc') for _ in range(ri(1, 3)))), mw_ref, cmp=lambda g, e, a: len(g) == len(e) and (not g or not (collections.Counter(a[1]) - collections.Counter(g)))))
run('A8/e1', lambda ns: diff(ns['find_anagrams'], lambda: (''.join(random.choice('ab') for _ in range(ri(0, 9))), ''.join(random.choice('ab') for _ in range(ri(1, 3)))), lambda s, p: [i for i in range(len(s) - len(p) + 1) if sorted(s[i:i + len(p)]) == sorted(p)]))
mwr = lambda a, k: [max(a[i:i + k]) for i in range(len(a) - k + 1)]
gak = lambda: (lambda a: (a, ri(1, len(a))))(arr(9, -5, 5, 1))
run('A9/T', lambda ns: diff(ns['max_window'], gak, mwr)); run('A9/e0', lambda ns: diff(ns['max_sliding_window'], gak, mwr))
def ss_ref(a, k):
    b = [j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if sum(a[i:j]) >= k]
    return min(b) if b else -1
run('A9/e1', lambda ns: diff(ns['shortest_subarray'], lambda: (arr(8, -5, 6, 1), ri(1, 10)), ss_ref, n=500))
run('A10/T', lambda ns: diff(ns['next_greater'], lambda: (arr(9),), lambda a: [next((y for y in a[i + 1:] if y > a[i]), -1) for i in range(len(a))]))
run('A10/e0', lambda ns: diff(ns['daily_temperatures'], lambda: (arr(9, 30, 40),), lambda a: [next((j - i for j in range(i + 1, len(a)) if a[j] > a[i]), 0) for i in range(len(a))]))
run('A10/e1', lambda ns: diff(ns['largest_rectangle_area'], lambda: (arr(8, 0, 6, 1),), lambda h: max(min(h[i:j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h) + 1))))
csk = lambda a, k: sum(1 for i in range(len(a)) for j in range(i + 1, len(a) + 1) if sum(a[i:j]) == k)
run('A11/T', lambda ns: diff(ns['count_subarrays'], lambda: (arr(8, -3, 3), ri(-3, 3)), csk))
run('A11/e0', lambda ns: diff(ns['subarray_sum'], lambda: (arr(8, -3, 3), ri(-3, 3)), csk))
run('A11/e1', lambda ns: diff(ns['find_max_length'], lambda: (arr(10, 0, 1),), lambda a: max([j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if 2 * sum(a[i:j]) == j - i] or [0])))
def cp_ref(trips, cap):
    load = collections.Counter()
    for n, f, t in trips:
        for x in range(f, t): load[x] += n
    return all(v <= cap for v in load.values())
run('A12/e0', lambda ns: diff(ns['car_pooling'], lambda: ([(lambda f: [ri(1, 4), f, ri(f + 1, 10)])(ri(0, 8)) for _ in range(ri(1, 5))], ri(1, 8)), cp_ref))
def cfb_ref(b, n):
    r = [0] * n
    for f, l, s in b:
        for i in range(f - 1, l): r[i] += s
    return r
run('A12/e1', lambda ns: diff(ns['corp_flight_bookings'], lambda: (lambda n: ([(lambda f: [f, ri(f, n), ri(1, 9)])(ri(1, n)) for _ in range(ri(1, 5))], n))(ri(1, 6)), cfb_ref))
def cs(ns):
    for _ in range(200):
        n = ri(1, 8); a = list(range(1, n + 1)); random.shuffle(a); eq(ns['cyclic_sort'](a[:]), sorted(a), f'cyclic_sort({a})')
run('A13/T', cs)
def gen_dups():
    n = ri(1, 8); a = []
    pool = list(range(1, n + 1)); random.shuffle(pool)
    for x in pool:
        if len(a) < n: a.append(x)
        if len(a) < n and random.random() < 0.3: a.append(x)
    while len(a) < n: a.append(ri(1, n)); a = [x for x in a if a.count(x) <= 2]
    random.shuffle(a); return (a,)
run('A13/e0', lambda ns: diff(ns['find_duplicates'], gen_dups, lambda a: sorted(x for x, c in collections.Counter(a).items() if c == 2), cmp=lambda g, e, a: sorted(g) == e))
def gen_mis():
    n = ri(2, 9); a = list(range(1, n + 1)); m = ri(1, n); d = ri(1, n)
    while d == m: d = ri(1, n)
    a[a.index(m)] = d; random.shuffle(a); return (a,)
run('A13/e1', lambda ns: diff(ns['find_error_nums'], gen_mis, lambda a: [next(x for x in a if a.count(x) == 2), next(x for x in range(1, len(a) + 1) if x not in a)]))
run('A14/T', lambda ns: [eq(to_list(ns['reverse'](mk_list(list(range(n))))), list(range(n))[::-1], f'n={n}') for n in range(0, 7)])
run('A14/e0', lambda ns: [eq(to_list(ns['reverse_list'](mk_list(list(range(n))))), list(range(n))[::-1], f'n={n}') for n in range(0, 7)])
def rkg(ns):
    for n in range(0, 10):
        for k in range(1, 5):
            a = list(range(n)); exp = []
            for i in range(0, n, k):
                ch = a[i:i + k]; exp += ch[::-1] if len(ch) == k else ch
            eq(to_list(ns['reverse_k_group'](mk_list(a), k)), exp, f'{a},k={k}')
run('A14/e1', rkg)
def rl(ns):
    for n in range(0, 9):
        a = list(range(n)); h = mk_list(a); r = ns['reorder_list'](h)
        exp = []; i, j = 0, n - 1
        while i <= j:
            exp.append(i);
            if i != j: exp.append(j)
            i += 1; j -= 1
        eq(to_list(h), exp, f'n={n}')
run('A15/e0', rl)
run('A15/e1', lambda ns: diff(lambda a, b: to_list(ns['merge_two_lists'](mk_list(a), mk_list(b))), lambda: (sorted(arr(5)), sorted(arr(5))), lambda a, b: sorted(a + b)))
def gen_maj():
    n = ri(1, 9); m = ri(0, 3); a = [m] * (n // 2 + 1) + [ri(0, 3) for _ in range(n - n // 2 - 1)]; random.shuffle(a); return (a,)
run('A16/e0', lambda ns: diff(ns['majority_element'], gen_maj, lambda a: collections.Counter(a).most_common(1)[0][0]))
run('A16/e1', lambda ns: diff(ns['majority_element_ii'], lambda: (arr(10, 0, 3),), lambda a: sorted(x for x, c in collections.Counter(a).items() if c > len(a) // 3), cmp=lambda g, e, a: sorted(g) == e))
run('A17/e0', lambda ns: diff(ns['max_sub_array'], lambda: (arr(8, -5, 5, 1),), lambda a: max(sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))))
run('A17/e1', lambda ns: diff(ns['max_product'], lambda: (arr(7, -3, 3, 1),), lambda a: max(math.prod(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))))
run('A18/e0', lambda ns: diff(ns['product_except_self'], lambda: (arr(7, -3, 3, 2),), lambda a: [math.prod(a[:i] + a[i + 1:]) for i in range(len(a))]))
def candy_ref(r):
    n = len(r); c = [1] * n; ch = True
    while ch:
        ch = False
        for i in range(n):
            if i > 0 and r[i] > r[i - 1] and c[i] <= c[i - 1]: c[i] = c[i - 1] + 1; ch = True
            if i < n - 1 and r[i] > r[i + 1] and c[i] <= c[i + 1]: c[i] = c[i + 1] + 1; ch = True
    return sum(c)
run('A18/e1', lambda ns: diff(ns['candy'], lambda: (arr(8, 0, 4, 1),), candy_ref))
def merge_ref(iv):
    pts = sorted(map(list, iv)); out = []
    for s, e in pts:
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out
gen_iv = lambda: ([(lambda s: [s, ri(s, s + 4)])(ri(0, 10)) for _ in range(ri(0, 6))],)
run('A19/T', lambda ns: diff(ns['merge'], gen_iv, merge_ref, cmp=lambda g, e, a: [list(x) for x in g] == e))
run('A19/e0', lambda ns: diff(ns['merge'], gen_iv, merge_ref, cmp=lambda g, e, a: [list(x) for x in g] == e))
run('A19/e1', lambda ns: diff(ns['insert'], lambda: (merge_ref(gen_iv()[0]), (lambda s: [s, ri(s, s + 4)])(ri(0, 12))), lambda iv, nw: merge_ref(iv + [nw]), cmp=lambda g, e, a: [list(x) for x in g] == e))
def rooms_ref(iv):
    ev = sorted([(s, 1) for s, e in iv] + [(e, -1) for s, e in iv], key=lambda x: (x[0], x[1]))
    c = b = 0
    for _, d in ev: c += d; b = max(b, c)
    return b
gen_mt = lambda: ([(lambda s: [s, ri(s + 1, s + 5)])(ri(0, 10)) for _ in range(ri(0, 6))],)
run('A20/e0', lambda ns: diff(ns['min_meeting_rooms'], gen_mt, rooms_ref))
def sky_ref(b):
    xs = sorted(set([x for l, r, h in b for x in (l, r)])); out = []
    for x in xs:
        h = max([hh for l, r, hh in b if l <= x < r] or [0])
        if not out or out[-1][1] != h: out.append([x, h])
    return out
run('A20/e1', lambda ns: diff(ns['get_skyline'], lambda: (sorted([(lambda l: [l, ri(l + 1, l + 5), ri(1, 6)])(ri(0, 8)) for _ in range(ri(1, 5))]),), sky_ref, cmp=lambda g, e, a: [list(x) for x in g] == e))
# ---------------- B ----------------
run('B1/T', lambda ns: diff(ns['lower_bound'], lambda: (sorted(arr(8)), ri(-6, 6)), lambda a, x: bisect.bisect_left(a, x)))
run('B1/e0', lambda ns: diff(ns['search_insert'], lambda: (sorted(set(arr(8))), ri(-6, 6)), lambda a, x: bisect.bisect_left(a, x)))
def fbv(ns):
    for n in range(1, 30):
        for bad in range(1, n + 1):
            ns['isBadVersion'] = lambda v, b=bad: v >= b
            eq(ns['first_bad_version'](n), bad, f'n={n} bad={bad}')
run('B1/e1', fbv)
def gen_rot():
    a = sorted(set(arr(8, -9, 9, 1))); r = ri(0, len(a) - 1); return (a[r:] + a[:r], ri(-10, 10))
run('B2/e0', lambda ns: diff(ns['search'], gen_rot, lambda a, t: a.index(t) if t in a else -1))
run('B2/e1', lambda ns: diff(ns['find_min'], lambda: (gen_rot()[0],), min))
def koko_ref(p, h): return next(k for k in range(1, max(p) + 1) if sum(-(-x // k) for x in p) <= h)
run('B3/T', lambda ns: diff(lambda p, h: ns['min_feasible'](1, max(p), lambda k: sum(-(-x // k) for x in p) <= h), lambda: (lambda p: (p, ri(len(p), len(p) + 6)))(arr(5, 1, 12, 1)), koko_ref))
run('B3/e0', lambda ns: diff(ns['min_eating_speed'], lambda: (lambda p: (p, ri(len(p), len(p) + 6)))(arr(5, 1, 12, 1)), koko_ref))
def ship_ref(w, d):
    for cap in range(max(w), sum(w) + 1):
        days, cur = 1, 0
        for x in w:
            if cur + x > cap: days += 1; cur = 0
            cur += x
        if days <= d: return cap
run('B3/e1', lambda ns: diff(ns['ship_within_days'], lambda: (lambda w: (w, ri(1, len(w))))(arr(7, 1, 9, 1)), ship_ref))
def med_ref(a, b):
    c = sorted(a + b); n = len(c); return c[n // 2] if n % 2 else (c[n // 2 - 1] + c[n // 2]) / 2
run('B4/e0', lambda ns: diff(ns['find_median_sorted_arrays'], lambda: (sorted(arr(5)), sorted(arr(5, mn=1))), med_ref, cmp=lambda g, e, a: abs(g - e) < 1e-9))
run('B4/e1', lambda ns: diff(ns['kth'], lambda: (lambda a, b: (a, b, ri(1, len(a) + len(b))))(sorted(arr(5)), sorted(arr(5, mn=1))), lambda a, b, k: sorted(a + b)[k - 1]))
def peak_chk(g, e, args):
    a = args[0]; i = g
    return 0 <= i < len(a) and (i == 0 or a[i] > a[i - 1]) and (i == len(a) - 1 or a[i] > a[i + 1])
def gen_peak():
    a = arr(8, 0, 9, 1)
    for i in range(1, len(a)):
        if a[i] == a[i - 1]: a[i] += 1  # no equal neighbours (LC guarantee)
    return (a,)
run('B5/e0', lambda ns: diff(ns['find_peak'], gen_peak, lambda a: None, cmp=peak_chk))
def gen_single():
    xs = random.sample(range(0, 20), ri(1, 5)); s = random.choice(xs); a = sorted(xs + [x for x in xs if x != s]); return (a,)
run('B5/e1', lambda ns: diff(ns['single_non_duplicate'], gen_single, lambda a: next(x for x in a if a.count(x) == 1)))
run('B6/e0', lambda ns: diff(ns['find_kth_largest'], lambda: (lambda a: (a, ri(1, len(a))))(arr(9, -5, 5, 1)), lambda a, k: sorted(a)[-k]))
def gen_topk():
    while True:
        a = arr(12, 0, 4, 1); c = collections.Counter(a).most_common(); k = ri(1, len(c))
        if k == len(c) or c[k - 1][1] > c[k][1]: return (a, k)
topk_ref = lambda a, k: sorted(x for x, _ in collections.Counter(a).most_common(k))
run('B6/e1', lambda ns: diff(ns['top_k_frequent'], gen_topk, topk_ref, cmp=lambda g, e, a: sorted(g) == e))
run('B7/e0', lambda ns: diff(ns['reverse_pairs'], lambda: (arr(8, -6, 6),), lambda a: sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > 2 * a[j])))
csmall = lambda a: [sum(1 for y in a[i + 1:] if y < a[i]) for i in range(len(a))]
run('B7/e1', lambda ns: diff(ns['count_smaller'], lambda: (arr(8, -4, 4),), csmall))
run('B8/e0', lambda ns: diff(ns['three_sum'], lambda: (arr(8, -4, 4),), lambda a: sorted(set(tuple(sorted(t)) for t in itertools.combinations(a, 3) if sum(t) == 0)), cmp=lambda g, e, a: sorted(tuple(sorted(t)) for t in g) == e))
run('B8/e1', lambda ns: diff(ns['two_sum'], gen_sorted_t, two_sum_ref, cmp=lambda g, e, a: (g in ([], None, [-1, -1])) if not e else (len(g) == 2 and a[0][g[0]-1] + a[0][g[1]-1] == a[1])))
def cal(ns):
    for _ in range(200):
        c = ns['MyCalendar'](); booked = []
        for _ in range(8):
            s = ri(0, 20); e = s + ri(1, 5)
            exp = all(e <= bs or s >= be for bs, be in booked)
            if exp: booked.append((s, e))
            eq(c.book(s, e), exp, f'book {s},{e} after {booked}')
run('B9/e0', cal)
def swm_ref(a, k):
    out = []
    for i in range(len(a) - k + 1):
        w = sorted(a[i:i + k]); out.append(float(w[k // 2]) if k % 2 else (w[k // 2 - 1] + w[k // 2]) / 2)
    return out
run('B9/e1', lambda ns: diff(ns['median_sliding_window'], gak, swm_ref))
run('B10/e0', lambda ns: diff(ns['array_rank_transform'], lambda: (arr(8, -3, 3),), lambda a: [sorted(set(a)).index(x) + 1 for x in a]))
def seg(ns):
    for _ in range(100):
        a = arr(8, -5, 5, 1); st = ns['SegTree'](a[:])
        for _ in range(20):
            if random.random() < 0.5: i = ri(0, len(a) - 1); v = ri(-5, 5); a[i] = v; st.update(i, v)
            else: l = ri(0, len(a)); r = ri(l, len(a)); eq(st.query(l, r), sum(a[l:r]), f'query[{l},{r}) on {a}')
run('B11/T', seg)
def na(ns):
    for _ in range(100):
        a = arr(8, -5, 5, 1); st = ns['NumArray'](a[:])
        for _ in range(20):
            if random.random() < 0.5: i = ri(0, len(a) - 1); v = ri(-5, 5); a[i] = v; st.update(i, v)
            else: l = ri(0, len(a) - 1); r = ri(l, len(a) - 1); eq(st.sumRange(l, r), sum(a[l:r + 1]), f'sumRange[{l},{r}] on {a}')
run('B11/e0', na)
def fs_ref(pos):
    sq = []; out = []; best = 0
    for l, s in pos:
        h = max([hh for ll, rr, hh in sq if ll < l + s and l < rr] or [0]) + s
        sq.append((l, l + s, h)); best = max(best, h); out.append(best)
    return out
run('B11/e1', lambda ns: diff(ns['falling_squares'], lambda: ([[ri(0, 10), ri(1, 4)] for _ in range(ri(1, 6))],), fs_ref))
def bit(ns):
    for _ in range(100):
        n = ri(1, 10); a = [0] * (n + 1); b = ns['BIT'](n)
        for _ in range(20):
            if random.random() < 0.5: i = ri(1, n); v = ri(-5, 5); a[i] += v; b.add(i, v)
            else: l = ri(1, n); r = ri(l, n); eq(b.range(l, r), sum(a[l:r + 1]), f'range({l},{r})'); eq(b.prefix(r), sum(a[1:r + 1]), 'prefix')
run('B12/T', bit)
run('B12/e0', lambda ns: diff(ns['count_smaller'], lambda: (arr(8, -4, 4),), csmall))
def csai_ref(ins):
    cur = []; cost = 0
    for x in ins:
        cost += min(sum(1 for y in cur if y < x), sum(1 for y in cur if y > x)); cur.append(x)
    return cost % (10 ** 9 + 7)
run('B12/e1', lambda ns: diff(ns['create_sorted_array'], lambda: (arr(9, 1, 6, 1),), csai_ref))
# ---------------- C ----------------
run('C1/T', lambda ns: diff(ns['k_largest'], lambda: (lambda a: (a, ri(1, len(a))))(arr(9, -5, 5, 1)), lambda a, k: sorted(a)[-k]))
def kl(ns):
    for _ in range(200):
        k = ri(1, 4); init = arr(5); obj = ns['KthLargest'](k, init[:]); cur = init[:]
        for _ in range(6):
            x = ri(-5, 5); cur.append(x); got = obj.add(x)
            if len(cur) >= k: eq(got, sorted(cur)[-k], f'k={k} init={init} cur={cur}')
run('C1/e0', kl)
run('C1/e1', lambda ns: diff(ns['topKFrequent'], gen_topk, topk_ref, cmp=lambda g, e, a: sorted(g) == e))
run('C2/T', lambda ns: diff(ns['merge_k'], lambda: ([sorted(arr(4)) for _ in range(ri(0, 4))],), lambda ls: sorted(sum(ls, []))))
run('C2/e0', lambda ns: diff(lambda ls: to_list(ns['mergeKLists']([mk_list(l) for l in ls])), lambda: ([sorted(arr(4)) for _ in range(ri(0, 4))],), lambda ls: sorted(sum(ls, []))))
def gen_mat():
    n = ri(1, 4); m = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n): m[i][j] = max(m[i - 1][j] if i else 0, m[i][j - 1] if j else 0) + ri(0, 3)
    return (m, ri(1, n * n))
run('C2/e1', lambda ns: diff(ns['kthSmallest'], gen_mat, lambda m, k: sorted(sum(m, []))[k - 1]))
def medchk(cls, add, med):
    def f(ns):
        for _ in range(100):
            o = ns[cls](); cur = []
            for _ in range(10):
                x = ri(-9, 9); cur.append(x); getattr(o, add)(x); s = sorted(cur); n = len(s)
                close(getattr(o, med)(), s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2, f'{cur}')
    return f
run('C3/T', medchk('Median', 'add', 'median')); run('C3/e0', medchk('MedianFinder', 'addNum', 'findMedian'))
run('C3/e1', lambda ns: diff(ns['slidingWindowMedian'], gak, swm_ref, cmp=lambda g, e, a: len(g) == len(e) and all(abs(x - y) < 1e-9 for x, y in zip(g, e))))
def sc3_ref(cs):
    best = 0
    for r in range(len(cs) + 1):
        for sub in itertools.combinations(cs, r):
            t = 0; ok = True
            for d, l in sorted(sub, key=lambda x: x[1]):
                t += d
                if t > l: ok = False; break
            if ok: best = max(best, r)
    return best
gen_courses = lambda: ([[ri(1, 5), ri(1, 12)] for _ in range(ri(0, 6))],)
run('C4/e0', t_me)
def reorg_chk(g, e, a):
    s = a[0]; c = collections.Counter(s); possible = max(c.values()) <= (len(s) + 1) // 2
    if not possible: return g == ''
    return sorted(g) == sorted(s) and all(g[i] != g[i + 1] for i in range(len(g) - 1))
run('C4/e1', lambda ns: diff(ns['reorganizeString'], lambda: (''.join(random.choice('aabc') for _ in range(ri(1, 8))),), lambda s: None, cmp=reorg_chk))
run('C5/e0', lambda ns: diff(ns['topKFrequent'], gen_topk, topk_ref, cmp=lambda g, e, a: sorted(g) == e))
def fsort_chk(g, e, a):
    s = a[0]; c = collections.Counter(s)
    if sorted(g) != sorted(s): return False
    # grouped and non-increasing freq
    groups = [k for k, _ in itertools.groupby(g)]
    return len(groups) == len(set(groups)) and all(c[groups[i]] >= c[groups[i + 1]] for i in range(len(groups) - 1))
run('C5/e1', lambda ns: diff(ns['frequencySort'], lambda: (''.join(random.choice('aabcd') for _ in range(ri(0, 9))),), lambda s: None, cmp=fsort_chk))
# ---------------- D ----------------
def subsets_ref(a): return sorted(set(tuple(sorted(c)) for r in range(len(a) + 1) for c in itertools.combinations(a, r)))
norm = lambda g: (sorted(set(tuple(sorted(x)) for x in g)), sorted(tuple(sorted(x)) for x in g))
def subset_cmp(g, e, a): s, full = norm(g); return s == e and len(full) == len(e)
run('D1/e0', lambda ns: diff(ns['subsets'], lambda: (random.sample(range(10), ri(0, 5)),), subsets_ref, cmp=subset_cmp))
run('D1/e1', lambda ns: diff(ns['subsetsWithDup'], lambda: (arr(6, 0, 3),), subsets_ref, cmp=subset_cmp))
run('D2/T', lambda ns: diff(ns['subsets_dup'], lambda: (arr(6, 0, 3),), subsets_ref, cmp=subset_cmp))
run('D2/e0', lambda ns: diff(ns['subsetsWithDup'], lambda: (arr(6, 0, 3),), subsets_ref, cmp=subset_cmp))
def cs2_ref(c, t): return sorted(set(tuple(sorted(x)) for r in range(len(c) + 1) for x in itertools.combinations(c, r) if sum(x) == t))
gen_cs2 = lambda: (arr(8, 1, 5, 1), ri(1, 10))
run('D2/e1', lambda ns: diff(ns['combinationSum2'], gen_cs2, cs2_ref, cmp=subset_cmp))
run('D4/e1', lambda ns: diff(ns['combinationSum2'], gen_cs2, cs2_ref, cmp=subset_cmp))
run('D3/e0', lambda ns: diff(ns['permute'], lambda: (random.sample(range(9), ri(0, 5)),), lambda a: sorted(itertools.permutations(a)), cmp=lambda g, e, a: sorted(map(tuple, g)) == e))
def np_ref(a):
    ps = sorted(set(itertools.permutations(a))); i = ps.index(tuple(a)); return list(ps[(i + 1) % len(ps)])
def npchk(ns):
    for _ in range(300):
        a = arr(6, 0, 3, 1); b = a[:]; ns['nextPermutation'](b); eq(b, np_ref(a), f'nextPermutation({a})')
run('D3/e1', npchk)
def cs1_ref(c, t):
    res = set()
    def go(i, rem, path):
        if rem == 0: res.add(tuple(sorted(path))); return
        if rem < 0 or i == len(c): return
        go(i, rem - c[i], path + [c[i]]); go(i + 1, rem, path)
    go(0, t, []); return sorted(res)
run('D4/e0', lambda ns: diff(ns['combinationSum'], lambda: (random.sample(range(2, 9), ri(1, 4)), ri(1, 14)), cs1_ref, cmp=subset_cmp))
NQ = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40, 8: 92}
def nq(ns):
    for n, c in NQ.items():
        sols = ns['solveNQueens'](n); eq(len(sols), c, f'n={n}')
        for b in sols:
            qs = [(r, row.index('Q')) for r, row in enumerate(b)]
            if len(set(c for _, c in qs)) != n or len(set(r - c for r, c in qs)) != n or len(set(r + c for r, c in qs)) != n: raise AssertionError(f'invalid board {b}')
run('D5/e0', nq)
SUD = [list(r) for r in ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]]
SUD_SOL = ["534678912", "672195348", "198342567", "859761423", "426853791", "713924856", "961537284", "287419635", "345286179"]
def sud(ns):
    b = copy.deepcopy(SUD); ns['solveSudoku'](b); eq([''.join(r) for r in b], SUD_SOL, 'sudoku')
run('D5/e1', sud)
def ws_ref(board, w):
    R, C = len(board), len(board[0])
    def go(r, c, i, seen):
        if i == len(w): return True
        if not (0 <= r < R and 0 <= c < C) or (r, c) in seen or board[r][c] != w[i]: return False
        return any(go(r + dr, c + dc, i + 1, seen | {(r, c)}) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return any(go(r, c, 0, frozenset()) for r in range(R) for c in range(C))
gen_board = lambda: [[random.choice('abc') for _ in range(ri(1, 4))] for _ in range(1)] and (lambda R, C: [[random.choice('abc') for _ in range(C)] for _ in range(R)])(ri(1, 3), ri(1, 4))
run('D6/e0', lambda ns: diff(ns['exist'], lambda: (gen_board(), ''.join(random.choice('abc') for _ in range(ri(1, 5)))), ws_ref))
def wsii(fname):
    return lambda ns: diff(ns[fname], lambda: (gen_board(), list(set(''.join(random.choice('abc') for _ in range(ri(1, 4))) for _ in range(ri(1, 6))))), lambda b, ws: sorted(w for w in ws if ws_ref(b, w)), cmp=lambda g, e, a: sorted(g) == e)
run('D6/e1', wsii('findWords'))
run('D7/e0', lambda ns: diff(ns['partition'], lambda: (''.join(random.choice('ab') for _ in range(ri(1, 7))),), lambda s: sorted(tuple(p) for p in (lambda go: go(go, s))(lambda go, s: [[]] if not s else [[s[:i]] + r for i in range(1, len(s) + 1) if s[:i] == s[:i][::-1] for r in go(go, s[i:])])), cmp=lambda g, e, a: sorted(map(tuple, g)) == e))
def ip_ref(s):
    out = []
    for a in itertools.combinations(range(1, len(s)), 3):
        parts = [s[i:j] for i, j in zip((0,) + a, a + (len(s),))]
        if all(p and (p == '0' or p[0] != '0') and int(p) <= 255 for p in parts): out.append('.'.join(parts))
    return sorted(out)
run('D7/e1', lambda ns: diff(ns['restoreIpAddresses'], lambda: (''.join(random.choice('0125') for _ in range(ri(1, 12))),), ip_ref, cmp=lambda g, e, a: sorted(g) == e))
fibs = lambda n: (lambda f: f(f, n))(lambda f, n: 1 if n <= 1 else f(f, n - 1) + f(f, n - 2))
run('D8/e0', lambda ns: [eq(ns['climbStairs'](n), fibs(n), f'n={n}') for n in range(1, 20)])
def rob_ref(a): return max([sum(a[i] for i in s) for r in range(len(a) + 1) for s in itertools.combinations(range(len(a)), r) if all(y - x > 1 for x, y in zip(s, s[1:]))])
run('D8/e1', lambda ns: diff(ns['rob'], lambda: (arr(8, 0, 9, 1),), rob_ref))
run('E8/e1', lambda ns: diff(ns['rob'], lambda: (arr(8, 0, 9, 1),), rob_ref))
# ---------------- E ----------------
cp_ref2 = lambda a: any(2 * sum(c) == sum(a) for r in range(len(a) + 1) for c in itertools.combinations(a, r))
run('E1/T', lambda ns: diff(ns['can_partition'], lambda: (arr(8, 1, 9, 1),), cp_ref2))
run('E1/e0', lambda ns: diff(ns['canPartition'], lambda: (arr(8, 1, 9, 1),), cp_ref2))
run('E1/e1', lambda ns: diff(ns['findTargetSumWays'], lambda: (arr(7, 0, 4, 1), ri(-6, 6)), lambda a, t: sum(1 for s in itertools.product((1, -1), repeat=len(a)) if sum(x * y for x, y in zip(a, s)) == t)))
def coin_ref(c, amt):
    d = [0] + [math.inf] * amt
    for x in range(1, amt + 1):
        for k in c:
            if k <= x: d[x] = min(d[x], d[x - k] + 1)
    return -1 if d[amt] == math.inf else d[amt]
gen_coin = lambda: (random.sample(range(1, 9), ri(1, 3)), ri(0, 20))
run('E2/e0', lambda ns: diff(ns['coinChange'], gen_coin, coin_ref))
def change_ref(amt, c):
    @lru_cache(None)
    def go(i, r):
        if r == 0: return 1
        if i == len(c) or r < 0: return 0
        return go(i, r - c[i]) + go(i + 1, r)
    return go(0, amt)
run('E2/e1', lambda ns: diff(ns['change'], lambda: (ri(0, 20), random.sample(range(1, 9), ri(1, 3))), change_ref))
def lcs_ref(a, b):
    @lru_cache(None)
    def g(i, j): return 0 if i == len(a) or j == len(b) else (1 + g(i + 1, j + 1) if a[i] == b[j] else max(g(i + 1, j), g(i, j + 1)))
    return g(0, 0)
rs = lambda n=6: ''.join(random.choice('abc') for _ in range(ri(0, n)))
run('E3/e0', lambda ns: diff(ns['longestCommonSubsequence'], lambda: (rs() or 'a', rs() or 'b'), lcs_ref))
def ed_ref(a, b):
    @lru_cache(None)
    def g(i, j):
        if i == len(a): return len(b) - j
        if j == len(b): return len(a) - i
        return g(i + 1, j + 1) if a[i] == b[j] else 1 + min(g(i + 1, j), g(i, j + 1), g(i + 1, j + 1))
    return g(0, 0)
run('E3/e1', lambda ns: diff(ns['minDistance'], lambda: (rs(), rs()), ed_ref))
lis_ref = lambda a: max([len(s) for r in range(len(a) + 1) for s in itertools.combinations(a, r) if all(x < y for x, y in zip(s, s[1:]))])
run('E4/e0', lambda ns: diff(ns['lengthOfLIS'], lambda: (arr(8, 0, 6, 1),), lis_ref))
def env_ref(e):
    e = sorted(map(tuple, e)); best = 0
    for r in range(len(e) + 1):
        for s in itertools.combinations(e, r):
            if all(a[0] < b[0] and a[1] < b[1] for a, b in zip(s, s[1:])): best = max(best, r)
    return best
run('E4/e1', lambda ns: diff(ns['maxEnvelopes'], lambda: ([[ri(1, 5), ri(1, 5)] for _ in range(ri(1, 7))],), env_ref))
def lps_chk(g, e, a):
    s = a[0]; best = max(j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1])
    return g in s and g == g[::-1] and len(g) == best
run('E5/e0', lambda ns: diff(ns['longestPalindrome'], lambda: (rs(9) or 'a',), lambda s: None, cmp=lps_chk))
def mincut_ref(s):
    @lru_cache(None)
    def g(i): return -1 if i == len(s) else min(1 + g(j) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1])
    return g(0)
run('E5/e1', lambda ns: diff(ns['minCut'], lambda: (rs(9) or 'a',), mincut_ref))
def bb_ref(nums):
    @lru_cache(None)
    def g(t):
        if not t: return 0
        b = [1] + list(t) + [1]
        return max(b[i] * b[i + 1] * b[i + 2] + g(t[:i] + t[i + 1:]) for i in range(len(t)))
    return g(tuple(nums))
run('E6/e0', lambda ns: diff(ns['maxCoins'], lambda: (arr(6, 0, 6, 1),), bb_ref, n=150))
def sg_ref(p):
    @lru_cache(None)
    def g(i, j): return 0 if i > j else max(p[i] - g(i + 1, j), p[j] - g(i, j - 1))
    return g(0, len(p) - 1) > 0
run('E6/e1', lambda ns: diff(ns['stoneGame'], lambda: ((lambda n: [ri(1, 9) for _ in range(n)])(2 * ri(1, 4)),), sg_ref, cmp=lambda g, e, a: g == e or (sum(a[0]) % 2 == 0 and False)))
run('E7/e0', lambda ns: [eq(ns['uniquePaths'](m, n), math.comb(m + n - 2, m - 1), f'{m}x{n}') for m in range(1, 8) for n in range(1, 8)])
def mps_ref(g):
    R, C = len(g), len(g[0])
    @lru_cache(None)
    def f(r, c):
        if r == R - 1 and c == C - 1: return g[r][c]
        return g[r][c] + min(f(r + 1, c) if r + 1 < R else math.inf, f(r, c + 1) if c + 1 < C else math.inf)
    return f(0, 0)
run('E7/e1', lambda ns: diff(ns['minPathSum'], lambda: ((lambda R, C: [[ri(0, 9) for _ in range(C)] for _ in range(R)])(ri(1, 4), ri(1, 4)),), mps_ref))
def cool_ref(p):
    @lru_cache(None)
    def g(i, hold):
        if i >= len(p): return 0
        if hold: return max(g(i + 1, True), p[i] + g(i + 2, False))
        return max(g(i + 1, False), -p[i] + g(i + 1, True))
    return g(0, False)
run('E8/e0', lambda ns: diff(ns['maxProfit'], lambda: (arr(8, 0, 9, 1),), cool_ref))
def pk_ref(a, k):
    if sum(a) % k: return False
    t = sum(a) // k
    def go(i, b):
        if i == len(a): return all(x == t for x in b)
        return any(b[j] + a[i] <= t and go(i + 1, b[:j] + [b[j] + a[i]] + b[j + 1:]) for j in range(k))
    return go(0, [0] * k)
gen_pk = lambda: (arr(7, 1, 6, 1), ri(1, 4))
run('E9/e0', lambda ns: diff(ns['canPartitionKSubsets'], gen_pk, pk_ref, n=200))
run('J2/e1', lambda ns: diff(ns['can_partition_k_subsets'], gen_pk, pk_ref, n=200))
def tsp_ref(c):
    n = len(c)
    if n == 1: return c[0][0] if False else 0
    return min(sum(c[a][b] for a, b in zip((0,) + p, p + (0,))) for p in itertools.permutations(range(1, n)))
run('E9/e1', lambda ns: diff(ns['tsp'], lambda: ((lambda n: [[0 if i == j else ri(1, 9) for j in range(n)] for i in range(n)])(ri(2, 6)),), tsp_ref))
def rob3_ref(t):
    ns_ = nodes_of(t); best = 0
    par = {}
    for n in ns_:
        for c in (n.left, n.right):
            if c: par[id(c)] = n
    for r in range(len(ns_) + 1):
        for s in itertools.combinations(ns_, r):
            ids = {id(x) for x in s}
            if all(id(par.get(id(x))) not in ids for x in s if id(x) in par): best = max(best, sum(x.val for x in s))
    return best
run('E10/e0', lambda ns: diff(ns['rob'], lambda: (rand_tree(ri(0, 7), 0, 9),), rob3_ref))
def diam_ref(t):
    def h(n): return 0 if not n else 1 + max(h(n.left), h(n.right))
    return max([h(n.left) + h(n.right) for n in nodes_of(t)] or [0])
run('E10/e1', t_sd)
run('E11/e0', t_cs)
run('E11/e1', lambda ns: [eq(ns['findIntegers'](n), sum(1 for x in range(n + 1) if '11' not in bin(x)), f'n={n}') for n in range(1, 300)])
def lip_ref(m):
    R, C = len(m), len(m[0])
    @lru_cache(None)
    def g(r, c): return 1 + max([g(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + dr < R and 0 <= c + dc < C and m[r + dr][c + dc] > m[r][c]] or [0])
    return max(g(r, c) for r in range(R) for c in range(C))
run('E12/e0', lambda ns: diff(ns['longestIncreasingPath'], lambda: ((lambda R, C: [[ri(0, 9) for _ in range(C)] for _ in range(R)])(ri(1, 4), ri(1, 4)),), lip_ref))
def lds_chk(g, e, a):
    s = sorted(g); return set(g) <= set(a[0]) and len(set(g)) == len(g) and all(y % x == 0 for x, y in zip(s, s[1:])) and len(g) == e
def lds_ref(a):
    best = 0
    for r in range(len(a) + 1):
        for s in itertools.combinations(sorted(a), r):
            if all(y % x == 0 for x, y in itertools.combinations(s, 2)): best = r
    return best
run('E12/e1', lambda ns: diff(ns['largestDivisibleSubset'], lambda: (random.sample(range(1, 30), ri(1, 7)),), lds_ref, cmp=lds_chk))
def kp_ref(N, K, r, c):
    @lru_cache(None)
    def g(k, r, c):
        if not (0 <= r < N and 0 <= c < N): return 0.0
        if k == 0: return 1.0
        return sum(g(k - 1, r + a, c + b) for a, b in ((2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1))) / 8
    return g(K, r, c)
run('E13/e0', lambda ns: diff(ns['knightProbability'], lambda: (lambda N: (N, ri(0, 4), ri(0, N - 1), ri(0, N - 1)))(ri(1, 6)), kp_ref, cmp=lambda g, e, a: abs(g - e) < 1e-9))
def n21_ref(N, K, W):
    @lru_cache(None)
    def g(x):
        if x >= K: return 1.0 if x <= N else 0.0
        return sum(g(x + i) for i in range(1, W + 1)) / W
    return g(0)
run('E13/e1', lambda ns: diff(ns['new21Game'], lambda: (ri(0, 15), ri(0, 10), ri(1, 6)), n21_ref, cmp=lambda g, e, a: abs(g - e) < 1e-9))
def jg6_ref(a, k):
    @lru_cache(None)
    def g(i): return a[i] if i == len(a) - 1 else a[i] + max(g(j) for j in range(i + 1, min(len(a), i + k + 1)))
    return g(0)
run('E14/e0', lambda ns: diff(ns['maxResult'], lambda: (arr(8, -5, 5, 1), ri(1, 4)), jg6_ref))
cat = lambda n: math.comb(2 * n, n) // (n + 1)
run('E15/e0', lambda ns: [eq(ns['numTrees'](n), cat(n), f'n={n}') for n in range(1, 15)])
run('E15/e1', lambda ns: [eq(ns['countParentheses'](n), cat(n), f'n={n}') for n in range(0, 15)])
# ---------------- F ----------------
def eoi_ref(iv):
    best = 0
    for r in range(len(iv) + 1):
        for s in itertools.combinations(sorted(map(tuple, iv), key=lambda x: x[0]), r):
            if all(a[1] <= b[0] for a, b in zip(s, s[1:])): best = r
    return len(iv) - best
run('F1/e0', lambda ns: diff(ns['eraseOverlapIntervals'], lambda: ([(lambda s: [s, ri(s + 1, s + 4)])(ri(0, 8)) for _ in range(ri(1, 7))],), eoi_ref))
def arrows_ref(p):
    best = len(p)
    xs = sorted(set(x for a in p for x in a))
    for r in range(1, len(p) + 1):
        for s in itertools.combinations(xs, r):
            if all(any(a <= x <= b for x in s) for a, b in p): return r
    return best
run('F1/e1', lambda ns: diff(ns['findMinArrowShots'], lambda: ([(lambda s: [s, ri(s, s + 4)])(ri(0, 8)) for _ in range(ri(1, 6))],), arrows_ref))
def jump_ref(a):
    d = [0] + [math.inf] * (len(a) - 1)
    for i in range(len(a)):
        for j in range(i + 1, min(len(a), i + a[i] + 1)): d[j] = min(d[j], d[i] + 1)
    return d[-1]
def gen_jump():
    while True:
        a = arr(8, 0, 4, 1)
        if jump_ref(a) != math.inf: return (a,)
run('F2/e0', lambda ns: diff(ns['jump'], gen_jump, jump_ref))
def gas_ref(g, c):
    n = len(g)
    for s in range(n):
        t = 0
        for i in range(n):
            t += g[(s + i) % n] - c[(s + i) % n]
            if t < 0: break
        else: return s
    return -1
run('F2/e1', lambda ns: diff(ns['canCompleteCircuit'], lambda: (lambda n: ([ri(0, 5) for _ in range(n)], [ri(0, 5) for _ in range(n)]))(ri(1, 6)), gas_ref, cmp=lambda g, e, a: g == e if e == -1 else (g != -1 and gas_ref(a[0][g:] + a[0][:g], a[1][g:] + a[1][:g]) == 0)))
def cookies_ref(g, s):
    best = 0
    for perm in itertools.permutations(s, min(len(s), len(g))):
        best = max(best, max(sum(1 for c, x in zip(perm, gg) if x >= c) for gg in [g]) if False else sum(1 for c, x in zip(g, perm) if x >= c))
    return best
def cookies_ref2(g, s):
    # brute force matching
    best = 0
    for r in range(len(g) + 1):
        for kids in itertools.combinations(g, r):
            for cs in itertools.permutations(s, r):
                if all(c >= k for k, c in zip(kids, cs)): best = max(best, r)
    return best
run('F3/e0', lambda ns: diff(ns['findContentChildren'], lambda: (arr(4, 1, 5), arr(4, 1, 5)), cookies_ref2, n=200))
def boats_ref(p, lim):
    @lru_cache(None)
    def g(rem):
        if not rem: return 0
        f = rem[0]; rest = rem[1:]; best = 1 + g(rest)
        for i in range(len(rest)):
            if f + rest[i] <= lim: best = min(best, 1 + g(rest[:i] + rest[i + 1:]))
        return best
    return g(tuple(sorted(p)))
run('F3/e1', lambda ns: diff(ns['numRescueBoats'], lambda: (lambda lim: (arr(7, 1, lim, 1), lim))(ri(3, 8)), boats_ref))
run('F4/e0', lambda ns: diff(ns['minMeetingRooms'], gen_mt, rooms_ref))
def gen_queue():
    hs = [ri(1, 6) for _ in range(ri(0, 6))]; q = random.sample(hs, len(hs))
    return ([[h, sum(1 for x in q[:i] if x >= h)] for i, h in enumerate(q)][::1] and sorted([[h, sum(1 for x in q[:i] if x >= h)] for i, h in enumerate(q)], key=lambda _: random.random()),)
def queue_chk(g, e, a):
    g = [list(x) for x in g]
    return sorted(g) == sorted(a[0]) and all(sum(1 for x in g[:i] if x[0] >= h) == k for i, (h, k) in enumerate(g))
run('F4/e1', lambda ns: diff(ns['reconstructQueue'], gen_queue, lambda p: None, cmp=queue_chk))
def huff_ref(a):
    a = list(a); heapq.heapify(a); t = 0
    while len(a) > 1: x = heapq.heappop(a) + heapq.heappop(a); t += x; heapq.heappush(a, x)
    return t
def sticks_ref(a):
    @lru_cache(None)
    def g(t):
        if len(t) <= 1: return 0
        return min(t[i] + t[j] + g(tuple(sorted(t[:i] + t[i + 1:j] + t[j + 1:] + (t[i] + t[j],)))) for i in range(len(t)) for j in range(i + 1, len(t)))
    return g(tuple(sorted(a)))
run('F5/e0', lambda ns: diff(ns['connectSticks'], lambda: (arr(6, 1, 9, 1),), sticks_ref, n=150))
run('F5/e1', lambda ns: diff(ns['huffmanCost'], lambda: (arr(6, 1, 9, 1),), sticks_ref, n=150))
def fb_ref(h, b, l):
    @lru_cache(None)
    def g(i, b, l):
        if i == len(h) - 1: return i
        d = h[i + 1] - h[i]
        if d <= 0: return g(i + 1, b, l)
        best = i
        if b >= d: best = max(best, g(i + 1, b - d, l))
        if l: best = max(best, g(i + 1, b, l - 1))
        return best
    return g(0, b, l)
run('F6/e0', lambda ns: diff(ns['furthestBuilding'], lambda: (arr(8, 1, 9, 1), ri(0, 10), ri(0, 2)), fb_ref))
run('F6/e1', lambda ns: diff(ns['scheduleCourse'], gen_courses, sc3_ref))
def rkd_ref(num, k):
    best = None
    for keep in itertools.combinations(range(len(num)), len(num) - k):
        s = ''.join(num[i] for i in keep).lstrip('0') or '0'
        if best is None or int(s) < int(best): best = s
    return best
gen_rkd = lambda: (lambda s: (s, ri(0, len(s))))(''.join(random.choice('0123459') for _ in range(ri(1, 7))))
run('F7/T', lambda ns: diff(ns['removeKdigits'], gen_rkd, rkd_ref))
run('F7/e1', lambda ns: diff(ns['removeKdigits'], gen_rkd, rkd_ref))
def pl_ref(s):
    out = []; i = 0
    while i < len(s):
        j = max(k for k in range(len(s)) if s[k] == s[i])
        k = i
        while k <= j: j = max(j, max(m for m in range(len(s)) if s[m] == s[k])); k += 1
        out.append(j - i + 1); i = j + 1
    return out
run('F7/e0', lambda ns: diff(ns['partitionLabels'], lambda: (''.join(random.choice('abcde') for _ in range(ri(1, 10))),), pl_ref))
# ---------------- G ----------------
gt = lambda: (rand_tree(ri(0, 9)),)
run('G1/e0', lambda ns: diff(ns['inorder_traversal'], gt, inorder))
run('G1/e1', lambda ns: diff(ns['preorder_traversal'], gt, preorder))
def levels(t):
    out = []; q = [t] if t else []
    while q: out.append([n.val for n in q]); q = [c for n in q for c in (n.left, n.right) if c]
    return out
run('G2/e0', lambda ns: diff(ns['level_order'], gt, levels))
run('G2/e1', lambda ns: diff(ns['right_side_view'], gt, lambda t: [l[-1] for l in levels(t)]))
def bt(ns):
    for _ in range(200):
        n = ri(0, 9); t = rand_tree(n)
        for i, x in enumerate(nodes_of(t)): x.val = i * 7 % 23 + 100 * (i % 2)  # distinct
        vals = [x.val for x in nodes_of(t)]
        if len(set(vals)) != len(vals): continue
        r = ns['build_tree'](preorder(t), inorder(t))
        if not tree_eq(r, t): raise AssertionError('build_tree mismatch')
run('G3/e0', bt)
def h_(n): return 0 if not n else 1 + max(h_(n.left), h_(n.right))
def balanced(n): return not n or (abs(h_(n.left) - h_(n.right)) <= 1 and balanced(n.left) and balanced(n.right))
run('G3/e1', lambda ns: [(lambda a, r: (eq(inorder(r), a, 'inorder'), eq(balanced(r), True, f'balanced {a}')))(list(range(n)), ns['sorted_array_to_bst'](list(range(n)))) for n in range(0, 20)])
def valid_bst_ref(t, lo=-math.inf, hi=math.inf):
    return not t or (lo < t.val < hi and valid_bst_ref(t.left, lo, t.val) and valid_bst_ref(t.right, t.val, hi))
def gen_bstish():
    t = rand_tree(ri(0, 7), 0, 6)
    if random.random() < 0.6:
        for i, x in enumerate(sorted(nodes_of(t), key=lambda z: inorder(t).index(z.val) if False else 0)): pass
        ns_ = nodes_of(t); vs = sorted(random.sample(range(0, 20), len(ns_)))
        for x, v in zip(ns_, vs): x.val = v
        if ns_ and random.random() < 0.4: random.choice(ns_).val = ri(0, 20)
    return (t,)
run('G4/e0', lambda ns: diff(ns['is_valid_bst'], gen_bstish, valid_bst_ref))
def gen_bst_k():
    t = rand_tree(ri(1, 8)); ns_ = nodes_of(t); vs = sorted(random.sample(range(0, 50), len(ns_)))
    for x, v in zip(ns_, vs): x.val = v
    return (t, ri(1, len(ns_)))
run('G4/e1', lambda ns: diff(ns['kth_smallest'], gen_bst_k, lambda t, k: inorder(t)[k - 1]))
def ps_ref(t, s):
    out = []
    def go(n, path):
        if not n: return
        path = path + [n.val]
        if not n.left and not n.right and sum(path) == s: out.append(path)
        go(n.left, path); go(n.right, path)
    go(t, []); return sorted(out)
run('G5/e0', lambda ns: diff(ns['path_sum'], lambda: (rand_tree(ri(0, 8), -3, 3), ri(-4, 4)), ps_ref, cmp=lambda g, e, a: sorted(map(list, g)) == e))
def mps_tree(t):
    best = -math.inf
    ns_ = nodes_of(t)
    # every path = pair of nodes (u,v) through LCA; brute force with parent pointers
    par = {}
    for n in ns_:
        for c in (n.left, n.right):
            if c: par[c] = n
    def anc(n):
        a = [n]
        while n in par: n = par[n]; a.append(n)
        return a
    for u in ns_:
        for v in ns_:
            au, av = anc(u), anc(v); sv = set(av)
            l = next(x for x in au if x in sv)
            path = au[:au.index(l) + 1] + av[:av.index(l)]
            best = max(best, sum(x.val for x in path))
    return best
run('G5/e1', lambda ns: diff(ns['max_path_sum'], lambda: (rand_tree(ri(1, 7)),), mps_tree))
def vt_ref(t):
    pts = []
    def go(n, r, c):
        if n: pts.append((c, r, n.val)); go(n.left, r + 1, c - 1); go(n.right, r + 1, c + 1)
    go(t, 0, 0); pts.sort(); out = []
    for c, g in itertools.groupby(pts, key=lambda x: x[0]): out.append([v for _, _, v in g])
    return out
run('G6/e0', lambda ns: diff(ns['vertical_traversal'], lambda: (rand_tree(ri(1, 9), 0, 5),), vt_ref))
def boundary_ref(root):
    if not root: return []
    def leaf(n): return not n.left and not n.right
    res = [root.val]
    if leaf(root): return res
    n = root.left; lb = []
    while n:
        if not leaf(n): lb.append(n.val)
        n = n.left if n.left else n.right
    leaves = []
    def gl(n):
        if not n: return
        if leaf(n): leaves.append(n.val); return
        gl(n.left); gl(n.right)
    gl(root.left); gl(root.right)
    n = root.right; rb = []
    while n:
        if not leaf(n): rb.append(n.val)
        n = n.right if n.right else n.left
    return res + lb + leaves + rb[::-1]
run('G6/e1', lambda ns: diff(ns['boundary_of_binary_tree'], lambda: (rand_tree(ri(0, 10)),), boundary_ref))
def lca_gen():
    t = rand_tree(ri(1, 9)); ns_ = nodes_of(t); return (t, random.choice(ns_), random.choice(ns_))
def lca_ref(t, p, q):
    par = {}
    for n in nodes_of(t):
        for c in (n.left, n.right):
            if c: par[c] = n
    def anc(n):
        a = [n]
        while n in par: n = par[n]; a.append(n)
        return a
    sq = set(anc(q)); return next(x for x in anc(p) if x in sq)
def lca_run(fname, bst=False):
    def f(ns):
        for _ in range(300):
            t, p, q = lca_gen()
            if bst:
                ns_ = nodes_of(t); vs = sorted(random.sample(range(100), len(ns_)))
                for x, v in zip(ns_, vs): x.val = v
            got = ns[fname](t, p, q); exp = lca_ref(t, p, q)
            if got is not exp and not (bst and got is not None and got.val == exp.val): raise AssertionError(f'{fname} wrong: {getattr(got, "val", got)} vs {exp.val}')
    return f
run('G7/e0', lca_run('lowest_common_ancestor')); run('G7/e1', lca_run('lca_bst', True))
def trie(ns):
    for _ in range(100):
        t = ns['Trie'](); words = set()
        for _ in range(15):
            w = ''.join(random.choice('ab') for _ in range(ri(1, 4))); op = ri(0, 2)
            if op == 0: t.insert(w); words.add(w)
            elif op == 1: eq(bool(t.search(w)), w in words, f'search {w} in {words}')
            else: eq(bool(t.startsWith(w)), any(x.startswith(w) for x in words), f'startsWith {w} in {words}')
run('G8/T', trie); run('G8/e0', trie)
def rw_ref(d, s):
    return ' '.join(min([r for r in d if w.startswith(r)], key=len, default=w) for w in s.split())
run('G8/e1', lambda ns: diff(ns['replace_words'], lambda: (list(set(rs(3) or 'a' for _ in range(ri(1, 4)))), ' '.join(rs(5) or 'b' for _ in range(ri(1, 4)))), rw_ref))
run('G9/e0', wsii('find_words'))
run('G9/e1', t_cw)
def flat(ns):
    for _ in range(200):
        t = rand_tree(ri(0, 9)); exp = preorder(t); ns['flatten'](t); got = []; n = t
        while n:
            if n.left: raise AssertionError('left child not None')
            got.append(n.val); n = n.right
        eq(got, exp, 'flatten')
run('G10/e0', flat)
def mirror(t): return None if not t else TreeNode(t.val, mirror(t.right), mirror(t.left))
run('G10/e1', lambda ns: [(lambda t: (lambda m, r: eq(tree_eq(r, m), True, 'invert'))(mirror(t), ns['invert_tree'](t)))(rand_tree(ri(0, 9))) for _ in range(200)])
# ---------------- H ----------------
def cg(ns):
    N = ns['Node']
    for _ in range(100):
        n = ri(1, 6); nodes = [N(i + 1) for i in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if random.random() < 0.4: nodes[i].neighbors.append(nodes[j]); nodes[j].neighbors.append(nodes[i])
        c = ns['cloneGraph'](nodes[0]); seen = {}; st = [c]
        orig_ids = {id(x) for x in nodes}
        while st:
            x = st.pop()
            if id(x) in orig_ids: raise AssertionError('returned original node')
            if x.val in seen: continue
            seen[x.val] = sorted(y.val for y in x.neighbors); st += x.neighbors
        def reach(s):
            r = set(); st = [s]
            while st:
                x = st.pop()
                if x.val in r: continue
                r.add(x.val); st += x.neighbors
            return r
        exp = {v: sorted(y.val for y in nodes[v - 1].neighbors) for v in reach(nodes[0])}
        eq(seen, exp, 'clone adjacency')
run('H1/e0', cg)
def comps(n, edges):
    p = list(range(n))
    def f(x):
        while p[x] != x: x = p[x]
        return x
    for u, v in edges: p[f(u)] = f(v)
    return p, f
def gen_graph(): n = ri(1, 7); return n, [[ri(0, n - 1), ri(0, n - 1)] for _ in range(ri(0, 8))]
run('H1/e1', lambda ns: diff(ns['validPath'], lambda: (lambda n, e: (n, e, ri(0, n - 1), ri(0, n - 1)))(*gen_graph()), lambda n, e, s, d: (lambda p, f: f(s) == f(d))(*comps(n, e))))
run('H2/e0', lambda ns: diff(ns['countComponents'], lambda: gen_graph(), lambda n, e: (lambda p, f: len({f(i) for i in range(n)}))(*comps(n, e))))
def bip_ref(g):
    n = len(g)
    for mask in range(1 << n):
        if all(((mask >> u) & 1) != ((mask >> v) & 1) for u in range(n) for v in g[u]): return True
    return False
def gen_bip():
    n = ri(1, 7); adj = [set() for _ in range(n)]
    for _ in range(ri(0, 9)):
        u, v = ri(0, n - 1), ri(0, n - 1)
        if u != v: adj[u].add(v); adj[v].add(u)
    return ([sorted(s) for s in adj],)
run('H2/e1', lambda ns: diff(ns['isBipartite'], gen_bip, bip_ref))
def rot_ref(g):
    g = [r[:] for r in g]; R, C = len(g), len(g[0]); t = 0
    while True:
        nxt = [(r, c) for r in range(R) for c in range(C) if g[r][c] == 1 and any(0 <= r + a < R and 0 <= c + b < C and g[r + a][c + b] == 2 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        if not nxt: break
        for r, c in nxt: g[r][c] = 2
        t += 1
    return -1 if any(1 in r for r in g) else t
gen_grid = lambda vals: (lambda R, C: [[random.choice(vals) for _ in range(C)] for _ in range(R)])(ri(1, 4), ri(1, 4))
run('H3/e0', lambda ns: diff(ns['orangesRotting'], lambda: (gen_grid([0, 1, 1, 2]),), rot_ref))
def um_ref(m):
    R, C = len(m), len(m[0]); zs = [(r, c) for r in range(R) for c in range(C) if m[r][c] == 0]
    return [[min(abs(r - a) + abs(c - b) for a, b in zs) for c in range(C)] for r in range(R)]
def gen_um():
    g = gen_grid([0, 1, 1])
    if not any(0 in r for r in g): g[0][0] = 0
    return (g,)
run('H3/e1', lambda ns: diff(ns['updateMatrix'], gen_um, um_ref))
def wl_ref(b, e, wl):
    ws = set(wl)
    if e not in ws: return 0
    q = collections.deque([(b, 1)]); seen = {b}
    while q:
        w, d = q.popleft()
        if w == e: return d
        for x in ws:
            if x not in seen and sum(a != c for a, c in zip(w, x)) == 1: seen.add(x); q.append((x, d + 1))
    return 0
def gen_wl():
    L = 3; words = list(set(''.join(random.choice('abc') for _ in range(L)) for _ in range(ri(1, 12))))
    b = ''.join(random.choice('abc') for _ in range(L)); e = random.choice(words) if random.random() < 0.85 else 'ccc'
    while e == b: b = ''.join(random.choice('abc') for _ in range(L))
    return (b, e, words)
run('H4/e0', lambda ns: diff(ns['ladderLength'], gen_wl, lambda b, e, w: wl_ref(b, e, w) if b != e else wl_ref(b, e, w)))
run('H5/e1', lambda ns: diff(ns['ladderLength'], gen_wl, wl_ref))
def ol_ref(dead, target):
    dead = set(dead)
    if '0000' in dead: return -1
    q = collections.deque([('0000', 0)]); seen = {'0000'}
    while q:
        s, d = q.popleft()
        if s == target: return d
        for i in range(4):
            for dd in (1, -1):
                t = s[:i] + str((int(s[i]) + dd) % 10) + s[i + 1:]
                if t not in seen and t not in dead: seen.add(t); q.append((t, d + 1))
    return -1
run('H4/e1', lambda ns: diff(ns['openLock'], lambda: ([''.join(str(ri(0, 2)) for _ in range(4)) for _ in range(ri(0, 8))], ''.join(str(ri(0, 2)) for _ in range(4))), ol_ref, n=150))
def mm_ref(s, e, bank):
    q = collections.deque([(s, 0)]); seen = {s}; bank = set(bank)
    while q:
        w, d = q.popleft()
        if w == e: return d
        for x in bank:
            if x not in seen and sum(a != c for a, c in zip(w, x)) == 1: seen.add(x); q.append((x, d + 1))
    return -1
gen_mm = lambda: (lambda bank: (''.join(random.choice('AC') for _ in range(4)), random.choice(bank) if bank and random.random() < .8 else 'GGGG', bank))(list(set(''.join(random.choice('AC') for _ in range(4)) for _ in range(ri(0, 10)))))
run('H5/e0', lambda ns: diff(ns['minMutation'], gen_mm, mm_ref))
def isl_ref(g):
    R, C = len(g), len(g[0]); seen = set(); c = 0
    for r in range(R):
        for cc in range(C):
            if g[r][cc] == '1' and (r, cc) not in seen:
                c += 1; st = [(r, cc)]
                while st:
                    a, b = st.pop()
                    if (a, b) in seen or not (0 <= a < R and 0 <= b < C) or g[a][b] != '1': continue
                    seen.add((a, b)); st += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
    return c
run('H6/e0', lambda ns: diff(ns['numIslands'], lambda: (gen_grid(['0', '1']),), isl_ref))
def sr_ref(b):
    R, C = len(b), len(b[0]); safe = set(); st = [(r, c) for r in range(R) for c in range(C) if (r in (0, R - 1) or c in (0, C - 1)) and b[r][c] == 'O']
    while st:
        r, c = st.pop()
        if (r, c) in safe or not (0 <= r < R and 0 <= c < C) or b[r][c] != 'O': continue
        safe.add((r, c)); st += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return [['O' if (r, c) in safe else 'X' for c in range(C)] for r in range(R)]
def srchk(ns):
    for _ in range(300):
        b = gen_grid(['X', 'O']); bb = [r[:] for r in b]; ns['solve'](bb); eq(bb, sr_ref(b), f'surrounded {b}')
run('H6/e1', srchk)
def topo_valid(order, n, edges, must_all=True):
    if not order: return False
    pos = {v: i for i, v in enumerate(order)}
    return len(order) == n and len(pos) == n and all(pos[u] < pos[v] for u, v in edges)
def has_cycle(n, edges):
    for perm in itertools.permutations(range(n)):
        pos = {v: i for i, v in enumerate(perm)}
        if all(pos[u] < pos[v] for u, v in edges): return False
    return True
def gen_dag(): n = ri(1, 5); return n, [[ri(0, n - 1), ri(0, n - 1)] for _ in range(ri(0, 6))]
run('H7/T', lambda ns: diff(ns['topo'], gen_dag, lambda n, e: has_cycle(n, e), cmp=lambda g, e, a: (g == []) if e else topo_valid(g, *a)))
run('H7/e0', lambda ns: diff(ns['findOrder'], lambda: (lambda n, e: (n, [[v, u] for u, v in e]))(*gen_dag()), lambda n, pre: has_cycle(n, [[b, a] for a, b in pre]), cmp=lambda g, e, a: (g == []) if e else topo_valid(g, a[0], [[b, c] for c, b in a[1]])))
def alien_ref_valid(words, out):
    # returns None if invalid input expected '' ; else check out consistent
    letters = set(''.join(words)); edges = set()
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y: edges.add((x, y)); break
        else:
            if len(a) > len(b): return out == ''
    # cycle?
    for perm in itertools.permutations(sorted(letters)):
        pos = {c: i for i, c in enumerate(perm)}
        if all(pos[x] < pos[y] for x, y in edges):
            if out == '': return False
            if set(out) != letters or len(out) != len(letters): return False
            p = {c: i for i, c in enumerate(out)}
            return all(p[x] < p[y] for x, y in edges)
    return out == ''
run('H7/e1', lambda ns: diff(ns['alienOrder'], lambda: ([''.join(random.choice('abcd') for _ in range(ri(1, 3))) for _ in range(ri(1, 5))],), lambda w: None, cmp=lambda g, e, a: alien_ref_valid(a[0], g)))
def dsu(ns):
    for _ in range(100):
        n = ri(1, 9); d = ns['DSU'](n); edges = []
        for _ in range(10):
            u, v = ri(0, n - 1), ri(0, n - 1); edges.append((u, v)); d.union(u, v)
            p, f = comps(n, edges)
            for a in range(n):
                for b in range(n): eq(d.find(a) == d.find(b), f(a) == f(b), 'dsu connectivity')
run('H8/T', dsu)
def gen_conn():
    n = ri(1, 7); m = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for _ in range(ri(0, 6)):
        i, j = ri(0, n - 1), ri(0, n - 1); m[i][j] = m[j][i] = 1
    return (m,)
run('H8/e0', lambda ns: diff(ns['findCircleNum'], gen_conn, lambda m: (lambda p, f: len({f(i) for i in range(len(m))}))(*comps(len(m), [(i, j) for i in range(len(m)) for j in range(len(m)) if m[i][j]]))))
def am_ref(acc):
    n = len(acc); edges = [(i, j) for i in range(n) for j in range(n) if set(acc[i][1:]) & set(acc[j][1:])]
    p, f = comps(n, edges); g = collections.defaultdict(set)
    for i in range(n): g[f(i)] |= set(acc[i][1:])
    return sorted([acc[r][0]] + sorted(es) for r, es in g.items())
def gen_acc():
    out = []
    for _ in range(ri(1, 5)):
        nm = random.choice(['A', 'B']); out.append([nm] + list(set(f'{nm}{ri(0, 4)}@x' for _ in range(ri(1, 3)))))
    return (out,)
run('H8/e1', lambda ns: diff(ns['accountsMerge'], gen_acc, am_ref, cmp=lambda g, e, a: sorted(g) == e))
def dj_ref(n, adj, s):
    d = [math.inf] * n; d[s] = 0
    for _ in range(n):
        for u in range(n):
            for v, w in adj[u]:
                if d[u] + w < d[v]: d[v] = d[u] + w
    return d
run('H9/T', lambda ns: diff(ns['dijkstra'], lambda: (lambda n: (n, [[(ri(0, n - 1), ri(0, 9)) for _ in range(ri(0, 3))] for _ in range(n)], ri(0, n - 1)))(ri(1, 6)), dj_ref))
def ndt_ref(times, n, k):
    adj = [[] for _ in range(n)]
    for u, v, w in times: adj[u - 1].append((v - 1, w))
    d = dj_ref(n, adj, k - 1); m = max(d); return -1 if m == math.inf else m
run('H9/e0', lambda ns: diff(ns['networkDelayTime'], lambda: (lambda n: ([[ri(1, n), ri(1, n), ri(0, 9)] for _ in range(ri(0, 8))], n, ri(1, n)))(ri(1, 5)), ndt_ref))
def mep_ref(h):
    R, C = len(h), len(h[0])
    for lim in range(0, 100):
        seen = {(0, 0)}; st = [(0, 0)]
        while st:
            r, c = st.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                x, y = r + a, c + b
                if 0 <= x < R and 0 <= y < C and (x, y) not in seen and abs(h[x][y] - h[r][c]) <= lim: seen.add((x, y)); st.append((x, y))
        if (R - 1, C - 1) in seen: return lim
run('H9/e1', lambda ns: diff(ns['minimumEffortPath'], lambda: (gen_grid(list(range(10))),), mep_ref))
def cf_ref(n, fl, s, d, k):
    best = math.inf
    def go(u, cost, stops, seen):
        nonlocal best
        if u == d: best = min(best, cost); return
        if stops > k: return
        for a, b, w in fl:
            if a == u and b not in seen: go(b, cost + w, stops + 1, seen | {b})
    go(s, 0, 0, {s}); return -1 if best == math.inf else best
run('H10/e0', lambda ns: diff(ns['findCheapestPrice'], lambda: (lambda n: (n, [list(e) for e in {(lambda a, b: (a, b))(ri(0, n - 1), ri(0, n - 1)) for _ in range(ri(0, 9))} if e[0] != e[1]] and [[a, b, ri(1, 9)] for a, b in {(ri(0, n - 1), ri(0, n - 1)) for _ in range(ri(0, 9))} if a != b], ri(0, n - 1), ri(0, n - 1), ri(0, 3)))(ri(2, 5)), cf_ref, cmp=lambda g, e, a: g == e or (a[2] == a[3] and g == 0)))
def neg_ref(n, edges):
    # Floyd: negative cycle iff some d[i][i] < 0
    d = [[0 if i == j else math.inf for j in range(n)] for i in range(n)]
    for u, v, w in edges: d[u][v] = min(d[u][v], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]: d[i][j] = d[i][k] + d[k][j]
    return any(d[i][i] < 0 for i in range(n))
run('H10/e1', lambda ns: diff(ns['hasNegativeCycle'], lambda: (lambda n: (n, [[ri(0, n - 1), ri(0, n - 1), ri(-3, 6)] for _ in range(ri(0, 7))]))(ri(1, 5)), neg_ref))
def city_ref(n, edges, t):
    d = [[0 if i == j else math.inf for j in range(n)] for i in range(n)]
    for u, v, w in edges: d[u][v] = d[v][u] = min(d[u][v], w)
    for k in range(n):
        for i in range(n):
            for j in range(n): d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    cnt = [sum(1 for j in range(n) if j != i and d[i][j] <= t) for i in range(n)]
    m = min(cnt); return max(i for i in range(n) if cnt[i] == m)
run('H11/e0', lambda ns: diff(ns['findTheCity'], lambda: (lambda n: (n, [[a, b, ri(1, 9)] for a, b in {(ri(0, n - 1), ri(0, n - 1)) for _ in range(ri(0, 8))} if a < b], ri(1, 10)))(ri(2, 6)), city_ref))
def tc_ref(n, edges):
    r = [[False] * n for _ in range(n)]
    for s in range(n):
        st = [s]; seen = {s}
        while st:
            u = st.pop()
            for a, b in edges:
                if a == u and b not in seen: seen.add(b); st.append(b)
        for v in seen: r[s][v] = True
    return r
run('H11/e1', lambda ns: diff(ns['transitiveClosure'], lambda: (lambda n: (n, [[ri(0, n - 1), ri(0, n - 1)] for _ in range(ri(0, 8))]))(ri(1, 6)), tc_ref))
def mst_ref(n, edges):
    edges = sorted(edges, key=lambda e: e[2]); p = list(range(n)); t = 0
    def f(x):
        while p[x] != x: x = p[x]
        return x
    for u, v, w in edges:
        if f(u) != f(v): p[f(u)] = f(v); t += w
    return t
run('H12/e0', lambda ns: diff(ns['minCostConnectPoints'], lambda: ([[ri(-5, 5), ri(-5, 5)] for _ in range(ri(1, 7))],), lambda pts: mst_ref(len(pts), [(i, j, abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])) for i in range(len(pts)) for j in range(i + 1, len(pts))])))
run('H12/e1', lambda ns: diff(ns['minCostToSupplyWater'], lambda: (lambda n: (n, [ri(1, 9) for _ in range(n)], [[a, b, ri(1, 9)] for a, b in [(ri(1, n), ri(1, n)) for _ in range(ri(0, 6))] if a != b]))(ri(1, 6)), lambda n, wells, pipes: mst_ref(n + 1, [(0, i + 1, w) for i, w in enumerate(wells)] + [(a, b, w) for a, b, w in pipes])))
def scc_ref(n, edges):
    tc = tc_ref(n, edges); comps_ = {frozenset(j for j in range(n) if tc[i][j] and tc[j][i]) for i in range(n)}
    return comps_
gen_dg = lambda: (lambda n: (n, [[ri(0, n - 1), ri(0, n - 1)] for _ in range(ri(0, 9))]))(ri(1, 7))
run('H13/e0', lambda ns: diff(ns['kosaraju'], gen_dg, lambda n, e: len(scc_ref(n, e))))
run('H13/e1', lambda ns: diff(ns['largestSCC'], gen_dg, lambda n, e: max(len(c) for c in scc_ref(n, e))))
def bridges_ref(n, edges):
    out = []
    for i, (u, v) in enumerate(edges):
        rest = edges[:i] + edges[i + 1:]; p, f = comps(n, rest); p2, f2 = comps(n, edges)
        if len({f(x) for x in range(n)}) > len({f2(x) for x in range(n)}): out.append(tuple(sorted((u, v))))
    return sorted(out)
def gen_ug():
    n = ri(2, 7); es = list({tuple(sorted((ri(0, n - 1), ri(0, n - 1)))) for _ in range(ri(1, 9))}); es = [list(e) for e in es if e[0] != e[1]]
    return (n, es)
run('H14/e0', lambda ns: diff(ns['criticalConnections'], gen_ug, bridges_ref, cmp=lambda g, e, a: sorted(tuple(sorted(x)) for x in g) == e))
def ap_ref(n, edges):
    base_p, base_f = comps(n, edges); base = len({base_f(x) for x in range(n)})
    out = []
    for v in range(n):
        rest = [e for e in edges if v not in e]; p, f = comps(n, rest)
        if len({f(x) for x in range(n) if x != v}) > base - 0 and len({f(x) for x in range(n) if x != v}) > len({base_f(x) for x in range(n) if x != v}): out.append(v)
    return out
run('H14/e1', lambda ns: diff(ns['articulationPoints'], gen_ug, ap_ref))
def itin_ref(t):
    best = None
    def go(cur, used, path):
        nonlocal best
        if len(path) == len(t) + 1:
            if best is None or path < best: best = path[:]
            return
        for i, (a, b) in enumerate(t):
            if not used[i] and a == cur: used[i] = True; path.append(b); go(b, used, path); path.pop(); used[i] = False
    go('JFK', [False] * len(t), ['JFK']); return best
def gen_itin():
    while True:
        cities = ['JFK', 'A', 'B', 'C']; path = ['JFK'] + [random.choice(cities) for _ in range(ri(1, 5))]
        if all(a != b for a, b in zip(path, path[1:])): t = [[a, b] for a, b in zip(path, path[1:])]; random.shuffle(t); return (t,)
run('H15/e0', lambda ns: diff(ns['findItinerary'], gen_itin, itin_ref, n=200))
def va_chk(g, e, a):
    g = [list(x) for x in g]
    return sorted(g) == sorted(map(list, a[0])) and all(x[1] == y[0] for x, y in zip(g, g[1:]))
def gen_va():
    path = [ri(0, 4) for _ in range(ri(2, 7))]; p = [[a, b] for a, b in zip(path, path[1:])]; random.shuffle(p); return (p,)
run('H15/e1', lambda ns: diff(ns['validArrangement'], gen_va, lambda p: None, cmp=va_chk))
def mbm_ref(adj, nL, nR):
    best = 0
    for perm in itertools.permutations(list(range(nR)) + [None] * nL, nL):
        used = [v for v in perm if v is not None]
        if len(used) == len(set(used)) and all(v is None or v in adj[u] for u, v in enumerate(perm)): best = max(best, len(used))
    return best
gen_bm = lambda: (lambda nL, nR: ([random.sample(range(nR), ri(0, nR)) for _ in range(nL)], nL, nR))(ri(1, 4), ri(1, 4))
run('H16/e0', lambda ns: diff(ns['maxBipartiteMatching'], gen_bm, mbm_ref, n=200))
run('H16/e1', lambda ns: diff(ns['canMatchAllLeft'], gen_bm, lambda adj, nL, nR: nL <= nR and mbm_ref(adj, nL, nR) == nL, n=200))
# ---------------- I ----------------
def ts_chk(g, e, a):
    nums, t = a
    if not e: return not g
    return len(g) == 2 and g[0] != g[1] and nums[g[0]] + nums[g[1]] == t
run('I1/e0', lambda ns: diff(ns['two_sum'], lambda: (arr(7), ri(-8, 8)), lambda a, t: any(a[i] + a[j] == t for i in range(len(a)) for j in range(i + 1, len(a))), cmp=ts_chk))
run('I1/e1', lambda ns: diff(ns['group_anagrams'], lambda: ([rs(3) for _ in range(ri(0, 7))],), lambda ws: sorted(sorted(g) for g in (lambda d: [d[k] for k in d])((lambda d: [d[''.join(sorted(w))].append(w) for w in ws] and d)(collections.defaultdict(list)) or collections.defaultdict(list))), cmp=lambda g, e, a: sorted(sorted(x) for x in g) == sorted(sorted([w for w in a[0] if sorted(w) == sorted(k)]) for k in {''.join(sorted(w)) for w in a[0]})))
run('I2/e0', lambda ns: diff(ns['contains_duplicate'], lambda: (arr(6, 0, 9),), lambda a: len(set(a)) != len(a)))
run('I2/e1', lambda ns: diff(ns['longest_consecutive'], lambda: (arr(10, 0, 12),), lambda a: max([k for x in a for k in range(1, 15) if all(x + i in a for i in range(k))] or [0])))
run('I3/e0', lambda ns: diff(ns['contains_nearby_duplicate'], lambda: (arr(8, 0, 4), ri(0, 4)), lambda a, k: any(a[i] == a[j] and j - i <= k for i in range(len(a)) for j in range(i + 1, len(a)))))
def gen_swd():
    ws = [random.choice(['a', 'b', 'c']) for _ in range(ri(2, 9))]
    ws[0] = 'a'; ws[-1] = 'b'; random.shuffle(ws)
    return (ws, 'a', 'b')
run('I3/e1', lambda ns: diff(ns['shortest_distance'], gen_swd, lambda ws, a, b: min(abs(i - j) for i, x in enumerate(ws) for j, y in enumerate(ws) if x == a and y == b)))
def lru(ns):
    for _ in range(200):
        cap = ri(1, 3); c = ns['LRUCache'](cap); od = collections.OrderedDict()
        for _ in range(20):
            k = ri(0, 4)
            if random.random() < 0.5:
                exp = -1
                if k in od: od.move_to_end(k); exp = od[k]
                eq(c.get(k), exp, f'get {k}')
            else:
                v = ri(0, 9); c.put(k, v)
                if k in od: od.move_to_end(k)
                od[k] = v
                if len(od) > cap: od.popitem(last=False)
run('I4/T', lru); run('I4/e0', lru)
def lfu(ns):
    for _ in range(300):
        cap = ri(0, 3); c = ns['LFUCache'](cap); store = {}; freq = {}; last = {}; t = 0
        for _ in range(25):
            t += 1; k = ri(0, 4)
            if random.random() < 0.5:
                exp = -1
                if k in store: freq[k] += 1; last[k] = t; exp = store[k]
                eq(c.get(k), exp, f'LFU get {k} cap={cap}')
            else:
                v = ri(0, 9); c.put(k, v)
                if cap == 0: continue
                if k in store: store[k] = v; freq[k] += 1; last[k] = t
                else:
                    if len(store) >= cap:
                        ev = min(store, key=lambda x: (freq[x], last[x])); del store[ev]; del freq[ev]; del last[ev]
                    store[k] = v; freq[k] = 1; last[k] = t
run('I4/e1', lfu)
def rset(ns):
    for _ in range(200):
        s = ns['RandomizedSet'](); ref = set()
        for _ in range(20):
            x = ri(0, 5); op = ri(0, 2)
            if op == 0: eq(s.insert(x), x not in ref, 'insert'); ref.add(x)
            elif op == 1: eq(s.remove(x), x in ref, 'remove'); ref.discard(x)
            elif ref:
                if s.get_random() not in ref: raise AssertionError('random not in set')
run('I5/e0', rset)
def blk(ns):
    for _ in range(200):
        n = ri(1, 10); bl = random.sample(range(n), ri(0, n - 1)); o = ns['Solution'](n, bl[:]); seen = set()
        for _ in range(60):
            x = o.pick()
            if not (0 <= x < n) or x in bl: raise AssertionError(f'picked {x} n={n} bl={bl}')
            seen.add(x)
        if len(seen) < n - len(bl) and n - len(bl) <= 3: raise AssertionError('not covering whitelist')
run('I5/e1', blk)
def logger(ns):
    for _ in range(100):
        lg = ns['Logger'](); last = {}; t = 0
        for _ in range(20):
            t += ri(0, 6); m = random.choice('ab'); exp = m not in last or t - last[m] >= 10
            if exp: last[m] = t
            eq(lg.should_print_message(t, m), exp, 'logger')
run('I6/e0', logger)
def tmap(ns):
    for _ in range(200):
        tm = ns['TimeMap'](); ref = collections.defaultdict(list); t = 0
        for _ in range(15):
            k = random.choice('ab')
            if random.random() < 0.5: t += ri(1, 3); v = rs(2); tm.set(k, v, t); ref[k].append((t, v))
            else:
                q = ri(0, t + 2); c = [v for tt, v in ref[k] if tt <= q]; eq(tm.get(k, q), c[-1] if c else '', 'timemap get')
run('I6/e1', tmap)
def nit(ns):
    def flatten(x): return [z for y in x for z in (flatten(y) if isinstance(y, list) else [y])]
    def gen(d=0): return [gen(d + 1) if d < 3 and random.random() < 0.3 else ri(0, 9) for _ in range(ri(0, 3))]
    for _ in range(200):
        L = gen(); it = ns['NestedIterator'](L); out = []
        while it.hasNext(): out.append(it.next())
        eq(out, flatten(L), f'nested {L}')
run('I7/e0', nit)
def bsti(ns):
    for _ in range(100):
        t, _k = gen_bst_k(); it = ns['BSTIterator'](t); out = []
        while it.hasNext(): out.append(it.next())
        eq(out, inorder(t), 'bst iterator')
run('I7/e1', bsti)
def snap(ns):
    for _ in range(200):
        n = ri(1, 5); s = ns['SnapshotArray'](n); cur = [0] * n; snaps = []
        for _ in range(20):
            op = ri(0, 2)
            if op == 0: i = ri(0, n - 1); v = ri(0, 9); s.set(i, v); cur[i] = v
            elif op == 1: eq(s.snap(), len(snaps), 'snap id'); snaps.append(cur[:])
            elif snaps: sid = ri(0, len(snaps) - 1); i = ri(0, n - 1); eq(s.get(i, sid), snaps[sid][i], 'snap get')
run('I8/e0', snap)
def ug(ns):
    for _ in range(100):
        u = ns['UndergroundSystem'](); trips = collections.defaultdict(list); t = 0; inside = {}
        for _ in range(20):
            t += ri(1, 3)
            pid = ri(0, 3)
            if pid not in inside: st = random.choice('AB'); u.checkIn(pid, st, t); inside[pid] = (st, t)
            else:
                st = random.choice('BC'); u.checkOut(pid, st, t); a, t0 = inside.pop(pid); trips[(a, st)].append(t - t0)
            for (a, b), ds in trips.items(): close(u.getAverageTime(a, b), sum(ds) / len(ds), 'avg')
run('I8/e1', ug)
# ---------------- J ----------------
def gen_single_num():
    xs = random.sample(range(-20, 20), ri(1, 5)); s = xs[0]; a = [s] + [x for x in xs[1:] for _ in (0, 1)]; random.shuffle(a); return (a,)
run('J1/e0', lambda ns: diff(ns['single_number'], gen_single_num, lambda a: next(x for x in a if a.count(x) == 1)))
def gen_s3():
    xs = random.sample(range(-20, 20), ri(2, 6)); a = xs[:2] + [x for x in xs[2:] for _ in (0, 1)]; random.shuffle(a); return (a,)
run('J1/e1', lambda ns: diff(ns['single_number3'], gen_s3, lambda a: sorted(x for x in a if a.count(x) == 1), cmp=lambda g, e, a: sorted(g) == e))
run('J2/e0', lambda ns: diff(ns['subsets'], lambda: (random.sample(range(10), ri(0, 5)),), subsets_ref, cmp=subset_cmp))
run('J3/e0', lambda ns: [eq(ns['count_bits'](n), [bin(i).count('1') for i in range(n + 1)], f'n={n}') for n in range(0, 40)])
run('J3/e1', lambda ns: diff(ns['get_sum'], lambda: (ri(-1000, 1000), ri(-1000, 1000)), lambda a, b: a + b, n=500))
run('J4/e0', lambda ns: [eq(ns['count_primes'](n), sum(1 for x in range(2, n) if all(x % d for d in range(2, int(x ** .5) + 1))), f'n={n}') for n in range(0, 200)])
def npa_ref(n):
    p = sum(1 for x in range(2, n + 1) if all(x % d for d in range(2, int(x ** .5) + 1)))
    return math.factorial(p) * math.factorial(n - p) % (10 ** 9 + 7)
run('J4/e1', lambda ns: [eq(ns['num_prime_arrangements'](n), npa_ref(n), f'n={n}') for n in range(1, 101)])
def jug_ref(x, y, t):
    seen = set(); st = [(0, 0)]
    while st:
        a, b = st.pop()
        if (a, b) in seen: continue
        seen.add((a, b))
        if a + b == t: return True
        p = min(a, y - b); q = min(b, x - a)
        st += [(x, b), (a, y), (0, b), (a, 0), (a - p, b + p), (a + q, b - q)]
    return False
run('J5/e0', lambda ns: diff(ns['can_measure_water'], lambda: (ri(1, 9), ri(1, 9), ri(0, 20)), jug_ref, n=500))
def gos_ref(a, b):
    for L in range(min(len(a), len(b)), 0, -1):
        c = a[:L]
        if len(a) % L == 0 and len(b) % L == 0 and c * (len(a) // L) == a and c * (len(b) // L) == b: return c
    return ''
run('J5/e1', lambda ns: diff(ns['gcd_of_strings'], lambda: (random.choice(['ab', 'a', 'abab', 'b']) * ri(1, 4), random.choice(['ab', 'a', 'abab', 'ba']) * ri(1, 3)), gos_ref))
run('J6/e0', lambda ns: diff(ns['my_pow'], lambda: (random.choice([2.0, -2.0, 0.5, 1.5, 3.0, -1.0, 1.0]), ri(-12, 12)), lambda x, n: x ** n, cmp=lambda g, e, a: abs(g - e) <= 1e-9 * max(1, abs(e)), n=500))
run('J6/e1', lambda ns: diff(ns['super_pow'], lambda: (ri(1, 3000), [ri(0, 9) for _ in range(ri(1, 5))]), lambda a, b: pow(a, int(''.join(map(str, b))), 1337), n=500))
run('J7/e0', lambda ns: [eq(ns['unique_paths'](m, n), math.comb(m + n - 2, m - 1), f'{m}x{n}') for m in range(1, 10) for n in range(1, 10)])
run('J7/e1', t_sm)
def area_ref(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    return (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - max(0, min(ax2, bx2) - max(ax1, bx1)) * max(0, min(ay2, by2) - max(ay1, by1))
def gen_rect():
    a = ri(-5, 5); b = ri(-5, 5); c = ri(-5, 5); d = ri(-5, 5)
    return (a, b, a + ri(0, 5), b + ri(0, 5), c, d, c + ri(0, 5), d + ri(0, 5))
run('J8/e0', lambda ns: diff(ns['compute_area'], gen_rect, area_ref, n=500))
run('J9/e0', lambda ns: [eq(ns['fib'](n), [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 4181, 6765, 10946, 17711, 28657, 46368, 75025, 121393, 196418, 317811, 514229, 832040, 1346269][n], f'n={n}') for n in range(0, 31)])
run('J9/e1', lambda ns: [eq(ns['bulb_switcher'](n), math.isqrt(n), f'n={n}') for n in range(0, 200)])
run('J10/e0', lambda ns: diff(ns['find_repeated_dna'], lambda: (''.join(random.choice('AC') for _ in range(ri(0, 25))),), lambda s: sorted({s[i:i + 10] for i in range(len(s) - 9) if s.count(s[i:i + 10]) > 1 or any(s[j:j + 10] == s[i:i + 10] for j in range(len(s) - 9) if j != i)}), cmp=lambda g, e, a: sorted(g) == e))
def lds2_ref(s):
    for L in range(len(s) - 1, 0, -1):
        seen = set()
        for i in range(len(s) - L + 1):
            if s[i:i + L] in seen: return L
            seen.add(s[i:i + L])
    return 0
run('J10/e1', lambda ns: diff(ns['longest_dup_substring'], lambda: (''.join(random.choice('ab') for _ in range(ri(2, 14))),), lds2_ref, cmp=lambda g, e, a: len(g) == e and (e == 0 or a[0].count(g) >= 2 or any(a[0][i:i + e] == g for i in range(1, len(a[0])) if a[0].find(g) != i))))

run('B10/e1', t_ra); run('E14/e1', t_ph); run('J8/e1', t_cp)
run('A21/T', lambda ns: diff(ns['is_valid'], lambda: (''.join(random.choice('()[]{}') for _ in range(ri(0, 8))),), valid_ref2, n=1500))
run('A21/e0', t_decode); run('A21/e1', t_calc)
run('A22/T', t_spiral); run('A22/e0', t_rot); run('A22/e1', t_sz)

# ---- report ----
untested = sorted(set(SRCS) - {k for k, _, _ in RESULTS})
by = collections.Counter(s for _, s, _ in RESULTS)
print('SUMMARY', dict(by), 'untested:', untested)
for k, s, m in RESULTS:
    if s != 'PASS': print(s, k, m)
