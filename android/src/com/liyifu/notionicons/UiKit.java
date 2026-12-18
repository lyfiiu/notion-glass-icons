package com.liyifu.notionicons;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;

/**
 * Dark Liquid Glass + Notion minimalist visual primitives & Canvas-drawn monochrome vector icons.
 */
public final class UiKit {
    // Obsidian & frosted dark glass palette
    public static final int BG = 0xFF0E1015;
    public static final int BG_BAR = 0xF212161E;
    public static final int CARD_TOP = 0xFF1E232E;
    public static final int CARD_BOTTOM = 0xFF171B24;
    public static final int CARD_BG = 0xFF191D26;
    public static final int CARD_ACTIVE_TOP = 0xFF252C3B;
    public static final int CARD_ACTIVE_BOTTOM = 0xFF1B212D;
    public static final int CARD_SUBTLE = 0xFF141820;
    public static final int INPUT_BG = 0xFF151922;

    public static final int BORDER = 0x2AFFFFFF;
    public static final int BORDER_SUBTLE = 0x18FFFFFF;
    public static final int BORDER_STRONG = 0x66FFFFFF;
    public static final int BORDER_SELECTED = 0xB8E6EDF8;

    public static final int TEXT_PRIMARY = 0xFFF5F6F8;
    public static final int TEXT_SECONDARY = 0xFF9BA3B4;
    public static final int TEXT_MUTED = 0xFF6E7688;

    public static final int PILL_PRIMARY_BG = 0xFFF5F6F8;
    public static final int PILL_PRIMARY_FG = 0xFF0E1015;
    public static final int PILL_SECONDARY_BG = 0x1EFFFFFF;
    public static final int PILL_SECONDARY_FG = 0xFFF5F6F8;
    public static final int RIPPLE = 0x28FFFFFF;
    public static final int RIPPLE_DARK = 0x22000000;

    public static final int SUCCESS_BG = 0x2628C87A;
    public static final int SUCCESS_FG = 0xFF6CE5A8;
    public static final int WARN_BG = 0x26F5A623;
    public static final int WARN_FG = 0xFFF8C66B;
    public static final int INFO_BG = 0x2464A8FF;
    public static final int INFO_FG = 0xFF8CC2FF;
    public static final int ERROR_BG = 0x26FF5C5C;
    public static final int ERROR_FG = 0xFFFF8F8F;

    private UiKit() {}

    public static int dp(Context ctx, float dp) {
        return Math.round(TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_DIP, dp, ctx.getResources().getDisplayMetrics()));
    }

    public static float dpf(Context ctx, float dp) {
        return TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_DIP, dp, ctx.getResources().getDisplayMetrics());
    }

    public static GradientDrawable glassCardDrawable(Context ctx, float radiusDp, boolean active) {
        GradientDrawable gd = new GradientDrawable(
                GradientDrawable.Orientation.TOP_BOTTOM,
                active ? new int[]{CARD_ACTIVE_TOP, CARD_ACTIVE_BOTTOM} : new int[]{CARD_TOP, CARD_BOTTOM});
        gd.setCornerRadius(dpf(ctx, radiusDp));
        gd.setStroke(Math.max(1, dp(ctx, active ? 1.5f : 1f)), active ? BORDER_SELECTED : BORDER);
        return gd;
    }

    public static GradientDrawable roundRect(Context ctx, float radiusDp, int fillColor, int strokeColor, float strokeDp) {
        GradientDrawable gd = new GradientDrawable();
        gd.setShape(GradientDrawable.RECTANGLE);
        gd.setCornerRadius(dpf(ctx, radiusDp));
        gd.setColor(fillColor);
        if (strokeColor != 0 && strokeDp > 0f) {
            gd.setStroke(Math.max(1, dp(ctx, strokeDp)), strokeColor);
        }
        return gd;
    }

    public static Drawable clickableGlassCard(Context ctx, float radiusDp, boolean active) {
        GradientDrawable content = glassCardDrawable(ctx, radiusDp, active);
        GradientDrawable mask = roundRect(ctx, radiusDp, 0xFFFFFFFF, 0, 0);
        return new RippleDrawable(ColorStateList.valueOf(RIPPLE), content, mask);
    }

    public static Drawable clickableRoundRect(Context ctx, float radiusDp, int fillColor, int strokeColor,
                                              float strokeDp, boolean darkRipple) {
        GradientDrawable content = roundRect(ctx, radiusDp, fillColor, strokeColor, strokeDp);
        GradientDrawable mask = roundRect(ctx, radiusDp, 0xFFFFFFFF, 0, 0);
        return new RippleDrawable(ColorStateList.valueOf(darkRipple ? RIPPLE_DARK : RIPPLE), content, mask);
    }

    public static LinearLayout makeGlassCard(Context ctx, float radiusDp, int padHDp, int padVDp) {
        LinearLayout box = new LinearLayout(ctx);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setBackground(glassCardDrawable(ctx, radiusDp, false));
        box.setPadding(dp(ctx, padHDp), dp(ctx, padVDp), dp(ctx, padHDp), dp(ctx, padVDp));
        return box;
    }

    public static TextView makePrimaryButton(Context ctx, String label) {
        TextView tv = new TextView(ctx);
        tv.setText(label);
        tv.setTextColor(PILL_PRIMARY_FG);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13.5f);
        tv.setTypeface(Typeface.DEFAULT_BOLD);
        tv.setGravity(Gravity.CENTER);
        tv.setSingleLine(true);
        tv.setEllipsize(TextUtils.TruncateAt.END);
        tv.setPadding(dp(ctx, 16), dp(ctx, 10), dp(ctx, 16), dp(ctx, 10));
        tv.setBackground(clickableRoundRect(ctx, 999, PILL_PRIMARY_BG, 0, 0, true));
        tv.setClickable(true);
        tv.setFocusable(true);
        return tv;
    }

    public static TextView makeSecondaryButton(Context ctx, String label) {
        TextView tv = new TextView(ctx);
        tv.setText(label);
        tv.setTextColor(PILL_SECONDARY_FG);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        tv.setGravity(Gravity.CENTER);
        tv.setSingleLine(true);
        tv.setEllipsize(TextUtils.TruncateAt.END);
        tv.setPadding(dp(ctx, 14), dp(ctx, 9), dp(ctx, 14), dp(ctx, 9));
        tv.setBackground(clickableRoundRect(ctx, 999, PILL_SECONDARY_BG, BORDER, 1f, false));
        tv.setClickable(true);
        tv.setFocusable(true);
        return tv;
    }

    public static TextView makePillBadge(Context ctx, String label, int bgColor, int fgColor) {
        TextView tv = new TextView(ctx);
        tv.setText(label);
        tv.setTextColor(fgColor);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f);
        tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        tv.setSingleLine(true);
        tv.setPadding(dp(ctx, 9), dp(ctx, 3.5f), dp(ctx, 9), dp(ctx, 3.5f));
        tv.setBackground(roundRect(ctx, 999, bgColor, 0, 0));
        return tv;
    }

    public static TextView makeChip(Context ctx, String label, boolean selected) {
        TextView tv = new TextView(ctx);
        tv.setText(label);
        tv.setSingleLine(true);
        tv.setGravity(Gravity.CENTER);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        tv.setPadding(dp(ctx, 13), dp(ctx, 7), dp(ctx, 13), dp(ctx, 7));
        styleChip(ctx, tv, selected);
        tv.setClickable(true);
        tv.setFocusable(true);
        return tv;
    }

    public static void styleChip(Context ctx, TextView tv, boolean selected) {
        if (selected) {
            tv.setTextColor(PILL_PRIMARY_FG);
            tv.setTypeface(Typeface.DEFAULT_BOLD);
            tv.setBackground(clickableRoundRect(ctx, 999, PILL_PRIMARY_BG, 0, 0, true));
        } else {
            tv.setTextColor(0xFFC5CCD9);
            tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            tv.setBackground(clickableRoundRect(ctx, 999, 0x16FFFFFF, 0x22FFFFFF, 1f, false));
        }
    }

    public static View makeDivider(Context ctx) {
        View v = new View(ctx);
        v.setBackgroundColor(BORDER_SUBTLE);
        v.setLayoutParams(new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Math.max(1, dp(ctx, 0.75f))));
        return v;
    }

    public static View makeHorizontalSpacer(Context ctx, float widthDp) {
        View v = new View(ctx);
        v.setLayoutParams(new LinearLayout.LayoutParams(dp(ctx, widthDp), 1));
        return v;
    }

    public static View makeVerticalSpacer(Context ctx, float heightDp) {
        View v = new View(ctx);
        v.setLayoutParams(new LinearLayout.LayoutParams(1, dp(ctx, heightDp)));
        return v;
    }

    // Crisp monochrome Notion-style vector icons drawn via Canvas (zero emoji clutter)
    public static final int ICON_HOME = 1;
    public static final int ICON_ICONS = 2;
    public static final int ICON_SHAPE = 3;
    public static final int ICON_REQUEST = 4;
    public static final int ICON_SEARCH = 5;
    public static final int ICON_CLOSE = 6;
    public static final int ICON_CHECK = 7;
    public static final int ICON_REFRESH = 8;

    public static Drawable vectorIcon(Context ctx, int iconType, int color, float sizeDp) {
        return new VectorDrawable(iconType, color, dp(ctx, sizeDp), dpf(ctx, 1.8f));
    }

    private static final class VectorDrawable extends Drawable {
        private final int type;
        private final int sizePx;
        private final Paint paint;
        private final RectF rf = new RectF();
        private final Path path = new Path();

        VectorDrawable(int type, int color, int sizePx, float strokeWidth) {
            this.type = type;
            this.sizePx = sizePx;
            this.paint = new Paint(Paint.ANTI_ALIAS_FLAG);
            this.paint.setColor(color);
            this.paint.setStyle(Paint.Style.STROKE);
            this.paint.setStrokeWidth(strokeWidth);
            this.paint.setStrokeCap(Paint.Cap.ROUND);
            this.paint.setStrokeJoin(Paint.Join.ROUND);
        }

        @Override
        public void draw(Canvas canvas) {
            Rect b = getBounds();
            float s = Math.min(b.width(), b.height());
            if (s <= 0f) s = sizePx;
            float ox = b.left + (b.width() - s) * 0.5f;
            float oy = b.top + (b.height() - s) * 0.5f;
            float u = s / 24f;
            path.reset();

            switch (type) {
                case ICON_HOME:
                    path.moveTo(ox + 3.5f * u, oy + 10.5f * u);
                    path.lineTo(ox + 12f * u, oy + 3.8f * u);
                    path.lineTo(ox + 20.5f * u, oy + 10.5f * u);
                    canvas.drawPath(path, paint);
                    path.reset();
                    path.moveTo(ox + 5.8f * u, oy + 9.2f * u);
                    path.lineTo(ox + 5.8f * u, oy + 19.5f * u);
                    path.lineTo(ox + 18.2f * u, oy + 19.5f * u);
                    path.lineTo(ox + 18.2f * u, oy + 9.2f * u);
                    canvas.drawPath(path, paint);
                    break;

                case ICON_ICONS:
                    float r = 2.2f * u;
                    rf.set(ox + 3.5f * u, oy + 3.5f * u, ox + 10.2f * u, oy + 10.2f * u);
                    canvas.drawRoundRect(rf, r, r, paint);
                    rf.set(ox + 13.8f * u, oy + 3.5f * u, ox + 20.5f * u, oy + 10.2f * u);
                    canvas.drawRoundRect(rf, r, r, paint);
                    rf.set(ox + 3.5f * u, oy + 13.8f * u, ox + 10.2f * u, oy + 20.5f * u);
                    canvas.drawRoundRect(rf, r, r, paint);
                    rf.set(ox + 13.8f * u, oy + 13.8f * u, ox + 20.5f * u, oy + 20.5f * u);
                    canvas.drawRoundRect(rf, r, r, paint);
                    break;

                case ICON_SHAPE:
                    rf.set(ox + 3.5f * u, oy + 4.5f * u, ox + 14.5f * u, oy + 15.5f * u);
                    canvas.drawRoundRect(rf, 3.6f * u, 3.6f * u, paint);
                    canvas.drawCircle(ox + 15.5f * u, oy + 14.8f * u, 5.2f * u, paint);
                    break;

                case ICON_REQUEST:
                    rf.set(ox + 4f * u, oy + 4f * u, ox + 20f * u, oy + 20f * u);
                    canvas.drawRoundRect(rf, 4f * u, 4f * u, paint);
                    canvas.drawLine(ox + 12f * u, oy + 8.3f * u, ox + 12f * u, oy + 15.7f * u, paint);
                    canvas.drawLine(ox + 8.3f * u, oy + 12f * u, ox + 15.7f * u, oy + 12f * u, paint);
                    break;

                case ICON_SEARCH:
                    canvas.drawCircle(ox + 10.5f * u, oy + 10.5f * u, 6.2f * u, paint);
                    canvas.drawLine(ox + 15.2f * u, oy + 15.2f * u, ox + 19.8f * u, oy + 19.8f * u, paint);
                    break;

                case ICON_CLOSE:
                    canvas.drawLine(ox + 6.5f * u, oy + 6.5f * u, ox + 17.5f * u, oy + 17.5f * u, paint);
                    canvas.drawLine(ox + 17.5f * u, oy + 6.5f * u, ox + 6.5f * u, oy + 17.5f * u, paint);
                    break;

                case ICON_CHECK:
                    path.moveTo(ox + 5.5f * u, oy + 12.2f * u);
                    path.lineTo(ox + 10f * u, oy + 16.8f * u);
                    path.lineTo(ox + 18.8f * u, oy + 7.5f * u);
                    canvas.drawPath(path, paint);
                    break;

                case ICON_REFRESH:
                    rf.set(ox + 4.5f * u, oy + 4.5f * u, ox + 19.5f * u, oy + 19.5f * u);
                    canvas.drawArc(rf, -55f, 295f, false, paint);
                    path.moveTo(ox + 16.2f * u, oy + 4.2f * u);
                    path.lineTo(ox + 19.6f * u, oy + 5.5f * u);
                    path.lineTo(ox + 18.2f * u, oy + 9.0f * u);
                    canvas.drawPath(path, paint);
                    break;

                default:
                    break;
            }
        }

        @Override public int getIntrinsicWidth() { return sizePx; }
        @Override public int getIntrinsicHeight() { return sizePx; }
        @Override public void setAlpha(int alpha) { paint.setAlpha(alpha); }
        @Override public void setColorFilter(ColorFilter cf) { paint.setColorFilter(cf); }
        @Override public int getOpacity() { return PixelFormat.TRANSLUCENT; }
    }
}
