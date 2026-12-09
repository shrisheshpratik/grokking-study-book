// Merge extra guide batches (content/extras/ep-*.json) into content/problems-extra.json
import { readFileSync, writeFileSync, readdirSync, existsSync } from "node:fs"
import { join } from "node:path"
const R = "C:\\Shri\\Temp\\grokking-study"
const dir = join(R, "content/extras")
if (!existsSync(dir)) { console.log("no extras dir"); process.exit(0) }
const files = readdirSync(dir).filter(f => /^ep-\d+\.json$/.test(f)).sort()
let all = []
for (const f of files) all = all.concat(JSON.parse(readFileSync(join(dir, f), "utf8")))
writeFileSync(join(R, "content/problems-extra.json"), JSON.stringify(all, null, 1))
console.log("extras merged:", all.length, "from", files.length, "batches")
const byMod = {}
for (const e of all) byMod[e.moduleNum] = (byMod[e.moduleNum] || 0) + 1
console.log("by module:", Object.entries(byMod).map(([k, v]) => k + "=" + v).join(" "))
