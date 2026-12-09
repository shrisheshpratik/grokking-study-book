import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const D = "C:\\Shri\\Temp\\grokking-study\\content\\atlas"
let total = 0, bad = []
for (const f of readdirSync(D).filter(x => x.endsWith(".json")).sort()) {
  const fam = JSON.parse(readFileSync(join(D, f), "utf8"))
  for (const p of fam.patterns) {
    total++
    const lack = []
    if (!p.cue) lack.push("cue")
    if (!(p.keys || []).length) lack.push("keys")
    if (!p.mnemonic) lack.push("mnemonic")
    if (!p.proof) lack.push("proof")
    if (!p.selfcheck || p.selfcheck.length < 2) lack.push("selfcheck")
    if (lack.length) bad.push(p.id + ":" + lack.join(","))
  }
}
console.log("patterns:", total, "| drill-incomplete:", bad.length)
if (bad.length) console.log(bad.join(" "))
// embedded tier stats in built site
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\site\\index.html", "utf8")
const s = h.indexOf('<script id="book-data"'), js = h.indexOf(">", s) + 1, je = h.indexOf("</script>", js)
const data = JSON.parse(h.slice(js, je))
let core = 0, ext = 0, lc = 0
for (const m of data.modules) for (const p of m.problems || []) { if (p.tier === "core") core++; else if (p.tier === "extended") ext++; if (p.lc) lc++ }
console.log("site tiers: core-slots:", core, "extended:", ext, "| leetcode-linked:", lc)
const drillCount = data.atlas.families.reduce((a, f) => a + f.patterns.filter(p => p.cue).length, 0)
console.log("site patterns with drill cue:", drillCount)