// Final completeness audit against the user's request.
import { readFileSync, readdirSync, existsSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const rd = p => JSON.parse(readFileSync(join(R, p), "utf8"))
const toc = rd("raw/toc.json"), inv = rd("raw/inventory.json")
const rep = {}

// 1 every lesson page visited & saved
const urls = toc.modules.flatMap(m => m.lessons.map(l => l.url))
const uniq = new Set(urls)
let saved = 0
for (const m of toc.modules) {
  if (!m.lessons.length) continue
  const d = join(R, "raw/lessons", String(m.num).padStart(2, "0"))
  if (existsSync(d)) saved += readdirSync(d).filter(f => f.endsWith(".json")).length
}
rep.pages = { tocEntries: urls.length, uniqueUrls: uniq.size, savedFiles: saved }

// 2 modules: deep-dive completeness
const modDir = join(R, "content/modules")
const mods = readdirSync(modDir).filter(f => f.endsWith(".json")).sort().map(f => rd("content/modules/" + f))
for (const m of mods) {
  const pf = join(R, "content/problems", String(m.num).padStart(2, "0") + ".json")
  if (existsSync(pf)) m.problems = JSON.parse(readFileSync(pf, "utf8"))
}
rep.modules = mods.map(m => {
  const i = inv.modules.find(x => x.num === m.num)
  return {
    num: m.num, sections: (m.sections || []).length, viz: (m.sections || []).filter(s => s.viz).length,
    template: !!m.template, pitfalls: (m.pitfalls || []).length, selfTest: (m.selfTest || []).length,
    problems: (m.problems || []).length, inventory: i ? i.problems.length : -1,
    match: i ? (m.problems || []).length === i.problems.length : false
  }
})
rep.moduleTotals = {
  count: mods.length,
  allMatch: rep.modules.every(m => m.match),
  withViz: rep.modules.filter(m => m.viz > 0).length,
  withTemplate: rep.modules.filter(m => m.template).length,
  withSelfTest: rep.modules.filter(m => m.selfTest > 0).length,
  totalSections: rep.modules.reduce((a, m) => a + m.sections, 0),
  totalViz: rep.modules.reduce((a, m) => a + m.viz, 0)
}

// 3 atlas completeness
const atlas = readdirSync(join(R, "content/atlas")).filter(f => f.endsWith(".json")).sort().map(f => rd("content/atlas/" + f))
const pats = atlas.flatMap(f => f.patterns)
rep.atlas = {
  families: atlas.length, patterns: pats.length,
  missingTrigger: pats.filter(p => !p.trigger).map(p => p.id),
  missingIdea: pats.filter(p => !p.md).map(p => p.id),
  missingComplexity: pats.filter(p => !(p.complexity || []).length).map(p => p.id),
  withTemplate: pats.filter(p => p.template).length
}

// 4 guide quality fields
let g = 0, badAsk = 0, badHints = 0, badAtlas = 0, rootUrl = 0, emptyConcepts = 0
for (const m of mods) for (const p of m.problems || []) {
  g++
  if (!p.ask || p.ask.length < 30) badAsk++
  if (!p.hints || p.hints.length < 2 || p.hints.some(h => !h || h.length < 20)) badHints++
  if (!p.atlas || !p.atlas.length) badAtlas++
  if (!p.concepts || !p.concepts.length) emptyConcepts++
  if (p.url === "https://www.educative.io/courses/grokking-coding-interview") rootUrl++
}
rep.guides = { total: g, weakAsk: badAsk, weakHints: badHints, noAtlasTag: badAtlas, noConcepts: emptyConcepts, rootUrlInsteadOfLesson: rootUrl }

// 5 foundations + plan + meta
rep.foundations = rd("content/foundations.json").map(f => ({ id: f.id, sections: f.sections.length, viz: f.sections.filter(s => s.viz).length }))
rep.planPhases = rd("content/plan.json").phases.length
rep.metaRules = rd("content/meta.json").rules.length

// 6 built site contains everything
const html = readFileSync(join(R, "site/index.html"), "utf8")
const data = JSON.parse(html.split('<script id="book-data" type="application/json">')[1].split("</script>")[0])
rep.site = {
  KB: Math.round(html.length / 1024),
  embeddedModules: data.modules.length,
  embeddedProblems: data.modules.reduce((a, m) => a + (m.problems || []).length, 0),
  embeddedPatterns: data.atlas.families.reduce((a, f) => a + f.patterns.length, 0),
  searchEntries: data.search.length
}
console.log(JSON.stringify(rep, null, 1))