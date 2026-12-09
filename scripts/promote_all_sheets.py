import io, json, re, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
def load(p): return json.load(io.open(p, encoding="utf-8"))
lc_all = load(R + r"\raw\leetcode_all.json")
by_slug = {p["slug"]: p for p in lc_all}
by_num = {str(p["id"]): p for p in lc_all}
lc_map = load(R + r"\content\leetcode-map.json")
ladder = load(R + r"\content\ladder-map.json")

def slugs_html(path):
    h = io.open(path, encoding="utf-8", errors="replace").read()
    return sorted(set(re.findall(r"leetcode\.com/problems/([a-z0-9-]+)", h)))
def norm_tokens(s): return set(re.findall(r"[a-z0-9]+", s.lower()))
def title_match(title):
    tt = norm_tokens(title); best, bs = None, 0.0
    for p in lc_all:
        lt = norm_tokens(p["title"])
        sc = len(tt & lt) / len(tt | lt) if tt | lt else 0
        if sc > bs: bs, best = sc, p
    return best, bs

sheets = {}
sheets["Blind 75"] = {str(by_slug[s]["id"]) for s in load(R + r"\raw\lists\blind75-slugs.json") if s in by_slug}
sheets["NeetCode 150"] = {str(by_slug[s]["id"]) for s in load(R + r"\raw\lists\neetcode150-official-slugs.json") if s in by_slug}
sheets["Grind 75"] = {str(by_slug[s]["id"]) for s in slugs_html(R + r"\raw\lists\grind75.html") if s in by_slug}
sheets["Striver A2Z"] = {str(by_slug[s]["id"]) for s in slugs_html(R + r"\raw\lists\striver-a2z.html") if s in by_slug}
g169 = set(sheets["Grind 75"])
for t in load(R + r"\raw\lists\grind169-titles.json"):
    p, sc = title_match(t)
    if p and sc >= 0.55: g169.add(str(p["id"]))
sheets["Grind 169"] = g169
# Love Babbar LC-matched
lb_raw = open(R + r"\raw\lists\lovebabbar-tree.txt", "rb").read()
lb_text = lb_raw.decode("utf-8", "ignore") if b"\x00" not in lb_raw[:200] else lb_raw.decode("utf-16", "ignore")
lb_nums = set()
for ln in lb_text.splitlines():
    ln = ln.strip()
    if ln.endswith(".java"):
        base = ln.rsplit("/", 1)[-1][:-5]
        words = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", base)
        if words:
            p, sc = title_match(" ".join(words))
            if p and sc >= 0.55: lb_nums.add(str(p["id"]))
sheets["Love Babbar 450 (LC-matched)"] = lb_nums

sheet_union = set()
for s in sheets.values(): sheet_union |= s
print("sheet union LC problems:", len(sheet_union))
for k, v in sheets.items(): print(" ", k, len(v))

promoted = 0
# 1) original guides: promote if LC number in any sheet
for key, ent in list(ladder.items()):
    lc = lc_map.get(key)
    if not lc: continue
    if str(lc["n"]) in sheet_union and ent.get("tier") != "core":
        ent["tier"] = "core"
        if not ent.get("pattern"):
            ent["pattern"] = lc.get("slug", "")  # placeholder overwritten below if needed
        promoted += 1
# fix pattern for newly promoted without one: use guide atlas[0]
guides_by_key = {}
for f in glob.glob(R + r"\content\problems\*.json"):
    if "chunks" in f: continue
    num = f[-7:-5]
    for g in load(f):
        guides_by_key[num + "|" + g["name"]] = g
for key, ent in ladder.items():
    if ent.get("tier") == "core" and ent.get("pattern") not in [p for s in sheets.values() for p in []] and (not ent.get("pattern") or ent["pattern"] in by_slug):
        g = guides_by_key.get(key)
        tags = (g or {}).get("atlas") or []
        if tags: ent["pattern"] = tags[0]

# 2) extras: ALL sheet extras become core under atlas[0]
extras = load(R + r"\content\problems-extra.json")
added = 0
for ex in extras:
    key = f"{int(ex['moduleNum']):02d}|{ex['name']}"
    pat = (ex.get("atlas") or [None])[0]
    if pat:
        ladder[key] = {"tier": "core", "pattern": pat, "reason": "Sheet problem (Striver/Love Babbar/Blind/NeetCode/Grind inclusion)"}
        added += 1
io.open(R + r"\content\ladder-map.json", "w", encoding="utf-8").write(json.dumps(ladder, ensure_ascii=False, indent=1))
core_entries = sum(1 for v in ladder.values() if v.get("tier") == "core")
core_lc = {str(lc_map[k]["n"]) for k, v in ladder.items() if v.get("tier") == "core" and k in lc_map}
print("promoted originals:", promoted, "| extras core:", added, "| core entries now:", core_entries, "| unique core LC:", len(core_lc))
for name, s in sheets.items():
    print(f"  {name}: core coverage {len(s & core_lc)}/{len(s)}")
