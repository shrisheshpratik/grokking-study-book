import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const D = "C:\\Shri\\Temp\\grokking-study\\content\\atlas"
const BAD = ["O(", "invariant", "monotone", "amortized", "canonical", "heuristic", "contiguous", "subarray", "substring", "n-squared", "log n", "deque", "hash map", "BFS", "DFS", "DP", "trie", "heap"]
for (const f of readdirSync(D).filter(x => x.endsWith(".json")).sort()) {
  const fam = JSON.parse(readFileSync(join(D, f), "utf8"))
  for (const p of fam.patterns) {
    const fields = { boils: p.boils || "", story: p.story || "", when: (p.when || []).join(" ") }
    for (const [k, v] of Object.entries(fields)) {
      const hits = BAD.filter(w => v.toLowerCase().includes(w.toLowerCase()))
      if (hits.length) {
        const m = v.match(new RegExp(".{0,60}" + hits[0].replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ".{0,60}", "i"))
        console.log(p.id, k, "|", hits.join(","), "|", m ? m[0].replace(/\s+/g, " ") : "")
      }
    }
  }
}
// embedded LC counts in built site
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\site\\index.html", "utf8")
const start = h.indexOf('<script id="book-data"')
const jsonStart = h.indexOf(">", start) + 1
const jsonEnd = h.indexOf("</script>", jsonStart)
const data = JSON.parse(h.slice(jsonStart, jsonEnd))
let tot = 0, lc = 0, prem = 0
for (const m of data.modules) for (const p of m.problems || []) { tot++; if (p.lc) { lc++; if (p.lc.paid) prem++ } }
console.log("site problems:", tot, "| with LeetCode link:", lc, "| premium:", prem)