import io, glob, json, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"C:\Shri\Temp\grokking-study"
rev = {}
for b in range(256):
    try:
        ch = bytes([b]).decode("cp1252")
        if ch not in rev: rev[ch] = b
    except Exception:
        pass
rev["˜"] = 0x98

def fix_run(m):
    s = m.group(0)
    try:
        raw = bytes(rev[c] for c in s)
    except Exception:
        return s
    try:
        dec = raw.decode("utf-8")
    except Exception:
        return s
    return dec if dec != s else s

def repair(text):
    for _ in range(2):
        new = re.sub(r"[^\x00-\x7f]+", fix_run, text)
        if new == text: break
        text = new
    return text

targets = [ROOT + r"\scripts\engine\app.js", ROOT + r"\scripts\engine\template.html",
           ROOT + r"\scripts\engine\style.css", ROOT + r"\scripts\build.mjs"]
targets += glob.glob(ROOT + r"\content\**\*.json", recursive=True)
total = 0
for path in targets:
    text = io.open(path, encoding="utf-8").read()
    new = repair(text)
    if new != text:
        io.open(path, "w", encoding="utf-8", newline="\n").write(new)
        n = sum(1 for a, b in zip(text.split("\n"), new.split("\n")) if a != b)
        print(path.split("grokking-study\\")[-1], "lines changed:", n)
        total += n
        if path.endswith(".json"):
            json.load(io.open(path, encoding="utf-8"))
print("total lines changed:", total)
