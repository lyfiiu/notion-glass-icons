package com.liyifu.icondumper;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.content.res.Configuration;
import android.content.res.Resources;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.Drawable;
import android.os.Bundle;
import android.widget.TextView;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStreamWriter;
import java.io.Writer;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;

/**
 * Renders the ORIGINAL launcher icon of every launcher activity straight from the target app's
 * Resources (bypassing PackageManager icon loading, which is where One UI theme icon packs hook in).
 * Output: getExternalFilesDir(null)/icons/{pkg}__{activity}.png (432 px), index.tsv, done.txt
 */
public class MainActivity extends Activity {
    static final int SIZE = 432;
    TextView tv;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        tv = new TextView(this);
        tv.setText("dumping...");
        setContentView(tv);
        new Thread(new Runnable() {
            public void run() {
                final String msg = dump();
                runOnUiThread(new Runnable() {
                    public void run() { tv.setText(msg); }
                });
            }
        }).start();
    }

    static String esc(CharSequence s) {
        return s == null ? "" : s.toString().replace('\t', ' ').replace('\n', ' ');
    }

    String label(PackageManager pm, ApplicationInfo app, int res, Locale loc) {
        try {
            Configuration c = new Configuration();
            c.setLocale(loc);
            Resources r = pm.getResourcesForApplication(app, c);
            if (res != 0) return r.getString(res);
        } catch (Throwable t) { }
        return "";
    }

    String dump() {
        File out = new File(getExternalFilesDir(null), "icons");
        if (out.exists()) for (File f : out.listFiles()) f.delete();
        out.mkdirs();
        new File(out.getParentFile(), "done.txt").delete();
        PackageManager pm = getPackageManager();
        Intent i = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> ris = pm.queryIntentActivities(i, PackageManager.MATCH_DISABLED_COMPONENTS);
        HashMap<String, Resources> resCache = new HashMap<>();
        int ok = 0, fail = 0;
        StringBuilder idx = new StringBuilder("pkg\tactivity\tlabel\tlabel_zh\tlabel_en\ticon_res\tdrawable\tmethod\n");
        for (ResolveInfo ri : ris) {
            ActivityInfo ai = ri.activityInfo;
            ApplicationInfo app = ai.applicationInfo;
            String method = "resources";
            String resName = "";
            String dcls = "";
            Bitmap bmp = null;
            try {
                int iconRes = ai.getIconResource();
                Resources r = resCache.get(app.packageName);
                if (r == null) { r = pm.getResourcesForApplication(app); resCache.put(app.packageName, r); }
                Drawable d;
                if (iconRes != 0) {
                    try { resName = r.getResourceName(iconRes); } catch (Throwable t) { resName = "0x" + Integer.toHexString(iconRes); }
                    d = r.getDrawableForDensity(iconRes, 640, null);
                } else {
                    method = "default";
                    d = pm.getDefaultActivityIcon();
                }
                dcls = d.getClass().getSimpleName();
                bmp = render(d);
            } catch (Throwable t) {
                method = "loadIcon:" + t.getClass().getSimpleName();
                try {
                    Drawable d = ri.loadIcon(pm);
                    dcls = d.getClass().getSimpleName();
                    bmp = render(d);
                } catch (Throwable t2) { bmp = null; }
            }
            String name = app.packageName + "__" + ai.name;
            if (bmp != null) {
                try (FileOutputStream fo = new FileOutputStream(new File(out, name + ".png"))) {
                    bmp.compress(Bitmap.CompressFormat.PNG, 100, fo);
                    ok++;
                } catch (Throwable t) { fail++; method += ":writefail"; }
            } else { fail++; method += ":fail"; }
            int labelRes = ai.labelRes != 0 ? ai.labelRes : app.labelRes;
            CharSequence lbl = "";
            try { lbl = ri.loadLabel(pm); } catch (Throwable t) { }
            idx.append(app.packageName).append('\t').append(ai.name).append('\t').append(esc(lbl)).append('\t')
               .append(esc(label(pm, app, labelRes, Locale.SIMPLIFIED_CHINESE))).append('\t')
               .append(esc(label(pm, app, labelRes, Locale.US))).append('\t')
               .append(resName).append('\t').append(dcls).append('\t').append(method).append('\n');
        }
        try (Writer w = new OutputStreamWriter(new FileOutputStream(new File(out.getParentFile(), "index.tsv")), "UTF-8")) {
            w.write(idx.toString());
        } catch (Throwable t) { }
        String msg = "activities=" + ris.size() + " ok=" + ok + " fail=" + fail;
        try (Writer w = new OutputStreamWriter(new FileOutputStream(new File(out.getParentFile(), "done.txt")), "UTF-8")) {
            w.write(msg + "\n");
        } catch (Throwable t) { }
        return msg;
    }

    static Bitmap render(Drawable d) {
        Bitmap bmp = Bitmap.createBitmap(SIZE, SIZE, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(bmp);
        if (d instanceof AdaptiveIconDrawable) {
            d.setBounds(0, 0, SIZE, SIZE);
            d.draw(c);
        } else {
            int w = d.getIntrinsicWidth(), h = d.getIntrinsicHeight();
            if (w <= 0 || h <= 0) { w = SIZE; h = SIZE; }
            float s = Math.min((float) SIZE / w, (float) SIZE / h);
            int dw = Math.round(w * s), dh = Math.round(h * s);
            int x = (SIZE - dw) / 2, y = (SIZE - dh) / 2;
            d.setBounds(x, y, x + dw, y + dh);
            d.draw(c);
        }
        return bmp;
    }
}
