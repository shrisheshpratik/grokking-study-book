// Patch remaining unexplained jargon in plain layer (E4, E14, F6 story).
import { readFileSync, writeFileSync } from "node:fs"
const E = "C:\\Shri\\Temp\\grokking-study\\content\\atlas\\E.json"
const e = JSON.parse(readFileSync(E, "utf8"))
const e4 = e.patterns.find(p => p.id === "E4")
e4.boils = e4.boils
  .replace("Checking all subsets is exponential. But the best tail for each length stays sorted, so each new number replaces or extends a slot in log time.",
    "Checking every possible subset is far too many tries. But the best (smallest) possible ending number for each chain length stays sorted, so each new number can replace or extend a slot by halving search — comparing with the middle slot again and again — which stays fast even for long lists.")
e4.when = e4.when.map(w => w
  .replace("n up to about 10^5 needs n log n steps; n up to about 1000 allows n squared steps.",
    "For very long lists (about 100,000 numbers) you need the fast halving method; for about 1,000 numbers, simply checking every possible earlier ending is fine.")
  .replace("2-D variants (envelopes) sort one axis first.", "Two-measure variants (like envelopes with width and height) sort by one measure first."))
const e14 = e.patterns.find(p => p.id === "E14")
e14.boils = "The question asks: you already have a correct method based on a table of saved answers, but it is too slow or uses too much memory. The idea is right; you speed up HOW it is computed. For example, instead of rescanning a whole stretch of recent entries to find the best one each time, keep that best value updated in a sliding window as you move."
e14.when = [
  "Your saved-answers method is correct but too slow or uses too much memory.",
  "Each new entry needs the best value inside a sliding window of recent entries.",
  "The best split point only ever moves forward as you go.",
  "Each choice adds a simple straight-line cost."
]
writeFileSync(E, JSON.stringify(e, null, 1))
const F = "C:\\Shri\\Temp\\grokking-study\\content\\atlas\\F.json"
const f = JSON.parse(readFileSync(F, "utf8"))
const f6 = f.patterns.find(p => p.id === "F6")
f6.story = f6.story.replace("the heap remembers what to undo", "the picker remembers what to undo")
writeFileSync(F, JSON.stringify(f, null, 1))
console.log("patched E4, E14, F6")