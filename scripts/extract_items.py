import io, re, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
h = io.open(R + r"\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
lc_all = json.load(io.open(R + r"\raw\leetcode_all.json", encoding="utf-8"))
by_slug = {p["slug"]: p for p in lc_all}
items = re.findall(r'\\"([a-z0-9-]+)\\",\\"item\\",\\"practice\\",\\"([^"]+?)\\"', h)
print("items parsed:", len(items))
seen = {}
for slug, title in items:
    seen[slug] = title
print("unique items:", len(seen))
lc_items = {s: t for s, t in seen.items() if s in by_slug}
nonlc = {s: t for s, t in seen.items() if s not in by_slug}
print("LC items:", len(lc_items), "| non-LC items:", len(nonlc))
print("sample non-LC:", list(nonlc.items())[:10])
# blog path per item: find /blogs/.../<slug> occurrences
blog = {}
for m in re.finditer(r"(/blogs/[a-z0-9\-/]+/([a-z0-9-]+))", h):
    blog[m.group(2)] = "https://takeuforward.org" + m.group(1)
out = []
for slug, title in nonlc.items():
    out.append({"title": title, "url": blog.get(slug, ""), "source": "Striver A2Z"})
# merge Love Babbar unmatched titles (dedupe by normalized)
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())
have = {norm(o["title"]) for o in out}
lb = json.load(io.open(R + r"\raw\lists\lovebabbar-unmatched.json", encoding="utf-8"))
added = 0
for t in lb:
    if norm(t) not in have:
        out.append({"title": t, "url": "", "source": "Love Babbar 450"}); added += 1; have.add(norm(t))
print("non-LC total (Striver + LoveBabbar deduped):", len(out), "| added from LB:", added)
io.open(R + r"\raw\nonlc-all.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
