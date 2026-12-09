import io, json, re, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
lc_all = json.load(io.open(R + r"\raw\leetcode_all.json", encoding="utf-8"))
by_slug = {p["slug"]: p for p in lc_all}
by_num = {str(p["id"]): p for p in lc_all}
lc_map = json.load(io.open(R + r"\content\leetcode-map.json", encoding="utf-8"))
book_nums = {str(v["n"]) for v in lc_map.values()}

def read_any(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        try: return raw.decode(enc)
        except Exception: continue
    return raw.decode("utf-8", "replace")

def norm_tokens(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))

def title_match(title):
    """Match a free-text title to a LeetCode problem by token Jaccard (best)."""
    tt = norm_tokens(title)
    best, bs = None, 0.0
    for p in lc_all:
        lt = norm_tokens(p["title"])
        if not lt: continue
        sc = len(tt & lt) / len(tt | lt)
        if sc > bs: bs, best = sc, p
    return best, bs

sheets = {}
sheets["Blind 75"] = {str(by_slug[s]["id"]) for s in json.load(io.open(R + r"\raw\lists\blind75-slugs.json", encoding="utf-8")) if s in by_slug}
sheets["NeetCode 150"] = {str(by_slug[s]["id"]) for s in json.load(io.open(R + r"\raw\lists\neetcode150-official-slugs.json", encoding="utf-8")) if s in by_slug}
def slugs_in_html(path):
    h = io.open(path, encoding="utf-8", errors="replace").read()
    return sorted(set(re.findall(r"leetcode\.com/problems/([a-z0-9-]+)", h)))
sheets["Grind 75"] = {str(by_slug[s]["id"]) for s in slugs_in_html(R + r"\raw\lists\grind75.html") if s in by_slug}
sheets["Striver A2Z"] = {str(by_slug[s]["id"]) for s in slugs_in_html(R + r"\raw\lists\striver-a2z.html") if s in by_slug}
# Grind 169 from mirror titles
g169_titles = json.load(io.open(R + r"\raw\lists\grind169-titles.json", encoding="utf-8"))
g169 = set(sheets["Grind 75"])
for t in g169_titles:
    p, sc = title_match(t)
    if p and sc >= 0.55: g169.add(str(p["id"]))
sheets["Grind 169"] = g169
# Love Babbar from java filenames (fuzzy title match)
lb_text = read_any(R + r"\raw\lists\lovebabbar-tree.txt")
lb_titles = []
for ln in lb_text.splitlines():
    ln = ln.strip()
    if ln.endswith(".java"):
        base = ln.rsplit("/", 1)[-1][:-5]
        words = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", base)
        if words: lb_titles.append(" ".join(words))
lb_nums = set(); lb_unmatched = []
for t in sorted(set(lb_titles)):
    p, sc = title_match(t)
    if p and sc >= 0.55: lb_nums.add(str(p["id"]))
    else: lb_unmatched.append(t)
sheets["Love Babbar 450 (LC-matched)"] = lb_nums
print("Love Babbar matched:", len(lb_nums), "unmatched titles:", len(lb_unmatched))

all_sheet_nums = set()
for s in sheets.values(): all_sheet_nums |= s
missing = sorted(all_sheet_nums - book_nums, key=lambda x: int(x))
print("union sheet LC problems:", len(all_sheet_nums), "| missing from book:", len(missing))
for name, s in sheets.items():
    print(f"  {name}: size={len(s)} missing_from_book={len(s - book_nums)}")

# nearest-neighbor tag suggestion from existing guides
guides = []
for f in sorted(glob.glob(R + r"\content\problems\*.json")):
    num = f[-7:-5]
    for p in json.load(io.open(f, encoding="utf-8")):
        guides.append({"num": num, "title": p["name"], "atlas": p.get("atlas") or [], "tokens": norm_tokens(p["name"])})
def suggest_tags(title):
    tt = norm_tokens(title)
    best, bs = None, 0
    for g in guides:
        if not g["tokens"]: continue
        sc = len(tt & g["tokens"]) / len(tt | g["tokens"])
        if sc > bs: bs, best = sc, g
    return (best["atlas"] if best else []), (best["title"] if best else ""), round(bs, 2)

out = []
for n in missing:
    p = by_num[n]
    tags, nn_title, sim = suggest_tags(p["title"])
    out.append({
        "n": n, "title": p["title"], "slug": p["slug"], "difficulty": ["Easy", "Medium", "Hard"][p["diff"] - 1],
        "paid": bool(p.get("paid")), "url": "https://leetcode.com/problems/" + p["slug"] + "/",
        "sheets": [name for name, s in sheets.items() if n in s],
        "suggestTags": tags, "nnTitle": nn_title, "nnSim": sim,
    })
io.open(R + r"\raw\missing-lc.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print("wrote raw/missing-lc.json:", len(out))
for o in out[:15]:
    print(" #%-6s %-45s %s tags=%s nn=%s(%.2f)" % (o["n"], o["title"], o["difficulty"], ",".join(o["suggestTags"][:3]), o["nnTitle"][:28], o["nnSim"]))
io.open(R + r"\raw\lists\lovebabbar-unmatched.json", "w", encoding="utf-8").write(json.dumps(lb_unmatched, ensure_ascii=False, indent=1))
