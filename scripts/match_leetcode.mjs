// Match every course problem guide to a LeetCode problem (when one exists).
// Output: content/leetcode-map.json  { "NN|Title": {n, slug, title, url, paid, how} }
//         raw/leetcode-unmatched.txt
import { readFileSync, writeFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const lc = JSON.parse(readFileSync(join(R, "raw/leetcode_all.json"), "utf8"))

const STOP = new Set(["the", "a", "an", "of", "in", "to", "with", "and", "for", "on", "is", "are", "be", "from", "by"])
function tokens(s) {
  return String(s).toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, " ").split(/\s+/).filter(Boolean)
}
function normSet(s) {
  let t = tokens(s).filter(w => w !== "problem")
  return new Set(t)
}
function normStr(s) { return [...normSet(s)].sort().join(" ") }
// word ORDER matters: "Integer to Roman" vs "Roman to Integer" share every word
function orderedTokens(s) { return tokens(s).filter(w => w !== "problem") }
function orderSim(a, b) {   // longest common subsequence of the two token lists / longer length
  const x = orderedTokens(a), y = orderedTokens(b), dp = new Array(y.length + 1).fill(0)
  for (const t of x) { let prev = 0; for (let j = 1; j <= y.length; j++) { const tmp = dp[j]; dp[j] = t === y[j - 1] ? prev + 1 : Math.max(dp[j], dp[j - 1]); prev = tmp } }
  return dp[y.length] / Math.max(x.length, y.length, 1)
}

const lcIdx = lc.map(p => ({ ...p, set: normSet(p.title), key: normStr(p.title) }))
const byKey = new Map()
for (const p of lcIdx) { if (!byKey.has(p.key)) byKey.set(p.key, []); byKey.get(p.key).push(p) }
// inverted index on rarest token to prune candidates
const inv = new Map()
for (const p of lcIdx) for (const t of p.set) { if (!inv.has(t)) inv.set(t, []); inv.get(t).push(p) }

const ALIASES = {
  // educative normalized -> leetcode slug (curated renames; grown from unmatched review)
  "3sum": "3sum", "4sum": "4sum",
  "container with most water": "container-with-most-water",
  "trapping rain water": "trapping-rain-water",
  "two sum ii": "two-sum-ii-input-array-is-sorted",
  "two sum": "two-sum",
  "my calendar i": "my-calendar-i", "my calendar ii": "my-calendar-ii", "my calendar iii": "my-calendar-iii",
  "longest consecutive sequence": "longest-consecutive-sequence",
  "minimum window substring": "minimum-window-substring",
  "find all anagrams in a string": "find-all-anagrams-in-a-string",
  "permutation in string": "permutation-in-string",
  "sliding window maximum": "sliding-window-maximum",
  "minimum size subarray sum": "minimum-size-subarray-sum",
  "longest substring without repeating characters": "longest-substring-without-repeating-characters",
  "fruit into baskets": "fruit-into-baskets",
  "find first and last position of element in sorted array": "find-first-and-last-position-of-element-in-sorted-array",
  "search in rotated sorted array": "search-in-rotated-sorted-array",
  "search in rotated sorted array ii": "search-in-rotated-sorted-array-ii",
  "find minimum in rotated sorted array": "find-minimum-in-rotated-sorted-array",
  "find minimum in rotated sorted array ii": "find-minimum-in-rotated-sorted-array-ii",
  "koko eating bananas": "koko-eating-bananas",
  "capacity to ship packages within d days": "capacity-to-ship-packages-within-d-days",
  "split array largest sum": "split-array-largest-sum",
  "median of two sorted arrays": "median-of-two-sorted-arrays",
  "find peak element": "find-peak-element",
  "peak index in a mountain array": "peak-index-in-a-mountain-array",
  "single element in a sorted array": "single-element-in-a-sorted-array",
  "search insert position": "search-insert-position",
  "kth largest element in an array": "kth-largest-element-in-an-array",
  "top k frequent elements": "top-k-frequent-elements",
  "k closest points to origin": "k-closest-points-to-origin",
  "merge k sorted lists": "merge-k-sorted-lists",
  "find median from data stream": "find-median-from-data-stream",
  "sliding window median": "sliding-window-median",
  "subsets": "subsets", "subsets ii": "subsets-ii",
  "permutations": "permutations", "permutations ii": "permutations-ii",
  "combination sum": "combination-sum", "combination sum ii": "combination-sum-ii",
  "combination sum iii": "combination-sum-iii", "combination sum iv": "combination-sum-iv",
  "n queens": "n-queens", "n queens ii": "n-queens-ii",
  "sudoku solver": "sudoku-solver",
  "word search": "word-search", "word search ii": "word-search-ii",
  "palindrome partitioning": "palindrome-partitioning",
  "restore ip addresses": "restore-ip-addresses",
  "letter combinations of a phone number": "letter-combinations-of-a-phone-number",
  "generate parentheses": "generate-parentheses",
  "partition equal subset sum": "partition-equal-subset-sum",
  "subset sum": null,
  "coin change": "coin-change", "coin change ii": "coin-change-ii",
  "perfect squares": "perfect-squares",
  "longest common subsequence": "longest-common-subsequence",
  "edit distance": "edit-distance",
  "delete operation for two strings": "delete-operation-for-two-strings",
  "distinct subsequences": "distinct-subsequences",
  "interleaving string": "interleaving-string",
  "longest increasing subsequence": "longest-increasing-subsequence",
  "russian doll envelopes": "russian-doll-envelopes",
  "number of longest increasing subsequence": "number-of-longest-increasing-subsequence",
  "longest palindromic substring": "longest-palindromic-substring",
  "palindromic substrings": "palindromic-substrings",
  "palindrome partitioning ii": "palindrome-partitioning-ii",
  "longest palindromic subsequence": "longest-palindromic-subsequence",
  "burst balloons": "burst-balloon",
  "unique paths": "unique-paths", "unique paths ii": "unique-paths-ii",
  "minimum path sum": "minimum-path-sum",
  "triangle": "triangle",
  "best time to buy and sell stock": "best-time-to-buy-and-sell-stock",
  "best time to buy and sell stock ii": "best-time-to-buy-and-sell-stock-ii",
  "best time to buy and sell stock iii": "best-time-to-buy-and-sell-stock-iii",
  "best time to buy and sell stock iv": "best-time-to-buy-and-sell-stock-iv",
  "best time to buy and sell stock with cooldown": "best-time-to-buy-and-sell-stock-with-cooldown",
  "best time to buy and sell stock with transaction fee": "best-time-to-buy-and-sell-stock-with-transaction-fee",
  "house robber": "house-robber", "house robber ii": "house-robber-ii", "house robber iii": "house-robber-iii",
  "climbing stairs": "climbing-stairs",
  "target sum": "target-sum",
  "word break": "word-break", "word break ii": "word-break-ii",
  "decode ways": "decode-ways",
  "jump game": "jump-game", "jump game ii": "jump-game-ii",
  "gas station": "gas-station",
  "assign cookies": "assign-cookies",
  "boats to save people": "boats-to-save-people",
  "two city scheduling": "two-city-scheduling",
  "advantages shuffle": "advantage-shuffle",
  "minimum cost to connect sticks": "min-cost-to-connect-sticks",
  "reorganize string": "reorganize-string",
  "furthest building you can reach": "furthest-building-you-can-reach",
  "course schedule iii": "course-schedule-iii",
  "partition labels": "partition-labels",
  "remove k digits": "remove-k-digits",
  "binary tree maximum path sum": "binary-tree-maximum-path-sum",
  "diameter of binary tree": "diameter-of-binary-tree",
  "path sum": "path-sum", "path sum iii": "path-sum-iii",
  "validate binary search tree": "validate-binary-search-tree",
  "kth smallest element in a bst": "kth-smallest-element-in-a-bst",
  "lowest common ancestor of a binary tree": "lowest-common-ancestor-of-a-binary-tree",
  "lowest common ancestor of a binary search tree": "lowest-common-ancestor-of-a-binary-search-tree",
  "construct binary tree from preorder and inorder traversal": "construct-binary-tree-from-preorder-and-inorder-traversal",
  "construct binary tree from inorder and postorder traversal": "construct-binary-tree-from-inorder-and-postorder-traversal",
  "convert sorted array to binary search tree": "convert-sorted-array-to-binary-search-tree",
  "serialize and deserialize binary tree": "serialize-and-deserialize-binary-tree",
  "binary tree level order traversal": "binary-tree-level-order-traversal",
  "binary tree zigzag level order traversal": "binary-tree-zigzag-level-order-traversal",
  "binary tree right side view": "binary-tree-right-side-view",
  "average of levels in binary tree": "average-of-levels-in-binary-tree",
  "minimum depth of binary tree": "minimum-depth-of-binary-tree",
  "maximum width of binary tree": "maximum-width-of-binary-tree",
  "implement trie prefix tree": "implement-trie-prefix-tree",
  "design add and search words data structure": "design-add-and-search-words-data-structure",
  "replace words": "replace-words",
  "longest word in dictionary": "longest-word-in-dictionary",
  "maximum xor of two numbers in an array": "maximum-xor-of-two-numbers-in-an-array",
  "number of islands": "number-of-islands",
  "max area of island": "max-area-of-island",
  "flood fill": "flood-fill",
  "surrounded regions": "surrounded-regions",
  "pacific atlantic water flow": "pacific-atlantic-water-flow",
  "rotting oranges": "rotting-oranges",
  "01 matrix": "01-matrix",
  "walls and gates": "walls-and-gates",
  "course schedule": "course-schedule", "course schedule ii": "course-schedule-ii",
  "alien dictionary": "alien-dictionary",
  "parallel courses": "parallel-courses",
  "sequence reconstruction": "sequence-reconstruction",
  "number of provinces": "number-of-provinces",
  "redundant connection": "redundant-connection",
  "accounts merge": "accounts-merge",
  "satisfiability of equality equations": "satisfiability-of-equality-equations",
  "network delay time": "network-delay-time",
  "path with minimum effort": "path-with-minimum-effort",
  "swim in rising water": "swim-in-rising-water",
  "cheapest flights within k stops": "cheapest-flights-within-k-stops",
  "min cost to connect all points": "min-cost-to-connect-all-points",
  "reconstruct itinerary": "reconstruct-itinerary",
  "valid arrangement of pairs": "valid-arrangement-of-pairs",
  "critical connections in a network": "critical-connections-in-a-network",
  "clone graph": "clone-graph",
  "graph valid tree": "graph-valid-tree",
  "word ladder": "word-ladder", "word ladder ii": "word-ladder-ii",
  "open the lock": "open-the-lock",
  "minimum genetic mutation": "minimum-genetic-mutation",
  "sliding puzzle": "sliding-puzzle",
  "bus routes": "bus-routes",
  "shortest path in binary matrix": "shortest-path-in-binary-matrix",
  "number of islands ii": "number-of-islands-ii",
  "shortest bridge": "shortest-bridge",
  "distinct islands": "number-of-distinct-islands",
  "euler circuit": null,
  "lru cache": "lru-cache", "lfu cache": "lfu-cache",
  "insert delete getrandom o1": "insert-delete-getrandom-o1",
  "insert delete getrandom o1 duplicates allowed": "insert-delete-getrandom-o1-duplicates-allowed",
  "time based key value store": "time-based-key-value-store",
  "snapshot array": "snapshot-array",
  "design hit counter": "design-hit-counter",
  "logger rate limiter": "logger-rate-limiter",
  "design underground system": "design-underground-system",
  "flatten nested list iterator": "flatten-nested-list-iterator",
  "binary search tree iterator": "binary-search-tree-iterator",
  "peeking iterator": "peeking-iterator",
  "moving average from data stream": "moving-average-from-data-stream",
  "group anagrams": "group-anagrams",
  "valid anagram": "valid-anagram",
  "ransom note": "ransom-note",
  "isomorphic strings": "isomorphic-strings",
  "word pattern": "word-pattern",
  "contains duplicate": "contains-duplicate",
  "contains duplicate ii": "contains-duplicate-ii",
  "contains duplicate iii": "contains-duplicate-iii",
  "longest consecutive sequence": "longest-consecutive-sequence",
  "happy number": "happy-number",
  "single number": "single-number", "single number ii": "single-number-ii", "single number iii": "single-number-iii",
  "missing number": "missing-number",
  "counting bits": "counting-bits",
  "reverse bits": "reverse-bits",
  "hamming distance": "hamming-distance",
  "number of 1 bits": "number-of-1-bits",
  "power of two": "power-of-two",
  "sum of two integers": "sum-of-two-integers",
  "multiply strings": "multiply-strings",
  "count primes": "count-primes",
  "water and jug problem": "water-and-jug-problem",
  "gcd of strings": "greatest-common-divisor-of-strings",
  "powx n": "powx-n",
  "super pow": "super-pow",
  "unique paths iii": "unique-paths-iii",
  "rectangle area": "rectangle-area",
  "rectangle area ii": "rectangle-area-ii",
  "convex polygon": "convex-polygon",
  "bulb switcher": "bulb-switcher", "bulb switcher ii": "bulb-switcher-ii", "bulb switcher iii": "bulb-switcher-iii",
  "nim game": "nim-game",
  "repeated dna sequences": "repeated-dna-sequences",
  "longest duplicate substring": "longest-duplicate-substring",
  "implement strstr": "implement-strstr",
  "koko eating bananas": "koko-eating-bananas",
  "minimum speed to arrive on time": "minimum-speed-to-arrive-on-time",
  "aggressive cows": null,
  "magnetic force between two balls": "magnetic-force-between-two-balls",
  "find kth largest xor subarray sum": null,
  "maximum twin sum of a linked list": "maximum-twin-sum-of-a-linked-list",
  "split linked list in parts": "split-linked-list-in-parts",
  "delete the middle node of a linked list": "delete-the-middle-node-of-a-linked-list",
  "remove nth node from end of list": "remove-nth-node-from-end-of-list",
  "remove linked list elements": "remove-linked-list-elements",
  "reverse linked list": "reverse-linked-list",
  "reverse linked list ii": "reverse-linked-list-ii",
  "reverse nodes in k group": "reverse-nodes-in-k-group",
  "swap nodes in pairs": "swap-nodes-in-pairs",
  "linked list cycle": "linked-list-cycle",
  "linked list cycle ii": "linked-list-cycle-ii",
  "middle of the linked list": "middle-of-the-linked-list",
  "palindrome linked list": "palindrome-linked-list",
  "merge two sorted lists": "merge-two-sorted-lists",
  "odd even linked list": "odd-even-linked-list",
  "reorder list": "reorder-list",
  "sort list": "sort-list",
  "partition list": "partition-list",
  "rotate list": "rotate-list",
  "copy list with random pointer": "copy-list-with-random-pointer",
  "lru cache": "lru-cache",
  "merge intervals": "merge-intervals",
  "insert interval": "insert-interval",
  "interval list intersections": "interval-list-intersections",
  "non overlapping intervals": "non-overlapping-intervals",
  "minimum number of arrows to burst balloons": "minimum-number-of-arrows-to-burst-balloons",
  "meeting rooms": "meeting-rooms", "meeting rooms ii": "meeting-rooms-ii",
  "employee free time": "employee-free-time",
  "car pooling": "car-pooling",
  "the skyline problem": "the-skyline-problem",
  "valid parentheses": "valid-parentheses",
  "minimum add to make parentheses valid": "minimum-add-to-make-parentheses-valid",
  "minimum remove to make valid parentheses": "minimum-remove-to-make-valid-string",
  "decode string": "decode-string",
  "evaluate reverse polish notation": "evaluate-reverse-polish-notation",
  "basic calculator": "basic-calculator", "basic calculator ii": "basic-calculator-ii",
  "min stack": "min-stack",
  "next greater element i": "next-greater-element-i",
  "next greater element ii": "next-greater-element-ii",
  "daily temperatures": "daily-temperatures",
  "largest rectangle in histogram": "largest-rectangle-in-histogram",
  "trapping rain water": "trapping-rain-water",
  "asteroid collision": "asteroid-collision",
  "remove k digits": "remove-k-digits",
  "smallest subsequence of distinct characters": "smallest-subsequence-of-distinct-characters",
  "binary tree inorder traversal": "binary-tree-inorder-traversal",
  "binary tree preorder traversal": "binary-tree-preorder-traversal",
  "binary tree postorder traversal": "binary-tree-postorder-traversal",
  "binary tree paths": "binary-tree-paths",
  "sum root to leaf numbers": "sum-root-to-leaf-numbers",
  "invert binary tree": "invert-binary-tree",
  "merge two binary trees": "merge-two-binary-trees",
  "flatten binary tree to linked list": "flatten-binary-tree-to-linked-list",
  "populating next right pointers in each node": "populating-next-right-pointers-in-each-node",
  "populating next right pointers in each node ii": "populating-next-right-pointers-in-each-node-ii",
  "same tree": "same-tree",
  "symmetric tree": "symmetric-tree",
  "balanced binary tree": "balanced-binary-tree",
  "maximum depth of binary tree": "maximum-depth-of-binary-tree",
  "minimum depth of binary tree": "minimum-depth-of-binary-tree",
  "subtree of another tree": "subtree-of-another-tree",
  "delete node in a bst": "delete-node-in-a-bst",
  "search in a binary search tree": "search-in-a-binary-search-tree",
  "insert into a binary search tree": "insert-into-a-binary-search-tree",
  "recover binary search tree": "recover-binary-search-tree",
  "convert bst to greater tree": "convert-bst-to-greater-tree",
  "range sum query immutable": "range-sum-query-immutable",
  "range sum query mutable": "range-sum-query-mutable",
  "range sum query 2d immutable": "range-sum-query-2d-immutable",
  "subarray sum equals k": "subarray-sum-equals-k",
  "contiguous array": "contiguous-array",
  "subarray sums divisible by k": "subarray-sums-divisible-by-k",
  "maximum subarray": "maximum-subarray",
  "maximum sum circular subarray": "maximum-sum-circular-subarray",
  "maximum product subarray": "maximum-product-subarray",
  "product of array except self": "product-of-array-except-self",
  "candy": "candy",
  "majority element": "majority-element", "majority element ii": "majority-element-ii",
  "trap rain water ii": "trap-rain-water-ii",
}
const bySlug = new Map(lcIdx.map(p => [p.slug, p]))
const byTitleNorm = new Map(lcIdx.map(p => [normStr(p.title), p]))
// cleaned-educative-title -> exact LeetCode title (verified against dataset)
const ALIASES_TITLE = {
  "minimum prefix removal for a strictly increasing array": "Minimum Prefix Removal to Make Array Strictly Increasing",
  "longest subarray with diff at most limit": "Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit",
  "subarrays of size k with average at least threshold": "Number of Sub-arrays of Size K and Average Greater than or Equal to Threshold",
  "find two non overlapping subarrays with target sum": "Find Two Non-overlapping Sub-arrays Each With Target Sum",
  "shortest lexicographically smallest beautiful string": "Shortest and Lexicographically Smallest Beautiful String",
  "count substrings with every vowel and k consonants i": "Count of Substrings Containing Every Vowel and K Consonants I",
  "count substrings with every vowel and k consonants ii": "Count of Substrings Containing Every Vowel and K Consonants II",
  "count substrings rearrangeable to contain a string i": "Count Substrings That Can Be Rearranged to Contain a String I",
  "count substrings rearrangeable to contain a string ii": "Count Substrings That Can Be Rearranged to Contain a String II",
  "maximize capital": "IPO",
  "maximize y sum with a triplet of distinct x values": "Maximize Y-Sum by Picking a Triplet of Distinct X-Values",
  "split array into two arrays to minimize sum difference": "Partition Array Into Two Arrays to Minimize Sum Difference",
  "k th smallest remaining even integer in subarrays": "K-th Smallest Remaining Even Integer in Subarray Queries",
  "kth smallest amount with single denomination combos": "Kth Smallest Amount With Single Denomination Combination",
  "jump game i": "Jump Game",
  "gas stations": "Gas Station",
  "check if string is transformable with substring sorts": "Check If String Is Transformable With Substring Sort Operations",
  "minimum operations to make binary array all ones i": "Minimum Operations to Make Binary Array Elements Equal to One I",
  "minimum operations to make binary array all ones ii": "Minimum Operations to Make Binary Array Elements Equal to One II",
  "check if string splits into value equal substrings": "Check if String Is Decomposable Into Value-Equal Substrings",
  "remove colored pieces if both neighbors share a color": "Remove Colored Pieces if Both Neighbors are the Same Color",
  "robot printing the lexicographically smallest string": "Using a Robot to Print the Lexicographically Smallest String",
  "minimize array after replacing pairs with products": "Minimizing Array After Replacing Pairs With Their Product",
  "lexicographically smallest permutation above target": "Lexicographically Smallest Permutation Greater Than Target",
  "longest concatenated string with unique characters": "Maximum Length of a Concatenated String with Unique Characters",
  "check for a path with equal number of 0s and 1s": "Check if There is a Path With Equal Number of 0's And 1's",
  "equalize strings by adding or removing end characters": "Equalize Strings by Adding or Removing Characters at Ends",
  "build array with maximum found in k comparisons": "Build Array Where You Can Find The Maximum Exactly K Comparisons",
  "check if an original string exists from two encodings": "Check if an Original String Exists Given Two Encoded Strings",
  "minimum time to remove all cars with illegal goods": "Minimum Time to Remove All Cars Containing Illegal Goods",
  "number of ways to reach a position in exactly k steps": "Number of Ways to Reach a Position After Exactly k Steps",
  "longest non decreasing subarray after one replacement": "Longest Non-Decreasing Subarray After Replacing at Most One Element",
  "longest alternating subarray after one removal": "Longest Alternating Subarray After Removing At Most One Element",
  "find the corrupt pair": "Set Mismatch",
  "widest vertical area between two points with no points": "Widest Vertical Area Between Two Points Containing No Points",
  "alert using same key card 3 or more times in an hour": "Alert Using Same Key-Card Three or More Times in a One Hour Period",
  "absolute difference of maximum and minimum k elements": "Absolute Difference Between Maximum and Minimum K Elements",
  "largest lexicographic string after pair transformation": "Lexicographically Largest String After Pair Transformations",
  "minimum difference between max and min in three moves": "Minimum Difference Between Largest and Smallest Value in Three Moves",
  "set matrix zeros": "Set Matrix Zeroes",
  "build binary tree from preorder and inorder traversal": "Construct Binary Tree from Preorder and Inorder Traversal",
  "implement trie": "Implement Trie (Prefix Tree)",
  "check if a word is a prefix of any word in a sentence": "Check If a Word Occurs As a Prefix of Any Word in a Sentence",
  "people whose favorite companies are not a subset": "People Whose List of Favorite Companies Is Not a Subset of Another List",
  "check if all characters occur an equal number of times": "Check if All Characters Have Equal Number of Occurrences",
  "smallest missing integer above sequential prefix sum": "Smallest Missing Integer Greater Than Sequential Prefix Sum",
  "longest subarray divisible by k up to one negation i": "Longest Subarray Divisible by K with At Most One Negation I",
  "ways where square of a number equals product of two": "Number of Ways Where Square of Number Is Equal to Product of Two Numbers",
  "number of pairs of strings that concatenate to target": "Number of Pairs of Strings With Concatenation Equal to Target",
  "max difference between adjacent circular array elements": "Maximum Difference Between Adjacent Elements in a Circular Array",
  "min and max number of nodes between critical points": "Find the Minimum and Maximum Number of Nodes Between Critical Points",
  "minimum changes to make binary string beautiful": "Minimum Number of Changes to Make Binary String Beautiful",
  "remove maximum edges to keep graph fully traversable": "Remove Max Number of Edges to Keep Graph Fully Traversable",
  "implement lru cache": "LRU Cache",
  "all o one data structures": "All O`one Data Structure",
  "find the longest substring having vowels in even counts": "Find the Longest Substring Containing Vowels in Even Counts",
  "minimum operations to make array xor equal to k": "Minimum Number of Operations to Make Array XOR Equal to K",
  "minimum operations to reinitialize a permutation": "Minimum Number of Operations to Reinitialize a Permutation",
  "smallest value after replacing with prime factor sum": "Smallest Value After Replacing With Sum of Prime Factors",
  "count strings rearrangeable to contain a substring": "Number of Strings Which Can Be Rearranged to Contain Substring",
  "apply operations to make array sum at least k": "Apply Operations to Make Sum of Array Greater Than or Equal to k",
  "last remaining integer after alternating deletions": "Last Remaining Integer After Alternating Deletion Operations",
  "count subarrays where boundary elements are maximum": "Find the Number of Subarrays Where Boundary Elements Are Maximum",
  "max side length of a square with sum at most threshold": "Maximum Side Length of a Square with Sum Less than or Equal to Threshold",
  "max non overlapping subarrays with sum equal to target": "Maximum Number of Non-Overlapping Subarrays With Sum Equals Target",
  "change min characters to meet one of three conditions": "Change Minimum Characters to Satisfy One of Three Conditions",
  "count submatrices from top left with sum less than k": "Count Submatrices with Top-Left Element and Sum Less Than k",
}
const NULL_ALIASES = new Set(["linked list cycle iii", "linked list cycle iv", "cyclic sort", "0 1 knapsack"])

function matchOne(title) {
  const keyRaw = title.toLowerCase().trim()
  const norm = normStr(title)
  // alias by normalized sorted-token key and by raw cleaned title
  const cleaned = title.toLowerCase().replace(/[^a-z0-9]+/g, " ").replace(/\s+/g, " ").trim().replace(/\s+problem$/, "")
  if (NULL_ALIASES.has(cleaned)) return { how: "none" }
  if (ALIASES_TITLE[cleaned]) {
    const p = byTitleNorm.get(normStr(ALIASES_TITLE[cleaned]))
    if (p) return { p, how: "alias-title" }
  }
  for (const k of [cleaned, norm]) {
    if (ALIASES[k] !== undefined) {
      const slug = ALIASES[k]
      if (!slug) return { how: "none" }
      const p = bySlug.get(slug)
      if (p) return { p, how: "alias" }
    }
  }
  // exact normalized match
  const exact = byKey.get(norm)
  if (exact && exact.length === 1) return { p: exact[0], how: "exact" }
  if (exact && exact.length > 1) {   // same words in a different order: prefer the same word order
    const ranked = [...exact].sort((a, b) => orderSim(title, b.title) - orderSim(title, a.title))
    if (orderSim(title, ranked[0].title) > orderSim(title, ranked[1].title)) return { p: ranked[0], how: "exact" }
  }
  // fuzzy via inverted index candidates
  const E = normSet(title)
  const cand = new Set()
  for (const t of E) for (const p of inv.get(t) || []) cand.add(p)
  let best = null, bestScore = 0, second = 0
  for (const p of cand) {
    let inter = 0
    for (const t of E) if (p.set.has(t)) inter++
    const uni = E.size + p.set.size - inter
    const score = uni ? inter / uni : 0
    if (score > bestScore || (score === bestScore && best && orderSim(title, p.title) > orderSim(title, best.title))) { second = bestScore; bestScore = score; best = p }
    else if (score > second) second = score
  }
  if (best && bestScore >= 0.85) return { p: best, how: "fuzzy-high:" + bestScore.toFixed(2) }
  if (best && bestScore >= 0.7 && bestScore - second >= 0.08) {
    // containment check strengthens
    let subset = true
    for (const t of E) if (!best.set.has(t)) subset = false
    let superset = true
    for (const t of best.set) if (!E.has(t)) superset = false
    if (subset || superset) return { p: best, how: "fuzzy-subset:" + bestScore.toFixed(2) }
  }
  return { how: "none", best: best ? best.title + " (" + bestScore.toFixed(2) + ")" : "" }
}

const guides = []
for (const f of readdirSync(join(R, "content/problems")).filter(x => /^\d\d\.json$/.test(x)).sort()) {
  const num = f.slice(0, 2)
  for (const p of JSON.parse(readFileSync(join(R, "content/problems", f), "utf8"))) guides.push({ num, ...p })
}
const map = {}
const unmatched = []
const lowconf = []
let exact = 0, alias = 0, fuzzy = 0
for (const g of guides) {
  const m = matchOne(g.name)
  const key = g.num + "|" + g.name
  if (m.p) {
    map[key] = { n: m.p.id, slug: m.p.slug, title: m.p.title, url: "https://leetcode.com/problems/" + m.p.slug + "/", paid: !!m.p.paid, how: m.how }
    if (m.how === "exact") exact++
    else if (m.how === "alias") alias++
    else { fuzzy++; if (!m.how.startsWith("fuzzy-high")) lowconf.push(g.name + " -> " + m.p.title + " [" + m.how + "]") }
  } else unmatched.push(g.num + " " + g.name + (m.best ? "  ~best: " + m.best : ""))
}
writeFileSync(join(R, "content/leetcode-map.json"), JSON.stringify(map, null, 1))
writeFileSync(join(R, "raw/leetcode-unmatched.txt"), unmatched.join("\n"))
console.log("guides:", guides.length, "| matched:", Object.keys(map).length, "| exact:", exact, "alias:", alias, "fuzzy:", fuzzy, "| unmatched:", unmatched.length)
console.log("low-confidence fuzzy accepts:", lowconf.length)
for (const s of lowconf.slice(0, 25)) console.log("  LC?", s)
console.log("--- unmatched sample (first 40) ---")
for (const s of unmatched.slice(0, 40)) console.log(" ", s)