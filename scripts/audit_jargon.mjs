// Jargon audit: flag plain-layer fields still using unexplained technical words.
import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const D = "C:\\Shri\\Temp\\grokking-study\\content\\atlas"
const BAD = ["O(", "invariant", "monotone", "amortized", "canonical", "heuristic", "contiguous", "subarray", "substring", "n-squared", "log n", "deque", "hash map", "BFS", "DFS", "DP", "trie", "heap"]
let flagged = [], total = 0
for (const f of readdirSync(D).filter(x => x.endsWith(".json")).sort()) {
  const fam = JSON.parse(readFileSync(join(D, f), "utf8"))
  for (const p of fam.patterns) {
    total++
    const text = [p.boils, p.story, ...(p.when || [])].join(" ")
    const hits = BAD.filter(w => new RegExp("\\b" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b", "i").test(text))
    if (hits.length) flagged.push({ id: p.id, hits })
  }
}
console.log("patterns:", total, "| with flagged jargon:", flagged.length)
for (const f of flagged.slice(0, 25)) console.log(f.id, f.hits.join(","))
if (flagged.length > 25) console.log("... +" + (flagged.length - 25) + " more")