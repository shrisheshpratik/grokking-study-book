import json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
# reuse helpers + reference solutions from the atlas harness (it also re-runs atlas tests; we discard those results)
_argv = sys.argv[:]
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open(sys.argv[0].replace('test_modules.py', 'test_atlas.py')).read().split('# ---- report ----')[0])
RESULTS.clear()
SRCS.clear(); SRCS.update(dict(json.load(open(_argv[2]))))

M = lambda k: k  # keys are like 'two-pointers/T'
run('two-pointers/T', lambda ns: (sc({'sort_colors': ns['sort_colors']}), diff(lambda a, t: ns['two_sum_sorted'](a, t), gen_sorted_t, two_sum_ref, cmp=lambda g, e, a: (g is None) if not e else a[0][g[0]] + a[0][g[1]] == a[1])))
run('fast-slow-pointers/T', lambda ns: (cyc('cycle_entry')(ns), rnfe(ns), [eq(ns['middle'](mk_list(list(range(n)))).val, n // 2, 'middle') for n in range(1, 9)]))
run('sliding-window/T', lambda ns: (diff(ns['longest'], lambda: (list(rs(10)),), lambda a: lls_ref(''.join(a))), diff(ns['shortest'], lambda: (arr(8, 1, 5), ri(1, 15)), lambda a, t: msl_ref(t, a)),
                                     diff(ns['min_window'], lambda: (''.join(random.choice('abc') for _ in range(ri(0, 9))), ''.join(random.choice('abc') for _ in range(ri(1, 3)))), mw_ref, cmp=lambda g, e, a: len(g) == len(e))))
run('intervals/T', lambda ns: (diff(ns['merge'], gen_iv, merge_ref), diff(ns['max_disjoint'], lambda: ([(lambda s: [s, ri(s + 1, s + 4)])(ri(0, 8)) for _ in range(ri(1, 7))],), lambda iv: len(iv) - eoi_ref(iv)), diff(ns['min_rooms'], gen_mt, rooms_ref)))
run('linked-list-inplace/T', lambda ns: (rl({'reorder_list': ns['reorder']}), diff(lambda a, b: to_list(ns['merge'](mk_list(a), mk_list(b))), lambda: (sorted(arr(5)), sorted(arr(5))), lambda a, b: sorted(a + b))))
run('two-heaps/T', medchk('MedianFinder', 'add', 'median'))
run('k-way-merge/T', lambda ns: (diff(ns['merge_k'], lambda: ([sorted(arr(4)) for _ in range(ri(0, 4))],), lambda ls: sorted(sum(ls, []))), diff(ns['kth_matrix'], gen_mat, lambda m, k: sorted(sum(m, []))[k - 1])))
run('top-k/T', lambda ns: (diff(ns['kth_largest_stream'], lambda: (lambda a: (a, ri(1, len(a))))(arr(9, -5, 5, 1)), lambda a, k: sorted(a)[-k]), diff(ns['top_k_frequent'], gen_topk, topk_ref, cmp=lambda g, e, a: sorted(g) == e)))
def gen_rot_dup():
    a = sorted(arr(8, 0, 4, 1)); r = ri(0, len(a) - 1); return (a[r:] + a[:r], ri(-1, 5))
run('modified-binary-search/T', lambda ns: (diff(ns['lower_bound'], lambda: (sorted(arr(8)), ri(-6, 6)), lambda a, x: bisect.bisect_left(a, x)),
    diff(ns['search_rotated'], gen_rot_dup, lambda a, t: t in a, cmp=lambda g, e, a: (g == -1) if not e else a[0][g] == a[1], n=2000),
    diff(lambda p, h: ns['min_feasible'](1, max(p), lambda k: sum(-(-x // k) for x in p) <= h), lambda: (lambda p: (p, ri(len(p), len(p) + 6)))(arr(5, 1, 12, 1)), koko_ref)))
run('subsets/T', lambda ns: (diff(ns['subsets_cascade'], lambda: (random.sample(range(10), ri(0, 5)),), subsets_ref, cmp=subset_cmp), diff(ns['subsets_dedup'], lambda: (arr(6, 0, 3),), subsets_ref, cmp=subset_cmp), diff(ns['subsets_bits'], lambda: (random.sample(range(10), ri(0, 5)),), subsets_ref, cmp=subset_cmp)))
run('greedy/T', lambda ns: (diff(ns['jump_game_ii'], lambda: (arr(8, 0, 3, 1),), lambda a: -1 if jump_ref(a) == math.inf else jump_ref(a)), diff(ns['course_schedule_iii'], gen_courses, sc3_ref)))
run('backtracking/T', lambda ns: (diff(ns['combination_sum_ii'], gen_cs2, cs2_ref, cmp=subset_cmp), diff(ns['combination_sum'], lambda: (random.sample(range(2, 9), ri(1, 4)), ri(1, 14)), cs1_ref, cmp=subset_cmp), [eq(ns['n_queens_count'](n), c, f'nq {n}') for n, c in NQ.items()]))
run('dynamic-programming/T', lambda ns: (diff(ns['subset_sum'], lambda: (arr(6, 1, 9, 1), ri(0, 20)), lambda a, t: any(sum(c) == t for r in range(len(a) + 1) for c in itertools.combinations(a, r))),
    diff(ns['coin_change_ways'], lambda: (random.sample(range(1, 9), ri(1, 3)), ri(0, 20)), lambda c, a: change_ref(a, c)), diff(ns['lcs'], lambda: (rs(), rs()), lcs_ref), diff(ns['lis'], lambda: (arr(8, 0, 6),), lambda a: lis_ref(a) if a else 0), diff(ns['stock_cooldown'], lambda: (arr(8, 0, 9),), lambda p: cool_ref(p) if p else 0)))
run('cyclic-sort/T', lambda ns: (cs(ns), diff(ns['find_corrupt_pair'], gen_mis, lambda a: [next(x for x in a if a.count(x) == 2), next(x for x in range(1, len(a) + 1) if x not in a)])))
def rounds_ref(n, e):
    if has_cycle(n, e): return -1
    @lru_cache(None)
    def depth(v): return 1 + max([depth(u) for u, w in e if w == v] or [0])
    return max(depth(v) for v in range(n))
run('topological-sort/T', lambda ns: (diff(ns['topo'], gen_dag, lambda n, e: has_cycle(n, e), cmp=lambda g, e, a: (g == []) if e else topo_valid(g, *a)), diff(ns['parallel_rounds'], gen_dag, rounds_ref)))
run('sort-and-search/T', lambda ns: (diff(ns['three_sum'], lambda: (arr(8, -4, 4),), lambda a: sorted(set(tuple(sorted(t)) for t in itertools.combinations(a, 3) if sum(t) == 0)), cmp=lambda g, e, a: sorted(tuple(sorted(t)) for t in g) == e),
    diff(ns['count_inversions'], lambda: (arr(8),), lambda a: sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])), diff(ns['quickselect'], lambda: (lambda a: (a, ri(0, len(a) - 1)))(arr(9, 0, 3, 1)), lambda a, k: sorted(a)[k], n=1000)))
def mrot_ref(m): return [list(r) for r in zip(*m[::-1])]
def spiral_ref(m):
    out = []; m = [r[:] for r in m]
    while m: out += m.pop(0); m = [list(r) for r in zip(*m)][::-1]
    return out
gen_m = lambda: ((lambda R, C: [[ri(0, 9) for _ in range(C)] for _ in range(R)])(ri(1, 4), ri(1, 4)),)
def rotchk(ns):
    for _ in range(200):
        n = ri(1, 5); m = [[ri(0, 9) for _ in range(n)] for _ in range(n)]; b = [r[:] for r in m]; ns['rotate'](b); eq(b, mrot_ref(m), 'rotate')
def gen_sm():
    R, C = ri(1, 4), ri(1, 4); m = [[0] * C for _ in range(R)]
    for i in range(R):
        for j in range(C): m[i][j] = max(m[i - 1][j] if i else 0, m[i][j - 1] if j else 0) + ri(1, 3)
    return (m, ri(0, 15))
run('matrices/T', lambda ns: (rotchk(ns), diff(ns['spiral'], gen_m, spiral_ref), diff(ns['search_matrix'], gen_sm, lambda m, t: any(t in r for r in m))))
def valid_ref(s):
    while any(p in s for p in ('()', '[]', '{}')):
        for p in ('()', '[]', '{}'): s = s.replace(p, '')
    return s == ''
def minstack(ns):
    for _ in range(100):
        st = ns['MinStack'](); ref = []
        for _ in range(20):
            if ref and random.random() < 0.4: st.pop(); ref.pop()
            else: x = ri(-5, 5); st.push(x); ref.append(x)
            if ref: eq(st.top(), ref[-1], 'top'); eq(st.getMin(), min(ref), 'getMin')
def rpn_ref(t):
    st = []
    for x in t:
        if x in '+-*/' and len(x) == 1:
            b, a = st.pop(), st.pop(); st.append(a + b if x == '+' else a - b if x == '-' else a * b if x == '*' else int(a / b))
        else: st.append(int(x))
    return st[0]
def gen_rpn():
    toks = [str(ri(-9, 9))]; depth = 1
    for _ in range(ri(0, 5)): toks.append(str(ri(1, 9) * random.choice([1, -1]))); toks.append(random.choice('+-*/'))
    return (toks,)
run('stacks/T', lambda ns: (diff(ns['valid'], lambda: (''.join(random.choice('()[]{}') for _ in range(ri(0, 8))),), valid_ref, n=1000), diff(ns['rpn'], gen_rpn, rpn_ref, n=500), minstack(ns)))
run('graphs/T', lambda ns: (diff(lambda n, e: ns['components'](n, ns['build'](n, e)), gen_graph, lambda n, e: (lambda p, f: len({f(i) for i in range(n)}))(*comps(n, e))), cg({'Node': type('N', (), {'__init__': lambda s, v=0, nb=None: (setattr(s, 'val', v), setattr(s, 'neighbors', nb or []))[0]}), 'cloneGraph': ns['clone_graph']})))
run('tree-dfs/T', lambda ns: (diff(ns['path_sum_ii'], lambda: (rand_tree(ri(0, 8), -3, 3), ri(-4, 4)), ps_ref, cmp=lambda g, e, a: sorted(map(list, g)) == e), diff(ns['max_path_sum'], lambda: (rand_tree(ri(1, 7)),), mps_tree), diff(ns['validate_bst'], gen_bstish, valid_bst_ref)))
def mind(t):
    if not t: return 0
    if not t.left and not t.right: return 1
    return 1 + min(mind(c) for c in (t.left, t.right) if c)
run('tree-bfs/T', lambda ns: (diff(ns['level_order'], gt, levels), diff(ns['zigzag'], gt, lambda t: [l if i % 2 == 0 else l[::-1] for i, l in enumerate(levels(t))]), diff(ns['right_view'], gt, lambda t: [l[-1] for l in levels(t)]), diff(ns['min_depth'], gt, mind)))
def trie_wild(ns):
    for _ in range(200):
        t = ns['Trie'](); ws = [rs(4) for _ in range(ri(0, 5))]
        for w in ws: t.insert(w)
        q = ''.join(random.choice('abc.') for _ in range(ri(0, 4)))
        exp = any(len(w) == len(q) and all(c == '.' or c == d for c, d in zip(q, w)) for w in ws)
        eq(bool(t.search(q)), exp, f'wild {q} in {ws}')
def xort(ns):
    for _ in range(200):
        a = arr(6, 0, 1000, 1); t = ns['XorTrie']()
        for x in a: t.insert(x)
        q = ri(0, 1000); eq(t.best(q), max(q ^ x for x in a), 'xor best')
run('trie/T', lambda ns: (trie_wild(ns), xort(ns)))
run('hash-maps/T', lambda ns: (diff(ns['two_sum'], lambda: (arr(7), ri(-8, 8)), lambda a, t: any(a[i] + a[j] == t for i in range(len(a)) for j in range(i + 1, len(a))), cmp=ts_chk), diff(ns['longest_consecutive'], lambda: (arr(10, 0, 12),), lambda a: max([k for x in a for k in range(1, 15) if all(x + i in a for i in range(k))] or [0])), diff(ns['accounts_merge'], gen_acc, am_ref, cmp=lambda g, e, a: sorted(g) == e)))
run('knowing-what-to-track/T', lambda ns: (diff(ns['max_subarray'], lambda: (arr(8, -5, 5, 1),), lambda a: max(sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))), diff(ns['majority'], gen_maj, lambda a: collections.Counter(a).most_common(1)[0][0]), diff(ns['product_except_self'], lambda: (arr(7, -3, 3, 2),), lambda a: [math.prod(a[:i] + a[i + 1:]) for i in range(len(a))])))
run('union-find/T', lambda ns: (dsu(ns), diff(ns['accounts_merge'], gen_acc, am_ref, cmp=lambda g, e, a: sorted(g) == e)))
def rset2(ns):
    for _ in range(200):
        s = ns['RandomizedSet'](); ref = set()
        for _ in range(20):
            x = ri(0, 5); op = ri(0, 2)
            if op == 0: eq(s.insert(x), x not in ref, 'insert'); ref.add(x)
            elif op == 1: eq(s.remove(x), x in ref, 'remove'); ref.discard(x)
            elif ref and s.getRandom() not in ref: raise AssertionError('random')
run('custom-data-structures/T', lambda ns: (lru(ns), rset2(ns)))
run('bitwise/T', lambda ns: (diff(ns['single_number_iii'], gen_s3, lambda a: sorted(x for x in a if a.count(x) == 1), cmp=lambda g, e, a: sorted(g) == e), [eq(ns['counting_bits'](n), [bin(i).count('1') for i in range(n + 1)], 'cb') for n in range(30)], diff(ns['add'], lambda: (ri(-1000, 1000), ri(-1000, 1000)), lambda a, b: a + b, n=500)))
def hull_ref(pts):
    pts = sorted(set(map(tuple, pts)))
    if len(pts) <= 2: return set(pts)
    out = set()
    for p in pts:
        # p is a hull vertex (strict) iff not in convex hull of others' ... approximate: use extreme direction test
        pass
    return None
def hullchk(ns):
    for _ in range(300):
        pts = list({(ri(0, 6), ri(0, 6)) for _ in range(ri(1, 9))}); h = ns['hull'](pts[:])
        if len(pts) <= 2: continue
        # every point inside or on hull (CCW), hull vertices strictly convex
        n = len(h)
        if n < 3:
            # all collinear
            if any(ns['cross'](pts[0], pts[1], p) != 0 for p in pts): raise AssertionError(f'hull too small {pts} -> {h}')
            continue
        for i in range(n):
            if ns['cross'](h[i], h[(i + 1) % n], h[(i + 2) % n]) <= 0: raise AssertionError(f'not strictly convex {h}')
            for p in pts:
                if ns['cross'](h[i], h[(i + 1) % n], p) < 0: raise AssertionError(f'point outside {p} hull {h}')
run('math-geometry/T', lambda ns: ([eq(ns['count_primes'](n), sum(1 for x in range(2, n) if all(x % d for d in range(2, int(x ** .5) + 1))), f'cp {n}') for n in range(0, 200)], diff(ns['powmod'], lambda: (ri(0, 50), ri(0, 50), ri(1, 50)), lambda a, e, m: pow(a, e, m), n=500), close(ns['shoelace']([(0, 0), (4, 0), (4, 3)]), 6.0, 'shoelace'), hullchk(ns)))
run('monotonic-stack/T', lambda ns: (diff(ns['next_greater'], lambda: (arr(9),), lambda a: [next((y for y in a[i + 1:] if y > a[i]), -1) for i in range(len(a))]), diff(ns['largest_rectangle'], lambda: (arr(8, 0, 6, 1),), lambda h: max(min(h[i:j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h) + 1))), diff(ns['window_max'], gak, mwr)))
def r2(ns):
    for _ in range(200):
        R, C = ri(1, 4), ri(1, 4); a = [[ri(-5, 5) for _ in range(C)] for _ in range(R)]; P = ns['build2d'](a)
        r1, r2_ = sorted((ri(0, R - 1), ri(0, R - 1))); c1, c2 = sorted((ri(0, C - 1), ri(0, C - 1)))
        eq(ns['rect_sum'](P, r1, c1, r2_, c2), sum(a[i][j] for i in range(r1, r2_ + 1) for j in range(c1, c2 + 1)), 'rect')
run('prefix-sum/T', lambda ns: (diff(ns['count_sum_k'], lambda: (arr(8, -3, 3), ri(-3, 3)), csk), diff(ns['longest_sum_k'], lambda: (arr(8, -3, 3), ri(-3, 3)), lambda a, k: max([j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if sum(a[i:j]) == k] or [0])),
    diff(ns['range_add'], lambda: (lambda n: (n, [(lambda l: [l, ri(l, n - 1), ri(-5, 5)])(ri(0, n - 1)) for _ in range(ri(0, 5))]))(ri(1, 6)), lambda n, u: [sum(v for l, r, v in u if l <= i <= r) for i in range(n)]), r2(ns)))
SRCS['ordered-set/T'] = '#'+SRCS['ordered-set/T'].split('# hand-rolled')[1]
def bitk(ns):
    for _ in range(200):
        n = ri(1, 12); b = ns['BIT'](n); cnt = [0] * (n + 1)
        for _ in range(10):
            i = ri(1, n); b.add(i, 1); cnt[i] += 1
            tot = sum(cnt); k = ri(1, tot); acc = 0
            for j in range(1, n + 1):
                acc += cnt[j]
                if acc >= k: break
            eq(b.kth(k), j, f'kth {k} counts {cnt}')
run('ordered-set/T', bitk, note='sortedcontainers demo lines skipped (third-party)')
run('segment-tree/T', seg)
run('fenwick-tree/T', lambda ns: diff(ns['smaller_after_self'], lambda: (arr(8, -4, 4),), csmall))
def gen_adj_dir(): n = ri(1, 6); return (n, [[ri(0, n - 1) for _ in range(ri(0, 2))] for _ in range(n)])
def bridges_chk(ns):
    for _ in range(300):
        n, es = gen_ug(); adj = [[] for _ in range(n)]
        for i, (u, v) in enumerate(es): adj[u].append((v, i)); adj[v].append((u, i))
        g = ns['bridges'](n, adj); eq(sorted(tuple(sorted(x)) for x in g), bridges_ref(n, es), f'bridges {es}')
run('graph-dfs/T', lambda ns: (diff(ns['has_cycle_directed'], gen_adj_dir, lambda n, adj: has_cycle(n, [(u, v) for u in range(n) for v in adj[u]])), bridges_chk(ns)))
def zob(ns):
    for _ in range(300):
        n = ri(1, 6); adj = [[(ri(0, n - 1), ri(0, 1)) for _ in range(ri(0, 3))] for _ in range(n)]; s = ri(0, n - 1)
        eq(ns['zero_one_bfs'](n, adj, s), dj_ref(n, adj, s), '0-1 bfs')
def msb(ns):
    for _ in range(200):
        g = gen_grid([0, 1]); R, C = len(g), len(g[0]); src = [(r, c) for r in range(R) for c in range(C) if g[r][c] == 0]
        if not src: continue
        d = ns['multi_source'](g, src); eq(d, um_ref(g), 'multi-source')
run('graph-bfs/T', lambda ns: (zob(ns), msb(ns)))
run('state-space-bfs/T', lambda ns: (diff(ns['ladder_length'], gen_wl, wl_ref), diff(ns['open_lock'], lambda: ([''.join(str(ri(0, 2)) for _ in range(4)) for _ in range(ri(0, 8))], ''.join(str(ri(0, 2)) for _ in range(4))), ol_ref, n=150)))
run('grid-graph/T', lambda ns: (diff(ns['num_islands'], lambda: (gen_grid(['0', '1']),), isl_ref), diff(ns['oranges'], lambda: (gen_grid([0, 1, 1, 2]),), rot_ref)))
def floyd_ref(n, edges): return [dj_ref(n, [[(v, w) for a, v, w in edges if a == u] for u in range(n)], s) for s in range(n)]
run('weighted-shortest-paths/T', lambda ns: (diff(ns['dijkstra'], lambda: (lambda n: (n, [[(ri(0, n - 1), ri(0, 9)) for _ in range(ri(0, 3))] for _ in range(n)], ri(0, n - 1)))(ri(1, 6)), dj_ref),
    diff(ns['cheapest_k'], lambda: (lambda n: (n, [[a, b, ri(1, 9)] for a, b in {(ri(0, n - 1), ri(0, n - 1)) for _ in range(ri(0, 9))} if a != b], ri(0, n - 1), ri(0, n - 1), ri(0, 3)))(ri(2, 5)), cf_ref, cmp=lambda g, e, a: g == e or (a[2] == a[3] and g == 0)),
    diff(ns['floyd'], lambda: (lambda n: (n, [[ri(0, n - 1), ri(0, n - 1), ri(0, 9)] for _ in range(ri(0, 8))]))(ri(1, 5)), floyd_ref)))
def mstchk(ns):
    for _ in range(300):
        n = ri(1, 6); es = [(ri(1, 9), ri(0, n - 1), ri(0, n - 1)) for _ in range(ri(0, 9))]
        p, f = comps(n, [(u, v) for _, u, v in es]); connected = len({f(i) for i in range(n)}) == 1
        exp = mst_ref(n, [(u, v, w) for w, u, v in es]) if connected else -1
        eq(ns['kruskal'](n, es), exp, f'kruskal {n} {es}')
        W = [[math.inf] * n for _ in range(n)]
        for w, u, v in es:
            if u != v: W[u][v] = W[v][u] = min(W[u][v], w)
        eq(ns['prim_dense'](n, W), exp, f'prim {n} {es}')
run('mst/T', mstchk)
run('advanced-graphs/T', lambda ns: (diff(lambda n, e: ns['tarjan_scc'](n, [[v for u2, v in e if u2 == u] for u in range(n)]), gen_dg, lambda n, e: scc_ref(n, e), cmp=lambda g, e, a: {frozenset(c) for c in g} == e and sum(map(len, g)) == a[0]), diff(ns['euler_itinerary'], gen_itin, itin_ref, n=200)))

for k in sorted(SRCS):
    if '/' in k and not k.endswith('/T'):
        def _x(ns): pass
        run(k, _x)
print('MODULE SUMMARY', dict(collections.Counter(s for _, s, _ in RESULTS)))
for k, s, m in RESULTS: print(s, k, m if s != 'PASS' else '')
print('not run:', sorted(set(SRCS) - {k for k, _, _ in RESULTS}))
