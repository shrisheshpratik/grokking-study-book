// Point every guide's url at its exact course lesson (match by title from inventory).
import { readFileSync, writeFileSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const inv = JSON.parse(readFileSync(join(R, "raw/inventory.json"), "utf8"))
let fixed = 0
for (const m of inv.modules) {
  const pf = join(R, "content/problems", String(m.num).padStart(2, "0") + ".json")
  const arr = JSON.parse(readFileSync(pf, "utf8"))
  const byTitle = new Map(m.problems.map(p => [p.title, p.url]))
  for (const g of arr) {
    const u = byTitle.get(g.name)
    if (u && g.url !== u) { g.url = u; fixed++ }
  }
  writeFileSync(pf, JSON.stringify(arr, null, 1))
}
console.log("urls fixed:", fixed)