import { readFileSync, writeFileSync } from "node:fs"
const R = "C:\\Shri\\Temp\\grokking-study\\"
const L = JSON.parse(readFileSync(R + "content\\ladder-map.json", "utf8"))
console.log("01|3Sum ->", JSON.stringify(L["01|3Sum"]))
const g = JSON.parse(readFileSync(R + "content\\problems\\01.json", "utf8")).find(p => p.name === "3Sum")
console.log("guide atlas:", JSON.stringify(g.atlas))
const h = readFileSync(R + "site\\index.html", "utf8")
const s = h.indexOf('<script id="book-data"')
const js = h.indexOf(">", s) + 1, je = h.indexOf("</script>", js)
const d = JSON.parse(h.slice(js, je))
const probs = d.modules.flatMap(m => (m.problems || []).map(p => ({ ...p, mod: m.num })))
const t = probs.find(p => p.name === "3Sum")
console.log("built: tier", t.tier, "corePattern", t.corePattern)
for (const pid of ["A1", "B8"]) {
  const core = probs.filter(p => p.tier === "core" && p.corePattern === pid)
  console.log(pid, "core count", core.length, "has 3Sum:", core.some(p => p.name === "3Sum"))
}
