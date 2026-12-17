"""Build installable icon-pack APKs (cross-OS & all-launcher compatible).

Usage: python tools/build_apk.py [--flavor personal|public|both]   (default: both)
Run tools/render.py first (it writes build/final_mapping.json, build/final_calendars.json,
and build/png/<flavor>/*.webp).

Requires: .sdk/bt/android-15 (aapt2, d8, zipalign, apksigner), .sdk/android.jar, JDK (javac, keytool).
Signing: keystore .sdk/release.keystore, password from $env:NOTIONICONS_KS_PASS
         (or the first line of .sdk/ks_pass.txt; both stay out of the repo).
Outputs: dist/NotionGlassIcons-v1.0.<VERSION>-<flavor>.apk, build/appfilter_<flavor>.xml
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import (  # noqa: E402
    BUILD,
    FLAVORS,
    MAX_DRAWABLES,
    OUT_SIZE,
    PNG,
    flavor_drawables,
    private_packages,
    select,
)

ROOT = Path(__file__).resolve().parent.parent
BT = ROOT / ".sdk" / "bt" / "android-15"
ANDROID_JAR = ROOT / ".sdk" / "android.jar"
KEYSTORE = ROOT / ".sdk" / "release.keystore"
DIST = ROOT / "dist"
PKG = "com.liyifu.notionicons"
VERSION = 10
APP_NAME = "Notion Icons"
THEME_INFO = "Notion Glass Icons"
# extra strings that must never appear in the public APK (device serials etc.), one per line;
# kept in the gitignored .sdk folder
NEEDLES_FILE = ROOT / ".sdk" / "private_needles.txt"

# Mod / alternate-brand / archive activity patterns that should ALWAYS sort LAST within a package
# so package-level matchers (like Samsung Theme Park, which picks the first entry per package)
# always pick the canonical app icon first.
MOD_DRAWABLES = {
    "morphe", "youtube_morphe", "ayugram", "exteragram", "nekogram",
    "metrolist", "lmc_84", "tiktok_mod", "piliplus", "instander", "eden",
}
SECONDARY_ACT_RE = re.compile(
    r"(?:ReactivateActivity|AppOpenAdActivity|DisplayLeakActivity|JojoyInstallerActivity|"
    r"DuAd|StartActivity|IconChangeAlias|ExteraIcon|AyuGram|Momogram|Neko|morphe|CameraLauncher|"
    r"MainActivityAlias|MainActivityDay\d+|shortcut|widget|alias)",
    re.I,
)
PRIMARY_ACT_RE = re.compile(
    r"(?:MainActivity|LauncherUI|LauncherActivity|SplashActivity|HomeActivity|AllInOneActivity|"
    r"LaunchActivity|IconChangeDefaultAlias|DefaultIcon|MainScreenActivity|MainTabActivity)$",
    re.I,
)


def _rec_sort_key(r, flavor):
    """Canonical-first ordering within each package (prevents Theme Park first-match hijacks)."""
    pkg = r["pkg"]
    act = r["activity"]
    d = r["drawable"]
    src = r.get("source", "")
    isrc = r.get("icon_source", "")

    # 1. Source priority: custom > device launcher (personal only, never leak device priority in public!)
    #    > lawnicons > other open packs > arcticons
    if src == "custom" or isrc == "custom":
        src_rank = 0
    elif flavor == "personal" and r.get("device"):
        src_rank = 1
    elif isrc == "lawnicons":
        src_rank = 2
    elif isrc and isrc != "arcticons":
        src_rank = 3
    else:
        src_rank = 4

    # 2. Mod / archive / secondary alias penalty (always LAST within package)
    is_archive = 1 if "ReactivateActivity" in act else 0
    is_mod = 1 if (d in MOD_DRAWABLES or "morphe" in act.lower() or "exteragram" in act.lower() or "ayugram" in act.lower() or "nekogram" in act.lower() or "momogram" in act.lower()) else 0
    is_secondary = 1 if SECONDARY_ACT_RE.search(act) else 0

    # 3. Prefer activities belonging to the package namespace & standard primary activity names
    in_pkg_ns = 0 if (act == pkg or act.startswith(pkg + ".")) else 1
    is_primary = 0 if PRIMARY_ACT_RE.search(act) else 1

    # 4. Prefer non-suffixed canonical drawable names (e.g. `spotify` over `spotify_2`)
    has_alt_suffix = 1 if re.search(r"_(?:\d+|alt(?:_\d+)?|classic_icon|minimal_icon|retro|plus|pro)$", d) else 0

    return (
        pkg,
        is_archive,
        is_mod,
        src_rank,
        is_secondary,
        in_pkg_ns,
        is_primary,
        has_alt_suffix,
        len(act),
        act,
    )


def sort_canonical(recs, flavor):
    return sorted(recs, key=lambda r: _rec_sort_key(r, flavor))


def run(cmd, quiet=False, **kw):
    t = time.time()
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if not quiet:
        print(
            f"> {time.time() - t:5.1f}s",
            " ".join(
                Path(str(c)).name if i == 0 or (len(cmd) > 1 and i == 1 and str(cmd[0]) == "cmd") else str(c)
                for i, c in enumerate(cmd)
            )[:140],
            flush=True,
        )
    if r.returncode != 0:
        print(r.stdout[-4000:], r.stderr[-4000:])
        raise SystemExit(r.returncode)
    return r.stdout


def ks_pass():
    p = os.environ.get("NOTIONICONS_KS_PASS")
    f = ROOT / ".sdk" / "ks_pass.txt"
    if not p and f.exists():
        p = f.read_text(encoding="utf-8").splitlines()[0].strip()
    if not p:
        raise SystemExit("set $env:NOTIONICONS_KS_PASS (keystore password) to sign the APK")
    return p


def appfilter_xml(recs, calendars):
    cals = "\n".join(
        f'  <calendar component={quoteattr(c["component"])} prefix={quoteattr(c["prefix"])} />'
        for c in calendars
    )
    items = "\n".join(
        f'  <item component={quoteattr(r["component"])} drawable={quoteattr(r["drawable"])} />'
        for r in recs
    )
    cal_block = f"\n{cals}" if cals else ""
    return f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
  <iconback img1="iconback" />
  <iconmask img1="iconmask" />
  <scale factor="0.77" />{cal_block}
{items}
</resources>
'''


def theme_resources_xml(recs):
    items = "\n".join(
        f'  <AppIcon name={quoteattr(r["pkg"] + "/" + r["activity"])} image={quoteattr(r["drawable"])} />'
        for r in recs
    )
    return f'''<?xml version="1.0" encoding="utf-8"?>
<Theme version="1">
  <Label value={quoteattr(APP_NAME)} />
  <IconBack img1="iconback" />
  <IconMask img1="iconmask" />
  <Scale factor="0.77" />
{items}
</Theme>
'''


def _build_manifest():
    # Comprehensive cross-OS & all-launcher intent-filters (audited against Lawnicons + Arcticons/CandyBar)
    simple_actions = (
        # ADW / standard
        "org.adw.launcher.THEMES",
        "org.adw.launcher.icons.ACTION_PICK_ICON",
        # Nova (legacy) / Atom / LauncherPro / Holo / +HOME
        "com.teslacoilsw.launcher.THEME",
        "com.dlto.atom.launcher.THEME",
        "com.fede.launcher.THEME_ICONPACK",
        "jp.co.a_tm.android.launcher.icons.ACTION_PICK_ICON",
        # Apex (action form; category+MAIN form also included below)
        "com.anddoes.launcher.THEME",
        # Lawnchair modern
        "app.lawnchair.icons.THEMED_ICON",
        # Smart Launcher
        "ginlemon.smartlauncher.THEMES",
        # OnePlus OxygenOS / OPPO ColorOS / Realme UI
        "net.oneplus.launcher.icons.ACTION_PICK_ICON",
        # Motorola
        "com.motorola.launcher.ACTION_ICON_PACK",
        "com.motorola.launcher3.ICON_PACK_CHANGED",
        # Sony Xperia
        "com.sonymobile.home.ICON_PACK",
        # Nine / Grid / Turbo / TSF / Projectivy TV
        "com.gridappsinc.launcher.theme.apk_action",
        "com.grid.launcher.THEMES",
        "com.phonemetra.turbo.launcher.icons.ACTION_PICK_ICON",
        "com.tsf.shell.themes",
        "com.spocky.projengmenu.icons.ACTION_PICK_ICON",
    )
    simple_blocks = "".join(
        f'''
      <intent-filter>
        <action android:name="{a}" />
        <category android:name="android.intent.category.DEFAULT" />
      </intent-filter>'''
        for a in simple_actions
    )
    special_blocks = '''
      <!-- Nova Launcher (incl. custom icon picker) -->
      <intent-filter>
        <action android:name="com.novalauncher.THEME" />
        <category android:name="android.intent.category.DEFAULT" />
        <category android:name="com.novalauncher.category.CUSTOM_ICON_PICKER" />
      </intent-filter>
      <!-- Apex Launcher (MAIN + THEME category) -->
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <category android:name="com.anddoes.launcher.THEME" />
      </intent-filter>
      <!-- Lawnchair Legacy (incl. icon picker) -->
      <intent-filter>
        <action android:name="ch.deletescape.lawnchair.ICONPACK" />
        <category android:name="android.intent.category.DEFAULT" />
        <category android:name="ch.deletescape.lawnchair.PICK_ICON" />
      </intent-filter>
      <!-- LG Home -->
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <action android:name="com.lge.launcher2.THEME" />
        <category android:name="android.intent.category.DEFAULT" />
      </intent-filter>
      <!-- GO & Zero Launcher -->
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <action android:name="com.gau.go.launcherex.theme" />
        <action android:name="com.zeroteam.zerolauncher.theme" />
        <category android:name="android.intent.category.DEFAULT" />
      </intent-filter>
      <!-- Solo Launcher -->
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <action android:name="home.solo.launcher.free.THEMES" />
        <action android:name="home.solo.launcher.free.ACTION_ICON" />
        <category android:name="android.intent.category.DEFAULT" />
      </intent-filter>
      <!-- V Launcher -->
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <action android:name="com.vivid.launcher.theme" />
        <category android:name="android.intent.category.DEFAULT" />
      </intent-filter>'''
    return f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{PKG}" android:versionCode="{VERSION}" android:versionName="1.0.{VERSION}">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="35" />
  <application android:label="@string/app_name" android:icon="@drawable/ic_pack" android:allowBackup="false">
    <activity android:name=".MainActivity" android:exported="true" android:theme="@android:style/Theme.Material.Light.NoActionBar">
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <category android:name="android.intent.category.LAUNCHER" />
      </intent-filter>{simple_blocks}{special_blocks}
    </activity>
  </application>
</manifest>
'''


def _write_scaled_png(src: Path, dst: Path, size: int):
    im = Image.open(src).convert("RGBA")
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    im.save(dst, format="PNG", optimize=True)


VALID_RES_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def build(flavor, final, calendars):
    recs = sort_canonical(select(final, flavor), flavor)
    src_png = PNG / flavor
    available = {p.stem for p in src_png.glob("*.webp")}
    names = sorted(flavor_drawables(final, calendars, available, flavor))

    # Hard check against Android's 65,535 resource-per-type limit (leave headroom for iconback/mask/ic_pack)
    total_drawables = len(names) + 3
    if total_drawables >= MAX_DRAWABLES:
        raise SystemExit(f"{flavor}: {total_drawables} drawables >= {MAX_DRAWABLES} (aapt2 limit 65,535)")

    bad_names = [n for n in names if not VALID_RES_RE.match(n)]
    if bad_names:
        raise SystemExit(f"{flavor}: invalid Android drawable names: {bad_names[:10]}")

    missing = [n for n in names if not (src_png / f"{n}.webp").exists()]
    if missing:
        raise SystemExit(f"{flavor}: {len(missing)} drawables not rendered, e.g. {missing[:5]} (run tools/render.py)")

    # Filter calendars to only those whose 31 day drawables exist in this flavor and are not private
    priv = private_packages() if flavor == "public" else set()
    name_set = set(names)
    flavor_cals = [
        c for c in calendars
        if c["pkg"] not in priv and all(f"{c['prefix']}{d}" in name_set for d in range(1, 32))
    ]

    W = Path(tempfile.gettempdir()) / f"notionicons_apk_{flavor}"  # aapt2 cannot handle non-ASCII paths
    if W.exists():
        shutil.rmtree(W)
    res = W / "res"
    dn = res / "drawable-nodpi"
    dn.mkdir(parents=True)
    (res / "xml").mkdir()
    (res / "values").mkdir()
    (W / "assets").mkdir()
    shutil.copy(ANDROID_JAR, W / "android.jar")

    for n in names:
        shutil.copy(src_png / f"{n}.webp", dn / f"{n}.webp")
    # Scale iconback/iconmask to match shipped drawable resolution cleanly
    _write_scaled_png(FLAVORS[flavor]["back"], dn / "iconback.png", OUT_SIZE)
    _write_scaled_png(FLAVORS[flavor]["mask"], dn / "iconmask.png", OUT_SIZE)
    pack_icon = src_png / "notion_glass.webp"  # the pack's own glyph, on this flavor's tile
    if not pack_icon.exists():
        pack_icon = src_png / "generic_app.webp"
    shutil.copy(pack_icon, dn / "ic_pack.webp")

    # Core XML manifests: appfilter, drawable, appmap, theme_resources, themecfg, themeinfo
    appfilter = appfilter_xml(recs, flavor_cals)
    (BUILD / f"appfilter_{flavor}.xml").write_text(appfilter, encoding="utf-8")

    drawable = (
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <version>1</version>\n  <category title="All" />\n'
        + "\n".join(f'  <item drawable={quoteattr(n)} />' for n in names)
        + "\n</resources>\n"
    )
    appmap = (
        '<?xml version="1.0" encoding="utf-8"?>\n<appmap>\n'
        + "\n".join(f'  <item class={quoteattr(r["activity"])} name={quoteattr(r["drawable"])} />' for r in recs)
        + "\n</appmap>\n"
    )
    theme_res = theme_resources_xml(recs)
    themecfg = (
        '<?xml version="1.0" encoding="utf-8"?>\n<theme>\n'
        f'  <version>1</version>\n  <pkgName>{escape(PKG)}</pkgName>\n'
        f'  <themeName>{escape(APP_NAME)}</themeName>\n'
        f'  <themeInfo>{escape(THEME_INFO)}</themeInfo>\n</theme>\n'
    )
    themeinfo = (
        '<?xml version="1.0" encoding="utf-8"?>\n<themeInfo>\n'
        f'  <packageName>{escape(PKG)}</packageName>\n'
        f'  <versionName>1.0.{VERSION}</versionName>\n'
        f'  <versionCode>{VERSION}</versionCode>\n'
        f'  <themeName>{escape(APP_NAME)}</themeName>\n</themeInfo>\n'
    )

    for d in (res / "xml", W / "assets"):
        (d / "appfilter.xml").write_text(appfilter, encoding="utf-8")
        (d / "drawable.xml").write_text(drawable, encoding="utf-8")
        (d / "appmap.xml").write_text(appmap, encoding="utf-8")
        (d / "theme_resources.xml").write_text(theme_res, encoding="utf-8")
        (d / "themecfg.xml").write_text(themecfg, encoding="utf-8")
    (res / "xml" / "themeinfo.xml").write_text(themeinfo, encoding="utf-8")

    # Values: strings, bools, and icon_pack string-array (used by ColorOS/OxygenOS/Nova/Apex/ADW pickers)
    (res / "values" / "strings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        f'  <string name="app_name">{escape(APP_NAME)}</string>\n'
        f'  <string name="theme_title">{escape(APP_NAME)}</string>\n'
        f'  <string name="theme_name">{escape(APP_NAME)}</string>\n'
        f'  <string name="iconpack">{escape(PKG)}</string>\n'
        '  <bool name="config_iconpack">true</bool>\n'
        '  <bool name="enableIconPack">true</bool>\n'
        '</resources>\n',
        encoding="utf-8",
    )
    (res / "values" / "icon_pack.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <string-array name="icon_pack" translatable="false">\n'
        + "\n".join(f'    <item>{escape(n)}</item>' for n in names)
        + "\n  </string-array>\n</resources>\n",
        encoding="utf-8",
    )

    (W / "AndroidManifest.xml").write_text(_build_manifest(), encoding="utf-8")

    src = W / "src" / "com" / "liyifu" / "notionicons"
    src.mkdir(parents=True)
    (src / "MainActivity.java").write_text(
        '''package com.liyifu.notionicons;
import android.app.Activity;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.ScrollView;
import android.widget.TextView;
public class MainActivity extends Activity {
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    ScrollView sv = new ScrollView(this);
    sv.setBackgroundColor(0xFF16181D);
    TextView t = new TextView(this);
    t.setText(
      "Notion Glass Icons\\n\\n" +
      "\\u5e94\\u7528\\u65b9\\u5f0f / How to apply\\n\\n" +
      "\\u2022 Samsung One UI:\\n" +
      "  Good Lock > Theme Park > Icon > Create new > Iconpack > Notion Icons\\n\\n" +
      "\\u2022 OPPO ColorOS / OnePlus OxygenOS / Realme UI:\\n" +
      "  Long-press Home > Icons > Custom / Third-party > Notion Icons\\n\\n" +
      "\\u2022 Nothing OS / ASUS ZenUI / POCO / OriginOS:\\n" +
      "  Home Settings > Icon pack > Notion Icons\\n\\n" +
      "\\u2022 Pixel / HyperOS / HarmonyOS / AOSP & Launchers:\\n" +
      "  Apply in Lawnchair, Nova, Niagara, Smart Launcher, Hyperion, Apex, or ADW"
    );
    t.setTextSize(15);
    t.setLineSpacing(6f, 1.1f);
    t.setPadding(64, 96, 64, 96);
    t.setGravity(Gravity.START);
    t.setTextColor(0xFFF2F2F2);
    sv.addView(t);
    setContentView(sv);
  }
}
''',
        encoding="utf-8",
    )

    # aapt2 compile is single-threaded: split drawables into shards and compile them in parallel
    flat = W / "flat"
    flat.mkdir()
    files = sorted(dn.iterdir())
    nshard = 16
    for k in range(nshard):
        (W / f"res_{k}" / "drawable-nodpi").mkdir(parents=True)
    for i, f in enumerate(files):
        f.rename(W / f"res_{i % nshard}" / "drawable-nodpi" / f.name)
    t = time.time()
    jobs = [[BT / "aapt2.exe", "compile", "--dir", W / f"res_{k}", "-o", flat / f"d{k}.zip"] for k in range(nshard)]
    jobs.append([BT / "aapt2.exe", "compile", "--dir", res, "-o", flat / "res.zip"])
    with ThreadPoolExecutor(nshard + 1) as ex:
        list(ex.map(lambda c: run(c, quiet=True), jobs))
    print(f"> {time.time() - t:5.1f}s aapt2 compile x{len(jobs)}", flush=True)
    flats = sorted(flat.glob("*.zip"))
    unsigned = W / "unsigned.apk"
    run([
        BT / "aapt2.exe", "link", "-o", unsigned, "-I", W / "android.jar",
        "--manifest", W / "AndroidManifest.xml", "-A", W / "assets", *flats,
        "--min-sdk-version", "26", "--target-sdk-version", "35",
        "-0", "png", "-0", "webp",
    ])
    cls = W / "classes"
    cls.mkdir()
    run([
        "javac", "-source", "1.8", "-target", "1.8", "-nowarn",
        "-classpath", W / "android.jar", "-d", cls, src / "MainActivity.java",
    ])
    dex = W / "dex"
    dex.mkdir()
    run([
        "cmd", "/c", BT / "d8.bat", "--release", "--min-api", "26",
        "--lib", W / "android.jar", "--output", dex, *cls.rglob("*.class"),
    ])
    with zipfile.ZipFile(unsigned, "a", zipfile.ZIP_DEFLATED) as z:
        z.write(dex / "classes.dex", "classes.dex")
    aligned = W / "aligned.apk"
    run([BT / "zipalign.exe", "-f", "-p", "4", unsigned, aligned])
    pw = ks_pass()
    if not KEYSTORE.exists():
        run([
            "keytool", "-genkeypair", "-keystore", KEYSTORE, "-storepass", pw, "-keypass", pw,
            "-alias", "notion", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
            "-dname", "CN=Notion Icons, O=Personal, C=CN",
        ])
    env = dict(os.environ, NOTIONICONS_KS_PASS=pw)
    run([
        "cmd", "/c", BT / "apksigner.bat", "sign", "--ks", KEYSTORE,
        "--ks-pass", "env:NOTIONICONS_KS_PASS", "--ks-key-alias", "notion",
        "--out", W / "signed.apk", aligned,
    ], env=env)
    DIST.mkdir(exist_ok=True)
    out = DIST / f"NotionGlassIcons-v1.0.{VERSION}-{flavor}.apk"
    shutil.copy(W / "signed.apk", out)
    if flavor == "public":
        privacy_check(out)
    print(
        f"OK {flavor}: {out} {out.stat().st_size / 1e6:.1f} MB, "
        f"{len(names)} icons (+3 pack/back/mask), {len(recs)} components, {len(flavor_cals)} calendars"
    )
    return out, len(names), len(recs), len(flavor_cals)


def privacy_check(apk):
    """Fail if any private package name or device serial appears anywhere in the APK."""
    extra = []
    if NEEDLES_FILE.exists():
        for line in NEEDLES_FILE.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#"):
                extra.append(s)
    needles = sorted(private_packages()) + extra
    pats = []
    for s in needles:
        pats += [s.encode("utf-8"), s.encode("utf-16-le")]
    hits = []
    with zipfile.ZipFile(apk) as z:
        for info in z.infolist():
            data = z.read(info)
            for s, p in zip([x for x in needles for _ in (0, 1)], pats):
                if p in data:
                    hits.append((info.filename, s))
    raw = Path(apk).read_bytes()
    for s, p in zip([x for x in needles for _ in (0, 1)], pats):
        if p in raw:
            hits.append(("<raw apk>", s))
    if hits:
        Path(apk).unlink()
        raise SystemExit(f"PRIVACY CHECK FAILED, APK deleted: {sorted(set(hits))[:20]}")
    print(f"privacy check passed: {len(needles)} names/serials absent from every entry of {Path(apk).name}")


def main():
    flavor = "auto"
    if "--flavor" in sys.argv:
        flavor = sys.argv[sys.argv.index("--flavor") + 1]
    final = json.loads((BUILD / "final_mapping.json").read_text(encoding="utf-8"))
    cal_path = BUILD / "final_calendars.json"
    calendars = json.loads(cal_path.read_text(encoding="utf-8")) if cal_path.exists() else []
    if flavor == "auto":
        targets = [f for f in ("personal", "public") if FLAVORS[f]["back"].exists()]
    elif flavor == "both":
        targets = ["personal", "public"]
    else:
        targets = [flavor]
    for f in targets:
        build(f, final, calendars)


if __name__ == "__main__":
    main()
