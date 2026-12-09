// Build per-chunk evaluation packets: every guide problem enriched with LC + frequency + pattern boils.
import { readFileSync, writeFileSync, readdirSync, mkdirSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const lcAll = JSON.parse(readFileSync(join(R, "raw/leetcode_all.json"), "utf8"))
const bySlug = new Map(lcAll.map(p => [p.slug, p]))
const lcMap = JSON.parse(readFileSync(join(R, "content/leetcode-map.json"), "utf8"))
const bSlugs = JSON.parse(readFileSync(join(R, "raw/lists/blind75-slugs.json"), "utf8"))
const blind75 = new Set(bSlugs.map(s => bySlug.get(s)?.id).filter(Boolean).map(String))
const ncText = readFileSync(join(R, "raw/lists/neetcode150.txt"), "utf8")
const neetcode = new Set([...ncText.matchAll(/(\d{1,4})\s+(Easy|Medium|Hard)\b/g)].map(m => m[1]))
const atlas = readdirSync(join(R, "content/atlas")).filter(f => f.endsWith(".json")).sort().map(f => JSON.parse(readFileSync(join(R, "content/atlas", f), "utf8")))
const patInfo = {}
for (const fam of atlas) for (const p of fam.patterns) patInfo[p.id] = { name: p.name, boils: (p.boils || "").slice(0, 220) }
const strip = s => String(s || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim()
mkdirSync(join(R, "raw/eval"), { recursive: true })
let packed = 0
for (const f of readdirSync(join(R, "content/problems/chunks")).filter(x => /^\d\d-\d+\.json$/.test(x)).sort()) {
  const num = f.slice(0, 2)
  const arr = JSON.parse(readFileSync(join(R, "content/problems/chunks", f), "utf8"))
  const packet = arr.map(g => {
    const lc = lcMap[num + "|" + g.name]
    return {
      title: g.name, difficulty: g.difficulty, lcN: lc ? lc.n : null, lcUrl: lc ? lc.url : null, paid: lc ? !!lc.paid : false,
      b75: lc ? blind75.has(lc.n) : false, nc150: lc ? neetcode.has(lc.n) : false,
      concepts: g.concepts || [], atlas: g.atlas || [],
      tags: (g.atlas || []).map(id => ({ id, name: patInfo[id]?.name || id, boils: patInfo[id]?.boils || "" })),
      ask: strip(g.ask).slice(0, 300), hint1: strip((g.hints || [])[0]).slice(0, 160)
    }
  })
  writeFileSync(join(R, "raw/eval", f), JSON.stringify(packet, null, 1))
  packed += packet.length
}
console.log("packets problems:", packed)