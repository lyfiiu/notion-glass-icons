package com.liyifu.notionicons;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.util.List;
import java.util.Locale;

/**
 * Pure Android SDK read-only ContentProvider serving strictly canonicalized files inside
 * getCacheDir()/share/ (exported="false", grantUriPermissions="true").
 */
public class RequestFileProvider extends ContentProvider {
    public static final String AUTHORITY = BuildInfo.PACKAGE_NAME + ".fileprovider";
    private static final String SHARE_SUBDIR = "share";
    private static final String[] DEFAULT_PROJECTION = {
            OpenableColumns.DISPLAY_NAME,
            OpenableColumns.SIZE
    };

    public static File getShareDir(Context ctx) {
        File dir = new File(ctx.getApplicationContext().getCacheDir(), SHARE_SUBDIR);
        if (!dir.exists()) {
            //noinspection ResultOfMethodCallIgnored
            dir.mkdirs();
        }
        return dir;
    }

    public static Uri getUriForFile(Context ctx, File file) throws IOException {
        File root = getShareDir(ctx).getCanonicalFile();
        File target = file.getCanonicalFile();
        String rootPrefix = root.getPath() + File.separator;
        if (!target.getPath().startsWith(rootPrefix) || !target.isFile()) {
            throw new SecurityException("File is outside share directory: " + file.getName());
        }
        String rel = target.getPath().substring(rootPrefix.length()).replace(File.separatorChar, '/');
        Uri.Builder b = new Uri.Builder()
                .scheme("content")
                .authority(AUTHORITY);
        for (String seg : rel.split("/")) {
            if (!seg.isEmpty()) {
                b.appendPath(seg);
            }
        }
        return b.build();
    }

    public static void cleanupOldRequestZips(Context ctx) {
        File dir = getShareDir(ctx);
        File[] files = dir.listFiles();
        if (files == null) return;
        long cutoff = System.currentTimeMillis() - 24L * 60L * 60L * 1000L;
        for (File f : files) {
            if (f.isFile() && f.getName().startsWith("NotionIcons_Request_") && f.lastModified() < cutoff) {
                //noinspection ResultOfMethodCallIgnored
                f.delete();
            }
        }
    }

    @Override
    public boolean onCreate() {
        return true;
    }

    private File resolveSafeFile(Uri uri) throws FileNotFoundException {
        Context ctx = getContext();
        if (ctx == null || uri == null) {
            throw new FileNotFoundException("Unavailable context or URI");
        }
        if (!AUTHORITY.equals(uri.getAuthority())) {
            throw new SecurityException("Invalid authority");
        }
        List<String> segments = uri.getPathSegments();
        if (segments == null || segments.isEmpty()) {
            throw new FileNotFoundException("Empty path");
        }
        StringBuilder rel = new StringBuilder();
        for (String seg : segments) {
            if (seg == null || seg.isEmpty() || ".".equals(seg) || "..".equals(seg)
                    || seg.indexOf('/') >= 0 || seg.indexOf('\\') >= 0 || seg.indexOf('\0') >= 0) {
                throw new SecurityException("Unsafe path segment");
            }
            if (rel.length() > 0) {
                rel.append(File.separatorChar);
            }
            rel.append(seg);
        }
        try {
            File root = getShareDir(ctx).getCanonicalFile();
            File target = new File(root, rel.toString()).getCanonicalFile();
            String rootPrefix = root.getPath() + File.separator;
            if (!target.getPath().startsWith(rootPrefix)) {
                throw new SecurityException("Path traversal blocked");
            }
            if (!target.isFile() || !target.canRead()) {
                throw new FileNotFoundException("File not found");
            }
            return target;
        } catch (IOException e) {
            FileNotFoundException fnf = new FileNotFoundException("Cannot resolve file");
            fnf.initCause(e);
            throw fnf;
        }
    }

    @Override
    public Cursor query(Uri uri, String[] projection, String selection, String[] selectionArgs, String sortOrder) {
        File file;
        try {
            file = resolveSafeFile(uri);
        } catch (FileNotFoundException e) {
            return new MatrixCursor(DEFAULT_PROJECTION);
        }
        String[] cols = (projection != null && projection.length > 0) ? projection : DEFAULT_PROJECTION;
        String[] outCols = new String[cols.length];
        Object[] outVals = new Object[cols.length];
        int n = 0;
        for (String col : cols) {
            if (OpenableColumns.DISPLAY_NAME.equals(col)) {
                outCols[n] = OpenableColumns.DISPLAY_NAME;
                outVals[n++] = file.getName();
            } else if (OpenableColumns.SIZE.equals(col)) {
                outCols[n] = OpenableColumns.SIZE;
                outVals[n++] = file.length();
            } else if ("mime_type".equals(col)) {
                outCols[n] = "mime_type";
                outVals[n++] = mimeFromName(file.getName());
            }
        }
        String[] finalCols = new String[n];
        Object[] finalVals = new Object[n];
        System.arraycopy(outCols, 0, finalCols, 0, n);
        System.arraycopy(outVals, 0, finalVals, 0, n);
        MatrixCursor cursor = new MatrixCursor(finalCols, 1);
        cursor.addRow(finalVals);
        return cursor;
    }

    @Override
    public String getType(Uri uri) {
        try {
            return mimeFromName(resolveSafeFile(uri).getName());
        } catch (FileNotFoundException e) {
            return "application/octet-stream";
        }
    }

    private static String mimeFromName(String name) {
        String low = name.toLowerCase(Locale.US);
        if (low.endsWith(".apk")) return "application/vnd.android.package-archive";
        if (low.endsWith(".zip")) return "application/zip";
        if (low.endsWith(".png")) return "image/png";
        if (low.endsWith(".webp")) return "image/webp";
        if (low.endsWith(".xml")) return "application/xml";
        if (low.endsWith(".md") || low.endsWith(".txt")) return "text/plain";
        return "application/octet-stream";
    }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (!"r".equals(mode)) {
            throw new SecurityException("RequestFileProvider is read-only");
        }
        File file = resolveSafeFile(uri);
        return ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override
    public Uri insert(Uri uri, ContentValues values) {
        throw new UnsupportedOperationException("Read-only provider");
    }

    @Override
    public int delete(Uri uri, String selection, String[] selectionArgs) {
        throw new UnsupportedOperationException("Read-only provider");
    }

    @Override
    public int update(Uri uri, ContentValues values, String selection, String[] selectionArgs) {
        throw new UnsupportedOperationException("Read-only provider");
    }
}
