// Verify every atlas pattern has the plain-language layer.
import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const D = "C:\\Shri\\Temp\\grokking-study\\content\\atlas"
let total = 0, missing = []
for (const f of readdirSync(D).filter(x => x.endsWith(".json")).sort()) {
  const fam = JSON.parse(readFileSync(join(D, f), "utf8"))
  for (const p of fam.patterns) {
    total++
    const lack = ["boils", "story", "when", "looks"].filter(k => !p[k] || (Array.isArray(p[k]) && !p[k].length))
    if (lack.length) missing.push(p.id + ":" + lack.join(","))
  }
}
console.log("patterns:", total, "| missing plain-language fields:", missing.length)
if (missing.length) console.log(missing.join(" "))