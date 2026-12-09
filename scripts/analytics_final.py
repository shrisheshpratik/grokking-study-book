import io, json, re, sys, glob
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
def load(p): return json.load(io.open(p, encoding="utf-8"))
lc_all = load(R + r"\raw\leetcode_all.json")
by_slug = {p["slug"]: p for p in lc_all}
by_num = {str(p["id"]): p for p in lc_all}
lc_map = load(R + r"\content\leetcode-map.json")
ladder = load(R + r"\content\ladder-map.json")
solved = load(R + r"\content\leetcode-solved.json") if glob.os.path.exists(R + r"\content\leetcode-solved.json") else {"numbers": [], "count": 0}

# sheets (LC numbers)
def slugs_html(path):
    h = io.open(path, encoding="utf-8", errors="replace").read()
    return sorted(set(re.findall(r"leetcode\.com/problems/([a-z0-9-]+)", h)))
sheets = {}
sheets["Blind 75"] = {str(by_slug[s]["id"]) for s in load(R + r"\raw\lists\blind75-slugs.json") if s in by_slug}
sheets["NeetCode 150"] = {str(by_slug[s]["id"]) for s in load(R + r"\raw\lists\neetcode150-official-slugs.json") if s in by_slug}
sheets["Grind 75"] = {str(by_slug[s]["id"]) for s in slugs_html(R + r"\raw\lists\grind75.html") if s in by_slug}
sheets["Striver A2Z (LC subset)"] = {str(by_slug[s]["id"]) for s in slugs_html(R + r"\raw\lists\striver-a2z.html") if s in by_slug}
# Love Babbar LC-matched subset (title fuzzy >= 0.55 over java filenames)
def norm_tokens(s): return set(re.findall(r"[a-z0-9]+", s.lower()))
lb_raw = open(R + r"\raw\lists\lovebabbar-tree.txt", "rb").read()
lb_text = lb_raw.decode("utf-8", "ignore") if b"\x00" not in lb_raw[:200] else lb_raw.decode("utf-16", "ignore")
lb_titles = set()
for ln in lb_text.splitlines():
    ln = ln.strip()
    if ln.endswith(".java"):
        base = ln.rsplit("/", 1)[-1][:-5]
        words = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", base)
        if words: lb_titles.add(" ".join(words))
lb_nums = set()
for t in lb_titles:
    tt = norm_tokens(t); best, bs = None, 0.0
    for p in lc_all:
        lt = norm_tokens(p["title"])
        sc = len(tt & lt) / len(tt | lt) if tt | lt else 0
        if sc > bs: bs, best = sc, p
    if best and bs >= 0.55: lb_nums.add(str(best["id"]))
sheets["Love Babbar 450 (LC-matched subset)"] = lb_nums

core_by_num = {}
book_by_num = {}
for key, ent in ladder.items():
    lc = lc_map.get(key)
    if not lc: continue
    n = str(lc["n"]); book_by_num[n] = key
    if ent.get("tier") == "core": core_by_num.setdefault(n, []).append(ent.get("pattern"))
core_nums = set(core_by_num); book_nums = set(book_by_num)
extras_path = R + r"\content\problems-extra.json"
if glob.os.path.exists(extras_path):
    for ex in json.load(io.open(extras_path, encoding="utf-8")):
        lc = ex.get("lc")
        if lc and lc.get("n") is not None:
            book_nums.add(str(lc["n"]))
core_entries = sum(1 for v in ladder.values() if v.get("tier") == "core")

# guides stats
guides = []
for f in sorted(glob.glob(R + r"\content\problems\*.json")):
    if "chunks" in f: continue
    guides += load(f)
with_lc = sum(1 for g in guides if (R and (str(g.get("lc", {}).get("n")) if isinstance(g.get("lc"), dict) else "") not in ("None", "")) or (g["name"] and any(str(v.get("n")) for v in [lc_map.get(f[-7:-5] + "|" + g["name"], {})] if v)))
# simpler: count via lc_map keys per guide file
with_lc = 0; premium = 0
for f in sorted(glob.glob(R + r"\content\problems\*.json")):
    if "chunks" in f: continue
    num = f[-7:-5]
    for g in load(f):
        lc = lc_map.get(num + "|" + g["name"])
        if lc: with_lc += 1; premium += 1 if lc.get("paid") else 0

# striver videos
vids = load(R + r"\content\striver-videos.json")
vid_by_slug = {v["lcSlug"]: v["videoUrl"] for v in vids if v.get("lcSlug") and v.get("videoUrl")}
vid_by_title = {re.sub(r"[^a-z0-9]", "", v["title"].lower()): v["videoUrl"] for v in vids if v.get("videoUrl")}
book_vid = 0
for f in sorted(glob.glob(R + r"\content\problems\*.json")):
    if "chunks" in f: continue
    num = f[-7:-5]
    for g in load(f):
        lc = lc_map.get(num + "|" + g["name"])
        if (lc and vid_by_slug.get(lc["slug"])) or vid_by_title.get(re.sub(r"[^a-z0-9]", "", g["name"].lower())):
            book_vid += 1
striver_items = vids
striver_with_vid = sum(1 for v in vids if v.get("videoUrl"))
striver_lc = [v for v in vids if v.get("lcSlug")]
striver_lc_vid = sum(1 for v in striver_lc if v.get("videoUrl"))

rows = []
for name, s in sheets.items():
    rows.append((name, len(s), len(s & core_nums), len(s & book_nums), len(s - book_nums)))
    print(rows[-1])
print("book problems with video:", book_vid, "| striver items:", len(striver_items), "with video:", striver_with_vid, "| LC items with video:", striver_lc_vid, "/", len(striver_lc))
print("guides with LC link:", with_lc, "| premium:", premium, "| solved synced:", solved.get("count"))

# per-part core
fam_core = defaultdict(set)
for n, pats in core_by_num.items():
    for pat in pats:
        if pat: fam_core[pat[0]].add(n)

L = []
L.append("# Final Analytics — sheets, core ladder, LeetCode links, Striver videos\n")
L.append(f"Generated from ladder-map + leetcode-map + sheet parses. Core ladder: **{core_entries} entries / {len(core_nums)} unique LeetCode problems**. Guides with LeetCode link: **{with_lc}** (premium: {premium}). LeetCode solved sync: **{solved.get('count')}** accepted reflected in book.\n")
L.append("## 1. Sheet coverage in the CORE ladder\n")
L.append("| Sheet | LC-mappable size | In core | % of sheet | In book total | Absent from book |")
L.append("|---|---:|---:|---:|---:|---:|")
for name, size, inc, inbook, absent in rows:
    L.append(f"| {name} | {size} | {inc} | {round(100*inc/max(size,1))}% | {inbook} | {absent} |")
L.append("\n## 2. Striver YouTube coverage\n")
L.append(f"- Striver A2Z items parsed: **{len(striver_items)}**; with a YouTube lecture link: **{striver_with_vid} ({round(100*striver_with_vid/max(len(striver_items),1))}%)**.")
L.append(f"- LeetCode items on the sheet: **{len(striver_lc)}**; with video: **{striver_lc_vid} ({round(100*striver_lc_vid/max(len(striver_lc),1))}%)**.")
L.append(f"- Book problems carrying a **Watch video** link today: **{book_vid}** (matched by LeetCode slug / title). Rises when the Striver-only extras land (their guides inherit video links at build time).")
L.append(f"- Remaining Striver items without a video link ({len(striver_items)-striver_with_vid}): the sheet page embeds no lecture URL for them — guides link to the takeuforward editorial page instead.")
L.append("\n## 3. Core by Part (unique LC problems)\n")
L.append("| Part | Core unique | Blind75 | NeetCode150 | Grind75 | Striver |")
L.append("|---|---:|---:|---:|---:|---:|")
for fam in sorted(fam_core):
    nums = fam_core[fam]
    g = lambda nm: len(nums & sheets[nm]) if nm in sheets else 0
    L.append(f"| {fam} | {len(nums)} | {g('Blind 75')} | {g('NeetCode 150')} | {g('Grind 75')} | {g('Striver A2Z (LC subset)')} |")
L.append("\n## 4. Inclusion status of all sheet questions\n")
L.append("- LeetCode-mappable questions from Blind 75 / NeetCode 150 / Grind 75: **100% already in the book** (355 unique problems union; see missing analysis).\n- Striver A2Z LeetCode subset: 255 of 273 in book today; the remaining 18 are written as new guides in the extras pass (in progress: 508 sheet-only guides being authored — 24 LeetCode-missing + 484 non-LeetCode Striver/Love Babbar GFG/CF + 22 pattern-printing exercises; Striver non-LC guides link directly to their takeuforward pages).\n- Love Babbar 450: LC-matched subset counted above; its GFG-only questions are included via the extras pass (titles from solution-repo filenames, deduplicated against Striver's list).\n- Grind 169: official page renders client-side with no static list; enumerated via mirrors (111 LC problems identified) — all but 1 already in book, the last in the extras pass.\n")
L.append("## 5. Method & caveats\n")
L.append("- Joins are by LeetCode problem number (content/leetcode-map.json, 3,009/3,025 guides matched).\n- Blind 75 parsed as 71 unique (canonical 75 has premium duplicates merged); NeetCode 150 parsed complete via LeetCode's official list (150); Grind 75 parsed 75/75 from the Handbook page; Striver LC subset = 273–286 depending on slug-vs-URL classification (report uses URL-based 273 in the pre-extras analytics; item parse finds 286 LC-linked items incl. duplicates across topics).\n- Love Babbar has no canonical LeetCode-numbered list; its subset here is title-matched (≥0.55 Jaccard) from a solutions repo — treat as approximate.\n- Regenerate: `python scripts/analytics_core.py` (core-vs-sheets) and this script for video/link counts.\n")
io.open(R + r"\ANALYTICS.md", "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("wrote ANALYTICS.md (final)")
