import { readFileSync, writeFileSync } from "node:fs"
const BAD = ["O(", "invariant", "monotone", "amortized", "canonical", "heuristic", "contiguous", "subarray", "substring", "n-squared", "log n", "deque", "hash map", "BFS", "DFS", "DP", "trie", "heap"]
const rx = w => new RegExp("\\b" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b", "i")
for (const L of "ABCDEFGHIJ") {
  const p = "C:\\Shri\\Temp\\grokking-study\\content\\atlas\\" + L + ".json"
  const d = JSON.parse(readFileSync(p, "utf8"))
  for (const pat of d.patterns) {
    for (const fld of ["boils", "story"]) {
      const t = pat[fld] || ""
      for (const w of BAD) if (rx(w).test(t)) {
        const ss = (t.match(/[^.!?]+[.!?]+/g) || [t]).filter(s => rx(w).test(s))
        console.log(pat.id + " [" + fld + "] " + w + ":")
        ss.forEach(s => console.log("   " + s.trim()))
      }
    }
    ;(pat.when || []).forEach((w, i) => { for (const b of BAD) if (rx(b).test(w)) console.log(pat.id + " [when" + i + "] " + b + ": " + w) })
  }
}
