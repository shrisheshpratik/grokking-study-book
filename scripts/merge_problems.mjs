// Merge problem-guide chunks into per-module files: content/problems/NN.json
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from "node:fs"
import { join } from "node:path"
const ROOT = "C:\\Shri\\Temp\\grokking-study"
const chunkDir = join(ROOT, "content/problems/chunks")
const outDir = join(ROOT, "content/problems")
mkdirSync(outDir, { recursive: true })
if (!existsSync(chunkDir)) { console.log("no chunks yet"); process.exit(0) }
const byMod = {}
for (const f of readdirSync(chunkDir).filter(f => /^\d\d-\d+\.json$/.test(f))) {
  const num = f.slice(0, 2)
  const arr = JSON.parse(readFileSync(join(chunkDir, f), "utf8"))
  const k = parseInt(f.slice(3, -5), 10)
  ;(byMod[num] ||= []).push({ k, arr })
}
let total = 0
for (const [num, parts] of Object.entries(byMod)) {
  parts.sort((a, b) => a.k - b.k)
  const all = parts.flatMap(p => p.arr)
  writeFileSync(join(outDir, num + ".json"), JSON.stringify(all, null, 1))
  total += all.length
  console.log(num, all.length)
}
console.log("merged total:", total)