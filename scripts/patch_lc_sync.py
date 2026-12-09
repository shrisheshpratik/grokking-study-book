import io, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"
src = io.open(P, encoding="utf-8").read()
def rep(old, new, label):
    global src
    n = src.count(old)
    print(label, "found:", n)
    assert n == 1, label
    src = src.replace(old, new)

rep("let PROG = { read: {}, solved: {}, readDates: {}, stage: {}, palace: {}, lcManual: [], dismissedUpdate: 0 };",
    "let PROG = { read: {}, solved: {}, readDates: {}, stage: {}, palace: {}, lcManual: [], dismissedUpdate: 0, lcRemote: { numbers: [], slugs: [], ts: null } };",
    "prog-init")
rep("lcManual: _p.lcManual || [], dismissedUpdate: _p.dismissedUpdate || 0 }",
    "lcManual: _p.lcManual || [], dismissedUpdate: _p.dismissedUpdate || 0, lcRemote: _p.lcRemote || { numbers: [], slugs: [], ts: null } }",
    "prog-merge")
rep("const LC_SOLVED = new Set([...(((DATA.leetcodeSolved || {}).numbers) || []).map(String), ...(((DATA.leetcodeSolved || {}).slugs) || [])]);",
    "const LC_SOLVED = new Set([...(((DATA.leetcodeSolved || {}).numbers) || []).map(String), ...(((DATA.leetcodeSolved || {}).slugs) || []), ...(((PROG.lcRemote || {}).numbers) || []).map(String), ...(((PROG.lcRemote || {}).slugs) || [])]);",
    "lcset")
rep("const lcMatched = PROBLEMS.filter(p => lcSolved(p) || manualSolved(p)).length;",
    "const lcMatched = PROBLEMS.filter(p => lcSolved(p) || manualSolved(p)).length;\n  const lcTs = [lcData.ts, PROG.lcRemote && PROG.lcRemote.ts].filter(Boolean).sort().pop() || null;",
    "lcts")
rep('`Auto-synced ${new Date(lcData.ts).toLocaleString()} · ${lcData.count || 0} accepted on LeetCode. Problems you solve there turn green here automatically.`',
    '`Synced ${new Date(lcTs).toLocaleString()} · ${lcData.count || 0} accepted on LeetCode. Solve more there, run the PC sync + publish, then tap Sync now here.`',
    "sync-text")
rep('<button class="solved-toggle" id="lc-import-btn">Import solved list</button>',
    '<button class="solved-toggle on" id="lc-sync-btn">Sync now</button><button class="solved-toggle" id="lc-import-btn">Import solved list</button>',
    "sync-btn")
rep("\n  bindQuiz();\n  bindPalace();",
    """
  const sb = $("#lc-sync-btn");
  if (sb) sb.addEventListener("click", async () => {
    sb.textContent = "Syncing\\u2026"; sb.disabled = true;
    try {
      const res = await fetch("https://shrisheshpratik.github.io/grokking-study-book/leetcode-solved.json?t=" + Date.now(), { cache: "no-store" });
      if (!res.ok) throw new Error("http " + res.status);
      const v = await res.json();
      PROG.lcRemote = { numbers: v.numbers || [], slugs: v.slugs || [], ts: v.ts || null };
      saveProg();
    } catch (e) {}
    render();
  });
  bindQuiz();
  bindPalace();""",
    "sync-handler")
io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("patched OK")
