package com.liyifu.notionicons;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.widget.Toast;
import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Built-in GitHub Releases update checker, semantic version comparator,
 * HTTPS streaming APK downloader, and RequestFileProvider installer bridge.
 */
public final class UpdateChecker {
    private static final int TIMEOUT_MS = 10000;
    private static final int MAX_REDIRECTS = 5;

    public static final class AssetInfo {
        public final String name;
        public final String downloadUrl;
        public final long sizeBytes;

        AssetInfo(String name, String downloadUrl, long sizeBytes) {
            this.name = name;
            this.downloadUrl = downloadUrl;
            this.sizeBytes = sizeBytes;
        }
    }

    public static final class ReleaseInfo {
        public final String tagName;
        public final String version;
        public final String title;
        public final String publishedDate;
        public final String htmlUrl;
        public final String body;
        public final AssetInfo squircleAsset;
        public final AssetInfo circleAsset;

        ReleaseInfo(String tagName, String version, String title, String publishedDate,
                    String htmlUrl, String body, AssetInfo squircleAsset, AssetInfo circleAsset) {
            this.tagName = tagName;
            this.version = version;
            this.title = title;
            this.publishedDate = publishedDate;
            this.htmlUrl = htmlUrl;
            this.body = body;
            this.squircleAsset = squircleAsset;
            this.circleAsset = circleAsset;
        }

        public AssetInfo getAssetForShape(String shape) {
            return AppPrefs.SHAPE_CIRCLE.equals(shape) ? circleAsset : squircleAsset;
        }

        public boolean isNewerThanCurrent() {
            return compareVersions(version, BuildInfo.VERSION_NAME) > 0;
        }
    }

    public interface CheckCallback {
        void onResult(ReleaseInfo release);
        void onError(boolean rateLimited, String detail);
    }

    public interface DownloadCallback {
        void onProgress(long downloaded, long total);
        void onSuccess(File apkFile);
        void onCancelled();
        void onError(String message);
    }

    public interface PendingInstallHandler {
        void onPendingInstallPermission(File apkFile);
    }

    public static final class DownloadHandle {
        private final AtomicBoolean cancelled = new AtomicBoolean(false);
        public void cancel() { cancelled.set(true); }
        public boolean isCancelled() { return cancelled.get(); }
    }

    private final ExecutorService executor = Executors.newFixedThreadPool(2);
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private volatile ReleaseInfo cachedRelease;

    public ReleaseInfo getCachedRelease() {
        return cachedRelease;
    }

    public void checkLatestAsync(final CheckCallback callback) {
        if (executor.isShutdown()) return;
        executor.execute(new Runnable() {
            @Override
            public void run() {
                HttpsURLConnection conn = null;
                try {
                    URL url = new URL(BuildInfo.RELEASES_API);
                    conn = (HttpsURLConnection) url.openConnection();
                    conn.setConnectTimeout(TIMEOUT_MS);
                    conn.setReadTimeout(TIMEOUT_MS);
                    conn.setInstanceFollowRedirects(true);
                    conn.setRequestMethod("GET");
                    conn.setRequestProperty("Accept", "application/vnd.github+json");
                    conn.setRequestProperty("User-Agent", "NotionGlassIcons-Android/" + BuildInfo.VERSION_NAME);

                    int code = conn.getResponseCode();
                    if (code == 403 || code == 429) {
                        postCheckError(callback, true, "HTTP " + code);
                        return;
                    }
                    if (code < 200 || code >= 300) {
                        postCheckError(callback, false, "HTTP " + code);
                        return;
                    }

                    String jsonText = readStreamUtf8(conn.getInputStream());
                    JSONObject obj = new JSONObject(jsonText);
                    String tag = obj.optString("tag_name", "").trim();
                    String ver = stripLeadingV(tag);
                    String title = obj.optString("name", tag).trim();
                    String publishedRaw = obj.optString("published_at", "");
                    String publishedDate = publishedRaw.length() >= 10 ? publishedRaw.substring(0, 10) : publishedRaw;
                    String htmlUrl = obj.optString("html_url", BuildInfo.RELEASES_URL);
                    String body = obj.optString("body", "").trim();

                    AssetInfo squircle = null;
                    AssetInfo circle = null;
                    AssetInfo fallbackApk = null;
                    JSONArray assets = obj.optJSONArray("assets");
                    if (assets != null) {
                        for (int i = 0; i < assets.length(); i++) {
                            JSONObject a = assets.optJSONObject(i);
                            if (a == null) continue;
                            String name = a.optString("name", "");
                            String dlUrl = a.optString("browser_download_url", "");
                            long size = a.optLong("size", -1L);
                            String low = name.toLowerCase(Locale.US);
                            if (!low.endsWith(".apk") || !dlUrl.startsWith("https://")) continue;
                            AssetInfo info = new AssetInfo(name, dlUrl, size);
                            if (low.endsWith("-circle-public.apk") || (low.contains("circle") && low.endsWith(".apk"))) {
                                circle = info;
                            } else if (low.endsWith("-public.apk")) {
                                squircle = info;
                            } else if (fallbackApk == null) {
                                fallbackApk = info;
                            }
                        }
                    }
                    if (squircle == null) {
                        squircle = fallbackApk;
                    }

                    final ReleaseInfo release = new ReleaseInfo(
                            tag, ver, title, publishedDate, htmlUrl, body, squircle, circle);
                    cachedRelease = release;
                    mainHandler.post(new Runnable() {
                        @Override
                        public void run() {
                            callback.onResult(release);
                        }
                    });
                } catch (final Throwable t) {
                    postCheckError(callback, false, t.getMessage());
                } finally {
                    if (conn != null) conn.disconnect();
                }
            }
        });
    }

    private void postCheckError(final CheckCallback cb, final boolean rateLimited, final String detail) {
        mainHandler.post(new Runnable() {
            @Override
            public void run() {
                cb.onError(rateLimited, detail != null ? detail : "");
            }
        });
    }

    public DownloadHandle downloadApkAsync(final Context ctx, final String downloadUrl,
                                           final DownloadCallback callback) {
        final DownloadHandle handle = new DownloadHandle();
        if (executor.isShutdown()) {
            callback.onError("Executor shut down");
            return handle;
        }
        executor.execute(new Runnable() {
            @Override
            public void run() {
                File shareDir = RequestFileProvider.getShareDir(ctx);
                File partFile = new File(shareDir, "update.apk.part");
                File outFile = new File(shareDir, "update.apk");
                HttpsURLConnection conn = null;
                try {
                    conn = openHttpsWithRedirects(downloadUrl);
                    int code = conn.getResponseCode();
                    if (code < 200 || code >= 300) {
                        postDlError(callback, "HTTP " + code);
                        return;
                    }
                    final long total = conn.getContentLengthLong();
                    if (partFile.exists()) {
                        //noinspection ResultOfMethodCallIgnored
                        partFile.delete();
                    }
                    long downloaded = 0L;
                    long lastEmit = 0L;
                    byte[] buf = new byte[16384];
                    try (InputStream in = new BufferedInputStream(conn.getInputStream(), 16384);
                         BufferedOutputStream out = new BufferedOutputStream(new FileOutputStream(partFile), 16384)) {
                        int n;
                        while ((n = in.read(buf)) != -1) {
                            if (handle.isCancelled()) {
                                //noinspection ResultOfMethodCallIgnored
                                partFile.delete();
                                mainHandler.post(new Runnable() {
                                    @Override public void run() { callback.onCancelled(); }
                                });
                                return;
                            }
                            out.write(buf, 0, n);
                            downloaded += n;
                            long now = System.currentTimeMillis();
                            if (now - lastEmit >= 100L) {
                                lastEmit = now;
                                final long cur = downloaded;
                                mainHandler.post(new Runnable() {
                                    @Override public void run() { callback.onProgress(cur, total); }
                                });
                            }
                        }
                        out.flush();
                    }
                    final long finalBytes = downloaded;
                    mainHandler.post(new Runnable() {
                        @Override public void run() { callback.onProgress(finalBytes, total); }
                    });

                    if (!isValidApkFile(partFile)) {
                        //noinspection ResultOfMethodCallIgnored
                        partFile.delete();
                        postDlError(callback, "Invalid APK file");
                        return;
                    }
                    if (outFile.exists()) {
                        //noinspection ResultOfMethodCallIgnored
                        outFile.delete();
                    }
                    if (!partFile.renameTo(outFile)) {
                        postDlError(callback, "Cannot stage APK");
                        return;
                    }
                    mainHandler.post(new Runnable() {
                        @Override public void run() { callback.onSuccess(outFile); }
                    });
                } catch (Throwable t) {
                    if (partFile.exists()) {
                        //noinspection ResultOfMethodCallIgnored
                        partFile.delete();
                    }
                    if (handle.isCancelled()) {
                        mainHandler.post(new Runnable() {
                            @Override public void run() { callback.onCancelled(); }
                        });
                    } else {
                        postDlError(callback, t.getMessage() != null ? t.getMessage() : "Network error");
                    }
                } finally {
                    if (conn != null) conn.disconnect();
                }
            }
        });
        return handle;
    }

    private HttpsURLConnection openHttpsWithRedirects(String initialUrl) throws IOException {
        String current = initialUrl;
        for (int hops = 0; hops <= MAX_REDIRECTS; hops++) {
            if (current == null || !current.startsWith("https://")) {
                throw new IOException("HTTPS required");
            }
            URL url = new URL(current);
            HttpsURLConnection conn = (HttpsURLConnection) url.openConnection();
            conn.setConnectTimeout(TIMEOUT_MS);
            conn.setReadTimeout(20000);
            conn.setInstanceFollowRedirects(false);
            conn.setRequestMethod("GET");
            conn.setRequestProperty("User-Agent", "NotionGlassIcons-Android/" + BuildInfo.VERSION_NAME);
            int code = conn.getResponseCode();
            if (code == HttpURLConnection.HTTP_MOVED_PERM
                    || code == HttpURLConnection.HTTP_MOVED_TEMP
                    || code == HttpURLConnection.HTTP_SEE_OTHER
                    || code == 307 || code == 308) {
                String loc = conn.getHeaderField("Location");
                conn.disconnect();
                if (loc == null || loc.isEmpty()) {
                    throw new IOException("Empty redirect");
                }
                current = new URL(url, loc).toString();
                continue;
            }
            return conn;
        }
        throw new IOException("Too many redirects");
    }

    private static boolean isValidApkFile(File file) {
        if (!file.isFile() || file.length() < 100_000L) return false;
        byte[] header = new byte[4];
        try (FileInputStream fis = new FileInputStream(file)) {
            if (fis.read(header) != 4) return false;
            return header[0] == 0x50 && header[1] == 0x4B && header[2] == 0x03 && header[3] == 0x04;
        } catch (IOException e) {
            return false;
        }
    }

    private void postDlError(final DownloadCallback cb, final String msg) {
        mainHandler.post(new Runnable() {
            @Override public void run() { cb.onError(msg); }
        });
    }

    public static void installApk(final Activity activity, final File apkFile,
                                  final PendingInstallHandler pendingHandler) {
        if (activity == null || activity.isFinishing() || activity.isDestroyed()) return;
        if (apkFile == null || !apkFile.isFile()) return;
        if (Build.VERSION.SDK_INT >= 26 && !activity.getPackageManager().canRequestPackageInstalls()) {
            new AlertDialog.Builder(activity, android.R.style.Theme_Material_Dialog_Alert)
                    .setTitle(Strings.installPermTitle())
                    .setMessage(Strings.installPermBody())
                    .setPositiveButton(Strings.installPermAction(), new DialogInterface.OnClickListener() {
                        @Override
                        public void onClick(DialogInterface dialog, int which) {
                            if (pendingHandler != null) {
                                pendingHandler.onPendingInstallPermission(apkFile);
                            }
                            try {
                                Intent intent = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                                        Uri.parse("package:" + activity.getPackageName()));
                                activity.startActivity(intent);
                            } catch (Throwable t) {
                                Toast.makeText(activity, Strings.browserOpenFailed(), Toast.LENGTH_SHORT).show();
                            }
                        }
                    })
                    .setNegativeButton(Strings.updateCancel(), null)
                    .show();
            return;
        }
        try {
            Uri uri = RequestFileProvider.getUriForFile(activity, apkFile);
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, "application/vnd.android.package-archive");
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            activity.startActivity(intent);
        } catch (Throwable t) {
            Toast.makeText(activity, Strings.updateDownloadFailed(t.getMessage() != null ? t.getMessage() : "Install error"),
                    Toast.LENGTH_LONG).show();
        }
    }

    public static String stripLeadingV(String tag) {
        if (tag == null) return "0.0.0";
        String s = tag.trim();
        if (s.startsWith("v") || s.startsWith("V")) {
            s = s.substring(1);
        }
        return s;
    }

    /**
     * Semantic version comparison (e.g. "1.10.0" > "1.2.0", "1.1.1" > "1.1.0").
     */
    public static int compareVersions(String a, String b) {
        int[] pa = parseSemver(a);
        int[] pb = parseSemver(b);
        int max = Math.max(pa.length, pb.length);
        for (int i = 0; i < max; i++) {
            int va = i < pa.length ? pa[i] : 0;
            int vb = i < pb.length ? pb[i] : 0;
            if (va != vb) return Integer.compare(va, vb);
        }
        return 0;
    }

    private static int[] parseSemver(String raw) {
        String s = stripLeadingV(raw);
        int cut = s.indexOf('-');
        if (cut >= 0) s = s.substring(0, cut);
        cut = s.indexOf('+');
        if (cut >= 0) s = s.substring(0, cut);
        String[] parts = s.split("\\.");
        int[] nums = new int[parts.length];
        for (int i = 0; i < parts.length; i++) {
            String digits = parts[i].replaceAll("[^0-9]", "");
            try {
                nums[i] = digits.isEmpty() ? 0 : Integer.parseInt(digits);
            } catch (NumberFormatException e) {
                nums[i] = 0;
            }
        }
        return nums;
    }

    private static String readStreamUtf8(InputStream in) throws IOException {
        try (InputStream s = in) {
            ByteArrayOutputStream out = new ByteArrayOutputStream(4096);
            byte[] buf = new byte[4096];
            int n;
            while ((n = s.read(buf)) != -1) {
                out.write(buf, 0, n);
            }
            return new String(out.toByteArray(), StandardCharsets.UTF_8);
        }
    }

    public void shutdown() {
        executor.shutdownNow();
    }
}
