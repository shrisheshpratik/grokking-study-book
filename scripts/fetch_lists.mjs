// Fetch candidate frequency-list sources (raw text saved for parsing).
const urls = [
  ["neetcode150-echobash-readme", "https://raw.githubusercontent.com/echobash/neetcode-150-with-leetcode-question-numbers/main/README.md"],
  ["blind75-jaimin-readme", "https://raw.githubusercontent.com/jaimin-bariya/blind-75-leetcode/main/README.md"],
]
import { writeFileSync, mkdirSync } from "node:fs"
mkdirSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists", { recursive: true })
for (const [name, u] of urls) {
  try {
    const r = await fetch(u, { headers: { "User-Agent": "Mozilla/5.0" } })
    const t = await r.text()
    writeFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists\\" + name + ".txt", t)
    console.log(name, r.status, t.length, "| head:", t.slice(0, 100).replace(/\n/g, " "))
  } catch (e) { console.log(name, "FAIL", e.message) }
}