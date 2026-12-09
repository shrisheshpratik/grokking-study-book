import io, re, sys, json, glob, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
h = io.open(R + r"\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
atlas = []
for f in sorted(glob.glob(R + r"\content\atlas\*.json")):
    atlas += json.load(io.open(f, encoding="utf-8"))["patterns"]
pat = {p["id"]: p for p in atlas}
guides = []
for f in sorted(glob.glob(R + r"\content\problems\*.json")):
    if "chunks" in f: continue
    num = os.path.basename(f)[:2]
    for p in json.load(io.open(f, encoding="utf-8")):
        guides.append({"num": num, "title": p["name"], "atlas": p.get("atlas") or [],
                       "tokens": set(re.findall(r"[a-z0-9]+", p["name"].lower()))})
def suggest(title):
    tt = set(re.findall(r"[a-z0-9]+", title.lower()))
    best, bs = None, 0
    for g in guides:
        if not g["tokens"]: continue
        sc = len(tt & g["tokens"]) / len(tt | g["tokens"])
        if sc > bs: bs, best = sc, g
    tags = []
    for pid in (best["atlas"] if best else [])[:3]:
        p = pat.get(pid)
        if p: tags.append({"id": pid, "name": p["name"], "boils": (p.get("boils") or "")[:200]})
    return tags, (best["num"] if best else "29"), (best["title"] if best else ""), round(bs, 2)

packet = []
for m in re.finditer(r'\\"([a-z0-9-]+)\\",\\"item\\",\\"practice\\",\\"([^"]+?)\\"', h):
    slug, title = m.group(1), m.group(2)
    if not re.fullmatch(r"Pattern \d+", title): continue
    window = h[m.start():m.start() + 700]
    bm = re.search(r"(/blogs/[a-z0-9\-/]+)", window)
    url = ("https://takeuforward.org" + bm.group(1)) if bm else ""
    tags, mod, nn, sim = suggest(title)
    packet.append({"title": title, "url": url, "source": "Striver A2Z",
                   "suggestTags": tags, "suggestModule": mod, "nnTitle": nn, "nnSim": sim, "kind": "nonlc"})
print("pattern items:", len(packet))
io.open(R + r"\raw\extra-packets\ep-15.json", "w", encoding="utf-8").write(json.dumps(packet, ensure_ascii=False, indent=1))
