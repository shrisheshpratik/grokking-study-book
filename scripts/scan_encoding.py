import glob, io
ROOT = r"C:\Shri\Temp\grokking-study"
targets = glob.glob(ROOT + r"\content\**\*.json", recursive=True) + [
    ROOT + r"\scripts\engine\app.js",
    ROOT + r"\scripts\engine\template.html",
    ROOT + r"\scripts\engine\style.css",
    ROOT + r"\site\index.html",
]
for path in targets:
    raw = open(path, "rb").read()
    bad = 0; repl = 0; samples = []
    try:
        text = raw.decode("utf-8")
        repl = text.count("�")
    except UnicodeDecodeError as e:
        bad = len(raw.decode("utf-8", "surrogateescape"))  # placeholder
        # count invalid bytes via surrogateescape
        t2 = raw.decode("utf-8", "surrogateescape")
        bad = sum(1 for c in t2 if 0xDC80 <= ord(c) <= 0xDCFF)
        repl = t2.count("�")
        i = next((k for k, c in enumerate(t2) if 0xDC80 <= ord(c) <= 0xDCFF), 0)
        samples.append(repr(t2[max(0, i-50):i+60]))
    if bad or repl:
        print(path.split("grokking-study\\")[-1], "| invalid-bytes:", bad, "| U+FFFD:", repl)
        for s in samples: print("   ", s)
print("scan done")
