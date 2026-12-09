import io, glob, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"C:\Shri\Temp\grokking-study"

# reverse map: unicode char -> original byte (cp1252 decode table)
rev = {}
for b in range(256):
    try:
        ch = bytes([b]).decode("cp1252")
        if ch not in rev:
            rev[ch] = b
    except Exception:
        pass
rev["˜"] = 0x98  # U+02DC soft hyphen: .NET ANSI maps byte 0x98 here
rev["\u02dc"] = 0x98

SUS = ("â€", "â†", "â–", "â—", "âŒ", "Ã¢", "Ã©", "Ã¨", "â€™", "â€œ", "â€¦", "Â©", "Â·")

def repair_line(s):
    if not any(p in s for p in SUS) and "Ã" not in s:
        return s, False
    cur = s
    for _ in range(3):
        bs = bytearray()
        ok = True
        for c in cur:
            o = ord(c)
            if c in rev: bs.append(rev[c])
            elif o < 256: bs.append(o)
            else: ok = False; break
        if not ok:
            return s, False
        raw = bytes(bs)
        try:
            dec = raw.decode("utf-8")
        except Exception:
            return s, False
        if dec == cur:
            break
        cur = dec
    return cur, cur != s

targets = [ROOT + r"\scripts\engine\app.js", ROOT + r"\scripts\engine\template.html",
           ROOT + r"\scripts\engine\style.css", ROOT + r"\scripts\build.mjs"]
targets += glob.glob(ROOT + r"\content\**\*.json", recursive=True)
total = 0
for path in targets:
    text = io.open(path, encoding="utf-8").read()
    lines = text.split("\n")
    changed = 0
    for i, ln in enumerate(lines):
        fixed, did = repair_line(ln)
        if did:
            lines[i] = fixed; changed += 1
    if changed:
        io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print(path.split("grokking-study\\")[-1], "lines repaired:", changed)
        total += changed
        if path.endswith(".json"):
            json.load(io.open(path, encoding="utf-8"))
            print("  json still valid")
print("total repaired:", total)
