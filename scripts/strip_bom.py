import io
for p in [r"C:\Shri\Temp\grokking-study\mobile\android\app\build.gradle",
          r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"]:
    b = open(p, "rb").read()
    if b.startswith(b"\xef\xbb\xbf"):
        open(p, "wb").write(b[3:])
        print("stripped BOM:", p)
    else:
        print("no BOM:", p)
