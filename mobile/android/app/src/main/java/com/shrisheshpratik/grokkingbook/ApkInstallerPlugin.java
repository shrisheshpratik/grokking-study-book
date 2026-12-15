package com.shrisheshpratik.grokkingbook;

import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;

/**
 * Downloads an APK update via DownloadManager into the app-specific external
 * files dir, then opens the system installer prompt. Android requires the
 * per-app "install unknown apps" permission — checked up front; if missing,
 * Settings is opened and the call rejects with "permission-required".
 *
 * IMPORTANT: DownloadManager never overwrites a destination file. When the
 * requested name already exists it silently downloads to a suffixed name
 * (grokking-update-1.apk, -2.apk, ...). The original code used a single fixed
 * destination name and then built the installer URI from that same hard-coded
 * name, so every update after the very first one downloaded the new APK under
 * a new name but handed the FIRST (stale) APK to the installer — the update
 * appeared to install while the app version never changed.
 *
 * The fix: use a unique destination name per release, delete stale update
 * APKs first, and read the ACTUAL written path back from DownloadManager
 * (COLUMN_LOCAL_URI) before launching the installer.
 */
@CapacitorPlugin(name = "ApkInstaller")
public class ApkInstallerPlugin extends Plugin {

    private static final long POLL_MS = 1000;
    private static final long MAX_WAIT_MS = 15 * 60 * 1000;   // 15 minutes
    private static final int MAX_EMPTY_POLLS = 20;            // cursor empty ~20s in a row => give up

    private static String safeName(String raw) {
        String s = raw == null ? "" : raw.replaceAll("[^A-Za-z0-9._-]", "_");
        if (s.isEmpty()) s = "update";
        return s;
    }

    /** Delete update APKs left over from previous runs so nothing stale can ever be installed. */
    private void cleanOldUpdates(File dir, String keepName) {
        File[] files = dir.listFiles();
        if (files == null) return;
        for (File f : files) {
            String n = f.getName();
            if (n.startsWith("grokking-update") && n.endsWith(".apk") && !n.equals(keepName)) {
                //noinspection ResultOfMethodCallIgnored
                f.delete();
            }
        }
    }

    @PluginMethod
    public void downloadAndInstall(PluginCall call) {
        String url = call.getString("url");
        if (url == null || url.isEmpty()) {
            call.reject("url required");
            return;
        }
        // Permission gate (Android 8+): without it the installer silently does nothing.
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                && !getContext().getPackageManager().canRequestPackageInstalls()) {
            try {
                Intent settings = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + getContext().getPackageName()));
                settings.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                getContext().startActivity(settings);
            } catch (Exception e) {
                try {
                    Intent fallback = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES);
                    fallback.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    getContext().startActivity(fallback);
                } catch (Exception ignored) {}
            }
            call.reject("permission-required");
            return;
        }
        try {
            File dir = getContext().getExternalFilesDir(null);
            if (dir == null) {
                call.reject("no-external-files-dir");
                return;
            }
            if (!dir.exists()) {
                //noinspection ResultOfMethodCallIgnored
                dir.mkdirs();
            }

            // Unique destination name per release (the JS side passes e.g. grokking-update-25.apk).
            String fileName = call.getString("fileName");
            if (fileName == null || fileName.isEmpty()) fileName = "grokking-update.apk";
            fileName = safeName(fileName);
            if (!fileName.endsWith(".apk")) fileName += ".apk";

            cleanOldUpdates(dir, fileName);
            final File target = new File(dir, fileName);
            if (target.exists()) {
                //noinspection ResultOfMethodCallIgnored
                target.delete();
            }

            DownloadManager dm = (DownloadManager) getContext().getSystemService(Context.DOWNLOAD_SERVICE);
            if (dm == null) {
                call.reject("download-manager-unavailable");
                return;
            }
            DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
            req.setTitle("Grokking DSA update");
            req.setDescription("Downloading update...");
            req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            req.setDestinationInExternalFilesDir(getContext(), null, fileName);
            req.setMimeType("application/vnd.android.package-archive");
            final long id = dm.enqueue(req);

            new Thread(() -> {
                final long started = System.currentTimeMillis();
                int emptyPolls = 0;
                String localFile = null;
                while (true) {
                    if (System.currentTimeMillis() - started > MAX_WAIT_MS) {
                        getBridge().executeOnMainThread(() -> call.reject("download-timeout"));
                        return;
                    }
                    DownloadManager.Query q = new DownloadManager.Query().setFilterById(id);
                    try (Cursor c = dm.query(q)) {
                        if (c.moveToFirst()) {
                            emptyPolls = 0;
                            int st = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS));
                            if (st == DownloadManager.STATUS_SUCCESSFUL) {
                                // Read the ACTUAL file DownloadManager wrote (never assume the name).
                                int col = c.getColumnIndex(DownloadManager.COLUMN_LOCAL_URI);
                                if (col >= 0) {
                                    String lu = c.getString(col);
                                    if (lu != null && lu.startsWith("file://")) {
                                        localFile = Uri.parse(lu).getPath();
                                    }
                                }
                                break;
                            } else if (st == DownloadManager.STATUS_FAILED) {
                                int reason = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_REASON));
                                final String msg = "download-failed:" + reason;
                                getBridge().executeOnMainThread(() -> call.reject(msg));
                                return;
                            }
                        } else if (++emptyPolls >= MAX_EMPTY_POLLS) {
                            getBridge().executeOnMainThread(() -> call.reject("download-missing"));
                            return;
                        }
                    } catch (Exception e) {
                        String msg = e.getMessage();
                        getBridge().executeOnMainThread(() -> call.reject(msg == null ? "query-failed" : msg));
                        return;
                    }
                    try {
                        Thread.sleep(POLL_MS);
                    } catch (InterruptedException ignored) {}
                }
                final String resolved = localFile;
                getBridge().executeOnMainThread(() -> {
                    try {
                        File f = target;
                        if (resolved != null) {
                            File rf = new File(resolved);
                            if (rf.exists()) f = rf;
                        }
                        if (!f.exists()) {
                            call.reject("downloaded-file-missing: " + f.getName());
                            return;
                        }
                        Uri uri = FileProvider.getUriForFile(getContext(),
                                getContext().getPackageName() + ".fileprovider", f);
                        Intent intent = new Intent(Intent.ACTION_VIEW);
                        intent.setDataAndType(uri, "application/vnd.android.package-archive");
                        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        getContext().startActivity(intent);
                        JSObject ret = new JSObject();
                        ret.put("ok", true);
                        ret.put("fileName", f.getName());
                        call.resolve(ret);
                    } catch (Exception e) {
                        call.reject("installer: " + e.getMessage());
                    }
                });
            }).start();
        } catch (Exception e) {
            String msg = e.getMessage();
            call.reject(msg == null ? "enqueue-failed" : msg);
        }
    }
}
