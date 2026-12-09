import io, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
base = r"C:\Shri\Temp\grokking-study\scripts\engine"
app = io.open(base + r"\app.js", encoding="utf-8").read()
reps = [
    ("Walk me through ▸", "Walk me through →"),
    ("▶ Play", "Play"),
    ("❚❚ Pause tour", "Pause tour"),
    ("❚❚ Pause", "Pause"),
    ('<span class="hnum">◷</span>', '<span class="hnum">»</span>'),
    ('item("/palace", "⌂"', 'item("/palace", "Pal"'),
    ('item("/review", "◷"', 'item("/review", "Rev"'),
]
for a, b in reps:
    n = app.count(a)
    app = app.replace(a, b)
    print(repr(a[:28]), "->", n)
io.open(base + r"\app.js", "w", encoding="utf-8", newline="\n").write(app)

css = io.open(base + r"\style.css", encoding="utf-8").read()
n1 = css.count('content: "⚠"')
css = css.replace('content: "⚠"; position: absolute; left: 13px; color: var(--red);',
                  'content: "!"; position: absolute; left: 13px; color: var(--red); font-weight: 800;')
n2 = css.count('content: "▸"')
css = css.replace('content: "▸";', 'content: "›";')
io.open(base + r"\style.css", "w", encoding="utf-8", newline="\n").write(css)
print("css warn:", n1, "css triangle:", n2)
