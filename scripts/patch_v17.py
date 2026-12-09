import io, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"
src = io.open(P, encoding="utf-8").read()

# 1) PROG: add dismissedUpdate default + merge
src = src.replace(
    "let PROG = { read: {}, solved: {}, readDates: {}, stage: {}, palace: {}, lcManual: [] };",
    "let PROG = { read: {}, solved: {}, readDates: {}, stage: {}, palace: {}, lcManual: [], dismissedUpdate: 0 };")
src = src.replace(
    "palace: _p.palace || {}, lcManual: _p.lcManual || [] }",
    "palace: _p.palace || {}, lcManual: _p.lcManual || [], dismissedUpdate: _p.dismissedUpdate || 0 }")

# 2) splice new checkForUpdate (keep installUpdate as-is)
start = src.index("async function checkForUpdate() {")
end = src.index("/* ---------- boot ---------- */")
new_fn = '''async function checkForUpdate() {
  try {
    if (!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform())) return;
    document.body.classList.add("native-app");
    const pill = document.querySelector(".ver-pill");
    if (pill) pill.textContent = "APP v" + APP_VERSION_NAME;
    try {
      const SB = window.Capacitor.Plugins && window.Capacitor.Plugins.StatusBar;
      if (SB) {
        const light = (window.Capacitor.StatusBarStyle && window.Capacitor.StatusBarStyle.Light) || "LIGHT";
        if (SB.setStyle) await SB.setStyle({ style: light });
        if (SB.setBackgroundColor) await SB.setBackgroundColor({ color: "#0a0c12" });
      }
    } catch (e) {}
    const res = await fetch("https://shrisheshpratik.github.io/grokking-study-book/version.json?t=" + Date.now(), { cache: "no-store" });
    if (!res.ok) return;
    const v = await res.json();
    if (!v || !v.apkUrl) return;
    if (!(v.versionCode > APP_VERSION_CODE)) {
      if (pill) { pill.textContent = "APP v" + APP_VERSION_NAME + " \\u00b7 LATEST"; pill.classList.add("ver-ok"); }
      return;
    }
    if (PROG.dismissedUpdate && PROG.dismissedUpdate >= v.versionCode) return;
    const bar = document.createElement("div");
    bar.className = "app-update";
    bar.innerHTML = `<span><b>Update available:</b> v${v.versionName || ""}${v.notes ? " \\u2014 " + v.notes : ""} <span class="upd-status"></span></span><button type="button" class="upd-btn">Download & install</button><button type="button" class="upd-x" aria-label="Dismiss">\\u00d7</button>`;
    bar.querySelector(".upd-btn").addEventListener("click", () => { bar.remove(); installUpdate(v.apkUrl); });
    bar.querySelector(".upd-x").addEventListener("click", () => { PROG.dismissedUpdate = v.versionCode; saveProg(); bar.remove(); });
    document.body.appendChild(bar);
    try {
      const LN = window.Capacitor.Plugins && window.Capacitor.Plugins.LocalNotifications;
      if (LN) {
        await LN.requestPermissions();
        LN.addListener("localNotificationActionPerformed", e => { const u = e.notification && e.notification.extra && e.notification.extra.url; if (u) installUpdate(u); });
        await LN.schedule({ notifications: [{ id: 42, title: "Grokking DSA update available", body: "Version " + (v.versionName || "") + " is ready. Tap to download and install.", schedule: { at: new Date(Date.now() + 1500) }, extra: { url: v.apkUrl } }] });
      }
    } catch (e) {}
  } catch (e) {}
}

'''
src = src[:start] + new_fn + src[end:]
io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("checkForUpdate replaced OK")
