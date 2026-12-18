package com.liyifu.notionicons;

import android.app.Dialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.os.Handler;
import android.os.Looper;
import android.text.Editable;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.util.DisplayMetrics;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.inputmethod.EditorInfo;
import android.widget.AdapterView;
import android.widget.BaseAdapter;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.GridView;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Icons Tab: 60fps virtualized 4-column (6-col tablet) GridView over all 20,691 icons,
 * instant live search, category chips (All / Installed / Featured / Calendar), live shape preview,
 * rich dark-glass detail dialog, and full launcher ACTION_PICK_ICON support.
 */
public final class IconBrowserView implements AppHost.TabPage {
    private static final int CAT_ALL = 0;
    private static final int CAT_INSTALLED = 1;
    private static final int CAT_FEATURED = 2;
    private static final int CAT_CALENDAR = 3;

    private final AppHost host;
    private final Context ctx;
    private final LinearLayout root;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final ExecutorService filterExecutor = Executors.newSingleThreadExecutor();
    private final AtomicInteger filterSeq = new AtomicInteger(0);

    private TextView pickerBanner;
    private EditText searchInput;
    private ImageView btnClearSearch;
    private TextView chipAll;
    private TextView chipInstalled;
    private TextView chipFeatured;
    private TextView chipCalendar;
    private TextView countLine;
    private TextView previewShapePill;
    private GridView gridView;
    private TextView loadingText;
    private LinearLayout emptyBox;
    private TextView emptyText;
    private TextView btnClearFilter;

    private final IconGridAdapter adapter;
    private List<PackIndex.IconEntry> allIcons = Collections.emptyList();
    private List<PackIndex.IconEntry> filteredIcons = Collections.emptyList();
    private Set<String> installedDrawables = Collections.emptySet();

    private int totalCount = BuildInfo.ICON_COUNT;
    private int featuredCount = 0;
    private int calendarCount = 0;
    private int installedCount = 0;

    private int activeCategory = CAT_ALL;
    private String searchQuery = "";
    private String previewShape;
    private boolean dataLoaded;

    private final Runnable debouncedFilter = new Runnable() {
        @Override
        public void run() {
            applyFilterAsync();
        }
    };

    public IconBrowserView(AppHost host) {
        this.host = host;
        this.ctx = host.getActivity();
        this.previewShape = host.getPreviewShape();
        this.adapter = new IconGridAdapter();
        this.root = buildUi();
        refreshStrings();
        loadData();
    }

    private LinearLayout buildUi() {
        LinearLayout container = new LinearLayout(ctx);
        container.setOrientation(LinearLayout.VERTICAL);

        // Optional launcher picker mode banner
        pickerBanner = new TextView(ctx);
        pickerBanner.setTextColor(UiKit.INFO_FG);
        pickerBanner.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        pickerBanner.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        pickerBanner.setBackgroundColor(UiKit.INFO_BG);
        pickerBanner.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 9), UiKit.dp(ctx, 16), UiKit.dp(ctx, 9));
        pickerBanner.setVisibility(host.isPickerMode() ? View.VISIBLE : View.GONE);
        container.addView(pickerBanner, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        // Pinned top controls
        LinearLayout topPanel = new LinearLayout(ctx);
        topPanel.setOrientation(LinearLayout.VERTICAL);
        topPanel.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 10), UiKit.dp(ctx, 16), UiKit.dp(ctx, 6));

        // Search box
        LinearLayout searchBar = new LinearLayout(ctx);
        searchBar.setOrientation(LinearLayout.HORIZONTAL);
        searchBar.setGravity(Gravity.CENTER_VERTICAL);
        searchBar.setBackground(UiKit.roundRect(ctx, 14, UiKit.INPUT_BG, UiKit.BORDER, 1f));
        searchBar.setPadding(UiKit.dp(ctx, 12), 0, UiKit.dp(ctx, 8), 0);

        ImageView searchIcon = new ImageView(ctx);
        searchIcon.setImageDrawable(UiKit.vectorIcon(ctx, UiKit.ICON_SEARCH, UiKit.TEXT_MUTED, 18));
        searchBar.addView(searchIcon, new LinearLayout.LayoutParams(UiKit.dp(ctx, 20), UiKit.dp(ctx, 20)));

        searchInput = new EditText(ctx);
        searchInput.setBackground(null);
        searchInput.setTextColor(UiKit.TEXT_PRIMARY);
        searchInput.setHintTextColor(UiKit.TEXT_MUTED);
        searchInput.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
        searchInput.setSingleLine(true);
        searchInput.setImeOptions(EditorInfo.IME_ACTION_SEARCH);
        searchInput.setPadding(UiKit.dp(ctx, 10), UiKit.dp(ctx, 10), UiKit.dp(ctx, 8), UiKit.dp(ctx, 10));
        searchInput.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                searchQuery = s != null ? s.toString().trim() : "";
                btnClearSearch.setVisibility(searchQuery.isEmpty() ? View.GONE : View.VISIBLE);
                mainHandler.removeCallbacks(debouncedFilter);
                mainHandler.postDelayed(debouncedFilter, 120L);
            }
        });
        searchBar.addView(searchInput, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnClearSearch = new ImageView(ctx);
        btnClearSearch.setImageDrawable(UiKit.vectorIcon(ctx, UiKit.ICON_CLOSE, UiKit.TEXT_SECONDARY, 16));
        btnClearSearch.setPadding(UiKit.dp(ctx, 6), UiKit.dp(ctx, 6), UiKit.dp(ctx, 6), UiKit.dp(ctx, 6));
        btnClearSearch.setVisibility(View.GONE);
        btnClearSearch.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { searchInput.setText(""); }
        });
        searchBar.addView(btnClearSearch, new LinearLayout.LayoutParams(UiKit.dp(ctx, 30), UiKit.dp(ctx, 30)));

        topPanel.addView(searchBar, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, UiKit.dp(ctx, 44)));

        // Scrollable category chips
        HorizontalScrollView hsv = new HorizontalScrollView(ctx);
        hsv.setHorizontalScrollBarEnabled(false);
        LinearLayout chipsRow = new LinearLayout(ctx);
        chipsRow.setOrientation(LinearLayout.HORIZONTAL);
        chipsRow.setPadding(0, UiKit.dp(ctx, 10), 0, UiKit.dp(ctx, 2));

        chipAll = addCategoryChip(chipsRow, CAT_ALL);
        chipsRow.addView(UiKit.makeHorizontalSpacer(ctx, 7));
        chipInstalled = addCategoryChip(chipsRow, CAT_INSTALLED);
        chipsRow.addView(UiKit.makeHorizontalSpacer(ctx, 7));
        chipFeatured = addCategoryChip(chipsRow, CAT_FEATURED);
        chipsRow.addView(UiKit.makeHorizontalSpacer(ctx, 7));
        chipCalendar = addCategoryChip(chipsRow, CAT_CALENDAR);

        hsv.addView(chipsRow);
        topPanel.addView(hsv, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        // Count & live shape quick-toggle row
        LinearLayout metaRow = new LinearLayout(ctx);
        metaRow.setOrientation(LinearLayout.HORIZONTAL);
        metaRow.setGravity(Gravity.CENTER_VERTICAL);
        metaRow.setPadding(UiKit.dp(ctx, 2), UiKit.dp(ctx, 8), UiKit.dp(ctx, 2), UiKit.dp(ctx, 2));

        countLine = new TextView(ctx);
        countLine.setTextColor(UiKit.TEXT_MUTED);
        countLine.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        metaRow.addView(countLine, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        previewShapePill = UiKit.makePillBadge(ctx, "", 0x1EFFFFFF, UiKit.TEXT_PRIMARY);
        previewShapePill.setClickable(true);
        previewShapePill.setFocusable(true);
        previewShapePill.setBackground(UiKit.clickableRoundRect(ctx, 999, 0x1CFFFFFF, UiKit.BORDER, 1f, false));
        previewShapePill.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                String next = AppPrefs.SHAPE_CIRCLE.equals(previewShape)
                        ? AppPrefs.SHAPE_SQUIRCLE : AppPrefs.SHAPE_CIRCLE;
                host.setPreviewShape(next);
            }
        });
        metaRow.addView(previewShapePill);
        topPanel.addView(metaRow);

        container.addView(topPanel);

        // Content FrameLayout (GridView + Loading + Empty)
        FrameLayout contentFrame = new FrameLayout(ctx);

        gridView = new GridView(ctx);
        DisplayMetrics dm = ctx.getResources().getDisplayMetrics();
        float widthDp = dm.widthPixels / dm.density;
        gridView.setNumColumns(widthDp >= 600f ? 6 : 4);
        gridView.setStretchMode(GridView.STRETCH_COLUMN_WIDTH);
        gridView.setHorizontalSpacing(UiKit.dp(ctx, 6));
        gridView.setVerticalSpacing(UiKit.dp(ctx, 10));
        gridView.setPadding(UiKit.dp(ctx, 12), UiKit.dp(ctx, 6), UiKit.dp(ctx, 12), UiKit.dp(ctx, 18));
        gridView.setClipToPadding(false);
        gridView.setSelector(new ColorDrawable(Color.TRANSPARENT));
        gridView.setFastScrollEnabled(true);
        gridView.setAdapter(adapter);
        gridView.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            @Override
            public void onItemClick(AdapterView<?> parent, View view, int position, long id) {
                if (position >= 0 && position < filteredIcons.size()) {
                    showIconDetailDialog(filteredIcons.get(position));
                }
            }
        });
        contentFrame.addView(gridView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        loadingText = new TextView(ctx);
        loadingText.setTextColor(UiKit.TEXT_SECONDARY);
        loadingText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
        loadingText.setGravity(Gravity.CENTER);
        contentFrame.addView(loadingText, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        emptyBox = new LinearLayout(ctx);
        emptyBox.setOrientation(LinearLayout.VERTICAL);
        emptyBox.setGravity(Gravity.CENTER);
        emptyBox.setPadding(UiKit.dp(ctx, 24), UiKit.dp(ctx, 24), UiKit.dp(ctx, 24), UiKit.dp(ctx, 24));
        emptyBox.setVisibility(View.GONE);

        emptyText = new TextView(ctx);
        emptyText.setTextColor(UiKit.TEXT_SECONDARY);
        emptyText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
        emptyText.setGravity(Gravity.CENTER);
        emptyBox.addView(emptyText);

        btnClearFilter = UiKit.makeSecondaryButton(ctx, "");
        btnClearFilter.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                activeCategory = CAT_ALL;
                searchInput.setText("");
                updateChipsUi();
                applyFilterAsync();
            }
        });
        LinearLayout.LayoutParams cfLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        cfLp.topMargin = UiKit.dp(ctx, 12);
        emptyBox.addView(btnClearFilter, cfLp);

        contentFrame.addView(emptyBox, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        container.addView(contentFrame, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        return container;
    }

    private TextView addCategoryChip(LinearLayout parent, final int category) {
        TextView chip = UiKit.makeChip(ctx, "", category == activeCategory);
        chip.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (activeCategory != category) {
                    activeCategory = category;
                    updateChipsUi();
                    applyFilterAsync();
                }
            }
        });
        parent.addView(chip);
        return chip;
    }

    private void loadData() {
        host.getPackIndex().loadIconsAsync(new PackIndex.IconsReadyListener() {
            @Override
            public void onIconsReady(List<PackIndex.IconEntry> icons) {
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                allIcons = icons;
                totalCount = icons.size();
                int feat = 0;
                int cal = 0;
                for (int i = 0; i < icons.size(); i++) {
                    String cat = icons.get(i).category;
                    if ("featured".equals(cat)) feat++;
                    else if ("calendar".equals(cat)) cal++;
                }
                featuredCount = feat;
                calendarCount = cal;
                dataLoaded = true;
                loadingText.setVisibility(View.GONE);
                searchInput.setHint(Strings.iconsSearchHint(totalCount));
                updateChipsUi();
                applyFilterAsync();
            }
        });

        host.getPackIndex().loadInstalledAppsAsync(false, new PackIndex.InstalledReadyListener() {
            @Override
            public void onInstalledReady(List<PackIndex.InstalledApp> apps, Set<String> drawables) {
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                installedDrawables = drawables;
                installedCount = drawables.size();
                updateChipsUi();
                if (activeCategory == CAT_INSTALLED || !searchQuery.isEmpty()) {
                    applyFilterAsync();
                } else if (dataLoaded) {
                    adapter.notifyDataSetChanged();
                }
            }
        });
    }

    private void updateChipsUi() {
        chipAll.setText(Strings.catAll() + " (" + Strings.fmtInt(totalCount) + ")");
        chipInstalled.setText(Strings.catInstalled()
                + (installedCount > 0 ? " (" + Strings.fmtInt(installedCount) + ")" : ""));
        chipFeatured.setText(Strings.catFeatured()
                + (featuredCount > 0 ? " (" + Strings.fmtInt(featuredCount) + ")" : ""));
        chipCalendar.setText(Strings.catCalendar()
                + (calendarCount > 0 ? " (" + Strings.fmtInt(calendarCount) + ")" : ""));

        UiKit.styleChip(ctx, chipAll, activeCategory == CAT_ALL);
        UiKit.styleChip(ctx, chipInstalled, activeCategory == CAT_INSTALLED);
        UiKit.styleChip(ctx, chipFeatured, activeCategory == CAT_FEATURED);
        UiKit.styleChip(ctx, chipCalendar, activeCategory == CAT_CALENDAR);
    }

    private void applyFilterAsync() {
        if (!dataLoaded) return;
        final int seq = filterSeq.incrementAndGet();
        final List<PackIndex.IconEntry> source = allIcons;
        final Set<String> inst = installedDrawables;
        final int cat = activeCategory;
        final String query = searchQuery.toLowerCase(Locale.ROOT);
        final PackIndex index = host.getPackIndex();

        if (filterExecutor.isShutdown()) return;
        filterExecutor.execute(new Runnable() {
            @Override
            public void run() {
                List<PackIndex.IconEntry> result;
                if (cat == CAT_ALL && query.isEmpty()) {
                    result = source;
                } else {
                    ArrayList<PackIndex.IconEntry> out = new ArrayList<PackIndex.IconEntry>(
                            cat == CAT_ALL ? 256 : 512);
                    for (int i = 0; i < source.size(); i++) {
                        if (filterSeq.get() != seq) return;
                        PackIndex.IconEntry e = source.get(i);
                        if (cat == CAT_INSTALLED && !inst.contains(e.drawable)) continue;
                        if (cat == CAT_FEATURED && !"featured".equals(e.category)) continue;
                        if (cat == CAT_CALENDAR && !"calendar".equals(e.category)) continue;

                        if (!query.isEmpty()) {
                            boolean match = e.searchKey.contains(query);
                            if (!match) {
                                String instLabel = index.getInstalledLabelForDrawable(e.drawable);
                                if (instLabel != null && instLabel.toLowerCase(Locale.ROOT).contains(query)) {
                                    match = true;
                                }
                            }
                            if (!match) continue;
                        }
                        out.add(e);
                    }
                    result = out;
                }

                final List<PackIndex.IconEntry> finalRes = result;
                mainHandler.post(new Runnable() {
                    @Override
                    public void run() {
                        if (filterSeq.get() != seq) return;
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        filteredIcons = finalRes;
                        adapter.notifyDataSetChanged();
                        countLine.setText(Strings.iconsCountLine(finalRes.size()));
                        boolean isEmpty = finalRes.isEmpty();
                        emptyBox.setVisibility(isEmpty ? View.VISIBLE : View.GONE);
                        gridView.setVisibility(isEmpty ? View.GONE : View.VISIBLE);
                    }
                });
            }
        });
    }

    private String displayLabel(PackIndex.IconEntry e) {
        String instLabel = host.getPackIndex().getInstalledLabelForDrawable(e.drawable);
        if (instLabel != null && !instLabel.isEmpty()) return instLabel;
        if (e.label != null && !e.label.isEmpty()) return e.label;
        return prettifyDrawable(e.drawable);
    }

    private static String prettifyDrawable(String name) {
        if (name == null || name.isEmpty()) return "";
        String s = name.replace('_', ' ');
        return Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    private void showIconDetailDialog(final PackIndex.IconEntry entry) {
        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
        final Dialog dialog = new Dialog(ctx);
        dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);
        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
        }

        final String[] dialogShape = {previewShape};

        LinearLayout card = UiKit.makeGlassCard(ctx, 24, 20, 20);
        card.setGravity(Gravity.CENTER_HORIZONTAL);
        card.setMinimumWidth(UiKit.dp(ctx, 300));

        // Large icon preview
        final ImageView previewIv = new ImageView(ctx);
        previewIv.setScaleType(ImageView.ScaleType.FIT_CENTER);
        LinearLayout.LayoutParams pvLp = new LinearLayout.LayoutParams(UiKit.dp(ctx, 112), UiKit.dp(ctx, 112));
        pvLp.topMargin = UiKit.dp(ctx, 4);
        card.addView(previewIv, pvLp);
        host.getBitmapEngine().loadPackIconAsync(previewIv, entry.drawable, dialogShape[0]);

        // Inline Squircle / Circle preview toggle inside dialog
        LinearLayout toggleRow = new LinearLayout(ctx);
        toggleRow.setOrientation(LinearLayout.HORIZONTAL);
        toggleRow.setGravity(Gravity.CENTER);
        toggleRow.setBackground(UiKit.roundRect(ctx, 999, UiKit.CARD_SUBTLE, UiKit.BORDER_SUBTLE, 1f));
        toggleRow.setPadding(UiKit.dp(ctx, 3), UiKit.dp(ctx, 3), UiKit.dp(ctx, 3), UiKit.dp(ctx, 3));
        LinearLayout.LayoutParams trLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        trLp.topMargin = UiKit.dp(ctx, 12);

        final TextView pillSq = UiKit.makeChip(ctx, Strings.shapeShort(AppPrefs.SHAPE_SQUIRCLE),
                AppPrefs.SHAPE_SQUIRCLE.equals(dialogShape[0]));
        pillSq.setPadding(UiKit.dp(ctx, 14), UiKit.dp(ctx, 5), UiKit.dp(ctx, 14), UiKit.dp(ctx, 5));
        final TextView pillCi = UiKit.makeChip(ctx, Strings.shapeShort(AppPrefs.SHAPE_CIRCLE),
                AppPrefs.SHAPE_CIRCLE.equals(dialogShape[0]));
        pillCi.setPadding(UiKit.dp(ctx, 14), UiKit.dp(ctx, 5), UiKit.dp(ctx, 14), UiKit.dp(ctx, 5));

        View.OnClickListener shapeToggleClick = new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                dialogShape[0] = (v == pillCi) ? AppPrefs.SHAPE_CIRCLE : AppPrefs.SHAPE_SQUIRCLE;
                UiKit.styleChip(ctx, pillSq, AppPrefs.SHAPE_SQUIRCLE.equals(dialogShape[0]));
                UiKit.styleChip(ctx, pillCi, AppPrefs.SHAPE_CIRCLE.equals(dialogShape[0]));
                host.getBitmapEngine().loadPackIconAsync(previewIv, entry.drawable, dialogShape[0]);
            }
        };
        pillSq.setOnClickListener(shapeToggleClick);
        pillCi.setOnClickListener(shapeToggleClick);
        toggleRow.addView(pillSq);
        toggleRow.addView(UiKit.makeHorizontalSpacer(ctx, 4));
        toggleRow.addView(pillCi);
        card.addView(toggleRow, trLp);

        // Title + badges
        TextView title = new TextView(ctx);
        title.setText(displayLabel(entry));
        title.setTextColor(UiKit.TEXT_PRIMARY);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 17.5f);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setGravity(Gravity.CENTER);
        title.setPadding(0, UiKit.dp(ctx, 12), 0, UiKit.dp(ctx, 6));
        card.addView(title);

        LinearLayout badges = new LinearLayout(ctx);
        badges.setOrientation(LinearLayout.HORIZONTAL);
        badges.setGravity(Gravity.CENTER);
        badges.addView(UiKit.makePillBadge(ctx, Strings.detailCategoryName(entry.category),
                0x20FFFFFF, UiKit.TEXT_SECONDARY));
        if (installedDrawables.contains(entry.drawable)) {
            badges.addView(UiKit.makeHorizontalSpacer(ctx, 6));
            badges.addView(UiKit.makePillBadge(ctx, Strings.detailInstalledBadge(),
                    UiKit.SUCCESS_BG, UiKit.SUCCESS_FG));
        }
        card.addView(badges);

        // Metadata glass well
        LinearLayout infoBox = new LinearLayout(ctx);
        infoBox.setOrientation(LinearLayout.VERTICAL);
        infoBox.setBackground(UiKit.roundRect(ctx, 14, UiKit.CARD_SUBTLE, UiKit.BORDER_SUBTLE, 1f));
        infoBox.setPadding(UiKit.dp(ctx, 12), UiKit.dp(ctx, 10), UiKit.dp(ctx, 12), UiKit.dp(ctx, 10));
        LinearLayout.LayoutParams ibLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        ibLp.topMargin = UiKit.dp(ctx, 14);

        addDetailField(infoBox, Strings.detailDrawable(), entry.drawable, true);
        infoBox.addView(UiKit.makeVerticalSpacer(ctx, 8));

        List<String> pkgs = host.getPackIndex().getPackagesForDrawable(entry.drawable);
        String pkgSummary;
        if (!pkgs.isEmpty()) {
            StringBuilder sb = new StringBuilder();
            Set<String> instPkgs = host.getPackIndex().getInstalledPackages();
            int shown = Math.min(pkgs.size(), 5);
            for (int i = 0; i < shown; i++) {
                if (i > 0) sb.append('\n');
                String p = pkgs.get(i);
                sb.append(p);
                if (instPkgs.contains(p)) {
                    sb.append("  [").append(Strings.detailInstalledBadge()).append("]");
                }
            }
            if (pkgs.size() > shown) {
                sb.append("\n+").append(pkgs.size() - shown).append(" more");
            }
            pkgSummary = sb.toString();
        } else if (entry.samplePkg != null && !entry.samplePkg.isEmpty()) {
            pkgSummary = entry.samplePkg;
        } else {
            pkgSummary = Strings.detailNoPackages();
        }
        addDetailField(infoBox, Strings.detailPackages(), pkgSummary, false);
        card.addView(infoBox, ibLp);

        // Action buttons
        LinearLayout btnRow = new LinearLayout(ctx);
        btnRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams brLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        brLp.topMargin = UiKit.dp(ctx, 16);

        if (host.isPickerMode()) {
            TextView btnPick = UiKit.makePrimaryButton(ctx, Strings.detailPickBtn());
            btnPick.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    dialog.dismiss();
                    host.deliverPickedIcon(entry.drawable, dialogShape[0]);
                }
            });
            btnRow.addView(btnPick, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.3f));
            btnRow.addView(UiKit.makeHorizontalSpacer(ctx, 8));
            TextView btnClose = UiKit.makeSecondaryButton(ctx, Strings.close());
            btnClose.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) { dialog.dismiss(); }
            });
            btnRow.addView(btnClose, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.8f));
        } else {
            TextView btnCopy = UiKit.makeSecondaryButton(ctx, Strings.detailCopyBtn());
            btnCopy.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    copyToClipboard(entry.drawable);
                }
            });
            btnRow.addView(btnCopy, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
            btnRow.addView(UiKit.makeHorizontalSpacer(ctx, 8));
            TextView btnClose = UiKit.makePrimaryButton(ctx, Strings.close());
            btnClose.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) { dialog.dismiss(); }
            });
            btnRow.addView(btnClose, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        }
        card.addView(btnRow, brLp);

        DisplayMetrics dm = ctx.getResources().getDisplayMetrics();
        int dialogW = Math.min(UiKit.dp(ctx, 332), dm.widthPixels - UiKit.dp(ctx, 32));
        ScrollView sv = new ScrollView(ctx);
        sv.setVerticalScrollBarEnabled(false);
        sv.addView(card, new ViewGroup.LayoutParams(dialogW, ViewGroup.LayoutParams.WRAP_CONTENT));

        FrameLayout wrapper = new FrameLayout(ctx);
        wrapper.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 16), UiKit.dp(ctx, 16), UiKit.dp(ctx, 16));
        wrapper.addView(sv, new FrameLayout.LayoutParams(
                dialogW, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.CENTER));
        dialog.setContentView(wrapper);
        dialog.show();
    }

    private void addDetailField(LinearLayout parent, String label, final String value, boolean clickCopy) {
        TextView lbl = new TextView(ctx);
        lbl.setText(label);
        lbl.setTextColor(UiKit.TEXT_MUTED);
        lbl.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f);
        parent.addView(lbl);

        TextView val = new TextView(ctx);
        val.setText(value);
        val.setTextColor(UiKit.TEXT_PRIMARY);
        val.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        val.setTypeface(Typeface.MONOSPACE);
        val.setLineSpacing(UiKit.dpf(ctx, 2), 1f);
        val.setPadding(0, UiKit.dp(ctx, 2), 0, 0);
        if (clickCopy) {
            val.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) { copyToClipboard(value); }
            });
        }
        parent.addView(val);
    }

    private void copyToClipboard(String text) {
        ClipboardManager cm = (ClipboardManager) ctx.getSystemService(Context.CLIPBOARD_SERVICE);
        if (cm != null) {
            cm.setPrimaryClip(ClipData.newPlainText("drawable", text));
            Toast.makeText(ctx, Strings.copiedToast(text), Toast.LENGTH_SHORT).show();
        }
    }

    private final class IconGridAdapter extends BaseAdapter {
        @Override public int getCount() { return filteredIcons.size(); }
        @Override public Object getItem(int position) { return filteredIcons.get(position); }
        @Override public long getItemId(int position) { return position; }

        @Override
        public View getView(int position, View convertView, ViewGroup parent) {
            ViewHolder vh;
            if (convertView == null) {
                LinearLayout cell = new LinearLayout(ctx);
                cell.setOrientation(LinearLayout.VERTICAL);
                cell.setGravity(Gravity.CENTER_HORIZONTAL);
                cell.setPadding(UiKit.dp(ctx, 4), UiKit.dp(ctx, 6), UiKit.dp(ctx, 4), UiKit.dp(ctx, 6));
                cell.setBackground(UiKit.clickableRoundRect(ctx, 14, Color.TRANSPARENT, 0, 0, false));

                ImageView iv = new ImageView(ctx);
                iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
                int iconSz = UiKit.dp(ctx, 54);
                cell.addView(iv, new LinearLayout.LayoutParams(iconSz, iconSz));

                TextView tv = new TextView(ctx);
                tv.setTextColor(0xFFC5CCD9);
                tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 10.5f);
                tv.setGravity(Gravity.CENTER);
                tv.setSingleLine(true);
                tv.setEllipsize(TextUtils.TruncateAt.END);
                tv.setPadding(UiKit.dp(ctx, 2), UiKit.dp(ctx, 5), UiKit.dp(ctx, 2), 0);
                cell.addView(tv, new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

                vh = new ViewHolder(iv, tv);
                cell.setTag(vh);
                convertView = cell;
            } else {
                vh = (ViewHolder) convertView.getTag();
            }

            PackIndex.IconEntry entry = filteredIcons.get(position);
            vh.label.setText(displayLabel(entry));
            host.getBitmapEngine().loadPackIconAsync(vh.icon, entry.drawable, previewShape);
            return convertView;
        }
    }

    private static final class ViewHolder {
        final ImageView icon;
        final TextView label;
        ViewHolder(ImageView icon, TextView label) {
            this.icon = icon;
            this.label = label;
        }
    }

    @Override
    public View getView() {
        return root;
    }

    @Override
    public void onShow() {
        // Refresh installed count if scan finished in background
        Set<String> cur = host.getPackIndex().getInstalledDrawables();
        if (cur.size() != installedCount) {
            installedDrawables = cur;
            installedCount = cur.size();
            updateChipsUi();
        }
    }

    @Override
    public void refreshStrings() {
        pickerBanner.setText(Strings.pickerBanner(previewShape));
        searchInput.setHint(Strings.iconsSearchHint(totalCount));
        loadingText.setText(Strings.iconsLoading());
        emptyText.setText(Strings.iconsEmpty());
        btnClearFilter.setText(Strings.iconsClearFilter());
        previewShapePill.setText(Strings.iconsPreviewChip(previewShape));
        countLine.setText(Strings.iconsCountLine(dataLoaded ? filteredIcons.size() : totalCount));
        updateChipsUi();
    }

    @Override
    public void onShapeChanged(String newShape) {
        this.previewShape = newShape;
        previewShapePill.setText(Strings.iconsPreviewChip(newShape));
        pickerBanner.setText(Strings.pickerBanner(newShape));
        adapter.notifyDataSetChanged();
    }

    public void updateGridColumns() {
        DisplayMetrics dm = ctx.getResources().getDisplayMetrics();
        float widthDp = dm.widthPixels / dm.density;
        gridView.setNumColumns(widthDp >= 600f ? 6 : 4);
    }

    public void shutdown() {
        mainHandler.removeCallbacks(debouncedFilter);
        filterExecutor.shutdownNow();
    }
}
