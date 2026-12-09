import io, json, re, sys, glob
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"

lc_all = json.load(io.open(R + r"\raw\leetcode_all.json", encoding="utf-8"))
by_slug = {p["slug"]: p for p in lc_all}
by_num = {str(p["id"]): p for p in lc_all}
lc_map = json.load(io.open(R + r"\content\leetcode-map.json", encoding="utf-8"))
ladder = json.load(io.open(R + r"\content\ladder-map.json", encoding="utf-8"))

def nums_of_slugs(slugs):
    return {str(by_slug[s]["id"]) for s in slugs if s in by_slug}

def slugs_in_html(path):
    h = io.open(path, encoding="utf-8", errors="replace").read()
    return sorted(set(re.findall(r"leetcode\.com/problems/([a-z0-9-]+)", h)))

sheets = {}
sheets["Blind 75"] = nums_of_slugs(json.load(io.open(R + r"\raw\lists\blind75-slugs.json", encoding="utf-8")))
nc_text = io.open(R + r"\raw\lists\neetcode150.txt", encoding="utf-8").read()
sheets["NeetCode 150"] = set(re.findall(r"(\d{1,4})\s+(?:Easy|Medium|Hard)\b", nc_text))
sheets["Grind 75"] = nums_of_slugs(slugs_in_html(R + r"\raw\lists\grind75.html"))
try:
    sheets["Grind 169"] = nums_of_slugs(slugs_in_html(R + r"\raw\lists\grind169.html"))
except Exception as e:
    print("grind169 skipped", e)
sheets["Striver A2Z (LeetCode subset)"] = nums_of_slugs(slugs_in_html(R + r"\raw\lists\striver-a2z.html"))

# core + book sets by LC number
core_by_num = {}
book_by_num = {}
for key, ent in ladder.items():
    lc = lc_map.get(key)
    if not lc: continue
    n = str(lc["n"])
    book_by_num[n] = key
    if ent.get("tier") == "core":
        core_by_num.setdefault(n, []).append(ent.get("pattern"))
# extras (sheet problems added as guides carry their own lc field)
import os
extras_path = R + r"\content\problems-extra.json"
if os.path.exists(extras_path):
    for ex in json.load(io.open(extras_path, encoding="utf-8")):
        lc = ex.get("lc")
        if lc and lc.get("n") is not None:
            book_by_num.setdefault(str(lc["n"]), "extra|" + ex.get("name", "?"))
core_nums = set(core_by_num)
book_nums = set(book_by_num)
core_entries = sum(1 for v in ladder.values() if v.get("tier") == "core")
print("core guide entries:", core_entries, "| unique core LC problems:", len(core_nums), "| book LC problems (unique):", len(book_nums))

rows = []
for name, s in sheets.items():
    in_core = s & core_nums
    in_book = s & book_nums
    rows.append((name, len(s), len(in_core), round(100 * len(in_core) / max(len(s), 1)), len(in_book - in_core), len(s - book_nums)))
    print(f"{name}: size={len(s)} in_core={len(in_core)} ({rows[-1][3]}% of sheet) in_book_extended={len(in_book - in_core)} absent={len(s - book_nums)}")

# composition of core
def in_any(n, names):
    return any(n in sheets[k] for k in names if k in sheets)
comp = Counter()
for n in core_nums:
    hits = sum(1 for s in sheets.values() if n in s)
    comp[hits] += 1
print("core by #sheet memberships:", dict(sorted(comp.items())))

# per family
fam_core = defaultdict(set)
fam_sheet_hits = defaultdict(Counter)
for n, pats in core_by_num.items():
    for pat in pats:
        fam = pat[0]
        fam_core[fam].add(n)
for fam, nums in fam_core.items():
    for sname, s in sheets.items():
        fam_sheet_hits[fam][sname] = len(nums & s)

# gaps: blind75 not in core
def title_of(n):
    p = by_num.get(n)
    return p["title"] if p else ("#" + n)
blind_missing = sorted(sheets["Blind 75"] - core_nums, key=lambda x: int(x))
print("\nBlind75 NOT in core:", len(blind_missing))
for n in blind_missing:
    where = "in book (extended)" if n in book_nums else "NOT in course"
    print(" #", n, title_of(n), "-", where)
striver_missing = sorted(sheets["Striver A2Z (LeetCode subset)"] - core_nums, key=lambda x: int(x))
print("\nStriver LC-subset NOT in core:", len(striver_missing), "of", len(sheets["Striver A2Z (LeetCode subset)"]))
print(" absent from course entirely:", len(sheets["Striver A2Z (LeetCode subset)"] - book_nums))

# write ANALYTICS.md
lines = []
lines.append("# Core Ladder Analytics — coverage of popular DSA sheets\n")
lines.append(f"Core ladder: **{core_entries} guide entries** covering **{len(core_nums)} unique LeetCode problems** (primary-pattern assignment; per-pattern cap 9 with Easy→Medium→Hard ramps). Book total: {len(book_nums)} unique LeetCode problems across 3,025 guides.\n")
lines.append("## Sheet coverage\n")
lines.append("| Sheet | LC-mappable size | In core ladder | % of sheet in core | In book (extended) | Not in course |")
lines.append("|---|---:|---:|---:|---:|---:|")
for name, size, inc, pct, ext, absent in rows:
    lines.append(f"| {name} | {size} | {inc} | {pct}% | {ext} | {absent} |")
lines.append("\n## Core composition (by sheet memberships)\n")
lines.append("| Sheets a core problem belongs to | Count |")
lines.append("|---|---:|")
for k in sorted(comp):
    lines.append(f"| {k} | {comp[k]} |")
lines.append("\n## Core by Part (unique LC problems; sheet hits)\n")
lines.append("| Part | Core | Blind75 | NeetCode150 | Grind75 | Striver |")
lines.append("|---|---:|---:|---:|---:|---:|")
for fam in sorted(fam_core):
    h = fam_sheet_hits[fam]
    lines.append(f"| {fam} | {len(fam_core[fam])} | {h.get('Blind 75',0)} | {h.get('NeetCode 150',0)} | {h.get('Grind 75',0)} | {h.get('Striver A2Z (LeetCode subset)',0)} |")
lines.append("\n## Blind 75 problems NOT in core ladder\n")
for n in blind_missing:
    where = "in book as Extended" if n in book_nums else "**not in course**"
    lines.append(f"- #{n} {title_of(n)} — {where}")
lines.append("\n## Notes on sources\n")
lines.append("- Blind 75: parsed list (71 unique LeetCode problems; canonical sheet has 75 with a few premium duplicates merged).\n- NeetCode 150: numbers parsed from its printable PDF (146 cleanly parsed of 150; remainder lost to line wraps).\n- Grind 75/169: slugs parsed from techinterviewhandbook.org pages.\n- Striver A2Z: LeetCode-mappable subset (274 slugs) parsed from the official A2Z sheet page; the full A2Z sheet also includes GFG/Codeforces problems not counted here.\n- Love Babbar 450: excluded from numeric comparison — public mirrors list GFG-style names without LeetCode IDs, so an exact join isn't reliable; its overlap with above sheets is high by construction.\n- Join by LeetCode problem number via content/leetcode-map.json (3,009/3,025 guides matched).\n")
io.open(R + r"\ANALYTICS.md", "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("\nwrote ANALYTICS.md")
