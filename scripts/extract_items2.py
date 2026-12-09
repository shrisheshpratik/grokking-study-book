import io, re, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
h = io.open(R + r"\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
lc_all = json.load(io.open(R + r"\raw\leetcode_all.json", encoding="utf-8"))
by_slug = {p["slug"]: p for p in lc_all}
items = []
for m in re.finditer(r'\\"([a-z0-9-]+)\\",\\"item\\",\\"practice\\",\\"([^"]+?)\\"', h):
    slug, title = m.group(1), m.group(2)
    window = h[m.start():m.start() + 700]
    lm = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", window)
    bm = re.search(r"(/blogs/[a-z0-9\-/]+)", window)
    items.append({"slug": slug, "title": title, "lcSlug": lm.group(1) if lm else "", "blog": ("https://takeuforward.org" + bm.group(1)) if bm else ""})
print("items:", len(items))
lc_items = [i for i in items if i["lcSlug"] in by_slug]
nonlc = []
seen = set()
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())
for it in items:
    t = it["title"]
    if re.fullmatch(r"Pattern \d+", t): continue
    if t.strip().lower() == "faqs": continue
    if it["lcSlug"]: continue
    k = norm(t)
    if k in seen: continue
    seen.add(k)
    nonlc.append({"title": t, "url": it["blog"], "source": "Striver A2Z"})
print("LC items (by embedded URL):", len(lc_items), "| non-LC kept:", len(nonlc))
# Love Babbar extras (filename titles not already present)
lb = json.load(io.open(R + r"\raw\lists\lovebabbar-unmatched.json", encoding="utf-8"))
added = 0
for t in lb:
    k = norm(t)
    if k not in seen:
        seen.add(k)
        nonlc.append({"title": t, "url": "", "source": "Love Babbar 450"})
        added += 1
print("after LB merge:", len(nonlc), "| LB-added:", added)
io.open(R + r"\raw\nonlc-final.json", "w", encoding="utf-8").write(json.dumps(nonlc, ensure_ascii=False, indent=1))
print("sample:", [o["title"] for o in nonlc[:12]])
