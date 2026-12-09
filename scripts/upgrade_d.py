import json

path = r"C:\Shri\Temp\grokking-study\content\atlas\D.json"
data = json.load(open(path, encoding="utf-8"))

proofs = {
"D1": "Every subset of the first i items is built by either keeping or dropping item i, so processing items one by one and doubling the list cannot skip or duplicate any subset. After i items the list contains exactly all 2^i subsets. The output size is unavoidable because there are 2^n subsets, so no algorithm can be asymptotically smaller.",
"D2": "Sorting makes equal values adjacent. At a given depth, skipping a value equal to the previous one at that same depth means the second copy is never chosen unless the first copy was already chosen earlier on the path. Thus every distinct multiset has exactly one construction path, and undoing each choice keeps the path honest. Pruning by value never removes a valid branch because it only removes branches that repeat an already-generated multiset.",
"D3": "You fix positions from left to right. At each position you try every still-unused item, so every complete ordering is reachable. The used array ensures no item appears twice, and undoing each choice restores the remaining multiset for the next candidate. For duplicates, skipping an equal value whose previous copy is unused at the same depth forces equal items to be used in index order, so each distinct ordering is generated exactly once. Next Permutation is the separate O(n) scan: find the rightmost ascent, swap with the smallest larger value to its right, then reverse the suffix.",
"D4": "Candidates are considered in non-decreasing index order, so each combination is built in sorted order and cannot be generated twice in different orders. Reuse is allowed by recursing at the same index; single use moves to the next index. Sorting makes the break safe: once a candidate exceeds the remainder, all later candidates also exceed it. If only a count is requested and order matters, the problem becomes unbounded knapsack counting, which has overlapping subproblems and should use a table instead of backtracking.",
"D5": "Placing one item per recursion level means each level owns one row or one cell, so a partial solution is always well-formed by construction. Conflict checks using sets or bitmasks are O(1) and test exactly the attacked lines; pruning before descending guarantees no invalid partial placement is ever extended. Undoing each placement restores the exact prior state, so siblings are independent. Bitmasking does not change correctness; it only packs the same sets into integers.",
"D6": "Marking a cell visited prevents using it twice on the current path, and restoring it on the way out makes it available to other paths. The visited set always equals exactly the cells on the current path, so a found word or path is real and no valid path is missed. Forgetting the restore is the classic bug because it shrinks the reachable space for siblings. Word Search II's trie does not change correctness; it only shares the walk across many targets.",
"D7": "At each position, every valid next piece is tried, then the problem reduces to the unconsumed suffix. Because pieces are tried in increasing end position, each partition is generated in a unique left-to-right order. Undoing each piece restores the exact state for the next candidate. Precomputing palindrome validity makes each check O(1) but does not change which pieces are valid. Restore IP Addresses adds format rules (no leading zeros except zero, value at most 255) that are checked before recursing.",
"D8": "If solve(state) is pure, meaning the same state always yields the same answer, then storing the first computed answer is safe and later calls can reuse it. The new cost is the number of distinct states times the work per state, because each state is solved once. If the cache never hits, the subproblems do not overlap, so memoization adds overhead without benefit and plain backtracking is better. The state signature must include every input that affects the answer; missing information makes the cache return wrong answers.",
}

edges_map = {
"D1": [
 "Empty input: the result is [[]], the one empty subset.",
 "n = 1: after one doubling the result is [[], [x]].",
 "Duplicates: plain doubling does not dedup; sort and use D2's skip rule when answers must be unique.",
 "Large n: there are 2^n subsets, so n must stay small (about 20 or less).",
],
"D2": [
 "No duplicates: the skip condition never triggers, so it behaves like plain subsets.",
 "All elements equal: only n + 1 distinct subsets are produced, not 2^n.",
 "Empty array: dfs(0) immediately records [[]].",
 "Combination Sum II variant: break when a candidate exceeds the remainder only after sorting; without sorting, break is unsafe.",
],
"D3": [
 "n = 0 or 1: returns [[]] or one permutation.",
 "All elements equal: only one distinct permutation is produced.",
 "Duplicates: the skip rule requires sorting and checking the previous copy's used flag; omitting it duplicates whole subtrees.",
 "Next Permutation with no ascent: reverse the whole array to the smallest order.",
],
"D4": [
 "Target 0: record the current path immediately as the empty combination.",
 "Candidate larger than target: no combination is possible with it or any later candidate after sorting.",
 "Duplicates with no reuse: apply D2's same-depth skip rule.",
 "Reuse allowed with a candidate equal to 0: handle zero candidates separately to avoid an infinite loop.",
],
"D5": [
 "n = 1: one queen gives one solution.",
 "No solution: the search exhausts all placements and correctly returns empty.",
 "Pruning must happen before recursion; checking after descending can leave dead states in the path.",
 "Sudoku: collecting empty cells first avoids scanning the board each step but does not change the result.",
],
"D6": [
 "Single-cell grid or word length 1: mark, record, then restore correctly.",
 "No path: exhaustive search returns false or empty without false positives.",
 "Forgetting restore: siblings fail to find valid paths; this is a correctness bug, not just slow code.",
 "Word Search II: deleting a found word from the trie prevents duplicate reports without affecting other words.",
],
"D7": [
 "Empty string: record only if the whole string has been consumed; otherwise no partition.",
 "Single character: it is always a palindrome, so there is one partition.",
 "Leading zero in an IP segment: invalid unless the segment is exactly '0'.",
 "Palindrome table: include the length-1 and length-2 base cases or validity checks fail.",
],
"D8": [
 "Base cases must be defined before the memo lookup to avoid infinite recursion.",
 "State missing information: the cache returns wrong answers; fix the signature, not the cache.",
 "No overlap: the cache never hits, so keep plain backtracking.",
 "Bottom-up flip: use the same recurrence, but compute states in dependency order and roll space if possible.",
],
}

classroom = {
"D1": "Dedup invariant: none in the plain version—every subset of the prefix appears once by construction, but duplicate input values create duplicate subsets. State-space size: 2^n subsets, n·2^n total output. Memoization does not apply because this is enumeration, not a repeated-state optimization problem.",
"D2": "Dedup invariant: at each depth, choose copies of an equal value in increasing index order; never pick a later copy before an earlier one. State-space size: up to 2^n subsets, but duplicates collapse many branches. Memoization does not apply because each distinct multiset is generated once and there are no overlapping subproblems to reuse.",
"D3": "Dedup invariant: equal items must be consumed in index order; a later copy is allowed only after its earlier copy is used. State-space size: n! permutations, fewer with duplicates. Memoization does not apply to full enumeration; it applies only to counting variants where state can be summarized, and only if subproblems overlap.",
"D4": "Dedup invariant: combinations are generated in non-decreasing candidate index order, so each multiset has one canonical order. State-space size: exponential in the number of candidates and the target. Memoization applies only to the counting version (Combination Sum IV), where order matters and states repeat; listing all combinations has no useful overlap.",
"D5": "Dedup invariant: not applicable; validity is enforced by conflict-free partial placements. State-space size: factorial or exponential worst case, reduced by pruning. Memoization does not apply because each partial placement is unique and there are no repeated states to cache.",
"D6": "Dedup invariant: visited set equals exactly the cells on the current path; restoring on backtrack keeps this true. State-space size: up to 4^L paths of length L in an m×n grid. Memoization generally does not apply because paths are unique sequences of cells; a trie only shares prefix work across multiple targets.",
"D7": "Dedup invariant: partitions are generated in unique left-to-right piece order; no two different recursion paths produce the same partition. State-space size: up to 2^(n-1) splits. Memoization applies to Different Ways to Add Parentheses (interval DP by substring), but not to listing all partitions because each partition is distinct.",
"D8": "Dedup invariant: not applicable to distinct solutions; the invariant is purity—same state implies same answer. State-space size: number of distinct states, which determines the memoized complexity. Memoization applies exactly when subproblems overlap (cache hits); otherwise plain backtracking is the right tool.",
}

for p in data["patterns"]:
    pid = p["id"]
    p["proof"] = proofs[pid]
    p["edges"] = edges_map[pid]
    p["md"] = p["md"].rstrip() + "\n\n**Classroom notes:** " + classroom[pid]

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("done", len(data["patterns"]))
