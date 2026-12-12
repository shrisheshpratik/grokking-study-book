# -*- coding: utf-8 -*-
# Execute every module template + foundation section code + atlas template/example;
# then functional spot-tests for each wave-1/wave-2 reported bug.
import io, json, glob, sys, ast
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
def load(p): return json.load(io.open(p, encoding="utf-8"))

exec_fails = []
ns_mod = {}
for f in sorted(glob.glob(R + r"\content\modules\*.json")):
    m = load(f)
    t = m.get("template")
    if t and t.get("src"):
        ns = {}
        try:
            exec(compile(t["src"], m["id"], "exec"), ns)
            ns_mod[m["id"]] = ns
        except Exception as e:
            exec_fails.append((m["id"], "template", type(e).__name__, str(e)[:120]))
for f in sorted(glob.glob(R + r"\content\atlas\*.json")):
    fam = load(f)
    for p in fam["patterns"]:
        for key, src in [("template", (p.get("template") or {}).get("src"))] + \
                        [("example%d" % i, e.get("code")) for i, e in enumerate(p.get("examples") or [])]:
            if not src: continue
            try:
                exec(compile(src, p["id"] + key, "exec"), {})
            except Exception as e:
                exec_fails.append((p["id"], key, type(e).__name__, str(e)[:120]))
for fnd in load(R + r"\content\foundations.json"):
    for s in fnd.get("sections", []):
        c = s.get("code")
        if c and c.get("src"):
            try:
                exec(compile(c["src"], fnd["id"] + "/" + s["h"], "exec"), {})
            except Exception as e:
                exec_fails.append((fnd["id"], s["h"], type(e).__name__, str(e)[:120]))
print("exec failures:", len(exec_fails))
for x in exec_fails: print("  EXEC FAIL", x)

T = []
def test(mod, name, fn):
    ns = ns_mod.get(mod)
    if ns is None or name not in ns:
        T.append((mod, name, "MISSING")); return
    try:
        ok, detail = fn(ns[name])
        T.append((mod, name, "PASS" if ok else "FAIL " + str(detail)))
    except Exception as e:
        T.append((mod, name, "RAISE " + type(e).__name__ + " " + str(e)[:80]))

test("intervals", "min_rooms", lambda f: (f([(0, 1), (0, 2), (0, 10), (3, 4)]) == 3, f([(0, 1), (0, 2), (0, 10), (3, 4)])))
test("sliding-window", "min_window", lambda f: (f("AB", "") == "", f("AB", "")))
test("linked-list-inplace", "reorder", lambda f: (f(None) is None, "None"))
def _median_test(C):
    try:
        v = C().median()
        return (v is None, v)
    except ValueError:
        return (True, "ValueError is the defined empty-stream signal")
test("two-heaps", "MedianFinder", _median_test)
test("top-k", "top_k_frequent", lambda f: (f([1, 1, 2], 0) == [], f([1, 1, 2], 0)))
test("modified-binary-search", "search_rotated", lambda f: (f([1, 0, 1, 1, 1], 0) != -1, f([1, 0, 1, 1, 1], 0)))
test("subsets", "subsets_dedup", lambda f: (lambda a: (f(a) is not None and a == [2, 1, 2], a))([2, 1, 2]))
test("backtracking", "combination_sum", lambda f: ([2, 2, 3] in f([2, 3, 6, 7], 7), f([2, 3, 6, 7], 7)))
test("topological-sort", "parallel_rounds", lambda f: (f(2, [[0, 1], [1, 0]]) in (-1, None), f(2, [[0, 1], [1, 0]])))
test("stacks", "rpn", lambda f: (f(["9007199254740993", "1", "/"]) == 9007199254740993, f(["9007199254740993", "1", "/"])))
test("hash-maps", "accounts_merge", lambda f: (len(f([["John", "a@x", "b@x"], ["John", "b@x", "c@x"]])) == 1, "merge"))
test("custom-data-structures", "LRUCache", lambda C: (lambda c: (c.put(1, 1) is None or True, True))(C(0)))
test("math-geometry", "powmod", lambda f: (f(5, 0, 1) == 0, f(5, 0, 1)))
test("graph-bfs", "multi_source", lambda f: (f([], []) == [], f([], [])))
test("grid-graph", "oranges", lambda f: (f([]) in (0, -1, None), f([])))
test("knowing-what-to-track", "max_subarray", lambda f: (f([]) == 0, f([])))
test("advanced-graphs", "euler_itinerary", lambda f: (f([]) in ([], None), f([])))
test("greedy", "jump_game_ii", lambda f: (f([0, 1]) in (-1, None), f([0, 1])))
print("functional tests:", len(T))
for t in T: print("  ", t[0], t[1], "->", t[2])
bad = [t for t in T if not t[2].startswith("PASS")]
print("FAILURES:", len(bad))
