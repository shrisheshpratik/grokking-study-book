// Audit interconnection: chapter practice counts, link targets, viz mapping.
import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const rd = p => JSON.parse(readFileSync(join(R, p), "utf8"))
const atlas = readdirSync(join(R, "content/atlas")).filter(f => f.endsWith(".json")).sort().map(f => rd("content/atlas/" + f))
const pats = atlas.flatMap(f => f.patterns)
const mods = readdirSync(join(R, "content/modules")).filter(f => f.endsWith(".json")).sort().map(f => rd("content/modules/" + f))
for (const m of mods) {
  const pf = join(R, "content/problems", String(m.num).padStart(2, "0") + ".json")
  m.problems = JSON.parse(readFileSync(pf, "utf8"))
}
const probs = mods.flatMap(m => m.problems.map(p => ({ ...p, mod: m.id })))
const ids = new Set(pats.map(p => p.id))
let zero = [], badUrl = 0, badTag = 0, exMissing = [], exBad = 0
for (const p of pats) {
  const n = probs.filter(x => (x.atlas || []).includes(p.id)).length
  if (!n) zero.push(p.id)
  if (!(p.examples || []).length) exMissing.push(p.id)
  for (const e of p.examples || []) if (!e.code || !e.walk || !e.walk.length) exBad++
}
for (const p of probs) {
  if (!p.url || p.url === "https://www.educative.io/courses/grokking-coding-interview") badUrl++
  for (const t of p.atlas || []) if (!ids.has(t)) badTag++
}
const PVIZ = { A1: [1, 0], A2: [1, 1], A4: [2, 0], A5: [2, 0], A7: [3, 0], A8: [3, 0], A13: [14, 0], A14: [5, 0], A15: [5, 0], A17: [24, 0], A19: [4, 0], A10: [30, 0], A9: [30, 0], A11: [31, 0], A12: [31, 0], B1: [9, 0], B3: [9, 1], B7: [16, 0], B9: [32, 0], B11: [33, 0], B12: [34, 0], C1: [8, 0], C2: [7, 0], C3: [6, 0], D2: [10, 0], D5: [12, 0], E1: [13, 0], E2: [13, 0], E3: [13, 1], E4: [13, 2], F2: [11, 0], G2: [21, 0], G5: [20, 0], G8: [22, 0], H2: [35, 0], H3: [36, 0], H5: [37, 0], H6: [38, 0], H7: [15, 0], H8: [25, 0], H9: [39, 0], H12: [40, 0], H15: [41, 0], I1: [23, 0], I4: [26, 0], J1: [27, 0], J4: [28, 0] }
let vizBad = []
for (const [pid, [mn, vi]] of Object.entries(PVIZ)) {
  const m = mods.find(x => x.num === mn)
  const vs = (m.sections || []).filter(s => s.viz)
  if (!vs[vi]) vizBad.push(pid)
}
console.log(JSON.stringify({
  patterns: pats.length,
  patternsWithZeroTaggedProblems: zero,
  guidesWithRootUrl: badUrl,
  guidesWithUnknownTag: badTag,
  patternsMissingExamples: exMissing,
  examplesMissingCodeOrWalk: exBad,
  vizMappingBroken: vizBad,
  totalExamples: pats.reduce((a, p) => a + (p.examples || []).length, 0)
}, null, 1))