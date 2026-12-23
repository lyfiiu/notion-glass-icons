package com.liyifu.notionicons;

import java.text.NumberFormat;
import java.util.Locale;

/**
 * Live bilingual (Simplified Chinese / English) string provider.
 */
public final class Strings {
    private static volatile boolean sChinese = false;

    private Strings() {}

    public static void setChinese(boolean zh) {
        sChinese = zh;
    }

    public static boolean isChinese() {
        return sChinese;
    }

    private static String t(String zh, String en) {
        return sChinese ? zh : en;
    }

    public static String fmtInt(int value) {
        return NumberFormat.getIntegerInstance(Locale.US).format(value);
    }

    public static String fmtBytes(long bytes) {
        if (bytes < 0) return "";
        if (bytes < 1024L) return bytes + " B";
        if (bytes < 1024L * 1024L) return String.format(Locale.US, "%.1f KB", bytes / 1024.0);
        return String.format(Locale.US, "%.1f MB", bytes / (1024.0 * 1024.0));
    }

    // Top bar & Tabs
    public static String appTitle() { return "Notion Glass Icons"; }
    public static String pickerTitle() { return t("选择图标", "Pick an Icon"); }
    public static String tabHome() { return t("首页", "Home"); }
    public static String tabIcons() { return t("图标", "Icons"); }
    public static String tabShape() { return t("形状", "Shape"); }
    public static String tabRequest() { return t("申请", "Request"); }

    // Shape names
    public static String shapeShort(String shape) {
        return AppPrefs.SHAPE_CIRCLE.equals(shape)
                ? t("圆形", "Circle")
                : t("方圆", "Squircle");
    }

    public static String shapeFull(String shape) {
        return AppPrefs.SHAPE_CIRCLE.equals(shape)
                ? t("圆形液态玻璃", "Circle Liquid Glass")
                : t("方圆液态玻璃", "Squircle Liquid Glass");
    }

    public static String shapeBadge(String shape) {
        return AppPrefs.SHAPE_CIRCLE.equals(shape)
                ? t("圆形版", "Circle")
                : t("方圆版", "Squircle");
    }

    // Home tab
    public static String tagline() {
        return t("深色液态玻璃手绘简约图标包", "Hand-drawn monochrome icons on dark liquid glass");
    }
    public static String statIcons() { return t("图标", "Icons"); }
    public static String statComponents() { return t("组件", "Components"); }
    public static String statCalendars() { return t("动态日历", "Calendars"); }
    public static String quickBrowse() { return t("浏览全部图标", "Browse Icons"); }
    public static String quickShape() { return t("背景形状", "Shape"); }
    public static String quickRequest() { return t("申请适配", "Request"); }

    // Update card
    public static String updateTitle() { return t("检查更新", "Updates"); }
    public static String updateCurrentVer(String ver) {
        return t("当前 v" + ver, "Current v" + ver);
    }
    public static String updateCheckBtn() { return t("检查更新", "Check"); }
    public static String updateChecking() {
        return t("正在连接 GitHub 检查最新版本...", "Checking GitHub Releases...");
    }
    public static String updateUpToDate() { return t("已是最新版本", "Up to date"); }
    public static String updateUpToDateDetail(String ver) {
        return t("当前已安装最新版 v" + ver + "。", "You are running the latest release v" + ver + ".");
    }
    public static String updateAvailable(String ver) {
        return t("发现新版本 v" + ver, "Update available: v" + ver);
    }
    public static String updatePublished(String date) {
        return t("发布于 " + date, "Published " + date);
    }
    public static String updateNotesTitle() { return t("更新内容", "Release Notes"); }
    public static String updateMatchedAsset(String name, String size) {
        return t("匹配安装包：" + name + (size.isEmpty() ? "" : "（" + size + "）"),
                "Matched APK: " + name + (size.isEmpty() ? "" : " (" + size + ")"));
    }
    public static String updateDownloadBtn() { return t("下载并安装", "Download & Install"); }
    public static String updateOpenGithub() { return t("在浏览器打开", "Open on GitHub"); }
    public static String updateRetry() { return t("重试", "Retry"); }
    public static String updateCancel() { return t("取消", "Cancel"); }
    public static String updateDownloading(int pct, String done, String total) {
        return t("正在下载 " + pct + "%（" + done + " / " + total + "）",
                "Downloading " + pct + "% (" + done + " / " + total + ")");
    }
    public static String updateDownloadingIndet(String done) {
        return t("正在下载 " + done + "...", "Downloading " + done + "...");
    }
    public static String updateCancelled() { return t("已取消下载", "Download cancelled"); }
    public static String updateInstalling() {
        return t("下载完成，正在调起系统安装程序...", "Download complete. Launching installer...");
    }
    public static String updateDownloadFailed(String reason) {
        return t("下载失败：" + reason, "Download failed: " + reason);
    }
    public static String updateErrOffline() {
        return t("无法连接 GitHub，请检查网络或代理后重试。", "Unable to reach GitHub. Check your network and retry.");
    }
    public static String updateErrRateLimit() {
        return t("GitHub API 暂时受限，可直接前往发布页下载。", "GitHub API rate limit reached. Open Releases in browser.");
    }
    public static String updateErrNoAsset() {
        return t("最新版本未找到对应形状的 APK，请前往 GitHub 查看。",
                "No matching APK asset found in the latest release. Open GitHub Releases.");
    }
    public static String installPermTitle() { return t("需要允许安装应用", "Allow App Installs"); }
    public static String installPermBody() {
        return t("请在系统设置中开启“允许来自此来源的应用”，返回后将自动继续安装。",
                "Please enable \"Allow from this source\" in system settings. Installation will resume automatically when you return.");
    }
    public static String installPermAction() { return t("前往设置", "Open Settings"); }

    // How to Apply
    public static String applySectionTitle() { return t("应用方式", "How to Apply"); }
    public static String applySamsungTitle() { return "Samsung One UI · Theme Park"; }
    public static String applySamsungSteps() {
        return t("Good Lock → Theme Park → 图标 → 新建 → 图标包 → 选择 Notion Icons → 保存并应用",
                "Good Lock → Theme Park → Icon → Create new → Iconpack → Notion Icons → Save & Apply");
    }
    public static String applySamsungCalTip() {
        return t("日历提示：若应用后三星日历不再随日期变化，请在 Theme Park 中单独重置日历图标，或重新应用一次图标包。",
                "Calendar tip: If Samsung Calendar stops updating the date, reset only the Calendar icon in Theme Park or re-apply the pack.");
    }
    public static String openThemePark() { return t("打开 Theme Park", "Open Theme Park"); }
    public static String themeParkNotFound() {
        return t("未检测到 Theme Park，请先通过 Samsung Good Lock 安装",
                "Theme Park not found. Install it from Samsung Good Lock first.");
    }
    public static String applyColorOsTitle() { return "ColorOS / OxygenOS / Realme UI"; }
    public static String applyColorOsSteps() {
        return t("长按桌面空白处 → 图标 → 自定义 / 第三方 → 选择 Notion Icons",
                "Long-press Home screen → Icons → Custom / Third-party → Notion Icons");
    }
    public static String applyNothingTitle() { return "Nothing OS / ASUS / POCO / OriginOS"; }
    public static String applyNothingSteps() {
        return t("桌面设置 → 图标包 → 选择 Notion Icons",
                "Home Settings → Icon pack → Notion Icons");
    }
    public static String applyLaunchersTitle() { return t("第三方启动器", "3rd-Party Launchers"); }
    public static String applyLaunchersSteps() {
        return t("支持 Lawnchair、Nova、Niagara、Smart Launcher、Hyperion、Apex、ADW 等，在启动器图标设置中选择 Notion Icons。",
                "Supported by Lawnchair, Nova, Niagara, Smart Launcher, Hyperion, Apex, and ADW via launcher icon settings.");
    }
    public static String footerLicense() {
        return t("开源免费 · Apache-2.0 许可协议", "Open Source · Apache-2.0 License");
    }
    public static String footerGithubBtn() { return t("GitHub 仓库", "GitHub Repo"); }

    // Icons Browser tab
    public static String pickerBanner(String shape) {
        return t("启动器选图模式：点击任意图标即可应用（当前预览：" + shapeShort(shape) + "）",
                "Picker mode: tap any icon to return it (Preview: " + shapeShort(shape) + ")");
    }
    public static String iconsSearchHint(int total) {
        return t("搜索 " + fmtInt(total) + " 个图标（名称 / 包名）...",
                "Search " + fmtInt(total) + " icons (name or package)...");
    }
    public static String catAll() { return t("全部", "All"); }
    public static String catInstalled() { return t("本机已装", "Installed"); }
    public static String catFeatured() { return t("角色与特色", "Featured"); }
    public static String catCalendar() { return t("动态日历", "Calendar"); }
    public static String iconsCountLine(int count) {
        return t("显示 " + fmtInt(count) + " 个图标", "Showing " + fmtInt(count) + " icons");
    }
    public static String iconsPreviewChip(String shape) {
        return t("预览：" + shapeShort(shape), "Preview: " + shapeShort(shape));
    }
    public static String iconsLoading() { return t("正在加载图标库...", "Loading icon catalog..."); }
    public static String iconsEmpty() { return t("未找到匹配的图标", "No matching icons found"); }
    public static String iconsClearFilter() { return t("清除筛选", "Clear filter"); }
    public static String detailDrawable() { return t("图标资源名", "Drawable"); }
    public static String detailCategory() { return t("分类", "Category"); }
    public static String detailCategoryName(String cat) {
        if ("featured".equals(cat)) return catFeatured();
        if ("calendar".equals(cat)) return catCalendar();
        return t("图标库", "Catalog");
    }
    public static String detailPackages() { return t("关联包名", "Matched Packages"); }
    public static String detailNoPackages() {
        return t("动态日历日期图标或通用图标", "Dynamic calendar tile or standalone glyph");
    }
    public static String detailInstalledBadge() { return t("本机已装", "Installed"); }
    public static String detailPickBtn() { return t("选择此图标", "Pick This Icon"); }
    public static String detailCopyBtn() { return t("复制名称", "Copy Name"); }
    public static String close() { return t("关闭", "Close"); }
    public static String copiedToast(String text) { return t("已复制：" + text, "Copied: " + text); }

    // Shape tab
    public static String shapeHeaderTitle() { return t("选择背景形状", "Background Shape"); }
    public static String shapeInstalledLabel(String shape) {
        return t("当前安装包形状：" + shapeFull(shape), "Installed APK: " + shapeFull(shape));
    }
    public static String shapePreviewLabel(String shape) {
        return t("当前应用内预览：" + shapeShort(shape), "In-app preview: " + shapeShort(shape));
    }
    public static String shapeSquircleTitle() { return t("方圆液态玻璃", "Squircle"); }
    public static String shapeSquircleSub() { return t("默认 · 经典超椭圆", "Default · Superellipse"); }
    public static String shapeCircleTitle() { return t("圆形液态玻璃", "Circle"); }
    public static String shapeCircleSub() { return t("360° 纯圆高光", "True 360° Specular"); }
    public static String shapeTagPreviewing() { return t("预览中", "Previewing"); }
    public static String shapeTagInstalled() { return t("已安装", "Installed"); }
    public static String shapeApplyTitle(String targetShape) {
        return t("应用" + shapeShort(targetShape) + "到桌面",
                "Apply " + shapeShort(targetShape) + " to Home Screen");
    }
    public static String shapeApplyDesc(String targetShape) {
        String s = shapeShort(targetShape);
        return t("应用内图标预览与启动器选图已即时切换为" + s + "。由于桌面启动器与 Theme Park 直接读取 APK 内静态图标，点击下方按钮下载并覆盖安装" + s + "版 APK 即可让整个桌面切换为" + s + "形状。",
                "In-app preview and icon picker are now using " + s + ". Because launchers and Theme Park read static APK drawables, download and install the " + s + " APK in-place to apply it to your entire home screen.");
    }
    public static String shapeDownloadBtn(String targetShape) {
        return t("下载并切换为" + shapeShort(targetShape) + "版",
                "Download & Switch to " + shapeShort(targetShape));
    }
    public static String shapeFetchingRelease(String targetShape) {
        return t("正在获取最新" + shapeShort(targetShape) + "版 APK...",
                "Fetching latest " + shapeShort(targetShape) + " APK...");
    }
    public static String shapeAlreadyTitle(String shape) {
        return t("当前桌面安装包已是" + shapeShort(shape) + "版",
                "Installed APK Is Already " + shapeShort(shape));
    }
    public static String shapeAlreadyDesc(String shape) {
        return t("你的设备已安装" + shapeFull(shape) + "版本，在桌面启动器或 Samsung Theme Park 中应用 Notion Icons 即可呈现此效果。",
                "Your device already has the " + shapeFull(shape) + " APK installed. Apply Notion Icons in your launcher or Theme Park.");
    }

    // Request tab
    public static String reqTabUnthemed(int count) {
        return t("未适配 (" + count + ")", "Unthemed (" + count + ")");
    }
    public static String reqTabAll(int count) {
        return t("全部应用 (" + count + ")", "All Apps (" + count + ")");
    }
    public static String reqSearchHint() {
        return t("搜索应用名称或包名...", "Search app name or package...");
    }
    public static String reqSelectUnthemed() { return t("全选未适配", "Select Unthemed"); }
    public static String reqClear() { return t("清空", "Clear"); }
    public static String reqRescan() { return t("刷新", "Rescan"); }
    public static String reqScanning() {
        return t("正在扫描已安装应用并比对适配列表...", "Scanning installed apps against appfilter.xml...");
    }
    public static String reqEmptyUnthemed() {
        return t("所有已安装的桌面应用均已适配！\n你也可以切换到“全部应用”申请重绘。",
                "All installed launcher apps are themed!\nSwitch to \"All Apps\" to request redesigns.");
    }
    public static String reqEmptySearch() { return t("没有找到匹配的应用", "No matching apps"); }
    public static String reqStatusUnthemed() { return t("未适配", "Unthemed"); }
    public static String reqStatusThemed() { return t("已适配", "Themed"); }
    public static String reqSelectedCount(int count) {
        return t("已选 " + count + " 个应用", count + " selected");
    }
    public static String reqSelectHint() {
        return t("勾选上方应用以自动提取包名、Activity 与原图标",
                "Select apps above to extract package, activity & original icons");
    }
    public static String reqBtnGithub() { return t("GitHub 提交", "GitHub Issue"); }
    public static String reqBtnZip() { return t("导出 ZIP", "Export ZIP"); }
    public static String reqBtnCopy() { return t("复制信息", "Copy"); }
    public static String reqCopiedToast(int count) {
        return t("已复制 " + count + " 个应用的适配信息与 appfilter 代码",
                "Copied request info & appfilter lines for " + count + " app(s)");
    }
    public static String reqGithubCopiedFallback() {
        return t("应用数量较多，完整内容已复制到剪贴板，请在 GitHub 页面直接粘贴",
                "Large batch copied to clipboard — paste it into the GitHub issue page");
    }
    public static String reqBatchDialogTitle(int count) {
        return t("已复制 " + count + " 个应用信息",
                "Copied " + count + " Apps to Clipboard");
    }
    public static String reqBatchDialogBody(int count) {
        return t("你一次选择了 " + count + " 个应用，超出浏览器链接长度限制。\n\n完整的组件列表（ComponentInfo）和 appfilter.xml 代码已自动复制到剪贴板。点击下方按钮打开 GitHub 后，请先在表单的“组件 / Component(s)”或“备注 / Notes”框中粘贴，再点击提交，否则 Issue 正文会为空。",
                "You selected " + count + " apps, which exceeds the browser URL length limit.\n\nThe full ComponentInfo list and appfilter.xml snippet have been copied to your clipboard. After opening GitHub, please paste them into the \"Component(s)\" or \"Notes\" field before submitting so the issue is not blank.");
    }
    public static String reqBatchDialogOpenBtn() {
        return t("打开 GitHub", "Open GitHub");
    }
    public static String reqBatchDialogCancelBtn() {
        return t("取消", "Cancel");
    }
    public static String reqExportingZip() {
        return t("正在生成原图与配置压缩包...", "Building request ZIP with 192px icons...");
    }
    public static String reqExportFailed(String msg) {
        return t("导出压缩包失败：" + msg, "Export failed: " + msg);
    }
    public static String reqShareTitle() {
        return t("分享图标适配申请压缩包", "Share Icon Request ZIP");
    }
    public static String browserOpenFailed() {
        return t("无法打开浏览器", "Unable to open browser");
    }
}
