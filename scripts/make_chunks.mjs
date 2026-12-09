// Split inventory problems into worker-sized chunks (<=60 each).
import { readFileSync, writeFileSync, mkdirSync } from "node:fs"
import { join } from "node:path"
const RAW = "C:\\Shri\\Temp\\grokking-study\\raw"
const inv = JSON.parse(readFileSync(join(RAW, "inventory.json"), "utf8"))
mkdirSync(join(RAW, "chunks"), { recursive: true })
const SIZE = 60
let n = 0
const manifest = []
for (const m of inv.modules) {
  for (let s = 0; s < m.problems.length; s += SIZE) {
    const chunk = m.problems.slice(s, s + SIZE)
    const k = Math.floor(s / SIZE)
    const file = `${String(m.num).padStart(2, "0")}-${k}.json`
    writeFileSync(join(RAW, "chunks", file), JSON.stringify({ moduleNum: m.num, moduleTitle: m.title, start: s, problems: chunk }, null, 1))
    manifest.push({ file, num: m.num, title: m.title, count: chunk.length })
    n++
  }
}
writeFileSync(join(RAW, "chunks", "manifest.json"), JSON.stringify(manifest, null, 1))
console.log("chunks:", n)
console.log(manifest.map(x => `${x.file} (${x.count})`).join(" "))