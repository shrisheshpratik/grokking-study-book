import io, collections, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = io.open(r"C:\Shri\Temp\grokking-study\site\index.html", encoding="utf-8").read()
c = collections.Counter(ch for ch in t if ord(ch) > 127)
for ch, n in c.most_common(40):
    print(hex(ord(ch)), repr(ch), n)
