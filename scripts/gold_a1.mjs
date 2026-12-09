// Inject gold-standard worked examples into A1 (voice reference for workers).
import { readFileSync, writeFileSync } from "node:fs"
const P = "C:\\Shri\\Temp\\grokking-study\\content\\atlas\\A.json"
const fam = JSON.parse(readFileSync(P, "utf8"))
const a1 = fam.patterns.find(p => p.id === "A1")
a1.examples = [
  {
    title: "Two Sum II — sorted input", difficulty: "Medium",
    ask: "A sorted array and a target: return the 1-based positions of the two numbers that add to the target.",
    walk: [
      "Put one pointer on the smallest number and one on the largest.",
      "Add them. If the sum is too small, the left number cannot pair with anything left of the right pointer, so move left up.",
      "If the sum is too big, move right down for the mirror-image reason.",
      "When the sum equals the target, stop: every discarded pair was provably useless."
    ],
    code: "def two_sum_ii(a, target):\n    l, r = 0, len(a) - 1\n    while l < r:\n        s = a[l] + a[r]\n        if s == target:\n            return [l + 1, r + 1]\n        if s < target:\n            l += 1\n        else:\n            r -= 1\n    return []",
    complexity: "O(n) time, O(1) space",
    why: "Sortedness turns each comparison into a proof that a whole row of pairs is useless — the converging-pointer invariant."
  },
  {
    title: "Valid Palindrome", difficulty: "Easy",
    ask: "Does a phrase read the same forwards and backwards, ignoring case and non-letter characters?",
    walk: [
      "Place one finger at each end of the string.",
      "Skip characters that are not letters or digits.",
      "Compare the two characters in lower case; any mismatch answers 'no'.",
      "Step both fingers inward until they meet; surviving all comparisons answers 'yes'."
    ],
    code: "def is_palindrome(s):\n    l, r = 0, len(s) - 1\n    while l < r:\n        while l < r and not s[l].isalnum(): l += 1\n        while l < r and not s[r].isalnum(): r -= 1\n        if s[l].lower() != s[r].lower():\n            return False\n        l += 1; r -= 1\n    return True",
    complexity: "O(n) time, O(1) space",
    why: "Mirrored positions are exactly the converging shape; no reversed copy and no extra memory."
  }
]
writeFileSync(P, JSON.stringify(fam, null, 1))
console.log("A1 examples injected:", a1.examples.length)