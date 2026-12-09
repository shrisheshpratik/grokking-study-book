import { readFileSync } from "node:fs"
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\site\\index.html", "utf8")
const s = h.indexOf('<script id="book-data"'), js = h.indexOf(">", s) + 1, je = h.indexOf("</script>", js)
const data = JSON.parse(h.slice(js, je))
const probs = data.modules.flatMap(m => (m.problems || []).map(p => ({ ...p, mod: m.num })))
const dRank = d => { const x = String(d || "").toLowerCase(); return x === "easy" ? 0 : x === "medium" ? 1 : 2; }
const numCmp = (a, b) => String((a.lc && a.lc.n) || 9999).localeCompare(String((b.lc && b.lc.n) || 9999), undefined, { numeric: true })
for (const pid of ["I1", "A1", "E1"]) {
  const core = probs.filter(p => p.tier === "core" && p.corePattern === pid)
    .sort((a, b) => dRank(a.difficulty) - dRank(b.difficulty) || numCmp(a, b))
  console.log("=== " + pid + " core count:", core.length)
  core.slice(0, 12).forEach((p, i) => console.log(` ${i + 1}. [${p.difficulty}] ${p.name} (LC #${p.lc ? p.lc.n : "-"})`))
  if (core.length > 12) console.log("  ... +" + (core.length - 12) + " more")
}
