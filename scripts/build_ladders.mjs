// Build per-pattern minimum question ladders from frequency lists (Blind75 + NeetCode150).
// Output: content/ladder-map.json { "NN|Title": "core"|"extended" } + per-pattern overviews in stdout.
import { readFileSync, writeFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const lcAll = JSON.parse(readFileSync(join(R, "raw/leetcode_all.json"), "utf8"))
const bySlug = new Map(lcAll.map(p => [p.slug, p]))
const lcMap = JSON.parse(readFileSync(join(R, "content/leetcode-map.json"), "utf8"))

// Blind75 numbers via slugs
const bSlugs = JSON.parse(readFileSync(join(R, "raw/lists/blind75-slugs.json"), "utf8"))
const blind75 = new Set(bSlugs.map(s => bySlug.get(s)?.id).filter(Boolean).map(String))
// NeetCode150 numbers via regex on extracted PDF text
const ncText = readFileSync(join(R, "raw/lists/neetcode150.txt"), "utf8")
const ncNums = [...ncText.matchAll(/(\d{1,4})\s+(Easy|Medium|Hard)\b/g)].map(m => m[1])
const neetcode = new Set(ncNums)
console.log("Blind75 numbers:", blind75.size, "| NeetCode150 numbers parsed:", neetcode.size)

// Load guides + atlas
const guides = []
for (const f of readdirSync(join(R, "content/problems")).filter(x => /^\d\d\.json$/.test(x)).sort()) {
  const num = f.slice(0, 2)
  for (const p of JSON.parse(readFileSync(join(R, "content/problems", f), "utf8"))) {
    const lc = lcMap[num + "|" + p.name]
    guides.push({ key: num + "|" + p.name, num, name: p.name, difficulty: (p.difficulty || "Medium").toLowerCase(), atlas: p.atlas || [], lc: lc ? lc.n : null, lcTitle: lc ? lc.title : null })
  }
}
const diffRank = d => d === "easy" ? 0 : d === "medium" ? 1 : 2
const freq = g => (g.lc && blind75.has(g.lc) ? 3 : 0) + (g.lc && neetcode.has(g.lc) ? 2 : 0)

const atlas = readdirSync(join(R, "content/atlas")).filter(f => f.endsWith(".json")).sort().map(f => JSON.parse(readFileSync(join(R, "content/atlas", f), "utf8")))
const patterns = atlas.flatMap(f => f.patterns.map(p => p.id))

const ladder = {}
const overview = []
for (const pid of patterns) {
  const pool = guides.filter(g => g.atlas.includes(pid))
  if (!pool.length) { overview.push(pid + ": EMPTY"); continue }
  const scored = pool.map(g => ({ g, f: freq(g) }))
  const numCmp = (a, b) => String(a.g.lc || "99999").localeCompare(String(b.g.lc || "99999"), undefined, { numeric: true })
  const byDiff = [[], [], []]
  for (const s of scored) byDiff[diffRank(s.g.difficulty)].push(s)
  for (const arr of byDiff) arr.sort((a, b) => b.f - a.f || numCmp(a, b))
  // desired core size: whole pool if tiny, else 7 (minimum-set philosophy)
  const desired = pool.length <= 9 ? pool.length : 7
  const core = []
  const quotas = [2, 3, 2]
  for (let d = 0; d < 3 && core.length < desired; d++) {
    for (let i = 0; i < quotas[d] && byDiff[d].length && core.length < desired; i++) core.push(byDiff[d].shift())
  }
  if (core.length < desired) {
    const rest = [...byDiff[0], ...byDiff[1], ...byDiff[2]].sort((a, b) => b.f - a.f || diffRank(a.g.difficulty) - diffRank(b.g.difficulty) || numCmp(a, b))
    for (const s of rest) { if (core.length >= desired) break; core.push(s) }
  }
  core.sort((a, b) => diffRank(a.g.difficulty) - diffRank(b.g.difficulty) || numCmp(a, b))
  for (const s of core) ladder[s.g.key] = "core"
  // extended: next best freq problems beyond core (up to 6)
  const coreSet = new Set(core.map(s => s.g.key))
  const ext = scored.filter(s => !coreSet.has(s.g.key))
    .sort((a, b) => b.f - a.f || diffRank(a.g.difficulty) - diffRank(b.g.difficulty) || numCmp(a, b)).slice(0, 6)
  for (const s of ext) ladder[s.g.key] = "extended"
  overview.push(`${pid}: pool=${pool.length} core=${core.length} [${core.map(s => s.g.difficulty[0].toUpperCase()).join("")}] extended=${ext.length}`)
}
writeFileSync(join(R, "content/ladder-map.json"), JSON.stringify(ladder, null, 1))
const coreCount = Object.values(ladder).filter(v => v === "core").length
console.log("ladder entries:", Object.keys(ladder).length, "| core problems:", coreCount)
console.log(overview.join("\n"))