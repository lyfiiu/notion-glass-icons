"""Build installable icon-pack APKs (cross-OS, all-launcher, full companion app).

Usage:
  python tools/build_apk.py [--flavor personal|public|both] [--shape squircle|circle|both]
  (default: --flavor auto --shape squircle)

Run tools/render.py first (writes build/final_mapping.json, build/final_calendars.json,
and build/png/<flavor>[_circle]/*.webp).

Requires: .sdk/bt/android-15 (aapt2, d8, zipalign, apksigner), .sdk/android.jar, JDK (javac, keytool).
Signing: keystore .sdk/release.keystore, password from $env:NOTIONICONS_KS_PASS
         (or the first line of .sdk/ks_pass.txt; both stay out of the repo).
Outputs:
  dist/NotionGlassIcons-v<VERSION_NAME>-<flavor>.apk           (squircle, default)
  dist/NotionGlassIcons-v<VERSION_NAME>-circle-<flavor>.apk    (circle)
  build/appfilter_<flavor>.xml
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
    CUSTOM,
    FLAVORS,
    MAX_DRAWABLES,
    OUT_SIZE,
    SHAPES,
    flavor_drawables,
    out_dir,
    private_packages,
    select,
    tile_paths,
)

ROOT = Path(__file__).resolve().parent.parent
ANDROID_DIR = ROOT / "android"
BT = ROOT / ".sdk" / "bt" / "android-15"
ANDROID_JAR = ROOT / ".sdk" / "android.jar"
KEYSTORE = ROOT / ".sdk" / "release.keystore"
DIST = ROOT / "dist"
PKG = "com.liyifu.notionicons"
VERSION = 12
VERSION_NAME = "1.1.1"
APP_NAME = "Notion Icons"
THEME_INFO = "Notion Glass Icons"
GITHUB_REPO = "lyfiiu/notion-glass-icons"
# extra strings that must never appear in the public APK (device serials etc.), one per line;
# kept in the gitignored .sdk folder
NEEDLES_FILE = ROOT / ".sdk" / "private_needles.txt"

# Pre-rendered shape sample icons embedded in both Squircle & Circle APKs for the Shape tab's 2x3 preview cards
SHAPE_SAMPLE_ICONS = ("wechat", "kazumi", "gogh", "spotify", "notion", "calendar_static")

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
VALID_RES_RE = re.compile(r"^[a-z][a-z0-9_]*$")
CAL_DAY_RE = re.compile(r"^themed_icon_calendar_\d+$")


def _rec_sort_key(r, flavor):
    """Canonical-first ordering within each package (prevents Theme Park first-match hijacks)."""
    pkg = r["pkg"]
    act = r["activity"]
    d = r["drawable"]
    src = r.get("source", "")
    isrc = r.get("icon_source", "")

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

    is_archive = 1 if "ReactivateActivity" in act else 0
    act_l = act.lower()
    is_mod = 1 if (
        d in MOD_DRAWABLES
        or "morphe" in act_l
        or "exteragram" in act_l
        or "ayugram" in act_l
        or "nekogram" in act_l
        or "momogram" in act_l
    ) else 0
    is_secondary = 1 if SECONDARY_ACT_RE.search(act) else 0
    in_pkg_ns = 0 if (act == pkg or act.startswith(pkg + ".")) else 1
    is_primary = 0 if PRIMARY_ACT_RE.search(act) else 1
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


def _clean_tsv(s: str) -> str:
    return re.sub(r"[\t\r\n]+", " ", str(s or "")).strip()


def build_icon_index_tsv(names, recs, catalog_names):
    """Build 4-column UTF-8 TSV for the companion app's Icon Browser:
    drawable_name\tcategory\tsample_pkg\tlabel
    category in {'calendar', 'featured', 'pack'} (calendar wins over featured for calendar tiles).
    """
    custom_stems = {p.stem for p in CUSTOM.glob("*.svg")}
    sample_pkg = {}
    for r in recs:
        sample_pkg.setdefault(r["drawable"], r["pkg"])
    lines = []
    for n in names:
        if n == "calendar_static" or CAL_DAY_RE.match(n):
            cat = "calendar"
        elif n in custom_stems:
            cat = "featured"
        else:
            cat = "pack"
        pkg = sample_pkg.get(n, "")
        label = catalog_names.get(n) or n.replace("_", " ").title()
        lines.append(f"{n}\t{cat}\t{_clean_tsv(pkg)}\t{_clean_tsv(label)}")
    return "\n".join(lines) + "\n"


def _build_info_java(flavor: str, shape: str, icon_count: int, comp_count: int, cal_count: int) -> str:
    return f'''package {PKG};

public final class BuildInfo {{
    public static final String PACKAGE_NAME = "{PKG}";
    public static final int VERSION_CODE = {VERSION};
    public static final String VERSION_NAME = "{VERSION_NAME}";
    public static final String FLAVOR = "{flavor}";
    public static final String ICON_SHAPE = "{shape}";
    public static final int ICON_COUNT = {icon_count};
    public static final int COMPONENT_COUNT = {comp_count};
    public static final int CALENDAR_COUNT = {cal_count};
    public static final String GITHUB_REPO = "{GITHUB_REPO}";
    public static final String RELEASES_API = "https://api.github.com/repos/{GITHUB_REPO}/releases/latest";
    public static final String RELEASES_URL = "https://github.com/{GITHUB_REPO}/releases/latest";
    public static final String ISSUES_NEW_URL = "https://github.com/{GITHUB_REPO}/issues/new";

    private BuildInfo() {{}}
}}
'''


def _build_manifest(has_companion: bool, has_app_theme: bool):
    simple_actions = (
        "org.adw.launcher.THEMES",
        "org.adw.launcher.icons.ACTION_PICK_ICON",
        "com.teslacoilsw.launcher.THEME",
        "com.dlto.atom.launcher.THEME",
        "com.fede.launcher.THEME_ICONPACK",
        "jp.co.a_tm.android.launcher.icons.ACTION_PICK_ICON",
        "com.anddoes.launcher.THEME",
        "app.lawnchair.icons.THEMED_ICON",
        "ginlemon.smartlauncher.THEMES",
        "net.oneplus.launcher.icons.ACTION_PICK_ICON",
        "com.motorola.launcher.ACTION_ICON_PACK",
        "com.motorola.launcher3.ICON_PACK_CHANGED",
        "com.sonymobile.home.ICON_PACK",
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

    perms = '''  <uses-permission android:name="android.permission.INTERNET" />
  <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES" />
  <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />
  <queries>
    <intent>
      <action android:name="android.intent.action.MAIN" />
      <category android:name="android.intent.category.LAUNCHER" />
    </intent>
    <package android:name="com.samsung.android.themedesigner" />
  </queries>
''' if has_companion else ""

    provider = f'''
    <provider
        android:name=".RequestFileProvider"
        android:authorities="{PKG}.fileprovider"
        android:exported="false"
        android:grantUriPermissions="true" />''' if has_companion else ""

    theme_attr = "@style/AppTheme" if has_app_theme else "@android:style/Theme.Material.NoActionBar"
    return f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{PKG}" android:versionCode="{VERSION}" android:versionName="{VERSION_NAME}">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="35" />
{perms}  <application android:label="@string/app_name" android:icon="@drawable/ic_pack" android:allowBackup="false" android:usesCleartextTraffic="false">
    <activity
        android:name=".MainActivity"
        android:exported="true"
        android:theme="{theme_attr}"
        android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|keyboardHidden"
        android:windowSoftInputMode="adjustResize">
      <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <category android:name="android.intent.category.LAUNCHER" />
      </intent-filter>{simple_blocks}{special_blocks}
    </activity>{provider}
  </application>
</manifest>
'''


def _write_scaled_png(src: Path, dst: Path, size: int):
    im = Image.open(src).convert("RGBA")
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    im.save(dst, format="PNG", optimize=True)


def _copy_tree(src: Path, dst: Path):
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        target = dst / rel
        if p.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)


def _fallback_main_activity() -> str:
    return f'''package {PKG};
import android.app.Activity;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.ScrollView;
import android.widget.TextView;
public class MainActivity extends Activity {{
  @Override protected void onCreate(Bundle b) {{
    super.onCreate(b);
    ScrollView sv = new ScrollView(this);
    sv.setBackgroundColor(0xFF16181D);
    TextView t = new TextView(this);
    t.setText("Notion Glass Icons v" + BuildInfo.VERSION_NAME + " (" + BuildInfo.ICON_SHAPE + ")");
    t.setTextSize(16);
    t.setPadding(64, 96, 64, 96);
    t.setGravity(Gravity.START);
    t.setTextColor(0xFFF2F2F2);
    sv.addView(t);
    setContentView(sv);
  }}
}}
'''


def apk_output_path(flavor: str, shape: str) -> Path:
    if shape == "squircle":
        return DIST / f"NotionGlassIcons-v{VERSION_NAME}-{flavor}.apk"
    return DIST / f"NotionGlassIcons-v{VERSION_NAME}-{shape}-{flavor}.apk"


def build(flavor, shape, final, calendars, catalog_names):
    recs = sort_canonical(select(final, flavor), flavor)
    src_png = out_dir(flavor, shape)
    available = {p.stem for p in src_png.glob("*.webp")}
    names = sorted(flavor_drawables(final, calendars, available, flavor))

    # Hard check against Android's 65,535 resource-per-type limit (leave headroom for helper drawables)
    extra_drawables = 3 + 3 + 2 * len(SHAPE_SAMPLE_ICONS)  # pack/back/mask + rim_circle/rim_squircle/back_sq + 12 samples
    if len(names) + extra_drawables >= MAX_DRAWABLES:
        raise SystemExit(f"{flavor}/{shape}: {len(names) + extra_drawables} drawables >= {MAX_DRAWABLES} (aapt2 limit 65,535)")

    bad_names = [n for n in names if not VALID_RES_RE.match(n)]
    if bad_names:
        raise SystemExit(f"{flavor}/{shape}: invalid Android drawable names: {bad_names[:10]}")

    missing = [n for n in names if not (src_png / f"{n}.webp").exists()]
    if missing:
        raise SystemExit(f"{flavor}/{shape}: {len(missing)} drawables not rendered, e.g. {missing[:5]} (run tools/render.py --shape {shape})")

    priv = private_packages() if flavor == "public" else set()
    name_set = set(names)
    flavor_cals = [
        c for c in calendars
        if c["pkg"] not in priv and all(f"{c['prefix']}{d}" in name_set for d in range(1, 32))
    ]

    W = Path(tempfile.gettempdir()) / f"notionicons_apk_{flavor}_{shape}"  # aapt2 cannot handle non-ASCII paths
    if W.exists():
        shutil.rmtree(W)
    res = W / "res"
    dn = res / "drawable-nodpi"
    dn.mkdir(parents=True)
    (res / "xml").mkdir()
    (res / "values").mkdir()
    (W / "assets").mkdir()
    shutil.copy(ANDROID_JAR, W / "android.jar")

    # Merge companion app resources (android/res/**) BEFORE writing generated XMLs
    android_res = ANDROID_DIR / "res"
    if android_res.is_dir():
        _copy_tree(android_res, res)

    for n in names:
        shutil.copy(src_png / f"{n}.webp", dn / f"{n}.webp")

    # Scale iconback/iconmask to shipped drawable resolution
    back_p, mask_p = tile_paths(flavor, shape)
    _write_scaled_png(back_p, dn / "iconback.png", OUT_SIZE)
    _write_scaled_png(mask_p, dn / "iconmask.png", OUT_SIZE)

    # Glass rim overlays + squircle back helper for in-app live shape switching
    rim_sq = FLAVORS[flavor]["rim_squircle"]
    rim_ci = FLAVORS[flavor]["rim_circle"]
    if rim_sq.exists():
        _write_scaled_png(rim_sq, dn / "glass_rim_squircle.png", OUT_SIZE)
    if rim_ci.exists():
        _write_scaled_png(rim_ci, dn / "glass_rim_circle.png", OUT_SIZE)
    sq_back_p, _ = tile_paths(flavor, "squircle")
    if sq_back_p.exists():
        _write_scaled_png(sq_back_p, dn / "glass_back_squircle.png", OUT_SIZE)

    # Pre-rendered 2x3 shape preview sample drawables (shape_squircle_<n>.webp & shape_circle_<n>.webp)
    sq_dir = out_dir(flavor, "squircle")
    ci_dir = out_dir(flavor, "circle")
    for sname in SHAPE_SAMPLE_ICONS:
        if (sq_dir / f"{sname}.webp").exists():
            shutil.copy(sq_dir / f"{sname}.webp", dn / f"shape_squircle_{sname}.webp")
        if (ci_dir / f"{sname}.webp").exists():
            shutil.copy(ci_dir / f"{sname}.webp", dn / f"shape_circle_{sname}.webp")

    pack_icon = src_png / "notion_glass.webp"  # the pack's own glyph, on this flavor & shape's tile
    if not pack_icon.exists():
        pack_icon = src_png / "generic_app.webp"
    shutil.copy(pack_icon, dn / "ic_pack.webp")

    # Core XML manifests
    appfilter = appfilter_xml(recs, flavor_cals)
    if shape == "squircle":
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
        f'  <versionName>{VERSION_NAME}</versionName>\n'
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

    # Companion app fast icon index (4-col TSV: drawable\tcategory\tsample_pkg\tlabel)
    (W / "assets" / "icon_index.tsv").write_text(
        build_icon_index_tsv(names, recs, catalog_names),
        encoding="utf-8",
    )

    # Values: only write default strings.xml if android/res/values/strings.xml was NOT supplied
    if not (res / "values" / "strings.xml").exists():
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

    # Java sources: copy android/src/** + generate BuildInfo.java in staging dir
    src_root = W / "src"
    android_src = ANDROID_DIR / "src"
    has_companion = android_src.is_dir() and any(android_src.rglob("MainActivity.java"))
    if has_companion:
        _copy_tree(android_src, src_root)
    else:
        pkg_dir = src_root / "com" / "liyifu" / "notionicons"
        pkg_dir.mkdir(parents=True, exist_ok=True)
        (pkg_dir / "MainActivity.java").write_text(_fallback_main_activity(), encoding="utf-8")

    pkg_dir = src_root / "com" / "liyifu" / "notionicons"
    pkg_dir.mkdir(parents=True, exist_ok=True)
    (pkg_dir / "BuildInfo.java").write_text(
        _build_info_java(flavor, shape, len(names), len(recs), len(flavor_cals)),
        encoding="utf-8",
    )

    has_app_theme = (res / "values" / "styles.xml").exists() and 'name="AppTheme"' in (res / "values" / "styles.xml").read_text(encoding="utf-8")
    (W / "AndroidManifest.xml").write_text(_build_manifest(has_companion, has_app_theme), encoding="utf-8")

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
    java_files = sorted(src_root.rglob("*.java"))
    run([
        "javac", "-encoding", "UTF-8", "-source", "1.8", "-target", "1.8", "-nowarn",
        "-classpath", W / "android.jar", "-d", cls, *java_files,
    ])
    # Pack compiled .class files into a single jar so Windows cmd.exe never hits the 8,191-char command limit on d8.bat
    classes_jar = W / "classes.jar"
    with zipfile.ZipFile(classes_jar, "w", zipfile.ZIP_STORED) as z:
        for cf in sorted(cls.rglob("*.class")):
            z.write(cf, cf.relative_to(cls).as_posix())
    dex = W / "dex"
    dex.mkdir()
    run([
        "cmd", "/c", BT / "d8.bat", "--release", "--min-api", "26",
        "--lib", W / "android.jar", "--output", dex, classes_jar,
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
    out = apk_output_path(flavor, shape)
    shutil.copy(W / "signed.apk", out)
    if flavor == "public":
        privacy_check(out)
    print(
        f"OK {flavor}/{shape}: {out} {out.stat().st_size / 1e6:.2f} MB, "
        f"{len(names)} icons (+helpers), {len(recs)} components, {len(flavor_cals)} calendars, "
        f"{len(java_files)} java files"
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
    shape = "squircle"
    if "--flavor" in sys.argv:
        flavor = sys.argv[sys.argv.index("--flavor") + 1]
    if "--shape" in sys.argv:
        shape = sys.argv[sys.argv.index("--shape") + 1]

    if shape == "both":
        shapes = list(SHAPES)
    elif shape in SHAPES:
        shapes = [shape]
    else:
        raise SystemExit(f"unknown shape: {shape} (expected squircle|circle|both)")

    final = json.loads((BUILD / "final_mapping.json").read_text(encoding="utf-8"))
    cal_path = BUILD / "final_calendars.json"
    calendars = json.loads(cal_path.read_text(encoding="utf-8")) if cal_path.exists() else []
    cat_path = BUILD / "catalog.json"
    catalog_names = json.loads(cat_path.read_text(encoding="utf-8")).get("names", {}) if cat_path.exists() else {}

    if flavor == "auto":
        targets = [f for f in ("personal", "public") if tile_paths(f, shapes[0])[0].exists()]
    elif flavor == "both":
        targets = ["personal", "public"]
    else:
        targets = [flavor]

    for f in targets:
        for sh in shapes:
            build(f, sh, final, calendars, catalog_names)


if __name__ == "__main__":
    main()
