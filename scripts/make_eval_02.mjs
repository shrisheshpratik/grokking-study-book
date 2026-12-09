import { readFileSync, writeFileSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const lcAll = JSON.parse(readFileSync(join(R, "raw/leetcode_all.json"), "utf8"))
const bySlug = new Map(lcAll.map(p => [p.slug, p]))
const lcMap = JSON.parse(readFileSync(join(R, "content/leetcode-map.json"), "utf8"))
const bSlugs = JSON.parse(readFileSync(join(R, "raw/lists/blind75-slugs.json"), "utf8"))
const blind75 = new Set(bSlugs.map(s => bySlug.get(s)?.id).filter(Boolean).map(String))
const ncText = readFileSync(join(R, "raw/lists/neetcode150.txt"), "utf8")
const neetcode = new Set([...ncText.matchAll(/(\d{1,4})\s+(Easy|Medium|Hard)\b/g)].map(m => m[1]))
const atlas = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"].map(f => JSON.parse(readFileSync(join(R, "content/atlas", f + ".json"), "utf8")))
const patInfo = {}
for (const fam of atlas) for (const p of fam.patterns) patInfo[p.id] = { name: p.name, boils: (p.boils || "").slice(0, 220) }
const strip = s => String(s || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim()
const arr = JSON.parse(readFileSync(join(R, "content/problems/02.json"), "utf8"))
const packet = arr.map(g => {
  const lc = lcMap["02|" + g.name]
  return {
    title: g.name, difficulty: g.difficulty, lcN: lc ? lc.n : null, lcUrl: lc ? lc.url : null, paid: lc ? !!lc.paid : false,
    b75: lc ? blind75.has(lc.n) : false, nc150: lc ? neetcode.has(lc.n) : false,
    concepts: g.concepts || [], atlas: g.atlas || [],
    tags: (g.atlas || []).map(id => ({ id, name: patInfo[id]?.name || id, boils: patInfo[id]?.boils || "" })),
    ask: strip(g.ask).slice(0, 300), hint1: strip((g.hints || [])[0]).slice(0, 160)
  }
})
writeFileSync(join(R, "raw/eval/02-0.json"), JSON.stringify(packet, null, 1))
console.log("02 packet:", packet.length)