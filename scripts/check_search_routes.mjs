import { readFileSync } from "node:fs"
const h = readFileSync("C:\\Shri\\Temp\\grokking-study\\site\\index.html", "utf8")
const s = h.indexOf('<script id="book-data"')
const js = h.indexOf(">", s) + 1, je = h.indexOf("</script>", js)
const d = JSON.parse(h.slice(js, je))
d.search.filter(e => e.k === "QUESTION" && /trapping/i.test(e.t)).forEach(e => console.log(e.t, "->", e.r, "|", e.c))
d.search.filter(e => e.k === "QUESTION" && /^3sum$/i.test(e.t)).forEach(e => console.log(e.t, "->", e.r, "|", e.c))
