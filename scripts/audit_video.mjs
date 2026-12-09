import { readFileSync } from "node:fs"
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\site\\index.html", "utf8")
const s = h.indexOf('<script id="book-data"'), js = h.indexOf(">", s) + 1, je = h.indexOf("</script>", js)
const data = JSON.parse(h.slice(js, je))
let tot = 0, vid = 0, samples = []
for (const m of data.modules) for (const p of m.problems || []) {
  tot++
  if (p.videoUrl) { vid++; if (samples.length < 5) samples.push(p.name + " -> " + p.videoUrl) }
}
console.log("problems:", tot, "| with Striver video:", vid)
for (const x of samples) console.log(" ", x)
