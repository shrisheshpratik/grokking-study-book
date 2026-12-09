import { readFileSync } from "node:fs"
const m = JSON.parse(readFileSync("C:\\Shri\\Temp\\grokking-study\\content\\leetcode-map.json", "utf8"))
const k = Object.keys(m).find(x => x.endsWith("|Two Sum"))
console.log("key:", k)
console.log("entry:", JSON.stringify(m[k]))
console.log("typeof n:", typeof m[k].n, "| == '1':", m[k].n === "1", "| == 1:", m[k].n === 1)
