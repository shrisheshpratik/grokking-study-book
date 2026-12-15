# Grokking Study Book — project plan

Goal: a hostable, dark-mode, highly visual single-file HTML study book that teaches
ALL theory before problem practice, organized around a **Pattern Atlas of ~105
patterns/subpatterns** (user goal: memorize 50-100 patterns covering any interview question).

## How to read it (lean path)
1. **Foundations** — complexity & constraints, choosing a data structure (one "when to use what" table + costs), recursion, pattern recognition.
2. **113 pattern chapters** (Atlas A–J), each self-contained and built from the ground up: the idea in plain words with a tiny example →
   recognition cues → *How it works / Why it works / Cost / Watch out* → **sub-patterns table** (every variant + the core questions that drill it) →
   worked examples (all code tested against brute force) → memory-palace station.
3. **Core ladder** per chapter — every sub-pattern is guaranteed to have at least one core question (checked by the build data, see below).
   Course modules are optional deep dives; extended practice is for patterns that still feel shaky.

## Layers
- L0 Foundations: complexity, Python DS cheatsheet, recursion, recognition meta-rules
- L1 Pattern Atlas: 10 families (A-J), ~105 patterns; each = trigger + idea + Python template + complexity + classics
- L2 Deep dives: the 41 course modules (full original theory + step-through SVG animations + pitfalls)
- L3 Problem guides: EVERY course question = paraphrased ask + concepts + progressive hints (NO full solutions) + atlas tags

## Source of truth
- Course syllabus: raw/syllabus.json (41 modules, scraped from public landing page)
- Lesson/problem inventory: raw/lessons/*.json (scraped from course player after login)
- Content is ORIGINAL writing (concepts are standard CS knowledge); course used for scope/structure only.
  Problem statements paraphrased briefly; no verbatim course text reproduced.

## Deliverable
- site/index.html — single self-contained file (inline CSS/JS/SVG, no external deps).
  Works from file://, hostable on any static host (GitHub Pages / Netlify / S3).
- Client-side: hash routing, sidebar nav, Ctrl+K search, localStorage reading progress,
  generic SVG "stepper" animation engine (array/list/tree/graph/grid/table/stack/heap frames).

## Build
- node scripts/build.mjs  → reads content/*.json + content/modules/*.json → site/index.html

## Status log
- [x] Public syllabus scraped (41 modules)
- [x] Atlas plan (105→111 patterns, 10 families) — content/atlas-plan.json + content/atlas/*.json
- [x] Educative login (cookie capture; session cookies re-injected headless)
- [x] Scrape course player TOC + EVERY lesson/problem page: 6090 pages, 0 failures (raw/lessons/, raw/toc.json)
- [x] Inventory: 3025 problems / 41 theory intros / 3024 solutions (raw/inventory.json)
- [x] Engine (CSS/app/build) + QA screenshots (qa/*.png), zero console errors
- [x] Foundations content (5 guides with interactive viz)
- [x] Module deep dives: ALL 41 (content/modules/*.json) with viz + templates + pitfalls + self-tests
- [x] Study plan (14 phases) + recognition meta-rules
- [x] Problem guides: ALL 77 chunks / 3,025 guides (verify_coverage: missing 0, dupes 0)
- [x] Final merge + build (site/index.html) + QA (desktop + mobile, zero console errors)
- [x] Delivery doc: DELIVERY.md (hosting instructions)
- [x] Plain-language layer on all 111 patterns (boils-down-to + analogy + when-you-see + typical phrasings; audit_plain: 0 missing)
- [x] BOOK EDITION rebuild: cover/parts/chapters, worked examples (219, all syntax-validated), fully interconnected practice lists (audit_links: 0 bad URLs/tags, viz mappings resolve; only H16 honestly zero)
- [x] Local server auto-restart at logon (Startup/grokking-book-server.cmd) — http://localhost:8777
- [x] Beginner rewrite of all 111 chapter openings (boils/story/when in everyday words; scripts/audit_jargon.mjs: 73 flagged -> 4, all explained inline; gold A1)
- [x] LeetCode mapping for course problems: 3009/3025 matched (99.5%), 380 premium-labeled, 16 genuinely unmatched (raw/leetcode-unmatched.txt); sidecar content/leetcode-map.json injected at build, "LeetCode #N ↗" chip on problem cards
- [x] Per-pattern minimum question ladders (scripts/build_ladders.mjs): Blind75+NeetCode150 frequency-joined, Easy→Hard ramps, 594 core slots + 396 extended (content/ladder-map.json), rendered as numbered Core ladder in each chapter
- [x] Memory-drill content for all 111 patterns (cue/keys/mnemonic/proof/selfcheck) + Memory gym: SRS review queue (1/3/7/14/30d from read dates), pattern quiz, Anki TSV export (scripts/engine/app.js)
- [x] Interactive-diagram overlap fixes (halo text, trimmed edges, side labels, staggered pointer marks, dynamic cell fonts, padded viewBox)
- [x] Content review + lean rewrite (Dec 2026): all 113 chapters rewritten in plain, ground-up language with a fixed
      *How / Why / Cost / Watch out* structure; 483 sub-patterns, each drilled by ≥ 1 core-ladder question (885 core questions labelled);
      new patterns A21 (Stack: matching, parsing & evaluation) and A22 (Matrix traversal & in-place transforms);
      C4 (serve the best available item) and F6 (regret heap) separated; concept errors fixed (E6 games, E13 direction, F5 Huffman depth,
      F6 ladders, J5 jug condition, …); ~170 misfiled or basic questions re-homed; 14 missing classics added as guides;
      4 wrong LeetCode links fixed and the title matcher made word-order aware; memory-palace stations rewritten as
      place → action → rule scenes; Complexity and Data-structure foundations rewritten lean with when-to-use tables.

## Tests
Every worked example, template and foundations snippet is executed against brute-force references:
```
python3 -I scripts/tests/extract_snippets.py .
python3 -I scripts/tests/test_atlas.py scripts/tests/srcs.json
python3 -I scripts/tests/test_modules.py scripts/tests/srcs.json scripts/tests/msrcs.json
```
Expected: all atlas snippets pass (A7's template is pseudocode and is skipped) and all module/foundation snippets pass.
