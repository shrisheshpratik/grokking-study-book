import { readFileSync, writeFileSync } from "node:fs"
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists\\neetcode150.html", "utf8")
const m = [...h.matchAll(/leetcode\.com\/problems\/([a-z0-9-]+)\//gi)].map(x => x[1])
const u = [...new Set(m)]
console.log("slug hits:", m.length, "unique:", u.length)
console.log(u.slice(0, 20).join(", "))
writeFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists\\neetcode150-slugs.json", JSON.stringify(u, null, 1))
// blind75 slugs from readme
const b = readFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists\\blind75-jaimin-readme.txt", "utf8")
const bm = [...b.matchAll(/leetcode\.com\/problems\/([a-z0-9-]+)\//g)].map(x => x[1])
console.log("blind75 slugs:", bm.length)
writeFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists\\blind75-slugs.json", JSON.stringify(bm, null, 1))