# Final Analytics — sheets, core ladder, LeetCode links, Striver videos

Generated from ladder-map + leetcode-map + sheet parses. Core ladder: **1194 entries / 688 unique LeetCode problems**. Guides with LeetCode link: **3009** (premium: 380). LeetCode solved sync: **59** accepted reflected in book.

## 1. Sheet coverage in the CORE ladder

| Sheet | LC-mappable size | In core | % of sheet | In book total | Absent from book |
|---|---:|---:|---:|---:|---:|
| Blind 75 | 71 | 71 | 100% | 71 | 0 |
| NeetCode 150 | 150 | 150 | 100% | 150 | 0 |
| Grind 75 | 75 | 75 | 100% | 75 | 0 |
| Striver A2Z (LC subset) | 273 | 255 | 93% | 273 | 0 |
| Love Babbar 450 (LC-matched subset) | 49 | 43 | 88% | 49 | 0 |

## 2. Striver YouTube coverage

- Striver A2Z items parsed: **444**; with a YouTube lecture link: **338 (76%)**.
- LeetCode items on the sheet: **286**; with video: **230 (80%)**.
- Book problems carrying a **Watch video** link today: **206** (matched by LeetCode slug / title). Rises when the Striver-only extras land (their guides inherit video links at build time).
- Remaining Striver items without a video link (106): the sheet page embeds no lecture URL for them — guides link to the takeuforward editorial page instead.

## 3. Core by Part (unique LC problems)

| Part | Core unique | Blind75 | NeetCode150 | Grind75 | Striver |
|---|---:|---:|---:|---:|---:|
| A | 157 | 22 | 34 | 22 | 65 |
| B | 56 | 3 | 9 | 5 | 29 |
| C | 22 | 1 | 6 | 3 | 7 |
| D | 34 | 5 | 15 | 8 | 16 |
| E | 125 | 9 | 19 | 6 | 38 |
| F | 50 | 2 | 9 | 1 | 12 |
| G | 65 | 12 | 18 | 13 | 33 |
| H | 59 | 9 | 20 | 8 | 23 |
| I | 54 | 4 | 10 | 8 | 15 |
| J | 67 | 4 | 10 | 1 | 18 |

## 4. Inclusion status of all sheet questions

- LeetCode-mappable questions from Blind 75 / NeetCode 150 / Grind 75: **100% already in the book** (355 unique problems union; see missing analysis).
- Striver A2Z LeetCode subset: 255 of 273 in book today; the remaining 18 are written as new guides in the extras pass (in progress: 508 sheet-only guides being authored — 24 LeetCode-missing + 484 non-LeetCode Striver/Love Babbar GFG/CF + 22 pattern-printing exercises; Striver non-LC guides link directly to their takeuforward pages).
- Love Babbar 450: LC-matched subset counted above; its GFG-only questions are included via the extras pass (titles from solution-repo filenames, deduplicated against Striver's list).
- Grind 169: official page renders client-side with no static list; enumerated via mirrors (111 LC problems identified) — all but 1 already in book, the last in the extras pass.

## 5. Method & caveats

- Joins are by LeetCode problem number (content/leetcode-map.json, 3,009/3,025 guides matched).
- Blind 75 parsed as 71 unique (canonical 75 has premium duplicates merged); NeetCode 150 parsed complete via LeetCode's official list (150); Grind 75 parsed 75/75 from the Handbook page; Striver LC subset = 273–286 depending on slug-vs-URL classification (report uses URL-based 273 in the pre-extras analytics; item parse finds 286 LC-linked items incl. duplicates across topics).
- Love Babbar has no canonical LeetCode-numbered list; its subset here is title-matched (≥0.55 Jaccard) from a solutions repo — treat as approximate.
- Regenerate: `python scripts/analytics_core.py` (core-vs-sheets) and this script for video/link counts.

