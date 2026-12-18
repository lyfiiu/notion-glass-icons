package com.liyifu.notionicons;

import android.content.Context;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.os.Handler;
import android.os.Looper;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.text.Collator;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Shared background-loaded index for icon_index.tsv, appfilter.xml, and installed launcher apps.
 */
public final class PackIndex {
    public static final class IconEntry {
        public final String drawable;
        public final String category; // "featured" | "calendar" | "pack"
        public final String samplePkg;
        public final String label;
        public final String searchKey;

        IconEntry(String drawable, String category, String samplePkg, String label) {
            this.drawable = drawable;
            this.category = category;
            this.samplePkg = samplePkg;
            this.label = label;
            this.searchKey = (drawable + " " + samplePkg + " " + label).toLowerCase(Locale.ROOT);
        }
    }

    public static final class InstalledApp {
        public final String label;
        public final String packageName;
        public final String activityName;
        public final String componentInfo;
        public final ResolveInfo resolveInfo;
        public final boolean isThemed;
        public final boolean isExactMatch;
        public final String matchedDrawable;
        public final String searchKey;

        InstalledApp(String label, String packageName, String activityName, String componentInfo,
                     ResolveInfo resolveInfo, boolean isThemed, boolean isExactMatch, String matchedDrawable) {
            this.label = label;
            this.packageName = packageName;
            this.activityName = activityName;
            this.componentInfo = componentInfo;
            this.resolveInfo = resolveInfo;
            this.isThemed = isThemed;
            this.isExactMatch = isExactMatch;
            this.matchedDrawable = matchedDrawable;
            this.searchKey = (label + " " + packageName + " " + activityName).toLowerCase(Locale.ROOT);
        }

        public String shortActivity() {
            if (activityName.startsWith(packageName + ".")) {
                return activityName.substring(packageName.length());
            }
            return activityName;
        }
    }

    public interface IconsReadyListener {
        void onIconsReady(List<IconEntry> icons);
    }

    public interface InstalledReadyListener {
        void onInstalledReady(List<InstalledApp> apps, Set<String> installedDrawables);
    }

    private final Context appContext;
    private final ExecutorService ioExecutor = Executors.newSingleThreadExecutor();
    private final Handler mainHandler = new Handler(Looper.getMainLooper());

    private volatile List<IconEntry> allIcons;
    private volatile boolean appfilterLoaded;
    private volatile Set<String> exactComponents = Collections.emptySet();
    private volatile Set<String> mappedPackages = Collections.emptySet();
    private volatile Map<String, String> componentToDrawable = Collections.emptyMap();
    private volatile Map<String, String> packageToDrawable = Collections.emptyMap();
    private volatile Map<String, List<String>> drawableToPackages = Collections.emptyMap();

    private volatile List<InstalledApp> installedApps;
    private volatile Set<String> installedDrawables = Collections.emptySet();
    private volatile Map<String, String> drawableToInstalledName = Collections.emptyMap();
    private volatile Set<String> installedPackages = Collections.emptySet();

    public PackIndex(Context context) {
        this.appContext = context.getApplicationContext();
    }

    public void preloadAsync() {
        loadIconsAsync(null);
        loadInstalledAppsAsync(false, null);
    }

    public List<IconEntry> getLoadedIcons() {
        return allIcons;
    }

    public List<InstalledApp> getLoadedInstalledApps() {
        return installedApps;
    }

    public Set<String> getInstalledDrawables() {
        return installedDrawables;
    }

    public Set<String> getInstalledPackages() {
        return installedPackages;
    }

    public String getInstalledLabelForDrawable(String drawable) {
        return drawableToInstalledName.get(drawable);
    }

    public List<String> getPackagesForDrawable(String drawable) {
        List<String> list = drawableToPackages.get(drawable);
        return list != null ? list : Collections.<String>emptyList();
    }

    public void loadIconsAsync(final IconsReadyListener listener) {
        List<IconEntry> cached = allIcons;
        if (cached != null) {
            if (listener != null) listener.onIconsReady(cached);
            return;
        }
        if (ioExecutor.isShutdown()) return;
        ioExecutor.execute(new Runnable() {
            @Override
            public void run() {
                final List<IconEntry> loaded = ensureIconsLoaded();
                if (listener != null) {
                    mainHandler.post(new Runnable() {
                        @Override
                        public void run() {
                            listener.onIconsReady(loaded);
                        }
                    });
                }
            }
        });
    }

    public void loadInstalledAppsAsync(final boolean forceRescan, final InstalledReadyListener listener) {
        if (!forceRescan && installedApps != null) {
            if (listener != null) listener.onInstalledReady(installedApps, installedDrawables);
            return;
        }
        if (ioExecutor.isShutdown()) return;
        ioExecutor.execute(new Runnable() {
            @Override
            public void run() {
                ensureAppfilterLoaded();
                scanInstalledAppsSync();
                final List<InstalledApp> apps = installedApps;
                final Set<String> drawables = installedDrawables;
                if (listener != null) {
                    mainHandler.post(new Runnable() {
                        @Override
                        public void run() {
                            listener.onInstalledReady(apps, drawables);
                        }
                    });
                }
            }
        });
    }

    private List<IconEntry> ensureIconsLoaded() {
        List<IconEntry> cached = allIcons;
        if (cached != null) return cached;
        List<IconEntry> list = new ArrayList<IconEntry>(21000);
        try (BufferedReader br = new BufferedReader(new InputStreamReader(
                appContext.getAssets().open("icon_index.tsv"), StandardCharsets.UTF_8), 32768)) {
            String line;
            while ((line = br.readLine()) != null) {
                if (line.isEmpty() || line.charAt(0) == '#') continue;
                int t1 = line.indexOf('\t');
                if (t1 <= 0) continue;
                String drawable = line.substring(0, t1);
                int t2 = line.indexOf('\t', t1 + 1);
                String category;
                String samplePkg = "";
                String label = "";
                if (t2 < 0) {
                    category = line.substring(t1 + 1);
                } else {
                    category = line.substring(t1 + 1, t2);
                    int t3 = line.indexOf('\t', t2 + 1);
                    if (t3 < 0) {
                        samplePkg = line.substring(t2 + 1);
                    } else {
                        samplePkg = line.substring(t2 + 1, t3);
                        label = line.substring(t3 + 1);
                    }
                }
                list.add(new IconEntry(drawable, category, samplePkg, label));
            }
        } catch (Throwable ignored) {
            // Fallback to drawable.xml if icon_index.tsv is absent
            try (BufferedReader br = new BufferedReader(new InputStreamReader(
                    appContext.getAssets().open("drawable.xml"), StandardCharsets.UTF_8), 32768)) {
                String line;
                while ((line = br.readLine()) != null) {
                    String d = extractAttr(line, "drawable");
                    if (d != null && !d.isEmpty()) {
                        list.add(new IconEntry(d, "pack", "", ""));
                    }
                }
            } catch (Throwable ignored2) {
            }
        }
        allIcons = Collections.unmodifiableList(list);
        return allIcons;
    }

    private void ensureAppfilterLoaded() {
        if (appfilterLoaded) return;
        synchronized (this) {
            if (appfilterLoaded) return;
            Set<String> localExact = new HashSet<String>(65536);
            Set<String> localMapped = new HashSet<String>(32768);
            Map<String, String> localCompToDraw = new HashMap<String, String>(65536);
            Map<String, String> localPkgToDraw = new HashMap<String, String>(32768);
            Map<String, List<String>> localDrawToPkgs = new HashMap<String, List<String>>(24576);
            try (BufferedReader br = new BufferedReader(new InputStreamReader(
                    appContext.getAssets().open("appfilter.xml"), StandardCharsets.UTF_8), 65536)) {
                String line;
                while ((line = br.readLine()) != null) {
                    int ci = line.indexOf("ComponentInfo{");
                    if (ci < 0) continue;
                    int end = line.indexOf('}', ci + 14);
                    if (end < 0) continue;
                    String inner = line.substring(ci + 14, end);
                    int slash = inner.indexOf('/');
                    if (slash <= 0 || slash >= inner.length() - 1) continue;
                    String pkg = inner.substring(0, slash);
                    String rawAct = inner.substring(slash + 1);
                    String fullAct = rawAct.startsWith(".") ? (pkg + rawAct) : rawAct;
                    String canonicalComp = "ComponentInfo{" + pkg + "/" + fullAct + "}";

                    localExact.add(canonicalComp);
                    localMapped.add(pkg);

                    String drawable = extractAttr(line, "drawable");
                    if (drawable == null) {
                        String prefix = extractAttr(line, "prefix");
                        if (prefix != null && !prefix.isEmpty()) {
                            drawable = prefix + "1";
                        }
                    }
                    if (drawable != null && !drawable.isEmpty()) {
                        if (!localCompToDraw.containsKey(canonicalComp)) {
                            localCompToDraw.put(canonicalComp, drawable);
                        }
                        if (!localPkgToDraw.containsKey(pkg)) {
                            localPkgToDraw.put(pkg, drawable);
                        }
                        List<String> pkgs = localDrawToPkgs.get(drawable);
                        if (pkgs == null) {
                            pkgs = new ArrayList<String>(2);
                            localDrawToPkgs.put(drawable, pkgs);
                        }
                        if (pkgs.size() < 10 && !pkgs.contains(pkg)) {
                            pkgs.add(pkg);
                        }
                    }
                }
            } catch (Throwable ignored) {
            }
            Map<String, List<String>> frozenDrawToPkgs = new HashMap<String, List<String>>(localDrawToPkgs.size());
            for (Map.Entry<String, List<String>> e : localDrawToPkgs.entrySet()) {
                frozenDrawToPkgs.put(e.getKey(), Collections.unmodifiableList(e.getValue()));
            }
            exactComponents = Collections.unmodifiableSet(localExact);
            mappedPackages = Collections.unmodifiableSet(localMapped);
            componentToDrawable = Collections.unmodifiableMap(localCompToDraw);
            packageToDrawable = Collections.unmodifiableMap(localPkgToDraw);
            drawableToPackages = Collections.unmodifiableMap(frozenDrawToPkgs);
            appfilterLoaded = true;
        }
    }

    private void scanInstalledAppsSync() {
        PackageManager pm = appContext.getPackageManager();
        Intent query = new Intent(Intent.ACTION_MAIN);
        query.addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> resolved = pm.queryIntentActivities(query, 0);
        if (resolved == null) resolved = Collections.emptyList();

        List<InstalledApp> list = new ArrayList<InstalledApp>(resolved.size());
        Set<String> seenComp = new HashSet<String>();
        Set<String> instDrawables = new LinkedHashSet<String>();
        Map<String, String> drawToName = new HashMap<String, String>();
        Set<String> instPkgs = new HashSet<String>();
        String selfPkg = appContext.getPackageName();

        for (ResolveInfo ri : resolved) {
            ActivityInfo ai = ri.activityInfo;
            if (ai == null || ai.packageName == null || ai.name == null) continue;
            String pkg = ai.packageName;
            String act = ai.name.startsWith(".") ? (pkg + ai.name) : ai.name;
            String comp = "ComponentInfo{" + pkg + "/" + act + "}";
            if (!seenComp.add(comp)) continue;

            instPkgs.add(pkg);
            CharSequence rawLabel = null;
            try {
                rawLabel = ri.loadLabel(pm);
            } catch (Throwable ignored) {
            }
            String label = (rawLabel != null && rawLabel.length() > 0) ? rawLabel.toString().trim() : pkg;

            boolean isSelf = selfPkg.equals(pkg);
            boolean exact = isSelf || exactComponents.contains(comp);
            boolean pkgHit = isSelf || mappedPackages.contains(pkg);
            boolean themed = exact || pkgHit;

            String matched = isSelf ? "notion_glass" : componentToDrawable.get(comp);
            if (matched == null) {
                matched = packageToDrawable.get(pkg);
            }
            if (matched != null) {
                instDrawables.add(matched);
                if (!drawToName.containsKey(matched)) {
                    drawToName.put(matched, label);
                }
                if (matched.endsWith("_1") && matched.contains("calendar")) {
                    instDrawables.add("calendar_static");
                }
            }

            list.add(new InstalledApp(label, pkg, act, comp, ri, themed, exact, matched));
        }

        final Collator collator = Collator.getInstance(Locale.getDefault());
        Collections.sort(list, new Comparator<InstalledApp>() {
            @Override
            public int compare(InstalledApp a, InstalledApp b) {
                int c = collator.compare(a.label, b.label);
                return c != 0 ? c : a.packageName.compareTo(b.packageName);
            }
        });

        installedApps = Collections.unmodifiableList(list);
        installedDrawables = Collections.unmodifiableSet(instDrawables);
        drawableToInstalledName = Collections.unmodifiableMap(drawToName);
        installedPackages = Collections.unmodifiableSet(instPkgs);
    }

    private static String extractAttr(String line, String attr) {
        String key = attr + "=\"";
        int idx = line.indexOf(key);
        if (idx < 0) return null;
        int start = idx + key.length();
        int end = line.indexOf('"', start);
        return end > start ? line.substring(start, end) : null;
    }

    public void shutdown() {
        ioExecutor.shutdownNow();
    }
}
