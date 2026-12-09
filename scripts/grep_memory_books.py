import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
books = {
    "make-it-stick": r"C:\Shri\Temp\grokking-study\books\extracted\make-it-stick.txt",
    "ultralearning": r"C:\Shri\Temp\grokking-study\books\extracted\ultralearning.txt",
    "willingham": r"C:\Shri\Temp\grokking-study\books\extracted\willingham.txt",
}
TERMS = ["mnemonic", "method of loci", "memory palace", "mental image", "vivid", "story", "picture", "association"]
for name, path in books.items():
    try:
        t = io.open(path, encoding="utf-8").read()
    except Exception as e:
        print(name, "SKIP", e); continue
    low = t.lower()
    print("=====", name, "chars:", len(t))
    for term in TERMS:
        idxs = [m.start() for m in re.finditer(re.escape(term), low)][:2]
        for i in idxs:
            snip = re.sub(r"\s+", " ", t[max(0, i-120):i+200])
            print(f"[{term}] ...{snip}...")
