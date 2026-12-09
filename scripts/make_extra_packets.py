import io, json, re, sys, glob, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
def load(p): return json.load(io.open(p, encoding="utf-8"))
atlas = []
for f in sorted(glob.glob(R + r"\content\atlas\*.json")):
    atlas += load(f)["patterns"]
pat = {p["id"]: p for p in atlas}
guides = []
for f in sorted(glob.glob(R + r"\content\problems\*.json")):
    if "chunks" in f: continue
    num = os.path.basename(f)[:2]
    for p in load(f):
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

os.makedirs(R + r"\raw\extra-packets", exist_ok=True)
# LC missing batch (first packet)
missing = load(R + r"\raw\missing-lc.json")
lc_packet = []
for o in missing:
    tags, mod, nn, sim = suggest(o["title"])
    lc_packet.append({**o, "suggestTags": tags, "suggestModule": mod, "nnTitle": nn, "nnSim": sim, "kind": "lc"})
io.open(R + r"\raw\extra-packets\ep-00.json", "w", encoding="utf-8").write(json.dumps(lc_packet, ensure_ascii=False, indent=1))
print("ep-00 LC missing:", len(lc_packet))
# Non-LC batches of 35
nonlc = load(R + r"\raw\nonlc-final.json")
packets = []
for o in nonlc:
    tags, mod, nn, sim = suggest(o["title"])
    packets.append({"title": o["title"], "url": o["url"], "source": o["source"],
                    "suggestTags": tags, "suggestModule": mod, "nnTitle": nn, "nnSim": sim, "kind": "nonlc"})
n = 0
for i in range(0, len(packets), 35):
    chunk = packets[i:i+35]
    fn = f"ep-{i//35+1:02d}.json"
    io.open(R + r"\raw\extra-packets\\" + fn, "w", encoding="utf-8").write(json.dumps(chunk, ensure_ascii=False, indent=1))
    n += 1
print("nonLC packets:", n, "total nonLC:", len(packets))
