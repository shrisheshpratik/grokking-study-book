"""Extract every runnable code snippet from a grokking-study-book checkout.

Usage: python3 -I extract_snippets.py <repo_dir>
Writes srcs.json (atlas templates + worked examples) and msrcs.json
(module templates, module section code, foundations code) next to this file.
"""
import glob, json, os, sys

repo = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))

atlas = []
for f in sorted(glob.glob(os.path.join(repo, "content/atlas/*.json"))):
    for p in json.load(open(f, encoding="utf8"))["patterns"]:
        if p.get("template"):
            atlas.append((p["id"] + "/T", p["template"]["src"]))
        for i, e in enumerate(p.get("examples", [])):
            atlas.append((f"{p['id']}/e{i}", e.get("code") or ""))

mods = []
for f in sorted(glob.glob(os.path.join(repo, "content/modules/*.json"))):
    m = json.load(open(f, encoding="utf8"))
    mods.append((m["id"] + "/T", (m.get("template") or {}).get("src", "")))
    for s in m["sections"]:
        if s.get("code"):
            mods.append((m["id"] + "/S/" + s["h"], s["code"].get("src", "")))
for fd in json.load(open(os.path.join(repo, "content/foundations.json"), encoding="utf8")):
    for s in fd["sections"]:
        c = s.get("code")
        if c and c.get("src"):
            mods.append((fd["id"] + "/" + s["h"], c["src"]))

json.dump(atlas, open(os.path.join(here, "srcs.json"), "w"))
json.dump(mods, open(os.path.join(here, "msrcs.json"), "w"))
print(f"atlas snippets: {len(atlas)}  module/foundation snippets: {len(mods)}")
