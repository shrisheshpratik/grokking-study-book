// Fetch LeetCode public problem list; save count + sample. No auth.
import { writeFileSync } from "node:fs"
const res = await fetch("https://leetcode.com/api/problems/all/", {
  headers: { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/133.0.0.0 Safari/537.36", "Accept": "application/json" }
})
console.log("status:", res.status)
const data = await res.json()
const pairs = data.stat_status_pairs || []
console.log("total problems:", pairs.length)
const sample = pairs.slice(0, 3).map(p => ({ id: p.stat.frontend_question_id, title: p.stat.question__title, slug: p.stat.question__title_slug, diff: p.difficulty.level }))
console.log(JSON.stringify(sample, null, 1))
const slim = pairs.map(p => ({ id: p.stat.frontend_question_id, title: p.stat.question__title, slug: p.stat.question__title_slug, diff: p.difficulty.level }))
writeFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\leetcode_all.json", JSON.stringify(slim))
console.log("saved raw/leetcode_all.json")