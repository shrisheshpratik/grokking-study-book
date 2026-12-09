import io, re, sys, json, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
h = io.open(R + r"\raw\lists\striver-a2z.html", encoding="utf-8", errors="replace").read()
anchors = re.findall(r'<a[^>]+href="(https?://[^"]*(?:geeksforgeeks|codeforces)[^"]*)"[^>]*>(.*?)</a>', h, re.S)
def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s
seen = {}
for url, text in anchors:
    t = clean(text)
    if len(t) < 4 or len(t) > 90: continue
    key = re.sub(r"[^a-z0-9]", "", t.lower())
    if key and key not in seen:
        seen[key] = {"title": t, "url": url, "source": "Striver A2Z"}
print("striver non-LC anchors:", len(seen))
# Love Babbar unmatched titles (no URL)
lb = json.load(io.open(R + r"\raw\lists\lovebabbar-unmatched.json", encoding="utf-8"))
for t in lb:
    key = re.sub(r"[^a-z0-9]", "", t.lower())
    if key and key not in seen:
        seen[key] = {"title": t, "url": "", "source": "Love Babbar 450"}
print("merged unique non-LC titles:", len(seen))
out = list(seen.values())
io.open(R + r"\raw\nonlc-titles.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
for o in out[:12]: print(" -", o["title"], "|", (o["url"][:60] if o["url"] else "no-url"))
