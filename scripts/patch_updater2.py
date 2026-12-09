import io
P = r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"
src = io.open(P, encoding="utf-8").read()

old_install = '''async function installUpdate(url) {
  try {
    const p = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.ApkInstaller;
    if (p && p.downloadAndInstall) { await p.downloadAndInstall({ url }); return; }
  } catch (e) {}
  window.open(url, "_blank");
}'''
new_install = '''async function installUpdate(url) {
  const bar = document.querySelector(".app-update");
  const setStatus = t => { const s = bar && bar.querySelector(".upd-status"); if (s) s.textContent = t; };
  setStatus("Downloading update\\u2026");
  try {
    const p = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.ApkInstaller;
    if (p && p.downloadAndInstall) {
      await p.downloadAndInstall({ url });
      setStatus("Downloaded \\u2014 confirm Install in the system prompt.");
      return;
    }
  } catch (e) {
    const msg = String((e && e.message) || e);
    if (msg.includes("permission")) {
      setStatus("One-time permission needed: allow \\u201cInstall unknown apps\\u201d for this app in Settings (just opened), then tap Download & install again.");
      return;
    }
    setStatus("Install could not start (" + msg + "). Opening direct download\\u2026");
    window.open(url, "_blank");
    return;
  }
  window.open(url, "_blank");
}'''
assert old_install in src, "installUpdate block not found"
src = src.replace(old_install, new_install)

old_bar = '`<span><b>Update available:</b> v${v.versionName || ""}${v.notes ? " — " + v.notes : ""}</span><button type="button" class="upd-btn">Download & install</button>'
new_bar = '`<span><b>Update available:</b> v${v.versionName || ""}${v.notes ? " — " + v.notes : ""} <span class="upd-status"></span></span><button type="button" class="upd-btn">Download & install</button>'
assert old_bar in src, "banner block not found"
src = src.replace(old_bar, new_bar)
io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("updater patched OK")
