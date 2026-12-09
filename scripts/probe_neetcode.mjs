import { readFileSync } from "node:fs"
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\raw\\lists\\neetcode150.html", "utf8")
for (const probe of ["two-sum", "Two Sum", "problems/", "questionId", "accepted", "__NEXT_DATA__", "neetcode150"]) {
  const i = h.indexOf(probe)
  console.log(probe, "->", i >= 0 ? h.slice(Math.max(0, i - 60), i + 120).replace(/\s+/g, " ") : "NOT FOUND")
}
// try generic slug-like tokens after /problems/
const m = [...h.matchAll(/\/problems\/([a-z0-9-]+)/gi)].map(x => x[1])
console.log("generic /problems/ hits:", m.length, "unique:", new Set(m).size)
if (m.length) console.log([...new Set(m)].slice(0, 20).join(", "))
