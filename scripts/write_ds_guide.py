# -*- coding: utf-8 -*-
# Build the expanded DS Selector guide: validate all Python, replace foundations entry.
import io, json, sys, ast, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ds_guide_part1 import SECTIONS_A
from ds_guide_part2 import SECTIONS_B
R = r"C:\Shri\Temp\grokking-study"
sections = SECTIONS_A + SECTIONS_B
bad = []
for s in sections:
    code = s.get("code")
    if code:
        try:
            ast.parse(code["src"])
        except SyntaxError as e:
            bad.append((s["h"], str(e)))
    # md code fences too
    import re
    for m in re.finditer(r"```python\n(.*?)```", s.get("md", ""), re.S):
        try:
            ast.parse(m.group(1))
        except SyntaxError as e:
            bad.append((s["h"] + " (fence)", str(e)))
print("sections:", len(sections), "| syntax errors:", len(bad))
for b in bad: print("  !", b)
if bad: sys.exit(1)
guide = {
    "id": "ds-selector",
    "title": "Choosing a Data Structure",
    "sub": "Every structure you need for interviews, one section each: what it is in plain words, the mental picture, when to reach for it and when not, what every operation costs, copy-ready Python with worked examples, and the trap that bites people.",
    "sections": sections,
}
io.open(os.path.join(R, "content", "ds-guide.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(guide, ensure_ascii=False, indent=1))
fpath = os.path.join(R, "content", "foundations.json")
founds = json.load(io.open(fpath, encoding="utf-8"))
for i, f in enumerate(founds):
    if f["id"] == "ds-selector":
        founds[i] = guide
        break
else:
    founds.append(guide)
io.open(fpath, "w", encoding="utf-8", newline="\n").write(json.dumps(founds, ensure_ascii=False, indent=1))
words = sum(len(s.get("md", "").split()) for s in sections)
lines = sum(len(s["code"]["src"].splitlines()) for s in sections if s.get("code"))
print(f"replaced ds-selector: {len(sections)} sections, ~{words} words, {lines} lines of validated Python")
