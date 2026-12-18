package com.liyifu.notionicons;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.Locale;

/**
 * Persisted user preferences (language & preview shape).
 */
public final class AppPrefs {
    private static final String PREFS_NAME = "notion_glass_prefs";
    private static final String KEY_LANG = "lang";
    private static final String KEY_PREVIEW_SHAPE = "preview_shape";

    public static final String LANG_AUTO = "auto";
    public static final String LANG_ZH = "zh";
    public static final String LANG_EN = "en";

    public static final String SHAPE_SQUIRCLE = "squircle";
    public static final String SHAPE_CIRCLE = "circle";

    private AppPrefs() {}

    private static SharedPreferences prefs(Context ctx) {
        return ctx.getApplicationContext().getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
    }

    public static boolean isChinese(Context ctx) {
        String lang = prefs(ctx).getString(KEY_LANG, LANG_AUTO);
        if (LANG_ZH.equals(lang)) {
            return true;
        }
        if (LANG_EN.equals(lang)) {
            return false;
        }
        Locale def = Locale.getDefault();
        return def != null && def.getLanguage() != null && def.getLanguage().startsWith("zh");
    }

    public static boolean toggleLanguage(Context ctx) {
        boolean nextZh = !isChinese(ctx);
        prefs(ctx).edit().putString(KEY_LANG, nextZh ? LANG_ZH : LANG_EN).apply();
        Strings.setChinese(nextZh);
        return nextZh;
    }

    public static String getPreviewShape(Context ctx) {
        String def = SHAPE_CIRCLE.equals(BuildInfo.ICON_SHAPE) ? SHAPE_CIRCLE : SHAPE_SQUIRCLE;
        String stored = prefs(ctx).getString(KEY_PREVIEW_SHAPE, def);
        return SHAPE_CIRCLE.equals(stored) ? SHAPE_CIRCLE : SHAPE_SQUIRCLE;
    }

    public static void setPreviewShape(Context ctx, String shape) {
        String normalized = SHAPE_CIRCLE.equals(shape) ? SHAPE_CIRCLE : SHAPE_SQUIRCLE;
        prefs(ctx).edit().putString(KEY_PREVIEW_SHAPE, normalized).apply();
    }
}
