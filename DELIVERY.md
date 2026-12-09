# Grokking Study Book — delivery & hosting

## 🌐 Live site & repo (deployed)
- **Website:** https://shrisheshpratik.github.io/grokking-study-book/
- **Repo:** https://github.com/shrisheshpratik/grokking-study-book (public, GitHub Pages from `docs/` on `main`)
- **Update flow:** edit anything under `content/` (or `scripts/engine/`), then run
  `powershell -File scripts\publish.ps1` — it rebuilds, copies `site/index.html` → `docs/index.html`,
  commits, and pushes; Pages redeploys automatically in ~1 minute.

## What you got — BOOK EDITION
A single self-contained, dark-mode, interactive HTML **book** (not a dashboard):
**C:\Shri\Temp\grokking-study\site\index.html** — live at http://localhost:8777 (auto-start server)

Structure: Cover → 10 Parts → **111 pattern Chapters** → Front matter / Course companion.
Read it like a book: ←/→ arrow keys turn chapters; "Continue reading" resumes; per-chapter progress.

Every chapter flows: ① plain-words idea (what it boils down to + analogy) → ② recognition
(✓ when-you-see checklist + typical question phrasings) → ③ in-depth mechanics (serif prose,
interactive animation, memorizable template) → ④ **2 worked examples with full solutions**
(thinking steps + code + cost + why-this-pattern; 219 total) → ⑤ traps → ⑥ **practice**:
exactly the course questions tagged with this pattern (difficulty filter, hints, direct lesson
link, mark-solved). Header chips ("N practice problems ↓") jump straight to that list.
Plus: 5 Foundations guides, 41 course-companion module chapters, 14-phase study plan,
Ctrl+K search (3,401 entries), localStorage progress.

Everything is original writing; the course was used for scope/structure and to link you back
to your licensed lessons. Question statements are paraphrased, never copied. The single
awareness pattern with no direct course problem (H16 matching/flow) says so honestly and
points to related chapters.

## Read it anywhere (hosting)
The file has ZERO external dependencies (all CSS/JS/SVG inline). Any of these works:

1. **Local**: double-click `site/index.html` (works from file://).
2. **GitHub Pages**: create a repo, put `index.html` at root (or /docs), Settings → Pages → deploy.
3. **Netlify Drop**: drag the `site` folder onto https://app.netlify.com/drop — instant URL.
4. **Any static host / S3 / Cloudflare Pages**: upload the single file.
5. **Phone**: open the hosted URL; layout is responsive (sidebar collapses to ☰).

Progress is stored per-browser (localStorage), so each device tracks its own reading.

## Rebuild / extend
```
node C:\Shri\Temp\grokking-study\scripts\merge_problems.mjs   # chunks -> per-module problem files
node C:\Shri\Temp\grokking-study\scripts\build.mjs           # content -> site/index.html
```
Content sources (editable):
- C:\Shri\Temp\grokking-study\content\foundations.json
- C:\Shri\Temp\grokking-study\content\atlas\A.json … J.json
- C:\Shri\Temp\grokking-study\content\modules\01-…41-*.json
- C:\Shri\Temp\grokking-study\content\problems\NN.json (merged guides)
- C:\Shri\Temp\grokking-study\content\plan.json, meta.json

## Evidence / scrape artifacts (your licensed course, local only)
- C:\Shri\Temp\grokking-study\raw\toc.json            (6,090 lesson URLs, 41 modules)
- C:\Shri\Temp\grokking-study\raw\lessons\NN\*.json   (every lesson page visited & saved)
- C:\Shri\Temp\grokking-study\raw\inventory.json      (3,025 problems / 41 theory / 3,024 solutions)
- C:\Shri\Temp\grokking-study\qa\*.png                (UI verification screenshots)

## Optional books (not required — the book is complete without them)
- *Cracking the Coding Interview* (McDowell) — interview-loop practice & behavioral prep.
- *Algorithm Design Manual* (Skiena) — deeper "war stories" for pattern recognition.
- *Competitive Programming 4* (Halim) — if you later want segment-tree/flow depth beyond interviews.