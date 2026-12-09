// Gold rewrite of A1 plain-language fields at true beginner level.
import { readFileSync, writeFileSync } from "node:fs"
const P = "C:\\Shri\\Temp\\grokking-study\\content\\atlas\\A.json"
const fam = JSON.parse(readFileSync(P, "utf8"))
const a1 = fam.patterns.find(p => p.id === "A1")
a1.boils = "Imagine a row of numbers written from smallest to biggest. The question secretly asks: pick two numbers from the row that add up to a given target. Trying every possible pair would mean checking hundreds of pairs. But because the row is in order, something clever happens. If the two end numbers add up to too little, the smallest number is too small to work with ANY partner — you can cross it off forever. If they add up to too much, cross off the largest instead. Each step crosses off exactly one number for good, so in the end you only ever look at each number once."
a1.story = "Like two people walking toward each other from opposite ends of a sorted shelf of books, crossing off books that can never be the right pair."
a1.when = [
  "The numbers are in increasing order (smallest first) — or you are allowed to put them in order first and nobody cares about their original places.",
  "You need two numbers (sometimes three) that together make a target sum.",
  "Or you compare matching positions from both ends, like checking whether a word reads the same forwards and backwards.",
  "You want to avoid checking every pair, and you want to avoid using extra memory like a hash map (a notebook that remembers where things are)."
]
writeFileSync(P, JSON.stringify(fam, null, 1))
console.log("A1 gold plain rewrite done")