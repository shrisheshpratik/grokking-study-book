import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for name in ["grind75", "striver-a2z"]:
    h = io.open(rf"C:\Shri\Temp\grokking-study\raw\lists\{name}.html", encoding="utf-8").read()
    slugs = sorted(set(re.findall(r"leetcode\.com/problems/([a-z0-9-]+)", h)))
    nums = sorted(set(re.findall(r"leetcode\.com/problems/\d+/?", h)))
    print(name, "| html chars:", len(h), "| leetcode slugs:", len(slugs), "| slugs with numbers:", len(nums))
    print("  sample slugs:", slugs[:8])
    # numbered list pattern like "1. Two Sum" in text?
    text = re.sub(r"<[^>]+>", " ", h)
    hits = re.findall(r"(?m)^\s*(\d{1,4})[.)]\s+([A-Z][A-Za-z0-9 ,\-']{3,60})", text)
    print("  numbered-title hits:", len(hits), hits[:5])
