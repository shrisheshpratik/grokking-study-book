import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const D = "C:\\Shri\\Temp\\grokking-study\\content\\atlas"
let total = 0, missing = []
for (const f of readdirSync(D).filter(x => x.endsWith(".json")).sort()) {
  const fam = JSON.parse(readFileSync(join(D, f), "utf8"))
  for (const p of fam.patterns) { total++; if (!p.palace || p.palace.length < 80) missing.push(p.id) }
}
console.log("patterns:", total, "| missing/short palace scenes:", missing.length, missing.join(" ") || "")
const a = JSON.parse(readFileSync(join(D, "A.json"), "utf8")).patterns.find(p => p.id === "A1")
console.log("A1 sample:", a.palace.slice(0, 220))