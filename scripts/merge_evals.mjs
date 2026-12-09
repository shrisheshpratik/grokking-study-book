// Merge per-question evaluations into final ladder-map v2.
// core -> {tier:"core", pattern:P, reason} (primary pattern only, capped per pattern with ramp preserved)
// extended -> {tier:"extended", reason}
import { readFileSync, writeFileSync, readdirSync, existsSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const lcAll = JSON.parse(readFileSync(join(R, "raw/leetcode_all.json"), "utf8"))
const bySlug = new Map(lcAll.map(p => [p.slug, p]))
const lcMap = JSON.parse(readFileSync(join(R, "content/leetcode-map.json"), "utf8"))
const bSlugs = JSON.parse(readFileSync(join(R, "raw/lists/blind75-slugs.json"), "utf8"))
const blind75 = new Set(bSlugs.map(s => bySlug.get(s)?.id).filter(Boolean).map(String))
const ncText = readFileSync(join(R, "raw/lists/neetcode150.txt"), "utf8")
const neetcode = new Set([...ncText.matchAll(/(\d{1,4})\s+(Easy|Medium|Hard)\b/g)].map(m => m[1]))
const freqOf = key => { const lc = lcMap[key]; if (!lc) return 0; return (blind75.has(lc.n) ? 3 : 0) + (neetcode.has(lc.n) ? 2 : 0) }
const dRank = d => d === "easy" ? 0 : d === "medium" ? 1 : 2

// load guides
const guides = new Map() // key NN|Title -> {difficulty, atlas}
for (const f of readdirSync(join(R, "content/problems")).filter(x => /^\d\d\.json$/.test(x)).sort()) {
  const num = f.slice(0, 2)
  for (const p of JSON.parse(readFileSync(join(R, "content/problems", f), "utf8")))
    guides.set(num + "|" + p.name, { difficulty: (p.difficulty || "Medium").toLowerCase(), atlas: p.atlas || [] })
}
// load evals
const verdicts = new Map()
const evalDir = join(R, "content/evals")
let files = existsSync(evalDir) ? readdirSync(evalDir).filter(f => f.endsWith(".json")).sort() : []
let missingFiles = []
for (const f of readdirSync(join(R, "raw/eval")).filter(x => x.endsWith(".json")).sort())
  if (!files.includes(f)) missingFiles.push(f)
for (const f of files) {
  const num = f.slice(0, 2)
  for (const e of JSON.parse(readFileSync(join(evalDir, f), "utf8"))) {
    const key = num + "|" + e.title
    verdicts.set(key, { verdict: e.verdict, pattern: e.pattern || null, reason: e.reason || "" })
  }
}
console.log("eval files:", files.length, "| verdicts:", verdicts.size, "| guides:", guides.size, "| missing eval files:", missingFiles.join(",") || "none")
const noVerdict = [...guides.keys()].filter(k => !verdicts.has(k))
console.log("guides without verdict:", noVerdict.length, noVerdict.slice(0, 10).join(" | "))

// group core claims by pattern
const claims = new Map()
for (const [key, v] of verdicts) {
  if (v.verdict !== "core" || !v.pattern) continue
  if (!claims.has(v.pattern)) claims.set(v.pattern, [])
  claims.get(v.pattern).push(key)
}
const CAP = 9
const demoted = []
const finalCore = new Map() // key -> {pattern, reason}
for (const [pid, keys] of claims) {
  let keep = keys
  if (keys.length > CAP) {
    const byD = [[], [], []]
    for (const k of keys) byD[dRank(guides.get(k)?.difficulty || "medium")].push(k)
    for (const arr of byD) arr.sort((a, b) => freqOf(b) - freqOf(a) || a.localeCompare(b))
    keep = []
    const quotas = [2, 4, 3]
    for (let d = 0; d < 3; d++) keep.push(...byD[d].slice(0, quotas[d]))
    const rest = keys.filter(k => !keep.includes(k)).sort((a, b) => freqOf(b) - freqOf(a))
    while (keep.length < CAP && rest.length) keep.push(rest.shift())
    for (const k of keys) if (!keep.includes(k)) demoted.push(k + " (was " + pid + ")")
  }
  for (const k of keep) finalCore.set(k, { pattern: pid, reason: verdicts.get(k).reason })
}
const out = {}
for (const [key] of guides) {
  const v = verdicts.get(key)
  if (finalCore.has(key)) out[key] = { tier: "core", pattern: finalCore.get(key).pattern, reason: finalCore.get(key).reason }
  else out[key] = { tier: "extended", reason: v ? v.reason : "" }
}
writeFileSync(join(R, "content/ladder-map.json"), JSON.stringify(out, null, 1))
const atlas = readdirSync(join(R, "content/atlas")).filter(f => f.endsWith(".json")).sort().flatMap(f => JSON.parse(readFileSync(join(R, "content/atlas", f), "utf8")).patterns.map(p => p.id))
const perPat = {}
for (const pid of atlas) perPat[pid] = 0
for (const v of Object.values(out)) if (v.tier === "core") perPat[v.pattern]++
const zeroCore = Object.entries(perPat).filter(([, n]) => n === 0).map(([k]) => k)
console.log("core unique problems:", finalCore.size, "| demoted by cap:", demoted.length)
console.log("patterns with zero core:", zeroCore.join(" ") || "none")
console.log("core per pattern:", Object.entries(perPat).map(([k, n]) => k + "=" + n).join(" "))