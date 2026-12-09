import json

path = r"C:\Shri\Temp\grokking-study\content\atlas\G.json"
with open(path, encoding="utf-8") as f:
    data = json.load(f)

mods = {
"G1": {
 "proof": "Preorder processes a node before its children, inorder between them, postorder after. For a BST, left < node < right, so inorder yields sorted order by induction on the BST property. A stack replays the same order by holding pending right spines, and each node is visited exactly once, giving O(n).",
 "edges": ["empty tree returns an empty list", "single node returns one element", "skewed tree (all left or all right children) makes recursion depth O(n) and the iterative stack O(n); recursion may overflow the call stack", "duplicate keys in a BST make inorder non-decreasing rather than strictly sorted"],
 "classroom": "**Classroom notes:** Bounds-down argument: each recursive call owns a contiguous slice of the traversal, so index ranges never overlap or drift. Return-contract subtlety: post-order returns a subtree result upward while pre-order carries state downward—mixing the two directions is the common traversal bug. Trie space: not applicable to plain trees; a trie costs O(total characters), not O(number of words).",
},
"G2": {
 "proof": "A queue holds nodes in arrival order, and the snapshot of its length at level start marks the exact boundary between levels, so children added during the level stay behind it and levels never mix. Variants only change what is recorded per level. Minimum depth stops at the first leaf because that is the first node with no children. Each node is enqueued and dequeued once, so O(n).",
 "edges": ["empty tree returns [] (no levels)", "single node gives one level with one value", "skewed tree has width 1, so the queue holds at most one node per level and space is O(1)", "minimum depth must stop at a leaf, not the first null child—otherwise a chain with one missing child reports depth 1 incorrectly"],
 "classroom": "**Classroom notes:** Bounds-down argument: the level boundary is fixed by the queue-length snapshot taken before any child is enqueued, so the bound on the current level cannot grow mid-level. Return-contract subtlety: BFS returns levels (lists), not a single node—confusing per-node with per-level returns breaks zigzag and right-view variants. Trie space: not applicable; queue space is O(width).",
},
"G3": {
 "proof": "Preorder's first item is always the root, and inorder splits items into left and right sizes, so each recursive call owns a contiguous, correctly-sized slice of each traversal; with a value-to-index map splits are O(1). For a sorted array, picking the middle each time balances the heights. Serialization with null markers or BFS makes structure recoverable because every child position is recorded.",
 "edges": ["empty tree serializes to an empty marker and deserializes to None", "duplicate values break the value-to-index map (use index ranges or positions instead)", "sorted array with even length has two middles—either choice keeps balance", "skewed input traversals (e.g., all left children) produce a chain and O(n) recursion depth"],
 "classroom": "**Classroom notes:** Bounds-down argument: each recursive call owns a contiguous slice of both traversals, so sizes stay correct and indices never drift out of range. Return-contract subtlety: the shared preorder iterator must be consumed in root-left-right order; consuming it in the wrong order rebuilds the wrong tree. Trie space: not applicable; construction uses O(n) extra space for the index map.",
},
"G4": {
 "proof": "In a BST left is smaller and right is larger, so inorder comes out sorted by induction. Validity is a range inherited from ancestors, not just a comparison with the parent, because a node must satisfy every ancestor's bound. Kth smallest counts during that sorted walk, stopping early. LCA walks one path using value ranges.",
 "edges": ["empty tree is a valid BST", "a node equal to an ancestor bound is invalid under strict BST (≤/≥ changes the rule)", "duplicates allowed only with a consistent convention (left ≤ or right ≥); comparing only to the parent lets bad values slip through (e.g., a right descendant smaller than an ancestor)", "skewed BST has height O(n), so recursion depth and search become O(n)"],
 "classroom": "**Classroom notes:** Bounds-down argument: each node's value must lie strictly inside the (min, max) bounds carried down from ancestors, so the bound tightens on every step. Return-contract subtlety: validation returns a boolean, but the bound must still be passed down even after a failure is found—short-circuiting is fine only if the bound is computed before the recursive call. Trie space: not applicable.",
},
"G5": {
 "proof": "Root-anchored paths carry the running value down to leaves and check it there, undoing steps on backtrack so siblings see correct state. Any-path (max path sum, diameter) returns the best one-sided gain upward while a global answer may combine both sides; the bend at a node uses left gain plus node plus right gain, and negative gains are skipped by max with zero. Prefix-sum-on-tree extends this with a map of root-prefix counts, undoing on backtrack.",
 "edges": ["empty tree: path sum with target 0 is false unless defined otherwise; max path sum is -inf", "all-negative values: max path sum is the largest single node (skipping negatives)", "skewed tree makes recursion depth O(n) and the path list O(n) per path", "Path Sum III with negative values needs prefix-count undo to avoid false matches"],
 "classroom": "**Classroom notes:** Bounds-down argument: the running sum is bounded by the path from root, so undoing on backtrack keeps the bound correct for siblings. Return-contract subtlety: the returned gain may use only one child branch even though the global answer may use both—returning the two-branch sum upward is the classic bug. Trie space: not applicable; prefix-sum map adds O(n) space.",
},
"G6": {
 "proof": "Each node gets a (row, col) coordinate, then nodes are grouped by column and ordered by row. Top view keeps the first seen per column; bottom view keeps the last. The boundary is left spine plus leaves plus reversed right spine, with corners deduplicated. BFS guarantees first-seen order for top view.",
 "edges": ["empty tree returns []", "single node: boundary is just [root], vertical order is one column", "skewed tree has one node per column for vertical order and a single spine for boundary", "ties in vertical order break by value, not arrival—BFS vs DFS arrival order differs only when ties exist"],
 "classroom": "**Classroom notes:** Bounds-down argument: column coordinates are assigned top-down, so a column's first/last seen is determined by row order. Return-contract subtlety: vertical order returns grouped lists per column, not a flat list—confusing the two breaks the tie-break rule. Trie space: not applicable.",
},
"G7": {
 "proof": "The LCA is the deepest node whose subtree contains both targets. In a plain tree, combine results from both sides; the first node where both sides return non-null is the LCA. In a BST, value ranges decide the side, so it is found by walking one path. With parent pointers, lift the deeper node to equal depth first, then walk up together.",
 "edges": ["one target is an ancestor of the other → that ancestor is the LCA", "targets not present → return None (or handle as specified)", "empty tree → None", "skewed tree makes parent-pointer lifting O(n)"],
 "classroom": "**Classroom notes:** Bounds-down argument: in a BST the LCA is bounded by the two target values, so the search path is confined between them. Return-contract subtlety: the recursive search returns the node if found, None otherwise, and the parent must combine left/right results—returning early on one side misses the LCA. Trie space: not applicable.",
},
"G8": {
 "proof": "Each node holds a map of child letters and a flag marking a complete word. Insert creates nodes along the character chain and sets the end flag; search and prefix checks follow the same chain. Operations cost one step per character, not per word, and shared prefixes are stored once.",
 "edges": ["empty string insertion: root's end flag becomes True", "searching a prefix that exists but is not a complete word returns False", "duplicate inserts are idempotent (end flag stays True)", "single-character words and words that are prefixes of others (e.g., 'a' and 'abc') need the end flag to distinguish them"],
 "classroom": "**Classroom notes:** Bounds-down argument: the path from root to node spells exactly the prefix stored there, so the depth of a node is bounded by the word length. Return-contract subtlety: search checks the end flag, startsWith does not—swapping them is the classic trie bug. Trie space: a trie uses O(total characters) nodes in the worst case; with 26-array children that is O(26·total chars), and shared prefixes reduce it.",
},
"G9": {
 "proof": "All targets go into a trie first, then a search walks the trie in parallel with the board or number bits. Branches the trie does not contain are pruned, shrinking a large search space. For XOR, the trie lets each number greedily pick the opposite bit at each level. Found words are deleted from the trie to avoid duplicate reporting.",
 "edges": ["empty word list → empty result", "board with no matching letters → empty result", "single number → XOR is 0", "grid cell reuse in one path must be temporarily marked and restored (backtrack)"],
 "classroom": "**Classroom notes:** Bounds-down argument: the trie position is bounded to equal exactly the prefix matched by the current path, so pruning is safe. Return-contract subtlety: in Word Search II, found words must be removed from the trie (or marked) to avoid reporting duplicates; returning the word without removing it inflates the result. Trie space: the bitwise trie uses O(32·n) nodes; the word trie uses O(total characters).",
},
"G10": {
 "proof": "Values stay the same while only the links change, usually in bottom-up or reverse order. Flatten threads nodes via reverse preorder with a running pointer. Invert swaps children recursively. Prune drops branches that become zero leaves after checking children. BST delete replaces with the inorder successor then removes that node.",
 "edges": ["empty tree → no change / None", "single node: flatten yields one node, invert is itself, prune removes it if zero", "BST delete of a node with two children uses the inorder successor (or predecessor); deleting the successor must handle its own children", "skewed tree makes recursion depth O(n) and pointer rewiring O(n)"],
 "classroom": "**Classroom notes:** Bounds-down argument: each recursive call guarantees the subtree satisfies the target shape before returning, so the bound on correctness holds bottom-up. Return-contract subtlety: flatten returns None but mutates in place; invert returns the (possibly new) root—confusing in-place mutation with a returned root breaks the caller. Trie space: not applicable.",
},
}

for p in data["patterns"]:
    m = mods[p["id"]]
    p["proof"] = m["proof"]
    p["edges"] = m["edges"]
    p["md"] = p["md"] + "\n\n" + m["classroom"]

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")

print("done", len(data["patterns"]))
