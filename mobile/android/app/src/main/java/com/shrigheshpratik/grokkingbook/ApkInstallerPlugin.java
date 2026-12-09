package com.shrisheshpratik.grokkingbook;

import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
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
 * Downloads an APK update via DownloadManager, then opens the system
 * installer. Each download uses a UNIQUE filename and old update files are
 * cleaned up first — reusing one filename makes later updates silently
 * reinstall the previous APK (or fail outright).
 */
@CapacitorPlugin(name = "ApkInstaller")
public class ApkInstallerPlugin extends Plugin {

    @PluginMethod
    public void downloadAndInstall(PluginCall call) {
        String url = call.getString("url");
        if (url == null || url.isEmpty()) {
            call.reject("url required");
            return;
        }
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
            final File dir = getContext().getExternalFilesDir(null);
            if (dir != null) {
                File[] old = dir.listFiles();
                if (old != null) {
                    for (File f : old) {
                        if (f.getName().startsWith("grokking-update")) f.delete();
                    }
                }
            }
            final String fname = "grokking-update-" + System.currentTimeMillis() + ".apk";

            DownloadManager dm = (DownloadManager) getContext().getSystemService(Context.DOWNLOAD_SERVICE);
            DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
            req.setTitle("Grokking DSA update");
            req.setDescription("Downloading update...");
            req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            req.setDestinationInExternalFilesDir(getContext(), null, fname);
            req.setMimeType("application/vnd.android.package-archive");
            final long id = dm.enqueue(req);
            if (id < 0) {
                call.reject("download-enqueue-failed");
                return;
            }

            new Thread(() -> {
                boolean done = false;
                while (!done) {
                    DownloadManager.Query q = new DownloadManager.Query().setFilterById(id);
                    try (android.database.Cursor c = dm.query(q)) {
                        if (c.moveToFirst()) {
                            int st = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS));
                            if (st == DownloadManager.STATUS_SUCCESSFUL) {
                                done = true;
                            } else if (st == DownloadManager.STATUS_FAILED) {
                                getBridge().executeOnMainThread(() -> call.reject("download-failed"));
                                return;
                            }
                        }
                    } catch (Exception e) {
                        String msg = e.getMessage();
                        getBridge().executeOnMainThread(() -> call.reject(msg));
                        return;
                    }
                    if (!done) {
                        try { Thread.sleep(1500); } catch (InterruptedException ignored) {}
                    }
                }
                getBridge().executeOnMainThread(() -> {
                    try {
                        File f = new File(dir, fname);
                        if (!f.exists()) {
                            call.reject("installer: downloaded file not found");
                            return;
                        }
                        Uri uri = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f);
                        Intent intent = new Intent(Intent.ACTION_VIEW);
                        intent.setDataAndType(uri, "application/vnd.android.package-archive");
                        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        getContext().startActivity(intent);
                        JSObject ret = new JSObject();
                        ret.put("ok", true);
                        ret.put("file", fname);
                        call.resolve(ret);
                    } catch (Exception e) {
                        call.reject("installer: " + e.getMessage());
                    }
                });
            }).start();
        } catch (Exception e) {
            call.reject(e.getMessage());
        }
    }
}
