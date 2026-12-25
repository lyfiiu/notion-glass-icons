package com.liyifu.notionicons;

import android.app.Dialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.net.Uri;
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
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.io.BufferedOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * Request Tab: Scans all installed launcher apps vs bundled assets/appfilter.xml,
 * extracts App Name, Package Name, Main Activity, ComponentInfo, appfilter.xml lines,
 * and 192x192 original PNGs — with 1-tap GitHub Issue, Export ZIP, and Clipboard Copy.
 */
public final class IconRequestView implements AppHost.TabPage {
    private static final int MAX_GITHUB_URL_LEN = 6500;

    private final AppHost host;
    private final Context ctx;
    private final LinearLayout root;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final ExecutorService exportExecutor = Executors.newSingleThreadExecutor();

    private TextView segUnthemed;
    private TextView segAll;
    private EditText searchInput;
    private ImageView btnClearSearch;
    private TextView btnSelectUnthemed;
    private TextView btnClearSel;
    private TextView btnRescan;
    private TextView selectedPill;
    private ListView listView;
    private TextView loadingText;
    private TextView emptyText;

    private LinearLayout bottomBar;
    private TextView bottomSummary;
    private TextView btnGithub;
    private TextView btnZip;
    private TextView btnCopy;

    private final AppListAdapter adapter;
    private List<PackIndex.InstalledApp> allApps = Collections.emptyList();
    private List<PackIndex.InstalledApp> visibleApps = Collections.emptyList();
    private final LinkedHashSet<String> selectedComponents = new LinkedHashSet<String>();

    private boolean showUnthemedOnly = true;
    private String searchQuery = "";
    private boolean scanning = true;
    private boolean exportingZip = false;
    private int unthemedTotal = 0;

    public IconRequestView(AppHost host) {
        this.host = host;
        this.ctx = host.getActivity();
        this.adapter = new AppListAdapter(ctx.getPackageManager());
        this.root = buildUi();
        refreshStrings();
        scanApps(false);
    }

    private LinearLayout buildUi() {
        LinearLayout container = new LinearLayout(ctx);
        container.setOrientation(LinearLayout.VERTICAL);

        // Top controls
        LinearLayout top = new LinearLayout(ctx);
        top.setOrientation(LinearLayout.VERTICAL);
        top.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 10), UiKit.dp(ctx, 16), UiKit.dp(ctx, 8));

        // Segmented toggle (Unthemed | All Apps)
        LinearLayout segBox = new LinearLayout(ctx);
        segBox.setOrientation(LinearLayout.HORIZONTAL);
        segBox.setBackground(UiKit.roundRect(ctx, 14, UiKit.CARD_SUBTLE, UiKit.BORDER_SUBTLE, 1f));
        segBox.setPadding(UiKit.dp(ctx, 3), UiKit.dp(ctx, 3), UiKit.dp(ctx, 3), UiKit.dp(ctx, 3));

        segUnthemed = makeSegmentButton(true);
        segUnthemed.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (!showUnthemedOnly) {
                    showUnthemedOnly = true;
                    updateSegmentUi();
                    rebuildVisibleList();
                }
            }
        });
        segBox.addView(segUnthemed, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        segAll = makeSegmentButton(false);
        segAll.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (showUnthemedOnly) {
                    showUnthemedOnly = false;
                    updateSegmentUi();
                    rebuildVisibleList();
                }
            }
        });
        segBox.addView(segAll, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        top.addView(segBox);

        // Search input
        LinearLayout searchBar = new LinearLayout(ctx);
        searchBar.setOrientation(LinearLayout.HORIZONTAL);
        searchBar.setGravity(Gravity.CENTER_VERTICAL);
        searchBar.setBackground(UiKit.roundRect(ctx, 14, UiKit.INPUT_BG, UiKit.BORDER, 1f));
        searchBar.setPadding(UiKit.dp(ctx, 12), 0, UiKit.dp(ctx, 8), 0);
        LinearLayout.LayoutParams sbLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, UiKit.dp(ctx, 42));
        sbLp.topMargin = UiKit.dp(ctx, 10);

        ImageView sIcon = new ImageView(ctx);
        sIcon.setImageDrawable(UiKit.vectorIcon(ctx, UiKit.ICON_SEARCH, UiKit.TEXT_MUTED, 17));
        searchBar.addView(sIcon, new LinearLayout.LayoutParams(UiKit.dp(ctx, 18), UiKit.dp(ctx, 18)));

        searchInput = new EditText(ctx);
        searchInput.setBackground(null);
        searchInput.setTextColor(UiKit.TEXT_PRIMARY);
        searchInput.setHintTextColor(UiKit.TEXT_MUTED);
        searchInput.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13.5f);
        searchInput.setSingleLine(true);
        searchInput.setImeOptions(EditorInfo.IME_ACTION_SEARCH);
        searchInput.setPadding(UiKit.dp(ctx, 10), UiKit.dp(ctx, 8), UiKit.dp(ctx, 8), UiKit.dp(ctx, 8));
        searchInput.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override public void onTextChanged(CharSequence s, int start, int before, int count) {}
            @Override
            public void afterTextChanged(Editable s) {
                searchQuery = s != null ? s.toString().trim().toLowerCase(Locale.ROOT) : "";
                btnClearSearch.setVisibility(searchQuery.isEmpty() ? View.GONE : View.VISIBLE);
                rebuildVisibleList();
            }
        });
        searchBar.addView(searchInput, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnClearSearch = new ImageView(ctx);
        btnClearSearch.setImageDrawable(UiKit.vectorIcon(ctx, UiKit.ICON_CLOSE, UiKit.TEXT_SECONDARY, 15));
        btnClearSearch.setPadding(UiKit.dp(ctx, 6), UiKit.dp(ctx, 6), UiKit.dp(ctx, 6), UiKit.dp(ctx, 6));
        btnClearSearch.setVisibility(View.GONE);
        btnClearSearch.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { searchInput.setText(""); }
        });
        searchBar.addView(btnClearSearch, new LinearLayout.LayoutParams(UiKit.dp(ctx, 28), UiKit.dp(ctx, 28)));
        top.addView(searchBar, sbLp);

        // Utility toolbar (Select Unthemed / Clear / Rescan / Selected pill)
        LinearLayout utilRow = new LinearLayout(ctx);
        utilRow.setOrientation(LinearLayout.HORIZONTAL);
        utilRow.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams urLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        urLp.topMargin = UiKit.dp(ctx, 8);

        btnSelectUnthemed = makeMiniActionPill();
        btnSelectUnthemed.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                for (int i = 0; i < allApps.size(); i++) {
                    PackIndex.InstalledApp app = allApps.get(i);
                    if (!app.isThemed) {
                        selectedComponents.add(app.componentInfo);
                    }
                }
                adapter.notifyDataSetChanged();
                updateSelectionBar();
            }
        });
        utilRow.addView(btnSelectUnthemed);
        utilRow.addView(UiKit.makeHorizontalSpacer(ctx, 6));

        btnClearSel = makeMiniActionPill();
        btnClearSel.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                selectedComponents.clear();
                adapter.notifyDataSetChanged();
                updateSelectionBar();
            }
        });
        utilRow.addView(btnClearSel);
        utilRow.addView(UiKit.makeHorizontalSpacer(ctx, 6));

        btnRescan = makeMiniActionPill();
        btnRescan.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { scanApps(true); }
        });
        utilRow.addView(btnRescan);

        View spacer = new View(ctx);
        utilRow.addView(spacer, new LinearLayout.LayoutParams(0, 1, 1f));

        selectedPill = UiKit.makePillBadge(ctx, "", 0x1EFFFFFF, UiKit.TEXT_SECONDARY);
        utilRow.addView(selectedPill);

        top.addView(utilRow, urLp);
        container.addView(top);

        // ListView content area
        FrameLayout listFrame = new FrameLayout(ctx);

        listView = new ListView(ctx);
        listView.setDivider(new ColorDrawable(UiKit.BORDER_SUBTLE));
        listView.setDividerHeight(Math.max(1, UiKit.dp(ctx, 0.5f)));
        listView.setSelector(new ColorDrawable(Color.TRANSPARENT));
        listView.setClipToPadding(false);
        listView.setPadding(0, 0, 0, UiKit.dp(ctx, 8));
        listView.setAdapter(adapter);
        listView.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            @Override
            public void onItemClick(AdapterView<?> parent, View view, int position, long id) {
                if (position >= 0 && position < visibleApps.size()) {
                    PackIndex.InstalledApp app = visibleApps.get(position);
                    if (selectedComponents.contains(app.componentInfo)) {
                        selectedComponents.remove(app.componentInfo);
                    } else {
                        selectedComponents.add(app.componentInfo);
                    }
                    adapter.notifyDataSetChanged();
                    updateSelectionBar();
                }
            }
        });
        listFrame.addView(listView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        loadingText = new TextView(ctx);
        loadingText.setTextColor(UiKit.TEXT_SECONDARY);
        loadingText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
        loadingText.setGravity(Gravity.CENTER);
        loadingText.setPadding(UiKit.dp(ctx, 24), UiKit.dp(ctx, 24), UiKit.dp(ctx, 24), UiKit.dp(ctx, 24));
        listFrame.addView(loadingText, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        emptyText = new TextView(ctx);
        emptyText.setTextColor(UiKit.TEXT_SECONDARY);
        emptyText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
        emptyText.setLineSpacing(UiKit.dpf(ctx, 4), 1f);
        emptyText.setGravity(Gravity.CENTER);
        emptyText.setPadding(UiKit.dp(ctx, 28), UiKit.dp(ctx, 28), UiKit.dp(ctx, 28), UiKit.dp(ctx, 28));
        emptyText.setVisibility(View.GONE);
        listFrame.addView(emptyText, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        container.addView(listFrame, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        // Sticky bottom submission bar
        bottomBar = new LinearLayout(ctx);
        bottomBar.setOrientation(LinearLayout.VERTICAL);
        bottomBar.setBackgroundColor(0xFF151923);
        bottomBar.setPadding(UiKit.dp(ctx, 14), UiKit.dp(ctx, 10), UiKit.dp(ctx, 14), UiKit.dp(ctx, 10));

        LinearLayout barWrapper = new LinearLayout(ctx);
        barWrapper.setOrientation(LinearLayout.VERTICAL);
        barWrapper.addView(UiKit.makeDivider(ctx));

        bottomSummary = new TextView(ctx);
        bottomSummary.setTextColor(UiKit.TEXT_SECONDARY);
        bottomSummary.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        bottomSummary.setPadding(UiKit.dp(ctx, 2), 0, UiKit.dp(ctx, 2), UiKit.dp(ctx, 8));
        bottomBar.addView(bottomSummary);

        LinearLayout actions = new LinearLayout(ctx);
        actions.setOrientation(LinearLayout.HORIZONTAL);

        btnGithub = UiKit.makePrimaryButton(ctx, "");
        btnGithub.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { submitToGithub(); }
        });
        actions.addView(btnGithub, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.25f));
        actions.addView(UiKit.makeHorizontalSpacer(ctx, 7));

        btnZip = UiKit.makeSecondaryButton(ctx, "");
        btnZip.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { exportZipAsync(); }
        });
        actions.addView(btnZip, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        actions.addView(UiKit.makeHorizontalSpacer(ctx, 7));

        btnCopy = UiKit.makeSecondaryButton(ctx, "");
        btnCopy.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { copySelectedInfo(); }
        });
        actions.addView(btnCopy, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.85f));

        bottomBar.addView(actions);
        barWrapper.addView(bottomBar);
        container.addView(barWrapper);

        return container;
    }

    private TextView makeSegmentButton(boolean active) {
        TextView tv = new TextView(ctx);
        tv.setGravity(Gravity.CENTER);
        tv.setSingleLine(true);
        tv.setEllipsize(TextUtils.TruncateAt.END);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        tv.setPadding(UiKit.dp(ctx, 10), UiKit.dp(ctx, 8), UiKit.dp(ctx, 10), UiKit.dp(ctx, 8));
        tv.setClickable(true);
        tv.setFocusable(true);
        styleSegment(tv, active);
        return tv;
    }

    private void styleSegment(TextView tv, boolean active) {
        if (active) {
            tv.setTextColor(UiKit.PILL_PRIMARY_FG);
            tv.setTypeface(Typeface.DEFAULT_BOLD);
            tv.setBackground(UiKit.roundRect(ctx, 11, UiKit.PILL_PRIMARY_BG, 0, 0));
        } else {
            tv.setTextColor(UiKit.TEXT_SECONDARY);
            tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            tv.setBackground(null);
        }
    }

    private TextView makeMiniActionPill() {
        TextView tv = new TextView(ctx);
        tv.setTextColor(0xFFC5CCD9);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11.5f);
        tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        tv.setSingleLine(true);
        tv.setPadding(UiKit.dp(ctx, 10), UiKit.dp(ctx, 5), UiKit.dp(ctx, 10), UiKit.dp(ctx, 5));
        tv.setBackground(UiKit.clickableRoundRect(ctx, 999, 0x16FFFFFF, UiKit.BORDER_SUBTLE, 1f, false));
        tv.setClickable(true);
        tv.setFocusable(true);
        return tv;
    }

    private void scanApps(boolean force) {
        scanning = true;
        loadingText.setVisibility(View.VISIBLE);
        listView.setVisibility(View.GONE);
        emptyText.setVisibility(View.GONE);
        host.getPackIndex().loadInstalledAppsAsync(force, new PackIndex.InstalledReadyListener() {
            @Override
            public void onInstalledReady(List<PackIndex.InstalledApp> apps, Set<String> installedDrawables) {
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                allApps = apps;
                int unthemed = 0;
                Set<String> validSet = new HashSet<String>(apps.size());
                for (int i = 0; i < apps.size(); i++) {
                    PackIndex.InstalledApp a = apps.get(i);
                    validSet.add(a.componentInfo);
                    if (!a.isThemed) unthemed++;
                }
                unthemedTotal = unthemed;
                selectedComponents.retainAll(validSet);
                scanning = false;
                loadingText.setVisibility(View.GONE);
                updateSegmentUi();
                rebuildVisibleList();
                updateSelectionBar();
            }
        });
    }

    private void updateSegmentUi() {
        segUnthemed.setText(Strings.reqTabUnthemed(unthemedTotal));
        segAll.setText(Strings.reqTabAll(allApps.size()));
        styleSegment(segUnthemed, showUnthemedOnly);
        styleSegment(segAll, !showUnthemedOnly);
    }

    private void rebuildVisibleList() {
        if (scanning) return;
        ArrayList<PackIndex.InstalledApp> out = new ArrayList<PackIndex.InstalledApp>();
        for (int i = 0; i < allApps.size(); i++) {
            PackIndex.InstalledApp app = allApps.get(i);
            if (showUnthemedOnly && app.isThemed) continue;
            if (!searchQuery.isEmpty() && !app.searchKey.contains(searchQuery)) continue;
            out.add(app);
        }
        visibleApps = out;
        adapter.notifyDataSetChanged();

        boolean empty = out.isEmpty();
        listView.setVisibility(empty ? View.GONE : View.VISIBLE);
        emptyText.setVisibility(empty ? View.VISIBLE : View.GONE);
        if (empty) {
            emptyText.setText(searchQuery.isEmpty() && showUnthemedOnly
                    ? Strings.reqEmptyUnthemed() : Strings.reqEmptySearch());
        }
    }

    private List<PackIndex.InstalledApp> getSelectedApps() {
        ArrayList<PackIndex.InstalledApp> list = new ArrayList<PackIndex.InstalledApp>(selectedComponents.size());
        for (int i = 0; i < allApps.size(); i++) {
            PackIndex.InstalledApp app = allApps.get(i);
            if (selectedComponents.contains(app.componentInfo)) {
                list.add(app);
            }
        }
        return list;
    }

    private void updateSelectionBar() {
        int count = selectedComponents.size();
        selectedPill.setText(Strings.reqSelectedCount(count));
        if (count > 0) {
            selectedPill.setTextColor(UiKit.INFO_FG);
            selectedPill.setBackground(UiKit.roundRect(ctx, 999, UiKit.INFO_BG, 0, 0));
            bottomSummary.setText(Strings.reqSelectedCount(count));
            bottomSummary.setTextColor(UiKit.TEXT_PRIMARY);
        } else {
            selectedPill.setTextColor(UiKit.TEXT_MUTED);
            selectedPill.setBackground(UiKit.roundRect(ctx, 999, 0x16FFFFFF, 0, 0));
            bottomSummary.setText(Strings.reqSelectHint());
            bottomSummary.setTextColor(UiKit.TEXT_MUTED);
        }

        boolean enabled = count > 0 && !exportingZip;
        float alpha = enabled ? 1f : 0.4f;
        btnGithub.setEnabled(enabled);
        btnGithub.setAlpha(alpha);
        btnZip.setEnabled(enabled);
        btnZip.setAlpha(alpha);
        btnCopy.setEnabled(enabled);
        btnCopy.setAlpha(alpha);
    }

    // ---- Formatting & Submission Actions ----

    private static String suggestDrawableName(PackIndex.InstalledApp app) {
        String base = app.label != null ? app.label.toLowerCase(Locale.US) : "";
        String cleaned = base.replaceAll("[^a-z0-9]+", "_").replaceAll("^_+|_+$", "");
        if (cleaned.length() < 2 || !Character.isLetter(cleaned.charAt(0))) {
            String[] parts = app.packageName.toLowerCase(Locale.US).split("\\.");
            StringBuilder sb = new StringBuilder();
            for (int i = parts.length - 1; i >= 0; i--) {
                String seg = parts[i].replaceAll("[^a-z0-9]", "");
                if (seg.isEmpty() || "android".equals(seg) || "app".equals(seg)
                        || "mobile".equals(seg) || "com".equals(seg) || "org".equals(seg) || "net".equals(seg)) {
                    continue;
                }
                sb.append(seg);
                break;
            }
            if (sb.length() == 0) {
                sb.append(app.packageName.toLowerCase(Locale.US).replaceAll("[^a-z0-9]+", "_"));
            }
            cleaned = sb.toString().replaceAll("^_+|_+$", "");
        }
        if (cleaned.isEmpty() || !Character.isLetter(cleaned.charAt(0))) {
            cleaned = "app_" + cleaned;
        }
        return cleaned;
    }

    private static String escapeXmlAttr(String s) {
        return s.replace("&", "&amp;").replace("\"", "&quot;")
                .replace("<", "&lt;").replace(">", "&gt;");
    }

    private static String buildAppfilterBlock(List<PackIndex.InstalledApp> selected) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < selected.size(); i++) {
            PackIndex.InstalledApp app = selected.get(i);
            String safeComment = app.label.replace("--", "-").replace("-->", "-");
            sb.append("<!-- ").append(safeComment).append(" -->\n");
            sb.append("<item component=\"").append(escapeXmlAttr(app.componentInfo))
                    .append("\" drawable=\"").append(suggestDrawableName(app)).append("\" />\n");
        }
        return sb.toString().trim();
    }

    private static String buildComponentsBlock(List<PackIndex.InstalledApp> selected) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < selected.size(); i++) {
            if (i > 0) sb.append('\n');
            sb.append(selected.get(i).componentInfo);
        }
        return sb.toString();
    }

    private static String buildMarkdownReport(List<PackIndex.InstalledApp> selected) {
        StringBuilder sb = new StringBuilder();
        sb.append("## Icon Adaptation Request (").append(selected.size()).append(")\n\n");
        sb.append("- **Pack**: Notion Glass Icons v").append(BuildInfo.VERSION_NAME)
                .append(" (`").append(BuildInfo.ICON_SHAPE).append("`)\n\n");
        sb.append("| App Name | Package | Activity |\n");
        sb.append("| --- | --- | --- |\n");
        for (int i = 0; i < selected.size(); i++) {
            PackIndex.InstalledApp a = selected.get(i);
            sb.append("| ").append(a.label.replace("|", "\\|"))
                    .append(" | `").append(a.packageName).append("`")
                    .append(" | `").append(a.activityName).append("` |\n");
        }
        sb.append("\n### Components\n```text\n");
        sb.append(buildComponentsBlock(selected));
        sb.append("\n```\n\n### Ready-to-paste `appfilter.xml`\n```xml\n");
        sb.append(buildAppfilterBlock(selected));
        sb.append("\n```\n");
        return sb.toString();
    }

    private static String buildCompactMarkdown(List<PackIndex.InstalledApp> selected, String appNamesStr) {
        StringBuilder sb = new StringBuilder();
        sb.append("### App name / 应用名称\n\n").append(appNamesStr).append("\n\n");
        sb.append("### Component(s) / 组件\n\n```text\n");
        sb.append(buildComponentsBlock(selected));
        sb.append("\n```\n\nSubmitted from Notion Glass Icons v").append(BuildInfo.VERSION_NAME)
                .append(" (`").append(BuildInfo.ICON_SHAPE).append("`)\n");
        return sb.toString();
    }

    private void submitToGithub() {
        List<PackIndex.InstalledApp> selected = getSelectedApps();
        if (selected.isEmpty()) return;

        StringBuilder appNames = new StringBuilder();
        int titleShown = Math.min(selected.size(), 3);
        StringBuilder titleSb = new StringBuilder("[Icon request] ");
        for (int i = 0; i < selected.size(); i++) {
            if (i > 0) appNames.append(", ");
            appNames.append(selected.get(i).label);
            if (i < titleShown) {
                if (i > 0) titleSb.append(", ");
                titleSb.append(selected.get(i).label);
            }
        }
        if (selected.size() > titleShown) {
            titleSb.append(" (+").append(selected.size() - titleShown).append(")");
        }

        String title = titleSb.toString();
        String appNamesStr = appNames.toString();
        String fullMarkdown = buildMarkdownReport(selected);
        String compactMarkdown = buildCompactMarkdown(selected, appNamesStr);

        // Use standard title/body/labels query params (without YAML template=) so BOTH
        // GitHub Web (desktop/mobile) AND the GitHub Android App reliably prefill the body.
        String basePrefix = BuildInfo.ISSUES_NEW_URL
                + "?labels=" + urlEnc("icon request")
                + "&title=" + urlEnc(title);

        // Tier 1: Full Markdown report (table + components + ready-to-paste appfilter.xml)
        String fullUrl = basePrefix + "&body=" + urlEnc(fullMarkdown);
        if (fullUrl.length() <= MAX_GITHUB_URL_LEN) {
            host.openUrl(fullUrl);
            return;
        }

        // Tier 2: Compact Markdown (app names + ComponentInfo block, fits ~55-65 apps)
        String compactUrl = basePrefix + "&body=" + urlEnc(compactMarkdown);
        if (compactUrl.length() <= MAX_GITHUB_URL_LEN) {
            host.openUrl(compactUrl);
            return;
        }

        // Tier 3: Very large batch — copy full Markdown to clipboard and guide the user clearly
        copyRawText(fullMarkdown);
        showLargeBatchDialog(selected.size(), basePrefix);
    }

    private void showLargeBatchDialog(int count, final String fallbackUrl) {
        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;

        final Dialog dialog = new Dialog(ctx);
        dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);
        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
        }

        LinearLayout card = UiKit.makeGlassCard(ctx, 22, 20, 20);

        TextView badge = UiKit.makePillBadge(ctx, "GitHub Issue", UiKit.INFO_BG, UiKit.INFO_FG);
        LinearLayout.LayoutParams bLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        bLp.bottomMargin = UiKit.dp(ctx, 10);
        card.addView(badge, bLp);

        TextView titleTv = new TextView(ctx);
        titleTv.setText(Strings.reqBatchDialogTitle(count));
        titleTv.setTextColor(UiKit.TEXT_PRIMARY);
        titleTv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 17f);
        titleTv.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(titleTv);

        TextView bodyTv = new TextView(ctx);
        bodyTv.setText(Strings.reqBatchDialogBody(count));
        bodyTv.setTextColor(UiKit.TEXT_SECONDARY);
        bodyTv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13.5f);
        bodyTv.setLineSpacing(UiKit.dpf(ctx, 3.5f), 1f);
        bodyTv.setPadding(0, UiKit.dp(ctx, 10), 0, UiKit.dp(ctx, 18));
        card.addView(bodyTv);

        LinearLayout btnRow = new LinearLayout(ctx);
        btnRow.setOrientation(LinearLayout.HORIZONTAL);

        TextView btnCancel = UiKit.makeSecondaryButton(ctx, Strings.reqBatchDialogCancelBtn());
        btnCancel.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                dialog.dismiss();
            }
        });
        btnRow.addView(btnCancel, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.85f));
        btnRow.addView(UiKit.makeHorizontalSpacer(ctx, 8));

        TextView btnOpen = UiKit.makePrimaryButton(ctx, Strings.reqBatchDialogOpenBtn());
        btnOpen.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                dialog.dismiss();
                host.openUrl(fallbackUrl);
            }
        });
        btnRow.addView(btnOpen, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.25f));
        card.addView(btnRow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        DisplayMetrics dm = ctx.getResources().getDisplayMetrics();
        int dialogW = Math.min(UiKit.dp(ctx, 336), dm.widthPixels - UiKit.dp(ctx, 32));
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

    private static String urlEnc(String s) {
        try {
            return URLEncoder.encode(s, "UTF-8");
        } catch (Throwable ignored) {
            return "";
        }
    }

    private void copySelectedInfo() {
        List<PackIndex.InstalledApp> selected = getSelectedApps();
        if (selected.isEmpty()) return;
        copyRawText(buildMarkdownReport(selected));
        Toast.makeText(ctx, Strings.reqCopiedToast(selected.size()), Toast.LENGTH_SHORT).show();
    }

    private void copyRawText(String text) {
        ClipboardManager cm = (ClipboardManager) ctx.getSystemService(Context.CLIPBOARD_SERVICE);
        if (cm != null) {
            cm.setPrimaryClip(ClipData.newPlainText("icon_request", text));
        }
    }

    private void exportZipAsync() {
        final List<PackIndex.InstalledApp> selected = getSelectedApps();
        if (selected.isEmpty() || exportingZip) return;

        exportingZip = true;
        updateSelectionBar();
        Toast.makeText(ctx, Strings.reqExportingZip(), Toast.LENGTH_SHORT).show();

        final PackageManager pm = ctx.getPackageManager();
        if (exportExecutor.isShutdown()) return;
        exportExecutor.execute(new Runnable() {
            @Override
            public void run() {
                try {
                    RequestFileProvider.cleanupOldRequestZips(ctx);
                    String stamp = new SimpleDateFormat("yyyyMMdd_HHmm", Locale.US).format(new Date());
                    File zipFile = new File(RequestFileProvider.getShareDir(ctx),
                            "NotionIcons_Request_" + stamp + ".zip");
                    if (zipFile.exists()) {
                        //noinspection ResultOfMethodCallIgnored
                        zipFile.delete();
                    }

                    String markdown = buildMarkdownReport(selected);
                    String appfilter = "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<resources>\n"
                            + buildAppfilterBlock(selected) + "\n</resources>\n";

                    try (ZipOutputStream zos = new ZipOutputStream(
                            new BufferedOutputStream(new FileOutputStream(zipFile), 32768))) {
                        zos.putNextEntry(new ZipEntry("request_info.md"));
                        zos.write(markdown.getBytes(StandardCharsets.UTF_8));
                        zos.closeEntry();

                        zos.putNextEntry(new ZipEntry("appfilter_request.xml"));
                        zos.write(appfilter.getBytes(StandardCharsets.UTF_8));
                        zos.closeEntry();

                        Set<String> usedNames = new HashSet<String>();
                        for (int i = 0; i < selected.size(); i++) {
                            PackIndex.InstalledApp app = selected.get(i);
                            Bitmap iconBmp = IconBitmapEngine.renderAppIcon192(pm, app.resolveInfo);
                            if (iconBmp == null) continue;
                            String baseName = app.packageName.replaceAll("[^a-zA-Z0-9._-]", "_");
                            String entryName = "icons/" + baseName + ".png";
                            int dup = 2;
                            while (!usedNames.add(entryName)) {
                                entryName = "icons/" + baseName + "_" + (dup++) + ".png";
                            }
                            zos.putNextEntry(new ZipEntry(entryName));
                            iconBmp.compress(Bitmap.CompressFormat.PNG, 100, zos);
                            zos.closeEntry();
                            iconBmp.recycle();
                        }
                        zos.finish();
                    }

                    final Uri uri = RequestFileProvider.getUriForFile(ctx, zipFile);
                    final String fileName = zipFile.getName();
                    mainHandler.post(new Runnable() {
                        @Override
                        public void run() {
                            exportingZip = false;
                            updateSelectionBar();
                            if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                            Intent share = new Intent(Intent.ACTION_SEND);
                            share.setType("application/zip");
                            share.putExtra(Intent.EXTRA_STREAM, uri);
                            share.putExtra(Intent.EXTRA_SUBJECT, "Notion Glass Icons Request");
                            share.setClipData(ClipData.newRawUri(fileName, uri));
                            share.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                            try {
                                ctx.startActivity(Intent.createChooser(share, Strings.reqShareTitle()));
                            } catch (Throwable t) {
                                Toast.makeText(ctx, Strings.reqExportFailed(
                                        t.getMessage() != null ? t.getMessage() : "No share target"),
                                        Toast.LENGTH_LONG).show();
                            }
                        }
                    });
                } catch (final Throwable t) {
                    mainHandler.post(new Runnable() {
                        @Override
                        public void run() {
                            exportingZip = false;
                            updateSelectionBar();
                            Toast.makeText(ctx, Strings.reqExportFailed(
                                    t.getMessage() != null ? t.getMessage() : "I/O error"),
                                    Toast.LENGTH_LONG).show();
                        }
                    });
                }
            }
        });
    }

    private final class AppListAdapter extends BaseAdapter {
        private final PackageManager pm;

        AppListAdapter(PackageManager pm) {
            this.pm = pm;
        }

        @Override public int getCount() { return visibleApps.size(); }
        @Override public Object getItem(int position) { return visibleApps.get(position); }
        @Override public long getItemId(int position) { return position; }

        @Override
        public View getView(int position, View convertView, ViewGroup parent) {
            RowHolder rh;
            if (convertView == null) {
                LinearLayout row = new LinearLayout(ctx);
                row.setOrientation(LinearLayout.HORIZONTAL);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 10), UiKit.dp(ctx, 16), UiKit.dp(ctx, 10));
                row.setBackground(UiKit.clickableRoundRect(ctx, 0, Color.TRANSPARENT, 0, 0, false));

                ImageView icon = new ImageView(ctx);
                icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
                LinearLayout.LayoutParams iLp = new LinearLayout.LayoutParams(UiKit.dp(ctx, 42), UiKit.dp(ctx, 42));
                iLp.rightMargin = UiKit.dp(ctx, 12);
                row.addView(icon, iLp);

                LinearLayout info = new LinearLayout(ctx);
                info.setOrientation(LinearLayout.VERTICAL);

                TextView name = new TextView(ctx);
                name.setTextColor(UiKit.TEXT_PRIMARY);
                name.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);
                name.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
                name.setSingleLine(true);
                name.setEllipsize(TextUtils.TruncateAt.END);
                info.addView(name);

                TextView pkg = new TextView(ctx);
                pkg.setTextColor(UiKit.TEXT_MUTED);
                pkg.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f);
                pkg.setTypeface(Typeface.MONOSPACE);
                pkg.setSingleLine(true);
                pkg.setEllipsize(TextUtils.TruncateAt.END);
                pkg.setPadding(0, UiKit.dp(ctx, 2), 0, 0);
                info.addView(pkg);

                row.addView(info, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

                TextView status = UiKit.makePillBadge(ctx, "", UiKit.WARN_BG, UiKit.WARN_FG);
                LinearLayout.LayoutParams sLp = new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
                sLp.leftMargin = UiKit.dp(ctx, 8);
                sLp.rightMargin = UiKit.dp(ctx, 10);
                row.addView(status, sLp);

                ImageView check = new ImageView(ctx);
                check.setScaleType(ImageView.ScaleType.CENTER);
                row.addView(check, new LinearLayout.LayoutParams(UiKit.dp(ctx, 22), UiKit.dp(ctx, 22)));

                rh = new RowHolder(icon, name, pkg, status, check);
                row.setTag(rh);
                convertView = row;
            } else {
                rh = (RowHolder) convertView.getTag();
            }

            PackIndex.InstalledApp app = visibleApps.get(position);
            rh.name.setText(app.label);
            rh.pkg.setText(app.packageName + " / " + app.shortActivity());

            if (app.isThemed) {
                rh.status.setText(Strings.reqStatusThemed());
                rh.status.setTextColor(UiKit.SUCCESS_FG);
                rh.status.setBackground(UiKit.roundRect(ctx, 999, UiKit.SUCCESS_BG, 0, 0));
            } else {
                rh.status.setText(Strings.reqStatusUnthemed());
                rh.status.setTextColor(UiKit.WARN_FG);
                rh.status.setBackground(UiKit.roundRect(ctx, 999, UiKit.WARN_BG, 0, 0));
            }

            boolean checked = selectedComponents.contains(app.componentInfo);
            if (checked) {
                rh.check.setBackground(UiKit.roundRect(ctx, 999, UiKit.PILL_PRIMARY_BG, 0, 0));
                rh.check.setImageDrawable(UiKit.vectorIcon(ctx, UiKit.ICON_CHECK, UiKit.PILL_PRIMARY_FG, 14));
            } else {
                rh.check.setBackground(UiKit.roundRect(ctx, 999, Color.TRANSPARENT, UiKit.BORDER_STRONG, 1.4f));
                rh.check.setImageDrawable(null);
            }

            host.getBitmapEngine().loadInstalledAppIconAsync(rh.icon, pm, app.resolveInfo, app.componentInfo);
            return convertView;
        }
    }

    private static final class RowHolder {
        final ImageView icon;
        final TextView name;
        final TextView pkg;
        final TextView status;
        final ImageView check;

        RowHolder(ImageView icon, TextView name, TextView pkg, TextView status, ImageView check) {
            this.icon = icon;
            this.name = name;
            this.pkg = pkg;
            this.status = status;
            this.check = check;
        }
    }

    @Override
    public View getView() {
        return root;
    }

    @Override
    public void onShow() {
        if (allApps.isEmpty() && !scanning) {
            scanApps(false);
        }
    }

    @Override
    public void refreshStrings() {
        updateSegmentUi();
        searchInput.setHint(Strings.reqSearchHint());
        btnSelectUnthemed.setText(Strings.reqSelectUnthemed());
        btnClearSel.setText(Strings.reqClear());
        btnRescan.setText(Strings.reqRescan());
        loadingText.setText(Strings.reqScanning());
        btnGithub.setText(Strings.reqBtnGithub());
        btnZip.setText(Strings.reqBtnZip());
        btnCopy.setText(Strings.reqBtnCopy());
        if (!scanning && visibleApps.isEmpty()) {
            emptyText.setText(searchQuery.isEmpty() && showUnthemedOnly
                    ? Strings.reqEmptyUnthemed() : Strings.reqEmptySearch());
        }
        adapter.notifyDataSetChanged();
        updateSelectionBar();
    }

    @Override
    public void onShapeChanged(String newShape) {
        // Request list displays original app icons; no change needed.
    }

    public void shutdown() {
        exportExecutor.shutdownNow();
    }
}
