# -*- coding: utf-8 -*-
# Merge theory-verification patches into atlas/modules/foundations, with depth guards.
# Usage: python scripts/merge_theory_patches.py [--dry]
import io, json, sys, glob, os, re, ast
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"C:\Shri\Temp\grokking-study"
DRY = "--dry" in sys.argv
P = os.path.join(R, "content", "theory-patches")
A = os.path.join(R, "content", "theory-audit")

def load(p): return json.load(io.open(p, encoding="utf-8"))
def save(p, d):
    if not DRY: io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1))

def depth_ok(old, new):
    """Reject rewrites that drop rigor markers or shrink depth drastically."""
    if not old: return True, ""
    for marker in ("**Invariant:**", "Invariant:", "**Classroom notes:**"):
        if marker in old and marker not in new:
            return False, f"dropped {marker}"
    if "O(" in old and "O(" not in new:
        return False, "dropped complexity notation"
    if len(new) < 0.72 * len(old):
        return False, f"depth shrink {len(old)}->{len(new)}"
    return True, ""

stats = {"boils": 0, "md": 0, "md_rejected": 0, "complexity": 0, "template": 0, "story": 0, "sections": 0, "sec_rejected": 0}
warns = []
def apply_md(item, key, new, label):
    old = item.get(key) or ""
    ok, why = depth_ok(old, new)
    if not ok:
        stats["md_rejected" if key == "md" else "sec_rejected"] += 1
        warns.append(f"{label}: md rejected ({why})")
        return
    item[key] = new
    stats["md" if key == "md" else "sections"] += 1

# ---- families ----
for L in "ABCDEFGHIJ":
    pf = os.path.join(P, L + ".json")
    if not os.path.exists(pf): warns.append(f"missing patch {L}"); continue
    patch = load(pf)
    fam = load(os.path.join(R, "content", "atlas", L + ".json"))
    for p in fam["patterns"]:
        u = patch.get(p["id"])
        if not u: warns.append(f"{p['id']}: no patch"); continue
        b = (u.get("boils") or "").strip()
        wc = len(b.split())
        if not b or wc < 90 or wc > 240: warns.append(f"{p['id']}: boils {wc} words")
        else: p["boils"] = b; stats["boils"] += 1
        if u.get("md"): apply_md(p, "md", u["md"], p["id"])
        if u.get("complexity"): p["complexity"] = u["complexity"]; stats["complexity"] += 1
        if u.get("story"): p["story"] = u["story"]; stats["story"] += 1
        if u.get("template"):
            try:
                ast.parse(u["template"]["src"]); p["template"] = u["template"]; stats["template"] += 1
            except SyntaxError as e: warns.append(f"{p['id']}: template fix invalid: {e}")
    save(os.path.join(R, "content", "atlas", L + ".json"), fam)

# ---- modules + foundations ----
def apply_unit_patches(pf, target_dir, is_found=False):
    if not os.path.exists(pf): return
    patch = load(pf)
    for uid, u in patch.items():
        tf = os.path.join(target_dir, uid + ".json") if not is_found else None
        if is_found:
            founds = load(os.path.join(R, "content", "foundations.json"))
            item = next((f for f in founds if f["id"] == uid), None)
            if item is None: warns.append(f"foundation {uid} not found"); continue
        else:
            if not os.path.exists(tf): warns.append(f"module {uid} not found"); continue
            item = load(tf)
        for h, newmd in (u.get("section_md") or {}).items():
            sec = next((s for s in item.get("sections", []) if s.get("h") == h), None)
            if sec is None: warns.append(f"{uid}: section not found: {h}"); continue
            apply_md(sec, "md", newmd, f"{uid}/{h}")
        if u.get("complexity"): item["complexity"] = u["complexity"]; stats["complexity"] += 1
        if u.get("pitfalls"): item["pitfalls"] = u["pitfalls"]
        if u.get("template"):
            try:
                ast.parse(u["template"]["src"]); item["template"] = u["template"]; stats["template"] += 1
            except SyntaxError as e: warns.append(f"{uid}: template fix invalid: {e}")
        if is_found: save(os.path.join(R, "content", "foundations.json"), founds)
        else: save(tf, item)

for pf in sorted(glob.glob(os.path.join(P, "mod-*.json"))):
    # resolve module id -> numbered file
    id2file = {}
    for mf in glob.glob(os.path.join(R, "content", "modules", "*.json")):
        mid = load(mf).get("id")
        if mid: id2file[mid] = mf
    patch = load(pf)
    for uid, u in patch.items():
        tf = id2file.get(uid)
        if not tf: warns.append(f"module {uid} not found"); continue
        item = load(tf)
        for h, newmd in (u.get("section_md") or {}).items():
            sec = next((s for s in item.get("sections", []) if s.get("h") == h), None)
            if sec is None: warns.append(f"{uid}: section not found: {h}"); continue
            apply_md(sec, "md", newmd, f"{uid}/{h}")
        if u.get("complexity"): item["complexity"] = u["complexity"]; stats["complexity"] += 1
        if u.get("pitfalls"): item["pitfalls"] = u["pitfalls"]
        if u.get("template"):
            try:
                ast.parse(u["template"]["src"]); item["template"] = u["template"]; stats["template"] += 1
            except SyntaxError as e: warns.append(f"{uid}: template fix invalid: {e}")
        save(tf, item)
apply_unit_patches(os.path.join(P, "found.json"), None, is_found=True)

# ---- aggregate audits ----
issues = []
for af in sorted(glob.glob(os.path.join(A, "*.json"))):
    if os.path.basename(af) == "ALL.json": continue
    d = load(af)
    for i in d.get("issues", []): i["unit"] = os.path.basename(af)[:-5]
    issues += d.get("issues", [])
save(os.path.join(A, "ALL.json"), {"issues": issues, "count": len(issues)})
print("stats:", json.dumps(stats))
print("audit issues:", len(issues))
for i in issues: print("  ISSUE", i.get("unit"), i.get("id"), i.get("field"), "|", i.get("problem"), "| fix:", i.get("fix"))
print("warnings:", len(warns))
for w in warns: print("  !", w)
