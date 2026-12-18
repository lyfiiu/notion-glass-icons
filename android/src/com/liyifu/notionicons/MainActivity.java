package com.liyifu.notionicons;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.Insets;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.TextUtils;
import android.text.style.ForegroundColorSpan;
import android.text.style.StyleSpan;
import android.util.TypedValue;
import android.view.DisplayCutout;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.io.File;
import java.util.Locale;
import java.util.Set;

/**
 * Main companion Activity for Notion Glass Icons.
 * Pure Android SDK (API 26-35), Android 15 edge-to-edge safe, live CN/EN toggle,
 * 4-tab frosted dark liquid-glass UI, and launcher icon-picker support.
 */
public class MainActivity extends Activity implements AppHost {
    private static final String THEME_PARK_PKG = "com.samsung.android.themedesigner";
    private static final int[] TAB_ICONS_RES = {
            UiKit.ICON_HOME, UiKit.ICON_ICONS, UiKit.ICON_SHAPE, UiKit.ICON_REQUEST
    };

    private IconBitmapEngine bitmapEngine;
    private PackIndex packIndex;
    private UpdateChecker updateChecker;

    private boolean pickerMode;
    private String previewShape;
    private int currentTab = TAB_HOME;
    private File pendingInstallApk;

    private LinearLayout rootLayout;
    private LinearLayout topBar;
    private ImageView topAppIcon;
    private TextView topTitle;
    private TextView langTogglePill;
    private FrameLayout contentHolder;
    private LinearLayout bottomNavWrapper;
    private LinearLayout bottomNavBar;

    private final View[] tabIconBgs = new View[4];
    private final ImageView[] tabIcons = new ImageView[4];
    private final TextView[] tabLabels = new TextView[4];

    private HomeView homeView;
    private IconBrowserView iconBrowserView;
    private ShapeView shapeView;
    private IconRequestView iconRequestView;
    private AppHost.TabPage[] pages;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        Strings.setChinese(AppPrefs.isChinese(this));
        previewShape = AppPrefs.getPreviewShape(this);
        pickerMode = isIconPickerIntent(getIntent());

        bitmapEngine = new IconBitmapEngine(this);
        packIndex = new PackIndex(this);
        updateChecker = new UpdateChecker();
        packIndex.preloadAsync();

        configureEdgeToEdge();
        buildRootUi();
        setContentView(rootLayout);
        rootLayout.requestApplyInsets();
        applySystemBarAppearance();
        rootLayout.post(new Runnable() {
            @Override
            public void run() {
                if (!isFinishing() && !isDestroyed()) {
                    applySystemBarAppearance();
                }
            }
        });

        homeView = new HomeView(this);
        iconBrowserView = new IconBrowserView(this);
        shapeView = new ShapeView(this);
        iconRequestView = new IconRequestView(this);
        pages = new AppHost.TabPage[]{homeView, iconBrowserView, shapeView, iconRequestView};

        for (int i = 0; i < pages.length; i++) {
            View v = pages[i].getView();
            v.setVisibility(View.GONE);
            contentHolder.addView(v, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        }

        refreshTopAndBottomStrings();
        updateTopAppIcon(previewShape);
        switchToTab(pickerMode ? TAB_ICONS : TAB_HOME);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (pendingInstallApk != null) {
            File apk = pendingInstallApk;
            if (Build.VERSION.SDK_INT < 26 || getPackageManager().canRequestPackageInstalls()) {
                pendingInstallApk = null;
                UpdateChecker.installApk(this, apk, null);
            }
        }
        if (pages != null && currentTab >= 0 && currentTab < pages.length) {
            pages[currentTab].onShow();
        }
    }

    @Override
    public void onBackPressed() {
        if (!pickerMode && currentTab != TAB_HOME) {
            switchToTab(TAB_HOME);
            return;
        }
        super.onBackPressed();
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        if (iconBrowserView != null) {
            iconBrowserView.updateGridColumns();
        }
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (homeView != null) homeView.shutdown();
        if (shapeView != null) shapeView.shutdown();
        if (iconBrowserView != null) iconBrowserView.shutdown();
        if (iconRequestView != null) iconRequestView.shutdown();
        if (bitmapEngine != null) bitmapEngine.shutdown();
        if (packIndex != null) packIndex.shutdown();
        if (updateChecker != null) updateChecker.shutdown();
    }

    private void configureEdgeToEdge() {
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        w.setStatusBarColor(Color.TRANSPARENT);
        w.setNavigationBarColor(Color.TRANSPARENT);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams lp = w.getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            w.setAttributes(lp);
        }
        if (Build.VERSION.SDK_INT >= 29) {
            w.setNavigationBarContrastEnforced(false);
            w.setStatusBarContrastEnforced(false);
        }
        if (Build.VERSION.SDK_INT >= 30) {
            w.setDecorFitsSystemWindows(false);
        } else {
            w.getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
    }

    private void applySystemBarAppearance() {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller != null) {
                controller.setSystemBarsAppearance(0,
                        WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS
                                | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS);
            }
        }
    }

    private void buildRootUi() {
        rootLayout = new LinearLayout(this);
        rootLayout.setOrientation(LinearLayout.VERTICAL);
        rootLayout.setBackgroundColor(UiKit.BG);
        rootLayout.setFocusable(true);
        rootLayout.setFocusableInTouchMode(true);

        // Top glass header bar
        LinearLayout topWrapper = new LinearLayout(this);
        topWrapper.setOrientation(LinearLayout.VERTICAL);
        topWrapper.setBackgroundColor(UiKit.BG_BAR);

        topBar = new LinearLayout(this);
        topBar.setOrientation(LinearLayout.HORIZONTAL);
        topBar.setGravity(Gravity.CENTER_VERTICAL);
        topBar.setPadding(UiKit.dp(this, 16), UiKit.dp(this, 12), UiKit.dp(this, 16), UiKit.dp(this, 10));

        topAppIcon = new ImageView(this);
        topAppIcon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        LinearLayout.LayoutParams iconLp = new LinearLayout.LayoutParams(UiKit.dp(this, 28), UiKit.dp(this, 28));
        iconLp.rightMargin = UiKit.dp(this, 10);
        topBar.addView(topAppIcon, iconLp);

        topTitle = new TextView(this);
        topTitle.setTextColor(UiKit.TEXT_PRIMARY);
        topTitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 17f);
        topTitle.setTypeface(Typeface.DEFAULT_BOLD);
        topTitle.setSingleLine(true);
        topTitle.setEllipsize(TextUtils.TruncateAt.END);
        topBar.addView(topTitle, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        // One-tap CN / EN toggle pill
        langTogglePill = new TextView(this);
        langTogglePill.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        langTogglePill.setGravity(Gravity.CENTER);
        langTogglePill.setPadding(UiKit.dp(this, 12), UiKit.dp(this, 6), UiKit.dp(this, 12), UiKit.dp(this, 6));
        langTogglePill.setBackground(UiKit.clickableRoundRect(this, 999, 0x1CFFFFFF, UiKit.BORDER, 1f, false));
        langTogglePill.setClickable(true);
        langTogglePill.setFocusable(true);
        langTogglePill.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                AppPrefs.toggleLanguage(MainActivity.this);
                refreshAllStringsLive();
            }
        });
        topBar.addView(langTogglePill);

        topWrapper.addView(topBar, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        topWrapper.addView(UiKit.makeDivider(this));
        rootLayout.addView(topWrapper, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        // Active tab content holder
        contentHolder = new FrameLayout(this);
        rootLayout.addView(contentHolder, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        // Frosted dark glass 4-tab bottom navigation bar
        bottomNavWrapper = new LinearLayout(this);
        bottomNavWrapper.setOrientation(LinearLayout.VERTICAL);
        bottomNavWrapper.setBackgroundColor(UiKit.BG_BAR);
        bottomNavWrapper.addView(UiKit.makeDivider(this));

        bottomNavBar = new LinearLayout(this);
        bottomNavBar.setOrientation(LinearLayout.HORIZONTAL);
        bottomNavBar.setPadding(UiKit.dp(this, 8), UiKit.dp(this, 7), UiKit.dp(this, 8), UiKit.dp(this, 7));

        for (int i = 0; i < 4; i++) {
            final int tabIdx = i;
            LinearLayout item = new LinearLayout(this);
            item.setOrientation(LinearLayout.VERTICAL);
            item.setGravity(Gravity.CENTER);
            item.setPadding(UiKit.dp(this, 4), UiKit.dp(this, 2), UiKit.dp(this, 4), UiKit.dp(this, 2));
            item.setClickable(true);
            item.setFocusable(true);
            item.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) { switchToTab(tabIdx); }
            });

            FrameLayout pillBg = new FrameLayout(this);
            ImageView iv = new ImageView(this);
            iv.setScaleType(ImageView.ScaleType.CENTER);
            pillBg.addView(iv, new FrameLayout.LayoutParams(
                    UiKit.dp(this, 20), UiKit.dp(this, 20), Gravity.CENTER));
            item.addView(pillBg, new LinearLayout.LayoutParams(UiKit.dp(this, 52), UiKit.dp(this, 28)));

            TextView lbl = new TextView(this);
            lbl.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f);
            lbl.setSingleLine(true);
            lbl.setGravity(Gravity.CENTER);
            lbl.setPadding(0, UiKit.dp(this, 3), 0, 0);
            item.addView(lbl);

            tabIconBgs[i] = pillBg;
            tabIcons[i] = iv;
            tabLabels[i] = lbl;
            bottomNavBar.addView(item, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        }

        bottomNavWrapper.addView(bottomNavBar, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        rootLayout.addView(bottomNavWrapper, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        // Android 15 (API 35) & API 26-34 edge-to-edge WindowInsets handler
        rootLayout.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override
            public WindowInsets onApplyWindowInsets(View v, WindowInsets insets) {
                int top;
                int bottom;
                int left;
                int right;
                int imeBottom = 0;
                boolean imeVisible = false;

                if (Build.VERSION.SDK_INT >= 30) {
                    Insets sys = insets.getInsets(
                            WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                    Insets ime = insets.getInsets(WindowInsets.Type.ime());
                    top = sys.top;
                    bottom = sys.bottom;
                    left = sys.left;
                    right = sys.right;
                    imeBottom = ime.bottom;
                    imeVisible = imeBottom > bottom;
                } else {
                    top = insets.getSystemWindowInsetTop();
                    bottom = insets.getSystemWindowInsetBottom();
                    left = insets.getSystemWindowInsetLeft();
                    right = insets.getSystemWindowInsetRight();
                    if (Build.VERSION.SDK_INT >= 28) {
                        DisplayCutout cutout = insets.getDisplayCutout();
                        if (cutout != null) {
                            top = Math.max(top, cutout.getSafeInsetTop());
                            left = Math.max(left, cutout.getSafeInsetLeft());
                            right = Math.max(right, cutout.getSafeInsetRight());
                        }
                    }
                    // Heuristic on API 26-29: large bottom inset indicates soft keyboard open
                    if (bottom > UiKit.dp(MainActivity.this, 120)) {
                        imeVisible = true;
                        imeBottom = bottom;
                    }
                }

                int padH = UiKit.dp(MainActivity.this, 16);
                topBar.setPadding(left + padH, top + UiKit.dp(MainActivity.this, 10),
                        right + padH, UiKit.dp(MainActivity.this, 10));

                if (imeVisible) {
                    bottomNavWrapper.setVisibility(View.GONE);
                    contentHolder.setPadding(left, 0, right, imeBottom);
                } else {
                    bottomNavWrapper.setVisibility(View.VISIBLE);
                    contentHolder.setPadding(left, 0, right, 0);
                    bottomNavBar.setPadding(
                            left + UiKit.dp(MainActivity.this, 8),
                            UiKit.dp(MainActivity.this, 7),
                            right + UiKit.dp(MainActivity.this, 8),
                            bottom + UiKit.dp(MainActivity.this, 7));
                }
                return Build.VERSION.SDK_INT >= 30
                        ? WindowInsets.CONSUMED : insets.consumeSystemWindowInsets();
            }
        });
    }

    private void refreshAllStringsLive() {
        refreshTopAndBottomStrings();
        if (pages != null) {
            for (int i = 0; i < pages.length; i++) {
                pages[i].refreshStrings();
            }
        }
    }

    private void refreshTopAndBottomStrings() {
        topTitle.setText(pickerMode ? Strings.pickerTitle() : Strings.appTitle());
        renderLangTogglePill();
        tabLabels[TAB_HOME].setText(Strings.tabHome());
        tabLabels[TAB_ICONS].setText(Strings.tabIcons());
        tabLabels[TAB_SHAPE].setText(Strings.tabShape());
        tabLabels[TAB_REQUEST].setText(Strings.tabRequest());
        updateBottomNavSelection();
    }

    private void renderLangTogglePill() {
        boolean zh = Strings.isChinese();
        SpannableStringBuilder ssb = new SpannableStringBuilder("中 / EN");
        int active = UiKit.TEXT_PRIMARY;
        int muted = UiKit.TEXT_MUTED;
        ssb.setSpan(new ForegroundColorSpan(zh ? active : muted), 0, 1, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        if (zh) ssb.setSpan(new StyleSpan(Typeface.BOLD), 0, 1, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        ssb.setSpan(new ForegroundColorSpan(0x55FFFFFF), 1, 4, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        ssb.setSpan(new ForegroundColorSpan(zh ? muted : active), 4, 6, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        if (!zh) ssb.setSpan(new StyleSpan(Typeface.BOLD), 4, 6, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        langTogglePill.setText(ssb);
    }

    private void updateBottomNavSelection() {
        for (int i = 0; i < 4; i++) {
            boolean active = (i == currentTab);
            tabIconBgs[i].setBackground(active
                    ? UiKit.roundRect(this, 999, 0x24FFFFFF, UiKit.BORDER_SUBTLE, 1f) : null);
            tabIcons[i].setImageDrawable(UiKit.vectorIcon(
                    this, TAB_ICONS_RES[i], active ? UiKit.TEXT_PRIMARY : UiKit.TEXT_MUTED, 19));
            tabLabels[i].setTextColor(active ? UiKit.TEXT_PRIMARY : UiKit.TEXT_MUTED);
            tabLabels[i].setTypeface(active ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
        }
    }

    private void updateTopAppIcon(String shape) {
        String iconName = bitmapEngine.getDrawableId("notion_glass") != 0 ? "notion_glass" : "ic_pack";
        bitmapEngine.loadPackIconAsync(topAppIcon, iconName, shape);
    }

    private static boolean isIconPickerIntent(Intent intent) {
        if (intent == null) return false;
        String action = intent.getAction();
        if (action != null) {
            String u = action.toUpperCase(Locale.US);
            if (u.contains("PICK_ICON") || u.contains("ACTION_ICON") || u.contains("ICON_PICKER")) {
                return true;
            }
        }
        Set<String> cats = intent.getCategories();
        if (cats != null) {
            for (String c : cats) {
                String u = c.toUpperCase(Locale.US);
                if (u.contains("PICK_ICON") || u.contains("ICON_PICKER")) {
                    return true;
                }
            }
        }
        return false;
    }

    // ---- AppHost Implementation ----

    @Override public Activity getActivity() { return this; }
    @Override public IconBitmapEngine getBitmapEngine() { return bitmapEngine; }
    @Override public PackIndex getPackIndex() { return packIndex; }
    @Override public UpdateChecker getUpdateChecker() { return updateChecker; }
    @Override public String getPreviewShape() { return previewShape; }
    @Override public boolean isPickerMode() { return pickerMode; }

    @Override
    public void setPreviewShape(String shape) {
        String norm = AppPrefs.SHAPE_CIRCLE.equals(shape) ? AppPrefs.SHAPE_CIRCLE : AppPrefs.SHAPE_SQUIRCLE;
        if (norm.equals(previewShape)) return;
        previewShape = norm;
        AppPrefs.setPreviewShape(this, norm);
        updateTopAppIcon(norm);
        if (pages != null) {
            for (int i = 0; i < pages.length; i++) {
                pages[i].onShapeChanged(norm);
            }
        }
    }

    @Override
    public void deliverPickedIcon(String drawableName, String shape) {
        Bitmap bmp = bitmapEngine.renderBitmapForPicker(drawableName, shape);
        if (bmp == null) {
            setResult(RESULT_CANCELED);
            finish();
            return;
        }
        Intent result = new Intent();
        result.putExtra("icon", bmp);
        result.putExtra(Intent.EXTRA_SHORTCUT_ICON, bmp);
        result.putExtra("icon_name", drawableName);
        setResult(RESULT_OK, result);
        finish();
    }

    @Override
    public void switchToTab(int tabIndex) {
        if (tabIndex < 0 || tabIndex >= 4 || pages == null) return;
        hideKeyboard();
        currentTab = tabIndex;
        for (int i = 0; i < pages.length; i++) {
            pages[i].getView().setVisibility(i == tabIndex ? View.VISIBLE : View.GONE);
        }
        updateBottomNavSelection();
        pages[tabIndex].onShow();
    }

    private void hideKeyboard() {
        View focused = getCurrentFocus();
        if (focused != null) {
            focused.clearFocus();
            InputMethodManager imm = (InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE);
            if (imm != null) {
                imm.hideSoftInputFromWindow(focused.getWindowToken(), 0);
            }
        }
        if (rootLayout != null) {
            rootLayout.requestFocus();
        }
    }

    @Override
    public void openUrl(String url) {
        try {
            Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(intent);
        } catch (Throwable t) {
            Toast.makeText(this, Strings.browserOpenFailed(), Toast.LENGTH_SHORT).show();
        }
    }

    @Override
    public boolean isThemeParkInstalled() {
        try {
            return getPackageManager().getLaunchIntentForPackage(THEME_PARK_PKG) != null;
        } catch (Throwable ignored) {
            return false;
        }
    }

    @Override
    public void openThemePark() {
        try {
            Intent launch = getPackageManager().getLaunchIntentForPackage(THEME_PARK_PKG);
            if (launch != null) {
                launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(launch);
            } else {
                Toast.makeText(this, Strings.themeParkNotFound(), Toast.LENGTH_LONG).show();
            }
        } catch (Throwable t) {
            Toast.makeText(this, Strings.themeParkNotFound(), Toast.LENGTH_LONG).show();
        }
    }

    @Override
    public void installDownloadedApk(File apkFile) {
        UpdateChecker.installApk(this, apkFile, new UpdateChecker.PendingInstallHandler() {
            @Override
            public void onPendingInstallPermission(File pendingFile) {
                pendingInstallApk = pendingFile;
            }
        });
    }
}
