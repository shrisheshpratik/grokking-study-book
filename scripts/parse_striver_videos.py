import io, re, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
h = io.open(R + r"\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
items = []
for m in re.finditer(r'\\"([a-z0-9-]+)\\",\\"item\\",\\"practice\\",\\"([^"]+?)\\"', h):
    slug, title = m.group(1), m.group(2)
    window = h[m.start():m.start() + 700]
    lm = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", window)
    ym = re.search(r"https:\\/\\/(?:www\.youtube\.com\/watch\?v=[\w-]+|youtu\.be\/[\w-]+)", window)
    if not ym:
        ym = re.search(r"https://(?:www\.youtube\.com/watch\?v=[\w-]+|youtu\.be/[\w-]+)", window)
    video = ""
    if ym:
        video = ym.group(0).replace("\\/", "/")
    items.append({"slug": slug, "title": title, "lcSlug": lm.group(1) if lm else "", "videoUrl": video})
seen = {}
for it in items: seen[it["slug"]] = it
items = list(seen.values())
with_vid = [i for i in items if i["videoUrl"]]
print("items:", len(items), "| with youtube link:", len(with_vid))
print("sample:", with_vid[:3])
io.open(R + r"\raw\striver-videos.json", "w", encoding="utf-8").write(json.dumps(items, ensure_ascii=False, indent=1))
lc_items = [i for i in items if i["lcSlug"]]
print("items with LC slug:", len(lc_items), "| of those with video:", sum(1 for i in lc_items if i["videoUrl"]))
