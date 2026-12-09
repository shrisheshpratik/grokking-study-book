// Build compact inventory from scraped lessons (no browser, no LLM).
import { readFileSync, writeFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
const RAW = "C:\\Shri\\Temp\\grokking-study\\raw"
const toc = JSON.parse(readFileSync(join(RAW, "toc.json"), "utf8"))
const mods = []
const totals = {}
for (const m of toc.modules) {
  if (!m.lessons || !m.lessons.length) continue
  const dir = join(RAW, "lessons", String(m.num).padStart(2, "0"))
  let files = []
  try { files = readdirSync(dir).filter(f => f.endsWith(".json")).sort() } catch { continue }
  const entry = { num: m.num, title: m.title, counts: {}, theory: [], problems: [], quizzes: [], other: [] }
  for (const f of files) {
    const L = JSON.parse(readFileSync(join(dir, f), "utf8"))
    const k = L.kind || "other"
    entry.counts[k] = (entry.counts[k] || 0) + 1
    totals[k] = (totals[k] || 0) + 1
    const base = { i: L.idx, title: L.title, url: L.url }
    if (k === "problem") {
      let st = L.statement || ""
      const m2 = (L.text || "").match(/## Statement\n([\s\S]*?)(?=\n## )/)
      if (m2 && m2[1].trim().length > st.trim().length) st = m2[1].trim()
      entry.problems.push({ ...base, difficulty: L.difficulty || null, statement: st.slice(0, 900), lists: L.problemLists || [] })
    }
    else if (k === "theory") entry.theory.push({ ...base, headings: L.headings || [] })
    else if (k === "quiz") entry.quizzes.push(base)
    else entry.other.push({ ...base, kind: k })
  }
  mods.push(entry)
}
writeFileSync(join(RAW, "inventory.json"), JSON.stringify({ modules: mods, totals }, null, 1))
console.log("totals:", JSON.stringify(totals))
for (const m of mods) console.log(m.num, m.title, "| problems:", m.problems.length, "theory:", m.theory.length, "quiz:", m.quizzes.length, "other:", m.other.length)