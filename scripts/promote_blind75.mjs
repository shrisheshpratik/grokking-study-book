// Promote missing Blind 75 canonical problems into core ladders (primary pattern assigned).
import { readFileSync, writeFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const lcMap = JSON.parse(readFileSync(join(R, "content/leetcode-map.json"), "utf8"))
const ladder = JSON.parse(readFileSync(join(R, "content/ladder-map.json"), "utf8"))
const PROMOTE = {
  "1": "I1", "20": "A10", "48": "H6", "49": "I1", "62": "E7", "139": "E2", "191": "J3",
  "198": "E8", "217": "I2", "238": "A18", "242": "I1", "271": "I7", "323": "H2",
  "338": "J3", "371": "J3", "572": "G1", "647": "E5"
}
const guides = new Map()
for (const f of readdirSync(join(R, "content/problems")).filter(x => /^\d\d\.json$/.test(x)).sort()) {
  const num = f.slice(0, 2)
  for (const p of JSON.parse(readFileSync(join(R, "content/problems", f), "utf8")))
    guides.set(num + "|" + p.name, p)
}
let promoted = 0
for (const [lcN, pattern] of Object.entries(PROMOTE)) {
  const cands = Object.keys(lcMap).filter(k => String(lcMap[k].n) === lcN)
  if (!cands.length) { console.log("no guide for LC", lcN); continue }
  const key = cands.find(k => (guides.get(k)?.atlas || []).includes(pattern)) || cands[0]
  const cur = ladder[key]
  const g = guides.get(key)
  const tagOk = (g.atlas || []).includes(pattern)
  ladder[key] = { tier: "core", pattern: tagOk ? pattern : (g.atlas || [pattern])[0], reason: cur?.reason || "Blind 75 canonical (analytics promotion)" }
  promoted++
  console.log("promoted", key, "->", ladder[key].pattern)
}
writeFileSync(join(R, "content/ladder-map.json"), JSON.stringify(ladder, null, 1))
const coreUnique = new Set(Object.entries(ladder).filter(([, v]) => v.tier === "core").map(([k]) => lcMap[k]?.n || k))
console.log("promoted:", promoted, "| unique core LC problems now:", coreUnique.size)