# Merge palace-upgrade patches into the atlas families.
# Usage: python scripts/merge_palace_upgrade.py [--dry]
import io, json, sys, glob, os, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
DRY = "--dry" in sys.argv
up_dir = os.path.join(R, "content", "palace-upgrade")
patches = {}
for f in sorted(glob.glob(os.path.join(up_dir, "*.json"))):
    d = json.load(io.open(f, encoding="utf-8"))
    for k, v in d.items():
        if k in patches: print("DUP patch id:", k)
        patches[k] = v
print("patch ids:", len(patches))
total = merged = 0
issues = []
for f in sorted(glob.glob(os.path.join(R, "content", "atlas", "*.json"))):
    fam = json.load(io.open(f, encoding="utf-8"))
    changed = False
    for p in fam["patterns"]:
        total += 1
        u = patches.get(p["id"])
        if not u:
            issues.append(p["id"] + ": NO PATCH"); continue
        for fld in ("cue", "palace", "mnemonic"):
            v = (u.get(fld) or "").strip()
            if not v:
                issues.append(p["id"] + ": empty " + fld); continue
            p[fld] = v; changed = True
        merged += 1
        wc = len(re.findall(r"\S+", u["cue"].replace("→", " ")))
        if wc > 13: issues.append(f"{p['id']}: cue {wc} words")
        if len(u["palace"]) < 300: issues.append(f"{p['id']}: palace {len(u['palace'])} chars (<300)")
        if len(u["palace"]) > 700: issues.append(f"{p['id']}: palace {len(u['palace'])} chars (>700)")
        if not re.search(r"[→\->]", u["cue"]): issues.append(f"{p['id']}: cue has no arrow")
    if changed and not DRY:
        io.open(f, "w", encoding="utf-8").write(json.dumps(fam, ensure_ascii=False, indent=1))
print(f"patterns: {total} | merged: {merged} | issues: {len(issues)}")
for i in issues: print("  !", i)
