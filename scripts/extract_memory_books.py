import zipfile, re, os, html
from pypdf import PdfReader

DL = r"C:\Users\user\Downloads"
OUT = r"C:\Shri\Temp\grokking-study\books\extracted"
os.makedirs(OUT, exist_ok=True)

def epub_text(path):
    z = zipfile.ZipFile(path)
    parts = []
    for n in sorted(z.namelist()):
        if n.lower().endswith((".xhtml", ".html", ".htm")):
            raw = z.read(n).decode("utf-8", "ignore")
            raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
            raw = re.sub(r"(?s)<[^>]+>", " ", raw)
            parts.append(html.unescape(raw))
    return re.sub(r"\s+", " ", " ".join(parts))

def pdf_text(path):
    r = PdfReader(path)
    return " ".join((p.extract_text() or "") for p in r.pages)

jobs = [
    ("make-it-stick", os.path.join(DL, "Make It Stick_ The Science of Successful Learning.epub"), epub_text),
    ("ultralearning", os.path.join(DL, "Ultralearning_ Master Hard Skills, Outsmart the Competition, and Accelerate Your Career.epub"), epub_text),
    ("willingham", os.path.join(DL, "why-dont-students-like-school.pdf"), pdf_text),
]
texts = {}
for name, path, fn in jobs:
    t = fn(path)
    texts[name] = t
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write(t)
    print(name, "chars:", len(t))

TERMS = ["retrieval practice", "testing effect", "spaced", "spacing", "interleav", "elaborat", "dual cod", "mental model", "feedback loop", "first principles", "directness", "retrieval", "forgetting curve", "days later", "interval"]
for name, t in texts.items():
    low = t.lower()
    print("\n=====", name)
    for term in TERMS:
        idxs = [m.start() for m in re.finditer(re.escape(term), low)][:2]
        for i in idxs:
            snip = re.sub(r"\s+", " ", t[max(0, i-140):i+220])
            print(f"[{term}] ...{snip}...")
