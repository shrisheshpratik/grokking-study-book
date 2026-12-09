import io
P = r"C:\Shri\Temp\grokking-study\ANALYTICS.md"
lines = io.open(P, encoding="utf-8").read().split("\n")
lines = [l for l in lines if not l.startswith("| Grind 169 |")]
txt = "\n".join(lines)
txt = txt.replace("- Grind 75/169: slugs parsed from techinterviewhandbook.org pages.",
                  "- Grind 75: slugs parsed from techinterviewhandbook.org (75/75). Grind 169 omitted: its page renders client-side and exposes no problem list in static HTML.")
io.open(P, "w", encoding="utf-8", newline="\n").write(txt)
print("grind169 row removed")
