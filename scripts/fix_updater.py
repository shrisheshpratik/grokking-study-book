import re
P = r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"
lines = open(P, encoding="utf-8").read().split("\n")
# repair mojibake lines (double-encoded utf8 read as cp1252)
fixed = 0
for i, ln in enumerate(lines):
    if "Ã" in ln:
        try:
            dec = ln.encode("cp1252").decode("utf-8")
            lines[i] = dec; fixed += 1
        except Exception:
            pass
print("mojibake lines fixed:", fixed)
# splice new updater functions between markers
start = next(i for i, l in enumerate(lines) if l.startswith("async function checkForUpdate"))
end = next(i for i, l in enumerate(lines) if l.startswith("/* ---------- boot"))
new_fn = '''async function installUpdate(url) {
  try {
    const p = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.ApkInstaller;
    if (p && p.downloadAndInstall) { await p.downloadAndInstall({ url }); return; }
  } catch (e) {}
  window.open(url, "_blank");
}
async function checkForUpdate() {
  try {
    if (!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform())) return;
    document.body.classList.add("native-app");
    const res = await fetch("https://shrisheshpratik.github.io/grokking-study-book/version.json", { cache: "no-store" });
    if (!res.ok) return;
    const v = await res.json();
    if (!v || !(v.versionCode > APP_VERSION_CODE) || !v.apkUrl) return;
    const bar = document.createElement("div");
    bar.className = "app-update";
    bar.innerHTML = `<span><b>Update available:</b> v${v.versionName || ""}${v.notes ? " — " + v.notes : ""}</span><button type="button" class="upd-btn">Download & install</button><button type="button" class="upd-x" aria-label="Dismiss">\\u00d7</button>`;
    bar.querySelector(".upd-btn").addEventListener("click", () => installUpdate(v.apkUrl));
    bar.querySelector(".upd-x").addEventListener("click", () => bar.remove());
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
'''.split("\n")
lines = lines[:start] + new_fn + lines[end:]
open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("updater spliced OK")
