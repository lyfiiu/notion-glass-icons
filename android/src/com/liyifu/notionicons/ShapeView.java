package com.liyifu.notionicons;

import android.content.Context;
import android.graphics.Typeface;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.File;

/**
 * Shape Tab: Side-by-side interactive Squircle vs Circle liquid-glass selector with real 2x3
 * pack icon mini-grids, live in-app/picker preview switching, and one-tap shape APK downloader.
 */
public final class ShapeView implements AppHost.TabPage {
    private static final String[] SAMPLE_ICONS = {
            "wechat", "kazumi", "gogh",
            "spotify", "notion", "calendar_static"
    };

    private final AppHost host;
    private final Context ctx;
    private final ScrollView root;

    private TextView headerTitle;
    private TextView installedPill;
    private TextView previewPill;

    private LinearLayout cardSquircle;
    private TextView squircleTitle;
    private TextView squircleSub;
    private TextView squircleTag;

    private LinearLayout cardCircle;
    private TextView circleTitle;
    private TextView circleSub;
    private TextView circleTag;

    // Action card
    private LinearLayout actionCard;
    private TextView actionTitle;
    private TextView actionDesc;
    private TextView actionStatusText;
    private LinearLayout dlProgressBox;
    private View dlProgressFill;
    private View dlProgressRest;
    private TextView dlProgressText;
    private TextView btnCancelDl;
    private LinearLayout actionBtnRow;
    private TextView btnDownloadShape;
    private TextView btnOpenGithub;
    private TextView btnThemePark;

    private String selectedShape;
    private boolean fetchingRelease;
    private boolean downloading;
    private long dlBytes;
    private long dlTotal = -1L;
    private String statusNote = "";
    private UpdateChecker.DownloadHandle activeDownload;

    public ShapeView(AppHost host) {
        this.host = host;
        this.ctx = host.getActivity();
        this.selectedShape = host.getPreviewShape();
        this.root = buildUi();
        refreshStrings();
        updateSelectionUi();
    }

    private ScrollView buildUi() {
        ScrollView sv = new ScrollView(ctx);
        sv.setFillViewport(true);
        sv.setVerticalScrollBarEnabled(false);

        LinearLayout content = new LinearLayout(ctx);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 12), UiKit.dp(ctx, 16), UiKit.dp(ctx, 24));

        // Header status glass bar
        LinearLayout headerCard = UiKit.makeGlassCard(ctx, 20, 16, 14);
        headerTitle = new TextView(ctx);
        headerTitle.setTextColor(UiKit.TEXT_PRIMARY);
        headerTitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 17f);
        headerTitle.setTypeface(Typeface.DEFAULT_BOLD);
        headerCard.addView(headerTitle);

        LinearLayout pillRow = new LinearLayout(ctx);
        pillRow.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams prLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        prLp.topMargin = UiKit.dp(ctx, 8);

        installedPill = UiKit.makePillBadge(ctx, "", UiKit.INFO_BG, UiKit.INFO_FG);
        LinearLayout.LayoutParams ipLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        pillRow.addView(installedPill, ipLp);

        previewPill = UiKit.makePillBadge(ctx, "", 0x20FFFFFF, UiKit.TEXT_PRIMARY);
        LinearLayout.LayoutParams ppLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        ppLp.topMargin = UiKit.dp(ctx, 6);
        pillRow.addView(previewPill, ppLp);
        headerCard.addView(pillRow, prLp);

        content.addView(headerCard);
        content.addView(UiKit.makeVerticalSpacer(ctx, 14));

        // Side-by-side option cards
        LinearLayout cardsRow = new LinearLayout(ctx);
        cardsRow.setOrientation(LinearLayout.HORIZONTAL);

        cardSquircle = buildShapeOptionCard(AppPrefs.SHAPE_SQUIRCLE);
        cardCircle = buildShapeOptionCard(AppPrefs.SHAPE_CIRCLE);

        cardsRow.addView(cardSquircle, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        cardsRow.addView(UiKit.makeHorizontalSpacer(ctx, 10));
        cardsRow.addView(cardCircle, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        content.addView(cardsRow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        content.addView(UiKit.makeVerticalSpacer(ctx, 16));

        // Apply / Switch action card
        actionCard = UiKit.makeGlassCard(ctx, 20, 16, 16);

        actionTitle = new TextView(ctx);
        actionTitle.setTextColor(UiKit.TEXT_PRIMARY);
        actionTitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15.5f);
        actionTitle.setTypeface(Typeface.DEFAULT_BOLD);
        actionCard.addView(actionTitle);

        actionDesc = new TextView(ctx);
        actionDesc.setTextColor(UiKit.TEXT_SECONDARY);
        actionDesc.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        actionDesc.setLineSpacing(UiKit.dpf(ctx, 3.2f), 1f);
        actionDesc.setPadding(0, UiKit.dp(ctx, 8), 0, 0);
        actionCard.addView(actionDesc);

        actionStatusText = new TextView(ctx);
        actionStatusText.setTextColor(UiKit.WARN_FG);
        actionStatusText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        actionStatusText.setPadding(0, UiKit.dp(ctx, 8), 0, 0);
        actionStatusText.setVisibility(View.GONE);
        actionCard.addView(actionStatusText);

        // Download progress bar
        dlProgressBox = new LinearLayout(ctx);
        dlProgressBox.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams dpLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        dpLp.topMargin = UiKit.dp(ctx, 12);

        LinearLayout track = new LinearLayout(ctx);
        track.setOrientation(LinearLayout.HORIZONTAL);
        track.setBackground(UiKit.roundRect(ctx, 999, 0x22FFFFFF, 0, 0));
        track.setClipToOutline(true);
        dlProgressFill = new View(ctx);
        dlProgressFill.setBackgroundColor(UiKit.PILL_PRIMARY_BG);
        dlProgressRest = new View(ctx);
        track.addView(dlProgressFill, new LinearLayout.LayoutParams(0, UiKit.dp(ctx, 6), 0f));
        track.addView(dlProgressRest, new LinearLayout.LayoutParams(0, UiKit.dp(ctx, 6), 1f));
        dlProgressBox.addView(track, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, UiKit.dp(ctx, 6)));

        LinearLayout progRow = new LinearLayout(ctx);
        progRow.setOrientation(LinearLayout.HORIZONTAL);
        progRow.setGravity(Gravity.CENTER_VERTICAL);
        progRow.setPadding(0, UiKit.dp(ctx, 6), 0, 0);

        dlProgressText = new TextView(ctx);
        dlProgressText.setTextColor(UiKit.TEXT_SECONDARY);
        dlProgressText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        progRow.addView(dlProgressText, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnCancelDl = UiKit.makeSecondaryButton(ctx, "");
        btnCancelDl.setPadding(UiKit.dp(ctx, 12), UiKit.dp(ctx, 5), UiKit.dp(ctx, 12), UiKit.dp(ctx, 5));
        btnCancelDl.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (activeDownload != null) activeDownload.cancel();
            }
        });
        progRow.addView(btnCancelDl);
        dlProgressBox.addView(progRow);
        dlProgressBox.setVisibility(View.GONE);
        actionCard.addView(dlProgressBox, dpLp);

        // Primary Download CTA
        btnDownloadShape = UiKit.makePrimaryButton(ctx, "");
        btnDownloadShape.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { startDownloadSelectedShapeApk(); }
        });
        LinearLayout.LayoutParams dlBtnLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        dlBtnLp.topMargin = UiKit.dp(ctx, 14);
        actionCard.addView(btnDownloadShape, dlBtnLp);

        // Secondary buttons row (Theme Park + GitHub)
        actionBtnRow = new LinearLayout(ctx);
        actionBtnRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams rowLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rowLp.topMargin = UiKit.dp(ctx, 10);

        btnThemePark = UiKit.makeSecondaryButton(ctx, "");
        btnThemePark.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.openThemePark(); }
        });
        actionBtnRow.addView(btnThemePark, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnOpenGithub = UiKit.makeSecondaryButton(ctx, "");
        btnOpenGithub.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.openUrl(BuildInfo.RELEASES_URL); }
        });
        LinearLayout.LayoutParams ghLp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        ghLp.leftMargin = UiKit.dp(ctx, 8);
        actionBtnRow.addView(btnOpenGithub, ghLp);

        actionCard.addView(actionBtnRow, rowLp);
        content.addView(actionCard);

        sv.addView(content, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        return sv;
    }

    private LinearLayout buildShapeOptionCard(final String shape) {
        LinearLayout card = new LinearLayout(ctx);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(UiKit.dp(ctx, 10), UiKit.dp(ctx, 12), UiKit.dp(ctx, 10), UiKit.dp(ctx, 14));
        card.setClickable(true);
        card.setFocusable(true);
        card.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (!shape.equals(selectedShape)) {
                    statusNote = "";
                    host.setPreviewShape(shape);
                }
            }
        });

        // Tag row
        TextView tag = UiKit.makePillBadge(ctx, "", 0x24FFFFFF, UiKit.TEXT_PRIMARY);
        LinearLayout.LayoutParams tagLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tagLp.bottomMargin = UiKit.dp(ctx, 10);
        card.addView(tag, tagLp);

        // 2x3 real icon mini-grid inside subtle obsidian preview well (responsive sizing for 360dp..tablet)
        int screenW = ctx.getResources().getDisplayMetrics().widthPixels;
        int availPerCard = (screenW - UiKit.dp(ctx, 32 + 10)) / 2 - UiKit.dp(ctx, 20 + 14);
        int gapPx = UiKit.dp(ctx, 5);
        int iconSz = Math.max(UiKit.dp(ctx, 30), Math.min(UiKit.dp(ctx, 52), (availPerCard - gapPx * 2) / 3));

        LinearLayout well = new LinearLayout(ctx);
        well.setOrientation(LinearLayout.VERTICAL);
        well.setBackground(UiKit.roundRect(ctx, 14, 0xFF10131A, UiKit.BORDER_SUBTLE, 1f));
        well.setPadding(UiKit.dp(ctx, 7), UiKit.dp(ctx, 9), UiKit.dp(ctx, 7), UiKit.dp(ctx, 9));

        for (int row = 0; row < 2; row++) {
            LinearLayout r = new LinearLayout(ctx);
            r.setOrientation(LinearLayout.HORIZONTAL);
            r.setGravity(Gravity.CENTER);
            if (row == 1) {
                LinearLayout.LayoutParams rLp = new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
                rLp.topMargin = UiKit.dp(ctx, 7);
                well.addView(r, rLp);
            } else {
                well.addView(r, new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            }
            for (int col = 0; col < 3; col++) {
                String sample = SAMPLE_ICONS[row * 3 + col];
                ImageView iv = new ImageView(ctx);
                iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
                LinearLayout.LayoutParams ivLp = new LinearLayout.LayoutParams(iconSz, iconSz);
                if (col > 0) ivLp.leftMargin = gapPx;
                r.addView(iv, ivLp);
                host.getBitmapEngine().loadShapeSampleAsync(iv, shape, sample);
            }
        }
        card.addView(well, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        TextView title = new TextView(ctx);
        title.setTextColor(UiKit.TEXT_PRIMARY);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setSingleLine(true);
        title.setEllipsize(TextUtils.TruncateAt.END);
        title.setPadding(UiKit.dp(ctx, 2), UiKit.dp(ctx, 12), UiKit.dp(ctx, 2), 0);
        card.addView(title);

        TextView sub = new TextView(ctx);
        sub.setTextColor(UiKit.TEXT_SECONDARY);
        sub.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11.5f);
        sub.setSingleLine(true);
        sub.setEllipsize(TextUtils.TruncateAt.END);
        sub.setPadding(UiKit.dp(ctx, 2), UiKit.dp(ctx, 3), UiKit.dp(ctx, 2), 0);
        card.addView(sub);

        if (AppPrefs.SHAPE_SQUIRCLE.equals(shape)) {
            squircleTag = tag;
            squircleTitle = title;
            squircleSub = sub;
        } else {
            circleTag = tag;
            circleTitle = title;
            circleSub = sub;
        }
        return card;
    }

    private void startDownloadSelectedShapeApk() {
        if (fetchingRelease || downloading) return;
        final String targetShape = selectedShape;
        UpdateChecker.ReleaseInfo cached = host.getUpdateChecker().getCachedRelease();
        if (cached != null) {
            UpdateChecker.AssetInfo asset = cached.getAssetForShape(targetShape);
            if (asset != null) {
                beginDownload(asset);
                return;
            }
        }
        fetchingRelease = true;
        statusNote = Strings.shapeFetchingRelease(targetShape);
        updateSelectionUi();

        host.getUpdateChecker().checkLatestAsync(new UpdateChecker.CheckCallback() {
            @Override
            public void onResult(UpdateChecker.ReleaseInfo release) {
                fetchingRelease = false;
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                UpdateChecker.AssetInfo asset = release.getAssetForShape(targetShape);
                if (asset == null) {
                    statusNote = Strings.updateErrNoAsset();
                    updateSelectionUi();
                    return;
                }
                statusNote = "";
                beginDownload(asset);
            }

            @Override
            public void onError(boolean rateLimited, String detail) {
                fetchingRelease = false;
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                statusNote = rateLimited ? Strings.updateErrRateLimit() : Strings.updateErrOffline();
                updateSelectionUi();
            }
        });
    }

    private void beginDownload(UpdateChecker.AssetInfo asset) {
        downloading = true;
        dlBytes = 0L;
        dlTotal = asset.sizeBytes;
        statusNote = "";
        updateSelectionUi();

        activeDownload = host.getUpdateChecker().downloadApkAsync(ctx, asset.downloadUrl,
                new UpdateChecker.DownloadCallback() {
                    @Override
                    public void onProgress(long downloaded, long total) {
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        dlBytes = downloaded;
                        if (total > 0) dlTotal = total;
                        renderDownloadProgress();
                    }

                    @Override
                    public void onSuccess(File apkFile) {
                        activeDownload = null;
                        downloading = false;
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        statusNote = Strings.updateInstalling();
                        updateSelectionUi();
                        host.installDownloadedApk(apkFile);
                    }

                    @Override
                    public void onCancelled() {
                        activeDownload = null;
                        downloading = false;
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        statusNote = Strings.updateCancelled();
                        updateSelectionUi();
                    }

                    @Override
                    public void onError(String message) {
                        activeDownload = null;
                        downloading = false;
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        statusNote = Strings.updateDownloadFailed(message);
                        updateSelectionUi();
                    }
                });
    }

    private void renderDownloadProgress() {
        float frac = (dlTotal > 0L) ? Math.min(1f, Math.max(0.02f, (float) dlBytes / (float) dlTotal)) : 0.35f;
        LinearLayout.LayoutParams lpFill = (LinearLayout.LayoutParams) dlProgressFill.getLayoutParams();
        LinearLayout.LayoutParams lpRest = (LinearLayout.LayoutParams) dlProgressRest.getLayoutParams();
        lpFill.weight = frac;
        lpRest.weight = Math.max(0f, 1f - frac);
        dlProgressFill.setLayoutParams(lpFill);
        dlProgressRest.setLayoutParams(lpRest);
        if (dlTotal > 0L) {
            int pct = (int) Math.min(100L, (dlBytes * 100L) / dlTotal);
            dlProgressText.setText(Strings.updateDownloading(pct, Strings.fmtBytes(dlBytes), Strings.fmtBytes(dlTotal)));
        } else {
            dlProgressText.setText(Strings.updateDownloadingIndet(Strings.fmtBytes(dlBytes)));
        }
    }

    private void updateSelectionUi() {
        boolean isSquircleSelected = AppPrefs.SHAPE_SQUIRCLE.equals(selectedShape);
        boolean isSquircleInstalled = AppPrefs.SHAPE_SQUIRCLE.equals(BuildInfo.ICON_SHAPE);

        cardSquircle.setBackground(UiKit.clickableGlassCard(ctx, 20, isSquircleSelected));
        cardCircle.setBackground(UiKit.clickableGlassCard(ctx, 20, !isSquircleSelected));

        styleOptionTag(squircleTag, isSquircleSelected, isSquircleInstalled, false);
        styleOptionTag(circleTag, !isSquircleSelected, !isSquircleInstalled, true);

        installedPill.setText(Strings.shapeInstalledLabel(BuildInfo.ICON_SHAPE));
        previewPill.setText(Strings.shapePreviewLabel(selectedShape));

        boolean needsSwitch = !selectedShape.equals(BuildInfo.ICON_SHAPE);
        boolean hasTp = host.isThemeParkInstalled();

        if (needsSwitch) {
            actionTitle.setText(Strings.shapeApplyTitle(selectedShape));
            actionDesc.setText(Strings.shapeApplyDesc(selectedShape));
            btnDownloadShape.setText(Strings.shapeDownloadBtn(selectedShape));
            btnDownloadShape.setVisibility(downloading ? View.GONE : View.VISIBLE);
            btnDownloadShape.setEnabled(!fetchingRelease);
            btnDownloadShape.setAlpha(fetchingRelease ? 0.5f : 1f);
            dlProgressBox.setVisibility(downloading ? View.VISIBLE : View.GONE);
            if (downloading) renderDownloadProgress();

            actionBtnRow.setVisibility(View.VISIBLE);
            btnThemePark.setVisibility(hasTp ? View.VISIBLE : View.GONE);
            btnOpenGithub.setVisibility(View.VISIBLE);
            LinearLayout.LayoutParams ghLp = (LinearLayout.LayoutParams) btnOpenGithub.getLayoutParams();
            ghLp.leftMargin = hasTp ? UiKit.dp(ctx, 8) : 0;
            btnOpenGithub.setLayoutParams(ghLp);
        } else {
            actionTitle.setText(Strings.shapeAlreadyTitle(BuildInfo.ICON_SHAPE));
            actionDesc.setText(Strings.shapeAlreadyDesc(BuildInfo.ICON_SHAPE));
            btnDownloadShape.setVisibility(View.GONE);
            dlProgressBox.setVisibility(View.GONE);

            if (hasTp) {
                actionBtnRow.setVisibility(View.VISIBLE);
                btnThemePark.setVisibility(View.VISIBLE);
                btnOpenGithub.setVisibility(View.GONE);
            } else {
                actionBtnRow.setVisibility(View.GONE);
            }
        }

        if (statusNote != null && !statusNote.isEmpty() && needsSwitch) {
            actionStatusText.setText(statusNote);
            actionStatusText.setVisibility(View.VISIBLE);
        } else {
            actionStatusText.setVisibility(View.GONE);
        }
    }

    private void styleOptionTag(TextView tv, boolean isPreview, boolean isInstalled, boolean isCircleCard) {
        if (isPreview && isInstalled) {
            tv.setText(Strings.shapeTagInstalled() + " · " + Strings.shapeTagPreviewing());
            tv.setTextColor(UiKit.SUCCESS_FG);
            tv.setBackground(UiKit.roundRect(ctx, 999, UiKit.SUCCESS_BG, 0, 0));
        } else if (isPreview) {
            tv.setText(Strings.shapeTagPreviewing());
            tv.setTextColor(UiKit.PILL_PRIMARY_FG);
            tv.setBackground(UiKit.roundRect(ctx, 999, UiKit.PILL_PRIMARY_BG, 0, 0));
        } else if (isInstalled) {
            tv.setText(Strings.shapeTagInstalled());
            tv.setTextColor(UiKit.INFO_FG);
            tv.setBackground(UiKit.roundRect(ctx, 999, UiKit.INFO_BG, 0, 0));
        } else {
            tv.setText(isCircleCard ? "360°" : Strings.shapeShort(AppPrefs.SHAPE_SQUIRCLE));
            tv.setTextColor(UiKit.TEXT_MUTED);
            tv.setBackground(UiKit.roundRect(ctx, 999, 0x18FFFFFF, 0, 0));
        }
    }

    @Override
    public View getView() {
        return root;
    }

    @Override
    public void onShow() {
        updateSelectionUi();
    }

    @Override
    public void refreshStrings() {
        headerTitle.setText(Strings.shapeHeaderTitle());
        squircleTitle.setText(Strings.shapeSquircleTitle());
        squircleSub.setText(Strings.shapeSquircleSub());
        circleTitle.setText(Strings.shapeCircleTitle());
        circleSub.setText(Strings.shapeCircleSub());
        btnCancelDl.setText(Strings.updateCancel());
        btnOpenGithub.setText(Strings.updateOpenGithub());
        btnThemePark.setText(Strings.openThemePark());
        updateSelectionUi();
    }

    @Override
    public void onShapeChanged(String newShape) {
        this.selectedShape = newShape;
        updateSelectionUi();
    }

    public void shutdown() {
        if (activeDownload != null) {
            activeDownload.cancel();
            activeDownload = null;
        }
    }
}
