// Verify every inventory problem has a guide; report gaps/dupes.
import { readFileSync, existsSync } from "node:fs"
import { join } from "node:path"
const ROOT = "C:\\Shri\\Temp\\grokking-study"
const inv = JSON.parse(readFileSync(join(ROOT, "raw/inventory.json"), "utf8"))
let missing = 0, dupes = 0, total = 0, guides = 0
for (const m of inv.modules) {
  const pf = join(ROOT, "content/problems", String(m.num).padStart(2, "0") + ".json")
  const arr = existsSync(pf) ? JSON.parse(readFileSync(pf, "utf8")) : []
  guides += arr.length
  const names = arr.map(p => p.name)
  const set = new Set(names)
  if (set.size !== names.length) { dupes++; console.log("DUPES in module", m.num) }
  for (const p of m.problems) {
    total++
    if (!set.has(p.title)) { missing++; console.log("MISSING", m.num, p.title) }
  }
}
console.log(`inventory problems: ${total} | guides: ${guides} | missing: ${missing} | modules with dupes: ${dupes}`)