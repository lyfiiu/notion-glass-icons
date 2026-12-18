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
 * Home Tab: Hero pack overview, built-in GitHub Releases update checker & downloader,
 * and cross-OS launcher / Samsung Theme Park instructions.
 */
public final class HomeView implements AppHost.TabPage {
    private static final int STATE_IDLE = 0;
    private static final int STATE_CHECKING = 1;
    private static final int STATE_UP_TO_DATE = 2;
    private static final int STATE_AVAILABLE = 3;
    private static final int STATE_ERROR_OFFLINE = 4;
    private static final int STATE_ERROR_RATE = 5;
    private static final int STATE_DOWNLOADING = 6;
    private static final int STATE_DOWNLOAD_ERR = 7;

    private final AppHost host;
    private final Context ctx;
    private final ScrollView root;

    // Hero views
    private ImageView heroIcon;
    private TextView heroTagline;
    private TextView heroShapeBadge;
    private TextView statIconsLabel;
    private TextView statCompLabel;
    private TextView statCalLabel;
    private TextView btnQuickBrowse;
    private TextView btnQuickShape;
    private TextView btnQuickRequest;

    // Update card views
    private TextView updTitle;
    private TextView updCurrentVer;
    private TextView btnCheckNow;
    private TextView updStatusBadge;
    private TextView updPublishedDate;
    private TextView updDetail;
    private LinearLayout updNotesBox;
    private TextView updNotesHeader;
    private TextView updNotesBody;
    private TextView updAssetLine;
    private LinearLayout updProgressBox;
    private View updProgressFill;
    private View updProgressRest;
    private TextView updProgressText;
    private TextView btnCancelDl;
    private LinearLayout updActionsRow;
    private TextView btnDownloadInstall;
    private TextView btnOpenGithub;
    private TextView btnRetryCheck;

    // How-to-apply views
    private TextView applySectionTitle;
    private TextView samsungSteps;
    private TextView samsungCalTip;
    private TextView btnOpenThemePark;
    private TextView colorOsSteps;
    private TextView nothingSteps;
    private TextView launchersTitle;
    private TextView launchersSteps;
    private TextView footerLicense;
    private TextView btnFooterGithub;

    // Update state
    private int updateState = STATE_IDLE;
    private UpdateChecker.ReleaseInfo lastRelease;
    private String lastDownloadErr = "";
    private long dlBytes = 0L;
    private long dlTotal = -1L;
    private UpdateChecker.DownloadHandle activeDownload;
    private boolean silentCheckStarted;

    public HomeView(AppHost host) {
        this.host = host;
        this.ctx = host.getActivity();
        this.root = buildUi();
        refreshStrings();
        onShapeChanged(host.getPreviewShape());
        triggerSilentCheckOnce();
    }

    private ScrollView buildUi() {
        ScrollView sv = new ScrollView(ctx);
        sv.setFillViewport(true);
        sv.setVerticalScrollBarEnabled(false);

        LinearLayout content = new LinearLayout(ctx);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(UiKit.dp(ctx, 16), UiKit.dp(ctx, 12), UiKit.dp(ctx, 16), UiKit.dp(ctx, 24));

        content.addView(buildHeroCard());
        content.addView(UiKit.makeVerticalSpacer(ctx, 14));
        content.addView(buildUpdateCard());
        content.addView(UiKit.makeVerticalSpacer(ctx, 18));

        applySectionTitle = new TextView(ctx);
        applySectionTitle.setTextColor(UiKit.TEXT_SECONDARY);
        applySectionTitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        applySectionTitle.setTypeface(Typeface.DEFAULT_BOLD);
        applySectionTitle.setPadding(UiKit.dp(ctx, 4), 0, UiKit.dp(ctx, 4), UiKit.dp(ctx, 8));
        content.addView(applySectionTitle);

        content.addView(buildSamsungCard());
        content.addView(UiKit.makeVerticalSpacer(ctx, 10));
        content.addView(buildApplyCard(Strings.applyColorOsTitle(), true));
        content.addView(UiKit.makeVerticalSpacer(ctx, 10));
        content.addView(buildApplyCard(Strings.applyNothingTitle(), false));
        content.addView(UiKit.makeVerticalSpacer(ctx, 10));
        content.addView(buildLaunchersCard());
        content.addView(UiKit.makeVerticalSpacer(ctx, 14));
        content.addView(buildFooterCard());

        sv.addView(content, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        return sv;
    }

    private View buildHeroCard() {
        LinearLayout card = UiKit.makeGlassCard(ctx, 22, 18, 18);

        LinearLayout topRow = new LinearLayout(ctx);
        topRow.setOrientation(LinearLayout.HORIZONTAL);
        topRow.setGravity(Gravity.CENTER_VERTICAL);

        heroIcon = new ImageView(ctx);
        heroIcon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        LinearLayout.LayoutParams iconLp = new LinearLayout.LayoutParams(UiKit.dp(ctx, 64), UiKit.dp(ctx, 64));
        iconLp.rightMargin = UiKit.dp(ctx, 14);
        topRow.addView(heroIcon, iconLp);

        LinearLayout meta = new LinearLayout(ctx);
        meta.setOrientation(LinearLayout.VERTICAL);

        TextView title = new TextView(ctx);
        title.setText(Strings.appTitle());
        title.setTextColor(UiKit.TEXT_PRIMARY);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 20f);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        meta.addView(title);

        heroTagline = new TextView(ctx);
        heroTagline.setTextColor(UiKit.TEXT_SECONDARY);
        heroTagline.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        heroTagline.setPadding(0, UiKit.dp(ctx, 2), 0, UiKit.dp(ctx, 8));
        meta.addView(heroTagline);

        LinearLayout pills = new LinearLayout(ctx);
        pills.setOrientation(LinearLayout.HORIZONTAL);
        pills.setGravity(Gravity.CENTER_VERTICAL);

        TextView verPill = UiKit.makePillBadge(ctx, "v" + BuildInfo.VERSION_NAME,
                0x24FFFFFF, UiKit.TEXT_PRIMARY);
        pills.addView(verPill);
        pills.addView(UiKit.makeHorizontalSpacer(ctx, 6));

        heroShapeBadge = UiKit.makePillBadge(ctx, Strings.shapeBadge(BuildInfo.ICON_SHAPE),
                UiKit.INFO_BG, UiKit.INFO_FG);
        pills.addView(heroShapeBadge);

        meta.addView(pills);
        topRow.addView(meta, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        card.addView(topRow);

        // 3 Live Stats tiles
        LinearLayout statsRow = new LinearLayout(ctx);
        statsRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams statsLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        statsLp.topMargin = UiKit.dp(ctx, 16);

        statIconsLabel = addStatTile(statsRow, Strings.fmtInt(BuildInfo.ICON_COUNT), "");
        statsRow.addView(UiKit.makeHorizontalSpacer(ctx, 8));
        statCompLabel = addStatTile(statsRow, Strings.fmtInt(BuildInfo.COMPONENT_COUNT), "");
        statsRow.addView(UiKit.makeHorizontalSpacer(ctx, 8));
        statCalLabel = addStatTile(statsRow, Strings.fmtInt(BuildInfo.CALENDAR_COUNT), "");
        card.addView(statsRow, statsLp);

        // Quick action row
        LinearLayout actions = new LinearLayout(ctx);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams actLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        actLp.topMargin = UiKit.dp(ctx, 14);

        btnQuickBrowse = UiKit.makePrimaryButton(ctx, "");
        btnQuickBrowse.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.switchToTab(AppHost.TAB_ICONS); }
        });
        actions.addView(btnQuickBrowse, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.35f));
        actions.addView(UiKit.makeHorizontalSpacer(ctx, 8));

        btnQuickShape = UiKit.makeSecondaryButton(ctx, "");
        btnQuickShape.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.switchToTab(AppHost.TAB_SHAPE); }
        });
        actions.addView(btnQuickShape, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.85f));
        actions.addView(UiKit.makeHorizontalSpacer(ctx, 8));

        btnQuickRequest = UiKit.makeSecondaryButton(ctx, "");
        btnQuickRequest.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.switchToTab(AppHost.TAB_REQUEST); }
        });
        actions.addView(btnQuickRequest, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.85f));

        card.addView(actions, actLp);
        return card;
    }

    private TextView addStatTile(LinearLayout parent, String number, String label) {
        LinearLayout tile = new LinearLayout(ctx);
        tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER);
        tile.setBackground(UiKit.roundRect(ctx, 14, UiKit.CARD_SUBTLE, UiKit.BORDER_SUBTLE, 1f));
        tile.setPadding(UiKit.dp(ctx, 8), UiKit.dp(ctx, 11), UiKit.dp(ctx, 8), UiKit.dp(ctx, 11));

        TextView num = new TextView(ctx);
        num.setText(number);
        num.setTextColor(UiKit.TEXT_PRIMARY);
        num.setTextSize(TypedValue.COMPLEX_UNIT_SP, 16f);
        num.setTypeface(Typeface.DEFAULT_BOLD);
        num.setSingleLine(true);
        tile.addView(num);

        TextView lbl = new TextView(ctx);
        lbl.setText(label);
        lbl.setTextColor(UiKit.TEXT_SECONDARY);
        lbl.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f);
        lbl.setSingleLine(true);
        lbl.setEllipsize(TextUtils.TruncateAt.END);
        lbl.setPadding(0, UiKit.dp(ctx, 2), 0, 0);
        tile.addView(lbl);

        parent.addView(tile, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        return lbl;
    }

    private View buildUpdateCard() {
        LinearLayout card = UiKit.makeGlassCard(ctx, 20, 16, 16);

        LinearLayout header = new LinearLayout(ctx);
        header.setOrientation(LinearLayout.HORIZONTAL);
        header.setGravity(Gravity.CENTER_VERTICAL);

        LinearLayout titleCol = new LinearLayout(ctx);
        titleCol.setOrientation(LinearLayout.VERTICAL);

        updTitle = new TextView(ctx);
        updTitle.setTextColor(UiKit.TEXT_PRIMARY);
        updTitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15.5f);
        updTitle.setTypeface(Typeface.DEFAULT_BOLD);
        titleCol.addView(updTitle);

        updCurrentVer = new TextView(ctx);
        updCurrentVer.setTextColor(UiKit.TEXT_MUTED);
        updCurrentVer.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11.5f);
        titleCol.addView(updCurrentVer);

        header.addView(titleCol, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnCheckNow = UiKit.makeSecondaryButton(ctx, "");
        btnCheckNow.setPadding(UiKit.dp(ctx, 13), UiKit.dp(ctx, 7), UiKit.dp(ctx, 13), UiKit.dp(ctx, 7));
        btnCheckNow.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { startUpdateCheck(); }
        });
        header.addView(btnCheckNow);
        card.addView(header);

        // Status pill + date
        LinearLayout statusRow = new LinearLayout(ctx);
        statusRow.setOrientation(LinearLayout.HORIZONTAL);
        statusRow.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams statusLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        statusLp.topMargin = UiKit.dp(ctx, 12);

        updStatusBadge = UiKit.makePillBadge(ctx, "", UiKit.INFO_BG, UiKit.INFO_FG);
        statusRow.addView(updStatusBadge);
        statusRow.addView(UiKit.makeHorizontalSpacer(ctx, 8));

        updPublishedDate = new TextView(ctx);
        updPublishedDate.setTextColor(UiKit.TEXT_MUTED);
        updPublishedDate.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11.5f);
        statusRow.addView(updPublishedDate);
        card.addView(statusRow, statusLp);

        updDetail = new TextView(ctx);
        updDetail.setTextColor(UiKit.TEXT_SECONDARY);
        updDetail.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        updDetail.setLineSpacing(UiKit.dpf(ctx, 3), 1f);
        updDetail.setPadding(0, UiKit.dp(ctx, 8), 0, 0);
        card.addView(updDetail);

        // Release notes preview
        updNotesBox = new LinearLayout(ctx);
        updNotesBox.setOrientation(LinearLayout.VERTICAL);
        updNotesBox.setBackground(UiKit.roundRect(ctx, 12, UiKit.CARD_SUBTLE, UiKit.BORDER_SUBTLE, 1f));
        updNotesBox.setPadding(UiKit.dp(ctx, 12), UiKit.dp(ctx, 10), UiKit.dp(ctx, 12), UiKit.dp(ctx, 10));
        LinearLayout.LayoutParams notesLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        notesLp.topMargin = UiKit.dp(ctx, 10);

        updNotesHeader = new TextView(ctx);
        updNotesHeader.setTextColor(UiKit.TEXT_PRIMARY);
        updNotesHeader.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        updNotesHeader.setTypeface(Typeface.DEFAULT_BOLD);
        updNotesBox.addView(updNotesHeader);

        updNotesBody = new TextView(ctx);
        updNotesBody.setTextColor(UiKit.TEXT_SECONDARY);
        updNotesBody.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        updNotesBody.setLineSpacing(UiKit.dpf(ctx, 2.5f), 1f);
        updNotesBody.setMaxLines(6);
        updNotesBody.setEllipsize(TextUtils.TruncateAt.END);
        updNotesBody.setPadding(0, UiKit.dp(ctx, 4), 0, 0);
        updNotesBox.addView(updNotesBody);
        updNotesBox.setVisibility(View.GONE);
        card.addView(updNotesBox, notesLp);

        updAssetLine = new TextView(ctx);
        updAssetLine.setTextColor(UiKit.TEXT_MUTED);
        updAssetLine.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11.5f);
        updAssetLine.setPadding(0, UiKit.dp(ctx, 8), 0, 0);
        updAssetLine.setVisibility(View.GONE);
        card.addView(updAssetLine);

        // Progress box (shown during download)
        updProgressBox = new LinearLayout(ctx);
        updProgressBox.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams progBoxLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        progBoxLp.topMargin = UiKit.dp(ctx, 10);

        LinearLayout track = new LinearLayout(ctx);
        track.setOrientation(LinearLayout.HORIZONTAL);
        track.setBackground(UiKit.roundRect(ctx, 999, 0x22FFFFFF, 0, 0));
        track.setClipToOutline(true);
        updProgressFill = new View(ctx);
        updProgressFill.setBackgroundColor(UiKit.PILL_PRIMARY_BG);
        updProgressRest = new View(ctx);
        track.addView(updProgressFill, new LinearLayout.LayoutParams(0, UiKit.dp(ctx, 6), 0f));
        track.addView(updProgressRest, new LinearLayout.LayoutParams(0, UiKit.dp(ctx, 6), 1f));
        updProgressBox.addView(track, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, UiKit.dp(ctx, 6)));

        LinearLayout progRow = new LinearLayout(ctx);
        progRow.setOrientation(LinearLayout.HORIZONTAL);
        progRow.setGravity(Gravity.CENTER_VERTICAL);
        progRow.setPadding(0, UiKit.dp(ctx, 6), 0, 0);

        updProgressText = new TextView(ctx);
        updProgressText.setTextColor(UiKit.TEXT_SECONDARY);
        updProgressText.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        progRow.addView(updProgressText, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnCancelDl = UiKit.makeSecondaryButton(ctx, "");
        btnCancelDl.setPadding(UiKit.dp(ctx, 12), UiKit.dp(ctx, 5), UiKit.dp(ctx, 12), UiKit.dp(ctx, 5));
        btnCancelDl.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (activeDownload != null) activeDownload.cancel();
            }
        });
        progRow.addView(btnCancelDl);
        updProgressBox.addView(progRow);
        updProgressBox.setVisibility(View.GONE);
        card.addView(updProgressBox, progBoxLp);

        // Action buttons
        updActionsRow = new LinearLayout(ctx);
        updActionsRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams btnRowLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        btnRowLp.topMargin = UiKit.dp(ctx, 12);

        btnDownloadInstall = UiKit.makePrimaryButton(ctx, "");
        btnDownloadInstall.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { startDownloadForCurrentShape(); }
        });
        updActionsRow.addView(btnDownloadInstall, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1.25f));

        btnRetryCheck = UiKit.makePrimaryButton(ctx, "");
        btnRetryCheck.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { startUpdateCheck(); }
        });
        updActionsRow.addView(btnRetryCheck, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.9f));

        btnOpenGithub = UiKit.makeSecondaryButton(ctx, "");
        btnOpenGithub.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                String url = (lastRelease != null && lastRelease.htmlUrl != null && !lastRelease.htmlUrl.isEmpty())
                        ? lastRelease.htmlUrl : BuildInfo.RELEASES_URL;
                host.openUrl(url);
            }
        });
        LinearLayout.LayoutParams ghLp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        ghLp.leftMargin = UiKit.dp(ctx, 8);
        updActionsRow.addView(btnOpenGithub, ghLp);

        card.addView(updActionsRow, btnRowLp);
        return card;
    }

    private View buildSamsungCard() {
        LinearLayout card = UiKit.makeGlassCard(ctx, 18, 16, 14);

        TextView title = new TextView(ctx);
        title.setText(Strings.applySamsungTitle());
        title.setTextColor(UiKit.TEXT_PRIMARY);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(title);

        samsungSteps = new TextView(ctx);
        samsungSteps.setTextColor(UiKit.TEXT_SECONDARY);
        samsungSteps.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        samsungSteps.setLineSpacing(UiKit.dpf(ctx, 3), 1f);
        samsungSteps.setPadding(0, UiKit.dp(ctx, 6), 0, 0);
        card.addView(samsungSteps);

        samsungCalTip = new TextView(ctx);
        samsungCalTip.setTextColor(UiKit.WARN_FG);
        samsungCalTip.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        samsungCalTip.setLineSpacing(UiKit.dpf(ctx, 2.5f), 1f);
        samsungCalTip.setBackground(UiKit.roundRect(ctx, 12, UiKit.WARN_BG, 0x33F8C66B, 1f));
        samsungCalTip.setPadding(UiKit.dp(ctx, 11), UiKit.dp(ctx, 8), UiKit.dp(ctx, 11), UiKit.dp(ctx, 8));
        LinearLayout.LayoutParams tipLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tipLp.topMargin = UiKit.dp(ctx, 10);
        card.addView(samsungCalTip, tipLp);

        btnOpenThemePark = UiKit.makeSecondaryButton(ctx, "");
        btnOpenThemePark.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.openThemePark(); }
        });
        LinearLayout.LayoutParams tpLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tpLp.topMargin = UiKit.dp(ctx, 10);
        card.addView(btnOpenThemePark, tpLp);

        return card;
    }

    private View buildApplyCard(String titleText, boolean isColorOs) {
        LinearLayout card = UiKit.makeGlassCard(ctx, 18, 16, 14);
        TextView title = new TextView(ctx);
        title.setText(titleText);
        title.setTextColor(UiKit.TEXT_PRIMARY);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(title);

        TextView body = new TextView(ctx);
        body.setTextColor(UiKit.TEXT_SECONDARY);
        body.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        body.setLineSpacing(UiKit.dpf(ctx, 3), 1f);
        body.setPadding(0, UiKit.dp(ctx, 6), 0, 0);
        card.addView(body);

        if (isColorOs) colorOsSteps = body;
        else nothingSteps = body;
        return card;
    }

    private View buildLaunchersCard() {
        LinearLayout card = UiKit.makeGlassCard(ctx, 18, 16, 14);
        launchersTitle = new TextView(ctx);
        launchersTitle.setTextColor(UiKit.TEXT_PRIMARY);
        launchersTitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);
        launchersTitle.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(launchersTitle);

        launchersSteps = new TextView(ctx);
        launchersSteps.setTextColor(UiKit.TEXT_SECONDARY);
        launchersSteps.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        launchersSteps.setLineSpacing(UiKit.dpf(ctx, 3), 1f);
        launchersSteps.setPadding(0, UiKit.dp(ctx, 6), 0, 0);
        card.addView(launchersSteps);
        return card;
    }

    private View buildFooterCard() {
        LinearLayout card = new LinearLayout(ctx);
        card.setOrientation(LinearLayout.HORIZONTAL);
        card.setGravity(Gravity.CENTER_VERTICAL);
        card.setBackground(UiKit.roundRect(ctx, 16, UiKit.CARD_SUBTLE, UiKit.BORDER_SUBTLE, 1f));
        card.setPadding(UiKit.dp(ctx, 14), UiKit.dp(ctx, 11), UiKit.dp(ctx, 12), UiKit.dp(ctx, 11));

        footerLicense = new TextView(ctx);
        footerLicense.setTextColor(UiKit.TEXT_MUTED);
        footerLicense.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        card.addView(footerLicense, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        btnFooterGithub = UiKit.makeSecondaryButton(ctx, "");
        btnFooterGithub.setPadding(UiKit.dp(ctx, 12), UiKit.dp(ctx, 6), UiKit.dp(ctx, 12), UiKit.dp(ctx, 6));
        btnFooterGithub.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { host.openUrl("https://github.com/" + BuildInfo.GITHUB_REPO); }
        });
        card.addView(btnFooterGithub);
        return card;
    }

    private void triggerSilentCheckOnce() {
        if (silentCheckStarted) return;
        silentCheckStarted = true;
        startUpdateCheck();
    }

    private void startUpdateCheck() {
        if (updateState == STATE_DOWNLOADING) return;
        updateState = STATE_CHECKING;
        renderUpdateState();
        host.getUpdateChecker().checkLatestAsync(new UpdateChecker.CheckCallback() {
            @Override
            public void onResult(UpdateChecker.ReleaseInfo release) {
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                lastRelease = release;
                updateState = release.isNewerThanCurrent() ? STATE_AVAILABLE : STATE_UP_TO_DATE;
                renderUpdateState();
            }

            @Override
            public void onError(boolean rateLimited, String detail) {
                if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                updateState = rateLimited ? STATE_ERROR_RATE : STATE_ERROR_OFFLINE;
                renderUpdateState();
            }
        });
    }

    private void startDownloadForCurrentShape() {
        if (lastRelease == null) return;
        UpdateChecker.AssetInfo asset = lastRelease.getAssetForShape(BuildInfo.ICON_SHAPE);
        if (asset == null) {
            host.openUrl(lastRelease.htmlUrl != null ? lastRelease.htmlUrl : BuildInfo.RELEASES_URL);
            return;
        }
        updateState = STATE_DOWNLOADING;
        dlBytes = 0L;
        dlTotal = asset.sizeBytes;
        renderUpdateState();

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
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        updateState = STATE_AVAILABLE;
                        renderUpdateState();
                        updDetail.setText(Strings.updateInstalling());
                        host.installDownloadedApk(apkFile);
                    }

                    @Override
                    public void onCancelled() {
                        activeDownload = null;
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        updateState = STATE_AVAILABLE;
                        renderUpdateState();
                        updDetail.setText(Strings.updateCancelled());
                    }

                    @Override
                    public void onError(String message) {
                        activeDownload = null;
                        if (host.getActivity().isFinishing() || host.getActivity().isDestroyed()) return;
                        lastDownloadErr = message;
                        updateState = STATE_DOWNLOAD_ERR;
                        renderUpdateState();
                    }
                });
    }

    private void renderDownloadProgress() {
        float frac = (dlTotal > 0L) ? Math.min(1f, Math.max(0.02f, (float) dlBytes / (float) dlTotal)) : 0.35f;
        LinearLayout.LayoutParams lpFill = (LinearLayout.LayoutParams) updProgressFill.getLayoutParams();
        LinearLayout.LayoutParams lpRest = (LinearLayout.LayoutParams) updProgressRest.getLayoutParams();
        lpFill.weight = frac;
        lpRest.weight = Math.max(0f, 1f - frac);
        updProgressFill.setLayoutParams(lpFill);
        updProgressRest.setLayoutParams(lpRest);

        if (dlTotal > 0L) {
            int pct = (int) Math.min(100L, (dlBytes * 100L) / dlTotal);
            updProgressText.setText(Strings.updateDownloading(pct, Strings.fmtBytes(dlBytes), Strings.fmtBytes(dlTotal)));
        } else {
            updProgressText.setText(Strings.updateDownloadingIndet(Strings.fmtBytes(dlBytes)));
        }
    }

    private void renderUpdateState() {
        btnCheckNow.setText(Strings.updateCheckBtn());
        btnCheckNow.setEnabled(updateState != STATE_CHECKING && updateState != STATE_DOWNLOADING);
        btnCheckNow.setAlpha(btnCheckNow.isEnabled() ? 1f : 0.45f);
        btnCancelDl.setText(Strings.updateCancel());
        btnDownloadInstall.setText(Strings.updateDownloadBtn());
        btnOpenGithub.setText(Strings.updateOpenGithub());
        btnRetryCheck.setText(Strings.updateRetry());
        updNotesHeader.setText(Strings.updateNotesTitle());

        updNotesBox.setVisibility(View.GONE);
        updAssetLine.setVisibility(View.GONE);
        updProgressBox.setVisibility(View.GONE);
        updPublishedDate.setVisibility(View.GONE);
        btnDownloadInstall.setVisibility(View.GONE);
        btnRetryCheck.setVisibility(View.GONE);
        btnOpenGithub.setVisibility(View.GONE);

        LinearLayout.LayoutParams ghLp = (LinearLayout.LayoutParams) btnOpenGithub.getLayoutParams();

        switch (updateState) {
            case STATE_CHECKING:
            case STATE_IDLE:
                styleBadge(updStatusBadge, Strings.updateCheckBtn(), UiKit.INFO_BG, UiKit.INFO_FG);
                updDetail.setText(Strings.updateChecking());
                updActionsRow.setVisibility(View.GONE);
                break;

            case STATE_UP_TO_DATE:
                styleBadge(updStatusBadge, Strings.updateUpToDate(), UiKit.SUCCESS_BG, UiKit.SUCCESS_FG);
                if (lastRelease != null && !lastRelease.publishedDate.isEmpty()) {
                    updPublishedDate.setText(Strings.updatePublished(lastRelease.publishedDate));
                    updPublishedDate.setVisibility(View.VISIBLE);
                }
                updDetail.setText(Strings.updateUpToDateDetail(BuildInfo.VERSION_NAME));
                updActionsRow.setVisibility(View.VISIBLE);
                btnOpenGithub.setVisibility(View.VISIBLE);
                ghLp.leftMargin = 0;
                btnOpenGithub.setLayoutParams(ghLp);
                break;

            case STATE_AVAILABLE:
            case STATE_DOWNLOADING:
            case STATE_DOWNLOAD_ERR:
                String latestVer = lastRelease != null ? lastRelease.version : "";
                styleBadge(updStatusBadge, Strings.updateAvailable(latestVer), UiKit.INFO_BG, UiKit.INFO_FG);
                if (lastRelease != null && !lastRelease.publishedDate.isEmpty()) {
                    updPublishedDate.setText(Strings.updatePublished(lastRelease.publishedDate));
                    updPublishedDate.setVisibility(View.VISIBLE);
                }
                UpdateChecker.AssetInfo asset = lastRelease != null
                        ? lastRelease.getAssetForShape(BuildInfo.ICON_SHAPE) : null;
                if (updateState == STATE_DOWNLOAD_ERR) {
                    updDetail.setText(Strings.updateDownloadFailed(lastDownloadErr));
                } else if (asset == null) {
                    updDetail.setText(Strings.updateErrNoAsset());
                } else {
                    updDetail.setText(Strings.updateMatchedAsset(asset.name, Strings.fmtBytes(asset.sizeBytes)));
                }
                if (lastRelease != null && !lastRelease.body.isEmpty()) {
                    updNotesBody.setText(cleanReleaseNotes(lastRelease.body));
                    updNotesBox.setVisibility(View.VISIBLE);
                }
                if (updateState == STATE_DOWNLOADING) {
                    updProgressBox.setVisibility(View.VISIBLE);
                    renderDownloadProgress();
                    updActionsRow.setVisibility(View.GONE);
                } else {
                    updActionsRow.setVisibility(View.VISIBLE);
                    if (asset != null) {
                        btnDownloadInstall.setVisibility(View.VISIBLE);
                        ghLp.leftMargin = UiKit.dp(ctx, 8);
                    } else {
                        ghLp.leftMargin = 0;
                    }
                    btnOpenGithub.setVisibility(View.VISIBLE);
                    btnOpenGithub.setLayoutParams(ghLp);
                }
                break;

            case STATE_ERROR_RATE:
                styleBadge(updStatusBadge, "GitHub API", UiKit.WARN_BG, UiKit.WARN_FG);
                updDetail.setText(Strings.updateErrRateLimit());
                updActionsRow.setVisibility(View.VISIBLE);
                btnRetryCheck.setVisibility(View.VISIBLE);
                btnOpenGithub.setVisibility(View.VISIBLE);
                ghLp.leftMargin = UiKit.dp(ctx, 8);
                btnOpenGithub.setLayoutParams(ghLp);
                break;

            case STATE_ERROR_OFFLINE:
            default:
                styleBadge(updStatusBadge, Strings.updateRetry(), UiKit.ERROR_BG, UiKit.ERROR_FG);
                updDetail.setText(Strings.updateErrOffline());
                updActionsRow.setVisibility(View.VISIBLE);
                btnRetryCheck.setVisibility(View.VISIBLE);
                btnOpenGithub.setVisibility(View.VISIBLE);
                ghLp.leftMargin = UiKit.dp(ctx, 8);
                btnOpenGithub.setLayoutParams(ghLp);
                break;
        }
    }

    private static String cleanReleaseNotes(String raw) {
        String s = raw.replace("\r\n", "\n").replace("### ", "").replace("## ", "").replace("# ", "")
                .replace("**", "").trim();
        if (s.length() > 420) {
            s = s.substring(0, 420).trim() + "...";
        }
        return s;
    }

    private void styleBadge(TextView tv, String text, int bg, int fg) {
        tv.setText(text);
        tv.setTextColor(fg);
        tv.setBackground(UiKit.roundRect(ctx, 999, bg, 0, 0));
    }

    @Override
    public View getView() {
        return root;
    }

    @Override
    public void onShow() {
        btnOpenThemePark.setVisibility(host.isThemeParkInstalled() ? View.VISIBLE : View.GONE);
    }

    @Override
    public void refreshStrings() {
        heroTagline.setText(Strings.tagline());
        heroShapeBadge.setText(Strings.shapeBadge(BuildInfo.ICON_SHAPE));
        statIconsLabel.setText(Strings.statIcons());
        statCompLabel.setText(Strings.statComponents());
        statCalLabel.setText(Strings.statCalendars());
        btnQuickBrowse.setText(Strings.quickBrowse());
        btnQuickShape.setText(Strings.quickShape());
        btnQuickRequest.setText(Strings.quickRequest());

        updTitle.setText(Strings.updateTitle());
        updCurrentVer.setText(Strings.updateCurrentVer(BuildInfo.VERSION_NAME));
        renderUpdateState();

        applySectionTitle.setText(Strings.applySectionTitle());
        samsungSteps.setText(Strings.applySamsungSteps());
        samsungCalTip.setText(Strings.applySamsungCalTip());
        btnOpenThemePark.setText(Strings.openThemePark());
        btnOpenThemePark.setVisibility(host.isThemeParkInstalled() ? View.VISIBLE : View.GONE);
        colorOsSteps.setText(Strings.applyColorOsSteps());
        nothingSteps.setText(Strings.applyNothingSteps());
        launchersTitle.setText(Strings.applyLaunchersTitle());
        launchersSteps.setText(Strings.applyLaunchersSteps());
        footerLicense.setText(Strings.footerLicense());
        btnFooterGithub.setText(Strings.footerGithubBtn());
    }

    @Override
    public void onShapeChanged(String newShape) {
        String iconName = host.getBitmapEngine().getDrawableId("notion_glass") != 0 ? "notion_glass" : "ic_pack";
        host.getBitmapEngine().loadPackIconAsync(heroIcon, iconName, newShape);
    }

    public void shutdown() {
        if (activeDownload != null) {
            activeDownload.cancel();
            activeDownload = null;
        }
    }
}
