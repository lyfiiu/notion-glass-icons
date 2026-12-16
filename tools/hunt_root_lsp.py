"""Mine GitHub FOSS Android + LSPosed/Xposed + KernelSU/APatch/Magisk/root ecosystem.

Subcommands:
  python tools/hunt_root_lsp.py mine-xposed     # fetch all repos from Xposed-Modules-Repo via gh api
  python tools/hunt_root_lsp.py mine-indexes    # fetch F-Droid & IzzyOnDroid index-v2.json to scratch
  python tools/hunt_root_lsp.py probe           # check catalog coverage of mined + curated root/LSP/FOSS apps
  python tools/hunt_root_lsp.py fetch-github    # fetch manifest activities & icon URLs from GitHub repos
  python tools/hunt_root_lsp.py emit-aliases    # emit build/extra_sources/root_lsp.json
"""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(os.environ.get("NI_SCRATCH", ROOT / "work"))
WORK = SCRATCH / "root_lsp"
WORK.mkdir(parents=True, exist_ok=True)
REFS_DIR = ROOT / "build" / "queue_refs" / "root_lsp"
REFS_DIR.mkdir(parents=True, exist_ok=True)
REFS_FLAT = ROOT / "build" / "queue_refs"
REFS_FLAT.mkdir(parents=True, exist_ok=True)
EXTRA_DIR = ROOT / "build" / "extra_sources"
EXTRA_DIR.mkdir(parents=True, exist_ok=True)

COMP_RE = re.compile(r"ComponentInfo\{([^/]+)/([^}]+)\}")


def load_json(path, default=None):
    if default is None:
        default = {}
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def load_existing_state():
    """Return catalog dicts + all already-covered packages + all existing drawable names + private pkgs."""
    cat = load_json(ROOT / "build" / "catalog.json", {"icons": {}, "components": {}, "names": {}})
    bypkg = {}
    for comp, drw in cat.get("components", {}).items():
        m = COMP_RE.match(comp)
        if m:
            bypkg.setdefault(m.group(1), []).append((m.group(2), drw, comp))

    custom = ROOT / "custom"
    overrides = load_json(custom / "overrides.json", {})
    private = set(load_json(custom / "overrides_private.json", {}).keys())
    private |= {k for k, v in overrides.items() if v == "generic_player"}

    custom_pkgs = set(overrides.keys())
    custom_comps = {}
    for jf in ["extra_components.json", "queue_a.json", "queue_b.json", "queue_c.json", "cn_mass.json", "oem_systems.json"]:
        p = custom / jf
        if not p.exists():
            continue
        data = load_json(p, {})
        if isinstance(data, dict):
            for c, d in data.items():
                custom_comps[c] = d
                m = COMP_RE.match(c)
                if m:
                    custom_pkgs.add(m.group(1))

    dq = load_json(ROOT / "build" / "design_queue.json", [])
    dq_pkgs = {x["package"] for x in dq if isinstance(x, dict) and "package" in x}

    drawables = set(cat.get("icons", {}).keys())
    drawables |= {f.stem for f in custom.glob("*.svg")}
    drawables |= set(overrides.values()) | set(custom_comps.values())

    return {
        "catalog": cat,
        "bypkg": bypkg,
        "overrides": overrides,
        "private": private,
        "custom_pkgs": custom_pkgs,
        "custom_comps": custom_comps,
        "dq_pkgs": dq_pkgs,
        "drawables": drawables,
    }


def load_lookup_appfilters():
    """Load third_party/appfilters/*.xml -> pkg -> [(act, name)]."""
    from lxml import etree
    out = {}
    af_dir = ROOT / "third_party" / "appfilters"
    if not af_dir.exists():
        return out
    for xmlf in sorted(af_dir.glob("*.xml")):
        try:
            tree = etree.parse(str(xmlf))
            for el in tree.getroot().iter("item"):
                c = el.get("component") or ""
                m = COMP_RE.match(c)
                if not m:
                    continue
                pkg, act = m.groups()
                if act.startswith("."):
                    act = pkg + act
                name = el.get("name") or ""
                lst = out.setdefault(pkg, [])
                if not any(a == act for a, _ in lst):
                    lst.append((act, name))
        except Exception as e:
            print("warn parsing", xmlf.name, e, file=sys.stderr)
    return out


def gh_api(endpoint, paginate=False):
    cmd = ["gh", "api", endpoint]
    if paginate:
        cmd.append("--paginate")
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=False)
    if res.returncode != 0:
        raise RuntimeError(f"gh api {endpoint} failed: {res.stderr.strip()}")
    txt = res.stdout.strip()
    if not txt:
        return []
    if paginate and "][" in txt:
        # gh --paginate on JSON arrays concatenates them as ][
        merged = []
        dec = json.JSONDecoder()
        idx = 0
        while idx < len(txt):
            while idx < len(txt) and txt[idx].isspace():
                idx += 1
            if idx >= len(txt):
                break
            obj, end = dec.raw_decode(txt, idx)
            if isinstance(obj, list):
                merged.extend(obj)
            else:
                merged.append(obj)
            idx = end
        return merged
    return json.loads(txt)


def cmd_mine_xposed():
    """Fetch all repos in Xposed-Modules-Repo + official modules.json if available."""
    out_file = WORK / "xposed_repos.json"
    print("Fetching Xposed-Modules-Repo repos via gh api...")
    repos = gh_api("orgs/Xposed-Modules-Repo/repos?per_page=100", paginate=True)
    # Also fetch the official Xposed-Modules-Repo/modules repo's modules.json!
    modules_json = None
    try:
        url = "https://modules.lsposed.org/modules.json"
        req = urllib.request.Request(url, headers={"User-Agent": "NotionGlassIcons/1.0"})
        raw = urllib.request.urlopen(req, timeout=30).read()
        modules_json = json.loads(raw.decode("utf-8"))
        (WORK / "lsposed_modules.json").write_text(json.dumps(modules_json, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"Fetched modules.lsposed.org/modules.json: {len(modules_json)} modules!")
    except Exception as e:
        print("Note: modules.lsposed.org/modules.json fetch failed:", e)

    slim = []
    for r in repos:
        slim.append({
            "name": r.get("name"),
            "full_name": r.get("full_name"),
            "description": r.get("description") or "",
            "stars": r.get("stargazers_count", 0),
            "homepage": r.get("homepage") or "",
            "archived": r.get("archived", False),
            "pushed_at": r.get("pushed_at") or "",
        })
    slim.sort(key=lambda x: -x["stars"])
    out_file.write_text(json.dumps(slim, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(slim)} repos to {out_file}")
    for r in slim[:30]:
        print(f"  {r['stars']:5d}*  {r['name']:45s}  {r['description'][:60]}")


def cmd_mine_indexes():
    """Download F-Droid and IzzyOnDroid index-v2.json into scratch."""
    urls = {
        "fdroid_index_v2.json": "https://f-droid.org/repo/index-v2.json",
        "izzy_index_v2.json": "https://apt.izzysoft.de/fdroid/repo/index-v2.json",
    }
    for fname, url in urls.items():
        dest = WORK / fname
        if dest.exists() and dest.stat().st_size > 100000:
            print(f"Using cached {fname} ({dest.stat().st_size // 1024} KB)")
            continue
        print(f"Downloading {url} ...")
        req = urllib.request.Request(url, headers={"User-Agent": "NotionGlassIcons/1.0"})
        data = urllib.request.urlopen(req, timeout=120).read()
        dest.write_bytes(data)
        print(f"Saved {fname} ({len(data) // 1024} KB)")


def cmd_probe():
    """Analyze coverage of Xposed modules, F-Droid, IzzyOnDroid, and curated root/FOSS apps."""
    st = load_existing_state()
    bypkg = st["bypkg"]
    custom_pkgs = st["custom_pkgs"]
    dq_pkgs = st["dq_pkgs"]
    private = st["private"]
    lookups = load_lookup_appfilters()

    def status(pkg):
        if pkg in private:
            return "PRIVATE"
        if pkg in bypkg:
            return f"CATALOG({bypkg[pkg][0][1]})"
        if pkg in custom_pkgs:
            return "CUSTOM"
        if pkg in dq_pkgs:
            return "DESIGN_QUEUE"
        return "MISSING"

    print(f"State: {len(bypkg)} catalog pkgs, {len(custom_pkgs)} custom pkgs, {len(dq_pkgs)} dq pkgs, {len(st['drawables'])} drawables")

    # 1. Check LSPosed modules
    lsp_file = WORK / "lsposed_modules.json"
    if lsp_file.exists():
        mods = json.loads(lsp_file.read_text(encoding="utf-8"))
        # Merge star counts from xposed_repos.json
        repos = {r["name"]: r for r in load_json(WORK / "xposed_repos.json", [])}
        covered = 0
        missing = []
        for m in mods:
            pkg = m.get("name")
            if not pkg or pkg.startswith("."):
                continue
            s = status(pkg)
            if s != "MISSING":
                covered += 1
            else:
                stars = repos.get(pkg, {}).get("stars", 0)
                rel = m.get("releases") or []
                dl = sum(a.get("downloadCount", 0) for r in rel for a in r.get("releaseAssets", []))
                missing.append((dl, stars, pkg, m.get("description") or "", m.get("sourceUrl") or "", pkg in lookups))
        missing.sort(reverse=True)
        print(f"\n=== LSPosed modules: {len(mods)} total, {covered} covered, {len(missing)} missing ===")
        print("Top 55 missing LSPosed modules (by download count):")
        for dl, stars, pkg, desc, src, has_lk in missing[:55]:
            lk = "LK" if has_lk else "  "
            print(f"  {dl:9d} dl | {stars:4d}* | {lk} | {pkg:45s} | {desc[:45]}")

    # 2. Check curated high-profile root / KernelSU / proxy / FOSS / anime / emulator apps
    curated = [
        # Root & KernelSU & Magisk & APatch & LSPosed
        ("KernelSU", "me.weishu.kernelsu"),
        ("KernelSU Next", "com.rifsxd.ksunext"),
        ("SukiSU Ultra", "com.sukisu.ultra"),
        ("SukiSU Ultra (shirkneko)", "com.shirkneko.sukisu"),
        ("APatch", "me.bmax.apatch"),
        ("APatch Next", "me.bmax.apatch.next"),
        ("FolkPatch", "com.folk.apatch"),
        ("Magisk", "com.topjohnwu.magisk"),
        ("Magisk Delta / Kitsune", "io.github.huskydg.magisk"),
        ("Magisk Alpha", "io.github.vvb2060.magisk"),
        ("LSPosed", "org.lsposed.manager"),
        ("JingMatrix LSPosed", "io.github.jingmatrix.lsposed"),
        ("ReLSPosed", "io.github.thehitman7.lsposed"),
        ("KSUWebUI", "io.github.a13e300.ksuwebui"),
        ("KSUWebUI Standalone", "com.dergoogler.mmrl.wx"),
        ("MMRL", "com.dergoogler.mmrl"),
        ("FoxMMM", "com.fox2code.mmm"),
        ("FoxMMM F-Droid", "com.fox2code.mmm.fdroid"),
        ("Kernel Flasher", "com.github.capntrips.kernelflasher"),
        ("Shizuku", "moe.shizuku.privileged.api"),
        ("Dhizuku", "com.rosan.dhizuku"),
        ("Hail", "com.aistra.hail"),
        ("Canta", "org.samo_lego.canta"),
        ("App Manager", "io.github.muntashirakon.AppManager"),
        ("App Manager Debug", "io.github.muntashirakon.AppManager.debug"),
        ("InstallerX", "com.rosan.installer.x"),
        ("InstallerX Revived", "com.rosan.installer.x.revived"),
        ("AppOps", "rikka.appops"),
        ("Storage Isolation", "moe.shizuku.redirectstorage"),
        ("Thanox", "github.tornaco.android.thanos"),
        ("Thanox Pro", "github.tornaco.android.thanos.pro"),
        ("LibChecker", "com.absinthe.libchecker"),
        ("Swift Backup", "org.swiftapps.swiftbackup"),
        ("Neo Backup", "com.machiav3lli.backup"),
        ("SD Maid SE", "eu.darken.sdmse"),
        ("Hide My Applist", "com.tsng.hidemyapplist"),
        ("Hide My Applist (Dr-TSNG)", "com.google.android.hmal"),
        ("HMA OSS", "icu.nullptr.hidemyapplist"),
        ("Applist Detector", "icu.nullptr.applistdetector"),
        ("Key Attestation", "io.github.vvb2060.keyattestation"),
        ("Momo", "io.github.vvb2060.mahoshojo"),
        ("Native Test", "com.reveny.nativecheck"),
        ("Native Detector", "io.github.vvb2060.nativedetector"),
        ("Ruru", "com.byxiaorun.detector"),
        ("SPIC Play Integrity", "com.henrikherzig.playintegritychecker"),
        ("YASNAC", "rikka.safetynetchecker"),
        ("TB Checker", "krypton.tbsafetychecker"),
        ("Tricky Addon / KSU", "com.koushikdutta.superuser"),
        ("Brevent", "me.piebridge.brevent"),
        ("IceBox", "com.catchingnow.icebox"),
        ("StopApp", "com.web1n.stopapp"),
        ("Island", "com.oasisfeng.island"),
        ("Insular", "com.oasisfeng.island.fdroid"),
        ("Shelter", "net.typeblog.shelter"),
        ("DataBackup", "com.xayah.databackup.foss"),
        ("OwnDroid", "com.bintianqi.owndroid"),
        ("MyAndroidTools / Blocker", "com.merxury.blocker"),
        ("DevCheck", "flar2.devcheck"),
        ("Device Info HW", "ru.andr7e.deviceinfohw"),
        ("Material Files", "me.zhanghai.android.files"),
        ("MT Manager", "bin.mt.plus"),
        ("MT Manager Canary", "bin.mt.plus.canary"),
        ("NP Manager", "player.normal.np"),
        ("aShell", "in.sunilpaulmathew.ashell"),
        ("ShizukuRunner", "com.yangdai.shizukurunner"),
        ("LADB", "com.draco.ladb"),
        ("Termux", "com.termux"),
        ("Termux:API", "com.termux.api"),
        ("Termux:Boot", "com.termux.boot"),
        ("Termux:Float", "com.termux.window"),
        ("Termux:Styling", "com.termux.styling"),
        ("Termux:Tasker", "com.termux.tasker"),
        ("Termux:Widget", "com.termux.widget"),
        ("Termux:X11", "com.termux.x11"),
        # FOSS App Stores
        ("Obtainium", "dev.imranr.obtainium"),
        ("Obtainium F-Droid", "dev.imranr.obtainium.fdroid"),
        ("Droid-ify", "com.looker.droidify"),
        ("Neo Store", "com.machiav3lli.fdroid"),
        ("F-Droid", "org.fdroid.fdroid"),
        ("Aurora Store", "com.aurora.store"),
        ("F-Droid Basic", "org.fdroid.basic"),
        ("Accrescent", "app.accrescent.client"),
        ("Updateme", "com.anandbibek.updateme"),
        # Proxy / VPN / Network
        ("Clash Meta for Android", "com.github.metacubex.clash.meta"),
        ("Clash for Android", "com.github.kr328.clash"),
        ("FlClash", "com.follow.clash"),
        ("Clash Mi", "com.karing.clashmi"),
        ("sing-box (SFA)", "io.nekohasekai.sfa"),
        ("NekoBox (NB4A)", "moe.nb4a"),
        ("Exclave", "com.github.dyhkwong.Exclave"),
        ("Husi", "fr.husi"),
        ("v2rayNG", "com.v2ray.ang"),
        ("v2rayN", "com.v2ray.v2rayn"),
        ("Karing", "com.nebula.karing"),
        ("Hiddify", "app.hiddify.com"),
        ("Surfboard", "com.getsurfboard"),
        ("SagerNet", "io.nekohasekai.sagernet"),
        ("Box for Root / BFM", "com.github.chibatching.box"),
        ("Clash Box / Mihomo", "com.mihomo.party"),
        ("Daedalus", "org.itxtech.daedalus"),
        ("RethinkDNS", "com.celzero.bravedns"),
        ("PCAPdroid", "com.emanuelef.remote_capture"),
        ("Reqable", "com.reqable.android"),
        ("AdAway", "org.adaway"),
        ("AFWall+", "dev.ukanth.ufirewall"),
        ("WG Tunnel", "com.zaneschepke.wireguardautotunnel"),
        ("AmneziaVPN", "org.amnezia.vpn"),
        ("AmneziaWG", "org.amnezia.awg"),
        # Patchers / Downloaders / Media / Anime / Manga
        ("ReVanced Manager", "app.revanced.manager.flutter"),
        ("RVX Manager", "app.rvx.manager.flutter"),
        ("Morphe / Revancify", "app.revanced.manager"),
        ("GmsCore (ReVanced)", "app.revanced.android.gms"),
        ("microG Services", "com.google.android.gms"),
        ("Seal", "com.junkfood.seal"),
        ("YTDLnis", "com.deniscerri.ytdl"),
        ("NewPipe", "org.schabi.newpipe"),
        ("PipePipe", "InfinityLoop1309.NewPipeEnhanced"),
        ("Tubular", "org.polymorphicshade.tubular"),
        ("Grayjay", "com.futo.platformplayer"),
        ("SmartTube", "com.teamsmart.videomanager.tv"),
        ("Mihon", "app.mihon"),
        ("TachiyomiSY", "eu.kanade.tachiyomi.sy"),
        ("TachiyomiJ2K", "eu.kanade.tachiyomi.j2k"),
        ("TachiyomiAZ", "eu.kanade.tachiyomi.az"),
        ("Yokais / Yokai", "eu.kanade.tachiyomi.j2k"),
        ("Komikku", "app.komikku"),
        ("Kotatsu", "org.koitharu.kotatsu"),
        ("Aniyomi", "xyz.jmir.tachiyomi.mi"),
        ("Anikku", "xyz.jmir.tachiyomi.mi.debug"),
        ("Dantotsu", "ani.dantotsu"),
        ("Himitsu", "ani.himitsu"),
        ("CloudStream", "com.lagradost.cloudstream3"),
        ("CloudStream Pre", "com.lagradost.cloudstream3.prerelease"),
        ("Kazumi", "com.example.kazumi"),
        ("PiliPala", "com.guozhigq.pilipala"),
        ("PiliPlus", "com.example.piliplus"),
        ("BiliYou", "com.imcys.bilibilias"),
        ("BILIBILIAS", "com.imcys.bilibilias"),
        ("BBLL", "com.tw.bbll"),
        ("BV", "dev.aaa1115910.bv"),
        ("Venera", "com.github.wgh136.venera"),
        ("EhViewer", "com.hippo.ehviewer"),
        ("EhViewer (NekoInverter)", "moe.tarsin.ehviewer"),
        ("JmComic", "com.jmcomic3"),
        ("Legado", "io.legado.app.release"),
        ("Legado Beta", "io.legado.app.beta"),
        ("ReadYou", "me.ash.reader"),
        ("OuterTune", "com.dd3boh.outertune"),
        ("InnerTune", "com.zionhuang.music"),
        ("Metrolist", "com.metrolist.music"),
        ("RiMusic", "it.fast4x.rimusic"),
        ("SimpMusic", "com.maxrave.simpmusic"),
        ("Spotube", "oss.krtirtho.spotube"),
        ("Salt Player", "com.salt.music"),
        ("Lx Music", "cn.toside.music.mobile"),
        ("Namida", "com.msob7y.namida"),
        ("mpvKt", "live.mehiz.mpvkt"),
        ("Next Player", "dev.anilbeesetti.nextplayer"),
        ("Fossify Gallery", "org.fossify.gallery"),
        ("Aves", "deckers.thibault.aves"),
        ("Ente Photos", "io.ente.photos"),
        ("Immich", "app.alextran.immich"),
        # File transfer / Sync / Utilities
        ("LocalSend", "org.localsend.localsend_app"),
        ("Syncthing-Fork", "com.github.catfriend1.syncthingandroid"),
        ("KDE Connect", "org.kde.kdeconnect_tp"),
        ("PairDrop", "com.pairdrop"),
        ("OpenList / AList", "com.alist"),
        ("Rclone / Round Sync", "de.felixnuesse.extract"),
        ("RCX", "io.github.x0b.rcx"),
        ("Bitwarden", "com.x8bit.bitwarden"),
        ("KeePassDX", "com.kunzisoft.keepass.free"),
        ("Ente Auth", "io.ente.auth"),
        ("Aegis", "com.beemdevelopment.aegis"),
        ("2FAS", "com.twofasapp"),
        ("Stratum", "com.stratumauth.app"),
        ("AppFlowy", "io.appflowy.appflowy"),
        ("Logseq", "com.logseq.app"),
        ("Obsidian", "md.obsidian"),
        ("Joplin", "net.cozic.joplin"),
        ("SiYuan", "org.b3log.siyuan"),
        ("Memos / MoeMemos", "me.mudkip.moememos"),
        ("Notesnook", "com.streetwriters.notesnook"),
        ("Cromite", "org.cromite.cromite"),
        ("IronFox", "org.ironfoxoss.ironfox"),
        ("Fennec", "org.mozilla.fennec_fdroid"),
        ("Via Browser", "mark.via.gp"),
        ("Via Browser CN", "mark.via"),
        ("Soul Browser", "com.mycompany.app.soulbrowser"),
        ("Alook Browser", "alook.browser"),
        ("XBrowser", "com.xbrowser.play"),
        ("Fcitx5 Android", "org.fcitx.fcitx5.android"),
        ("Trime (Rime)", "com.osfans.trime"),
        ("HeliBoard", "helium314.keyboard"),
        ("FUTO Keyboard", "org.futo.inputmethod.latin"),
        ("FUTO Voice", "org.futo.voiceinput"),
        ("FlorisBoard", "dev.patrickgold.florisboard"),
        ("Breezy Weather", "org.breezyweather"),
        ("Organic Maps", "app.organicmaps"),
        ("CoMaps", "app.comaps.fdroid"),
        ("OsmAnd~", "net.osmand.plus"),
        # Emulators / PC / Gaming FOSS
        ("Winlator", "com.winlator"),
        ("Winlator Glibc/Cmod", "com.winlator.cmod"),
        ("Mobox / Horizon", "com.termux.x11"),
        ("GameHub / GameFusion", "com.xiaoji.egggame"),
        ("Dolphin Emulator", "org.dolphinemu.dolphinemu"),
        ("PPSSPP", "org.ppsspp.ppsspp"),
        ("PPSSPP Gold", "org.ppsspp.ppssppgold"),
        ("RetroArch", "com.retroarch"),
        ("RetroArch AArch64", "com.retroarch.aarch64"),
        ("Eden Emulator", "dev.eden.eden_emulator"),
        ("Citron Emulator", "org.citron.citron_emu"),
        ("Sudachi", "org.sudachi.sudachi_emu"),
        ("Yuzu", "org.yuzu.yuzu_emu"),
        ("Vita3K", "org.vita3k.emulator"),
        ("NetherSX2 / AetherSX2", "xyz.aethersx2.android"),
        ("Azahar (3DS)", "io.github.lime3ds.android"),
        ("Azahar Official", "org.azahar_emu.azahar"),
        ("melonDS", "me.magnum.melonds"),
        ("DuckStation", "com.github.stenzek.duckstation"),
        ("Flycast", "com.flycast.emulator"),
        ("Cemu Android", "info.cemu.cemu"),
        ("RPCSX / RPCS3", "net.rpcsx"),
        ("Daijisho", "com.magneticchen.daijishou"),
        ("ES-DE", "org.es_de.frontend"),
        ("Beacon Launcher", "com.radikal.gamelauncher"),
        ("Artemis (Moonlight)", "com.limelight.noir"),
        ("Moonlight", "com.limelight"),
        ("Sunshine", "dev.lizardbyte.sunshine"),
        ("PojavLauncher", "net.kdt.pojavlaunch"),
        ("Zalith Launcher", "com.movtery.zalithlauncher"),
        ("Fold Craft Launcher", "com.tungsten.fcl"),
        ("OpenMW", "is.xyz.omw"),
        # Key Xposed / LSPosed modules (by known package)
        ("QAuxiliary", "io.github.qauxv"),
        ("WAuxiliary", "me.hd.wauxv"),
        ("BiliRoaming", "me.iacn.biliroaming"),
        ("BiliRoamingX", "app.revanced.bilibili"),
        ("HyperCeiler", "com.sevtinge.hyperceiler"),
        ("WooBox for MIUI", "com.simo.simo_xposed"),
        ("WooBox MIUI (official)", "com.lt2333.simplicitytools"),
        ("WooBox ColorOS", "com.ocarina.woobox"),
        ("LuckyTool", "com.luckyzyx.luckytool"),
        ("CustoMIUIzer14", "name.monwf.customiuizer"),
        ("CustoMIUIzer", "name.mikanoshi.customiuizer"),
        ("Iconify", "com.drdisagree.iconify"),
        ("PixelXpert", "sh.siava.pixelxpert"),
        ("ColorBlendr", "com.drdisagree.colorblendr"),
        ("CorePatch", "com.coderstory.toolkit"),
        ("KnoxPatch", "io.mesalabs.knoxpatch"),
        ("AllTrans", "akhil.alltrans"),
        ("DisableFlagSecure", "com.varuns2002.disable_flag_secure"),
        ("FakeLocation", "com.lerist.fakelocation"),
        ("Fake Location (Xposed)", "com.aviraxp.adblocker.continued"),
        ("XPrivacyLua", "eu.faircode.xlua"),
        ("XPL-EX", "eu.faircode.xlua.pro"),
        ("GPS Setter", "com.android1500.gpssetter"),
        ("LetMeDowngrade", "com.davidb.letmedowngrade"),
        ("NoHello / Shamiko", "com.topjohnwu.magisk"),
        ("Xposed Edge", "com.jozein.xedgepro"),
        ("GravityBox", "com.ceco.r.gravitybox"),
        ("App Settings Reborn", "ru.bluecat.android.xposed.mods.appsettings"),
        ("WaEnhancer", "com.wmods.wppenhacer"),
        ("SnapEnhance", "me.rhunk.snapenhance"),
        ("InstaEclipse", "com.instaeclipse"),
        ("Twifucker", "com.blanke.mdwechat"),
        ("WeChatPad / WeXposed", "com.fkzhang.wechatxposed"),
        ("FukBili / BiliHD", "com.bili.hd"),
        ("HookVip", "top.hookvip.pro"),
        ("FuckAd / AdClose", "com.close.ad"),
        ("GKD", "li.songe.gkd"),
        ("Liyue / LiTiaotiao", "hello.litiaotiao.app"),
        ("Skip / Snooze", "com.android.skip"),
        ("MiSans / OneUI", "io.github.soclear.oneuix"),
        ("AppShare", "info.muge.appshare"),
        ("Clash Verge / GUI", "com.clash.verge"),
        ("PakePlus", "com.pakeplus"),
        ("F-Droid Izzy", "de.izzysoft.fdroid"),
        ("Sui", "rikka.sui"),
    ]
    print("\n=== Curated ecosystem probe ===")
    for name, pkg in curated:
        s = status(pkg)
        lk = "LK" if pkg in lookups else "  "
        print(f"  {s:32s} | {lk} | {pkg:44s} | {name}")


def cmd_xposed_releases():
    """Batch GraphQL query for top 160 uncovered Xposed-Modules-Repo repos' latest release APKs."""
    st = load_existing_state()
    repos = load_json(WORK / "xposed_repos.json", [])
    missing = [
        r for r in repos
        if "." in r["name"]
        and r["name"] not in st["private"]
        and r["name"] not in st["bypkg"]
        and r["name"] not in st["custom_pkgs"]
        and r["name"] not in st["dq_pkgs"]
    ]
    # Also include a few notable lower-star Xposed modules by package name if present
    must_have = {
        "io.mesalabs.knoxpatch", "com.lt2333.simplicitytools", "com.ocarina.woobox",
        "name.mikanoshi.customiuizer", "com.jozein.xedgepro", "com.davidb.letmedowngrade",
        "ru.bluecat.android.xposed.mods.appsettings", "com.android1500.gpssetter",
        "com.varuns2002.disable_flag_secure", "com.instaeclipse", "com.simo.simo_xposed",
        "dev.lackluster.mihelper", "com.shatyuka.zhiliao", "io.github.chsbuffer.revancedxposed",
    }
    top = missing[:140]
    top_names = {r["name"] for r in top}
    for r in missing[140:]:
        if r["name"] in must_have and r["name"] not in top_names:
            top.append(r)
            top_names.add(r["name"])

    out = {}
    for i in range(0, len(top), 25):
        chunk = top[i:i + 25]
        parts = []
        for j, r in enumerate(chunk):
            name = r["name"]
            parts.append(
                f'r{j}: repository(owner:"Xposed-Modules-Repo", name:"{name}") {{ '
                'name description stargazerCount homepageUrl '
                'releases(first:2, orderBy:{field:CREATED_AT, direction:DESC}) { '
                'nodes { tagName releaseAssets(first:6) { nodes { name downloadUrl size downloadCount } } } } }'
            )
        q = "query { " + " ".join(parts) + " }"
        res = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"],
                             capture_output=True, text=True, encoding="utf-8")
        if res.returncode != 0:
            print(f"GraphQL chunk {i} failed:", res.stderr[:300])
            continue
        data = json.loads(res.stdout).get("data") or {}
        for v in data.values():
            if v:
                out[v["name"]] = v

    dest = WORK / "xposed_missing_releases.json"
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    with_apk = 0
    for v in out.values():
        apks = [a for rel in v["releases"]["nodes"] for a in rel["releaseAssets"]["nodes"]
                if a["name"].lower().endswith(".apk")]
        if apks:
            with_apk += 1
    print(f"Queried {len(out)} missing Xposed repos: {with_apk} have APK releases -> {dest}")


def cmd_analyze_indexes():
    """Analyze F-Droid & IzzyOnDroid index-v2.json against catalog + appfilters."""
    st = load_existing_state()
    bypkg = st["bypkg"]
    lookups = load_lookup_appfilters()
    private = st["private"]
    cat_comps = set(st["catalog"].get("components", {}).keys())

    # Index packages from both F-Droid and IzzyOnDroid
    all_foss = {}  # pkg -> info
    for label, fname, base_url in [
        ("fdroid", "fdroid_index_v2.json", "https://f-droid.org/repo"),
        ("izzy", "izzy_index_v2.json", "https://apt.izzysoft.de/fdroid/repo"),
    ]:
        p = WORK / fname
        if not p.exists() or p.stat().st_size < 10000:
            print(f"Missing or incomplete {fname}")
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        pkgs = data.get("packages") or {}
        print(f"{label}: {len(pkgs)} packages")
        for pkg, entry in pkgs.items():
            if pkg in private:
                continue
            meta = entry.get("metadata") or {}
            name_obj = meta.get("name") or {}
            app_name = name_obj.get("en-US") or name_obj.get("en") or (next(iter(name_obj.values()), "") if isinstance(name_obj, dict) else str(name_obj))
            icon_obj = meta.get("icon") or {}
            icon_val = icon_obj.get("en-US") or icon_obj.get("en") or (next(iter(icon_obj.values()), None) if isinstance(icon_obj, dict) else None)
            icon_url = None
            if isinstance(icon_val, dict) and icon_val.get("name"):
                icon_url = base_url + icon_val["name"]
            src = meta.get("sourceCode") or ""
            cats = meta.get("categories") or []
            added = meta.get("added", 0)
            updated = meta.get("lastUpdated", 0)
            if pkg not in all_foss or (not all_foss[pkg]["icon_url"] and icon_url):
                all_foss[pkg] = {
                    "pkg": pkg, "repo": label, "name": app_name,
                    "sourceCode": src, "icon_url": icon_url, "categories": cats,
                    "added": added, "updated": updated,
                }

    # 1. Check same-package missing activities (for F-Droid/Izzy/Xposed pkgs already in catalog)
    xposed_pkgs = {r["name"] for r in load_json(WORK / "xposed_repos.json", []) if "." in r["name"]}
    foss_and_xposed = set(all_foss.keys()) | xposed_pkgs
    same_pkg_new_comps = {}
    for pkg in sorted(foss_and_xposed):
        if pkg not in bypkg or pkg in private:
            continue
        # Pick the primary drawable for this pkg in catalog
        drws = [d for _, d, _ in bypkg[pkg]]
        primary = max(sorted(set(drws)), key=drws.count)
        for act, _nm in lookups.get(pkg, []):
            comp = f"ComponentInfo{{{pkg}/{act}}}"
            if comp not in cat_comps:
                same_pkg_new_comps[comp] = primary

    # 2. Find sourceCode-matched sibling packages (e.g. .foss / .fdroid / .debug / .beta / .libre / fork)
    by_src = {}
    for pkg, info in all_foss.items():
        s = (info["sourceCode"] or "").strip().rstrip("/").lower()
        if s.endswith(".git"):
            s = s[:-4]
        if s and ("github.com/" in s or "gitlab.com/" in s or "codeberg.org/" in s):
            by_src.setdefault(s, []).append(pkg)

    # Also build sourceCode index from catalog packages? We already have all_foss packages that ARE in catalog!
    src_siblings = []
    for s, plist in by_src.items():
        in_cat = [p for p in plist if p in bypkg]
        not_in_cat = [p for p in plist if p not in bypkg and p not in st["custom_pkgs"] and p not in st["dq_pkgs"]]
        if in_cat and not_in_cat:
            ref_pkg = in_cat[0]
            drws = [d for _, d, _ in bypkg[ref_pkg]]
            primary = max(sorted(set(drws)), key=drws.count)
            for npkg in not_in_cat:
                src_siblings.append((npkg, all_foss[npkg]["name"], ref_pkg, all_foss[ref_pkg]["name"], primary, s, npkg in lookups))

    # 3. Also check suffix variants (.debug, .foss, .fdroid, .libre, .beta, .nightly, .next, .dev, .alpha)
    suffixes = [".foss", ".fdroid", ".libre", ".debug", ".beta", ".nightly", ".alpha", ".canary", ".dev", ".play", ".github", ".release"]
    suffix_matches = []
    for pkg, info in all_foss.items():
        if pkg in bypkg or pkg in st["custom_pkgs"] or pkg in st["dq_pkgs"]:
            continue
        for suf in suffixes:
            if pkg.endswith(suf):
                base = pkg[:-len(suf)]
                if base in bypkg:
                    drws = [d for _, d, _ in bypkg[base]]
                    primary = max(sorted(set(drws)), key=drws.count)
                    suffix_matches.append((pkg, info["name"], base, primary, pkg in lookups))
                    break
        else:
            # Check reverse: pkg is base, pkg + suf is in catalog
            for suf in suffixes:
                cand = pkg + suf
                if cand in bypkg:
                    drws = [d for _, d, _ in bypkg[cand]]
                    primary = max(sorted(set(drws)), key=drws.count)
                    suffix_matches.append((pkg, info["name"], cand, primary, pkg in lookups))
                    break

    # 4. Find high-profile uncovered FOSS apps on GitHub from all_foss (especially ones present in lookups -> requested by users!)
    uncovered_in_lookups = []
    for pkg, info in all_foss.items():
        if pkg in bypkg or pkg in st["custom_pkgs"] or pkg in st["dq_pkgs"]:
            continue
        if pkg in lookups and info["icon_url"]:
            uncovered_in_lookups.append((len(lookups[pkg]), info["updated"], pkg, info["name"], info["sourceCode"], info["icon_url"]))
    uncovered_in_lookups.sort(reverse=True)

    summary = {
        "total_foss_pkgs": len(all_foss),
        "in_catalog": sum(1 for p in all_foss if p in bypkg),
        "same_pkg_new_comps": len(same_pkg_new_comps),
        "src_siblings": src_siblings,
        "suffix_matches": suffix_matches,
        "uncovered_in_lookups_count": len(uncovered_in_lookups),
    }
    (WORK / "foss_analysis.json").write_text(json.dumps({
        "same_pkg_new_comps": same_pkg_new_comps,
        "src_siblings": src_siblings,
        "suffix_matches": suffix_matches,
        "uncovered_in_lookups": uncovered_in_lookups[:200],
    }, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"\nFOSS Index Summary: {summary['total_foss_pkgs']} unique pkgs, {summary['in_catalog']} in catalog")
    print(f"Same-package missing activities (from appfilters): {len(same_pkg_new_comps)}")
    print(f"SourceCode-matched sibling pkgs: {len(src_siblings)}")
    for row in src_siblings[:30]:
        print("  SRC:", row[:5], "LK" if row[6] else "")
    print(f"Suffix-matched sibling pkgs: {len(suffix_matches)}")
    for row in suffix_matches[:30]:
        print("  SUF:", row[:4], "LK" if row[4] else "")
    print(f"Uncovered FOSS apps with icon & in lookup appfilters: {len(uncovered_in_lookups)}")
    for row in uncovered_in_lookups[:45]:
        print(f"  [{row[0]} acts] {row[2]:42s} | {row[3][:30]:30s} | {row[4][:45]}")


AAPT2 = ROOT / ".sdk" / "bt" / "android-15" / "aapt2.exe"


def _parse_badging(apk_path: Path):
    """Run aapt2 dump badging + AndroidManifest xmltree to extract pkg, ALL launcher activities/aliases, label, icon paths."""
    res = subprocess.run([str(AAPT2), "dump", "badging", str(apk_path)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = res.stdout or ""
    pkg = None
    m = re.search(r"package: name='([^']+)'", txt)
    if m:
        pkg = m.group(1)
    acts = re.findall(r"launchable-activity: name='([^']+)'", txt)
    # Also parse AndroidManifest.xml to catch <activity-alias> or disabled LAUNCHER entries (toggleable Xposed icons!)
    r2 = subprocess.run([str(AAPT2), "dump", "xmltree", str(apk_path), "--file", "AndroidManifest.xml"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    mtxt = r2.stdout or ""
    if "android.intent.category.LAUNCHER" in mtxt:
        # Split on activity or activity-alias element starts
        for blk in re.split(r"(?=E: activity(?:-alias)?\s)", mtxt)[1:]:
            # Trim block at next sibling element at same or shallower indent (e.g. E: service / E: receiver / E: provider)
            blk = re.split(r"\n\s*E: (?:service|receiver|provider|uses-|meta-data|application)\b", blk)[0]
            if "android.intent.category.LAUNCHER" in blk:
                mn = re.search(r'android:name\([^)]+\)="([^"]+)"', blk)
                if mn:
                    an = mn.group(1)
                    if an.startswith(".") and pkg:
                        an = pkg + an
                    if an not in acts:
                        acts.append(an)
    label = ""
    for pat in [r"application-label-zh-CN:'([^']*)'", r"application-label-en:'([^']*)'", r"application-label:'([^']*)'"]:
        ml = re.search(pat, txt)
        if ml and ml.group(1):
            label = ml.group(1)
            break
    icons = []
    for mi in re.finditer(r"application-icon-(\d+):'([^']+)'", txt):
        icons.append((int(mi.group(1)), mi.group(2)))
    m0 = re.search(r"application:.*icon='([^']+)'", txt)
    if m0:
        icons.append((0, m0.group(1)))
    icons.sort(key=lambda x: -x[0])
    return {"pkg": pkg, "activities": acts, "label": label, "icons": [p for _, p in icons]}


def _resolve_adaptive_xml(apk_path: Path, xml_path: str):
    """Resolve adaptive-icon XML (even with R8/obfuscated res names) to foreground & background file paths or colors."""
    r = subprocess.run([str(AAPT2), "dump", "xmltree", str(apk_path), "--file", xml_path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = r.stdout or ""
    if "E: adaptive-icon" not in txt and "E: vector" not in txt:
        return None
    if "E: vector" in txt:
        return {"fg_files": [xml_path], "bg_color": "#2b2e36"}
    fg_ids = re.findall(r"E: foreground[\s\S]*?android:drawable\([^)]+\)=@(0x[0-9a-fA-F]+)", txt)
    bg_ids = re.findall(r"E: background[\s\S]*?android:drawable\([^)]+\)=@(0x[0-9a-fA-F]+)", txt)
    bg_col = re.search(r"E: background[\s\S]*?android:drawable\([^)]+\)=#([0-9a-fA-F]{6,8})", txt)
    need_ids = set(fg_ids + bg_ids)
    if not need_ids:
        return None
    # Dump resources table and look up those resource IDs
    rr = subprocess.run([str(AAPT2), "dump", "resources", str(apk_path)],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    rtxt = rr.stdout or ""
    id_files = {}
    id_color = {}
    cur_id = None
    for line in rtxt.splitlines():
        mr = re.match(r"\s*resource\s+(0x[0-9a-fA-F]+)\s+", line)
        if mr:
            cur_id = mr.group(1).lower()
            continue
        if cur_id and cur_id in {x.lower() for x in need_ids}:
            mf = re.search(r"\((?:[^)]+)\)\s+\(file\)\s+(\S+)", line)
            if mf:
                id_files.setdefault(cur_id, []).append(mf.group(1))
            mc = re.search(r"#([0-9a-fA-F]{6,8})", line)
            if mc and cur_id not in id_color:
                hx = mc.group(1)
                id_color[cur_id] = "#" + (hx[2:] if len(hx) == 8 else hx)
    fg_files = []
    for fid in fg_ids:
        fg_files.extend(id_files.get(fid.lower(), []))
    bg_color = "#2b2e36"
    if bg_col:
        hx = bg_col.group(1)
        bg_color = "#" + (hx[2:] if len(hx) == 8 else hx)
    elif bg_ids:
        bg_color = id_color.get(bg_ids[0].lower(), "#2b2e36")
    return {"fg_files": fg_files, "bg_color": bg_color}


def _extract_apk_icon(apk_path: Path, icon_paths: list, out_png: Path) -> str:
    """Extract highest-res raster icon from APK (PNG/WebP), or resolve adaptive icon / vector drawable."""
    import zipfile
    from PIL import Image
    import io

    with zipfile.ZipFile(apk_path, "r") as zf:
        names = set(zf.namelist())
        # 1. Try raster paths directly reported by aapt2
        for p in icon_paths:
            if p.lower().endswith((".png", ".webp", ".jpg", ".jpeg")) and p in names:
                try:
                    im = Image.open(io.BytesIO(zf.read(p))).convert("RGBA")
                    if im.width >= 48:
                        im.save(out_png)
                        return f"badging:{p} ({im.width}x{im.height})"
                except Exception:
                    pass
        # 2. If icon_paths has adaptive-icon XML, resolve its foreground via resources table!
        for p in icon_paths:
            if p.endswith(".xml") and p in names:
                resolved = _resolve_adaptive_xml(apk_path, p)
                if resolved:
                    # Prefer raster PNG/WebP foreground (largest file size = highest DPI)
                    rasters = [f for f in resolved["fg_files"] if f.lower().endswith((".png", ".webp")) and f in names]
                    rasters.sort(key=lambda f: -zf.getinfo(f).file_size)
                    for rf in rasters:
                        try:
                            fg = Image.open(io.BytesIO(zf.read(rf))).convert("RGBA")
                            if fg.width >= 48:
                                bg = Image.new("RGBA", fg.size, resolved["bg_color"])
                                bg.alpha_composite(fg)
                                bg.save(out_png)
                                return f"adaptive-raster:{rf} ({fg.width}x{fg.height})"
                        except Exception:
                            pass
                    # Otherwise vector XML!
                    xmls = [f for f in resolved["fg_files"] if f.endswith(".xml") and f in names]
                    if xmls:
                        svg_txt = _extract_vector_from_apk(apk_path, xmls, list(names), bg_color=resolved["bg_color"])
                        if svg_txt:
                            out_svg = out_png.with_suffix(".svg")
                            out_svg.write_text(svg_txt, encoding="utf-8")
                            return f"adaptive-vector:{out_svg.name}"
        # 3. Fallback: search for mipmap/drawable ic_launcher PNG/WebP inside APK
        cands = []
        for n in names:
            nl = n.lower()
            if not nl.endswith((".png", ".webp")):
                continue
            bn = Path(nl).name
            score = 0
            if "ic_launcher" in bn or "app_icon" in bn or "launcher" in bn or bn in ("icon.png", "icon.webp", "logo.png", "logo.webp"):
                score += 100
            if "foreground" in bn:
                score += 20
            if "background" in bn or "monochrome" in bn or "splash" in bn or "notif" in bn or "banner" in bn:
                continue
            if "xxxhdpi" in nl:
                score += 50
            elif "xxhdpi" in nl:
                score += 40
            elif "xhdpi" in nl:
                score += 30
            if score >= 100:
                cands.append((score, zf.getinfo(n).file_size, n))
        cands.sort(reverse=True)
        for _sc, _sz, n in cands[:8]:
            try:
                im = Image.open(io.BytesIO(zf.read(n))).convert("RGBA")
                if im.width >= 64 and im.height >= 64 and abs(im.width - im.height) <= max(im.width, im.height) * 0.25:
                    im.save(out_png)
                    return f"zip:{n} ({im.width}x{im.height})"
            except Exception:
                pass
    return ""


def _extract_vector_from_apk(apk_path: Path, xml_cands: list, all_names: list, bg_color="#2b2e36"):
    """Extract Android <vector> paths via aapt2 dump xmltree -> SVG string."""
    seen = set()
    for xp in xml_cands[:6]:
        if xp in seen:
            continue
        seen.add(xp)
        r = subprocess.run([str(AAPT2), "dump", "xmltree", str(apk_path), "--file", xp],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        txt = r.stdout or ""
        if "E: vector" not in txt:
            continue
        vw_m = re.search(r"viewportWidth.*?=(?:float\()?([\d.]+)", txt)
        vh_m = re.search(r"viewportHeight.*?=(?:float\()?([\d.]+)", txt)
        vw = float(vw_m.group(1)) if vw_m else 108.0
        vh = float(vh_m.group(1)) if vh_m else 108.0
        paths = []
        blocks = txt.split("E: path")
        for blk in blocks[1:]:
            dm = re.search(r'pathData.*?="([^"]+)"', blk)
            if not dm:
                continue
            d = dm.group(1)
            fc = re.search(r"fillColor.*?=#([0-9a-fA-F]{6,8})", blk)
            sc = re.search(r"strokeColor.*?=#([0-9a-fA-F]{6,8})", blk)
            sw = re.search(r"strokeWidth.*?=(?:float\()?([\d.]+)", blk)
            fill = "none"
            if fc:
                hx = fc.group(1)
                fill = "#" + (hx[2:] if len(hx) == 8 else hx)
            stroke = "none"
            if sc:
                hx = sc.group(1)
                stroke = "#" + (hx[2:] if len(hx) == 8 else hx)
            if fill == "none" and stroke == "none":
                fill = "#ffffff"
            sw_attr = f' stroke-width="{sw.group(1)}"' if sw and stroke != "none" else ""
            paths.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}"{sw_attr}/>')
        if paths:
            return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" '
                    f'viewBox="0 0 {vw} {vh}"><rect width="{vw}" height="{vh}" fill="{bg_color}"/>'
                    + "".join(paths) + "</svg>")
    return None


def _pick_apk_asset(releases_nodes):
    """Pick the best (universal or arm64, smallest reasonable) APK asset from GitHub releases."""
    apks = []
    for rel in releases_nodes:
        for a in rel.get("releaseAssets", {}).get("nodes", []):
            name = (a.get("name") or "").lower()
            if not name.endswith(".apk"):
                continue
            sz = a.get("size", 0)
            if sz <= 0 or sz > 35_000_000:
                continue
            pref = 0
            if "arm64" in name or "universal" in name or "release" in name:
                pref += 10
            if "x86" in name or "armeabi" in name:
                pref -= 5
            if "debug" in name:
                pref -= 3
            apks.append((pref, -sz, a))
    if not apks:
        return None
    apks.sort(key=lambda x: (-x[0], -x[1]))
    return apks[0][2]


def _download_file(url: str, dest: Path, timeout: int = 45) -> bool:
    if dest.exists() and dest.stat().st_size > 1000:
        return True
    try:
        res = subprocess.run(
            ["curl.exe", "-sSL", "--max-time", str(timeout), "-o", str(dest), url],
            capture_output=True, text=True
        )
        return res.returncode == 0 and dest.exists() and dest.stat().st_size > 1000
    except Exception:
        return False


def cmd_inspect_xposed():
    """Download & inspect top uncovered Xposed module APKs (aapt2 badging + icon extraction)."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    rel_data = load_json(WORK / "xposed_missing_releases.json", {})
    apks_dir = WORK / "apks_xposed"
    icons_dir = WORK / "icons_xposed"
    apks_dir.mkdir(exist_ok=True)
    icons_dir.mkdir(exist_ok=True)

    # Sort by stars descending, inspect top 95
    items = sorted(rel_data.values(), key=lambda v: -v.get("stargazerCount", 0))[:95]

    def worker(v):
        repo_pkg = v["name"]
        asset = _pick_apk_asset(v["releases"]["nodes"])
        if not asset:
            return repo_pkg, {"repo_pkg": repo_pkg, "stars": v["stargazerCount"], "desc": v.get("description", ""), "err": "no_apk"}
        apk_path = apks_dir / f"{repo_pkg}.apk"
        ok = _download_file(asset["downloadUrl"], apk_path, timeout=45)
        if not ok:
            return repo_pkg, {"repo_pkg": repo_pkg, "stars": v["stargazerCount"], "desc": v.get("description", ""), "err": "dl_fail", "url": asset["downloadUrl"]}
        info = _parse_badging(apk_path)
        icon_src = ""
        if info["activities"]:
            out_png = icons_dir / f"{info['pkg'] or repo_pkg}.png"
            icon_src = _extract_apk_icon(apk_path, info["icons"], out_png)
        return repo_pkg, {
            "repo_pkg": repo_pkg,
            "apk_pkg": info["pkg"],
            "stars": v["stargazerCount"],
            "desc": v.get("description", ""),
            "label": info["label"],
            "activities": info["activities"],
            "icon_src": icon_src,
            "apk_size": asset["size"],
        }

    results = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(worker, v) for v in items]
        for f in as_completed(futs):
            k, val = f.result()
            results[k] = val

    out_path = WORK / "xposed_inspected.json"
    out_path.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")

    with_launcher = [v for v in results.values() if v.get("activities")]
    with_launcher.sort(key=lambda x: -x["stars"])
    headless = [v for v in results.values() if not v.get("activities") and not v.get("err")]
    errs = [v for v in results.values() if v.get("err")]
    print(f"Inspected {len(results)} Xposed APKs: {len(with_launcher)} HAVE launcher activity, {len(headless)} headless, {len(errs)} errors")
    print("\n--- Xposed modules WITH launcher activity (sorted by stars) ---")
    for i, v in enumerate(with_launcher, 1):
        print(f"{i:2d}. {v['stars']:4d}* | {v['apk_pkg'] or v['repo_pkg']:40s} | {v['label'][:20]:20s} | {v['activities'][0]} | {v['icon_src'][:30]}")


# Curated GitHub repos for uncovered or fork/alias Root, KernelSU, APatch, LSPosed, Proxy, Anime, Media, Emulator, FOSS Android apps
CURATED_REPOS = [
    # Root / KernelSU / APatch / Magisk / LSPosed forks & managers & detectors
    "SukiSU-Ultra/SukiSU-Ultra",
    "KernelSU-Next/KernelSU-Next",
    "tiann/KernelSU",
    "bmax121/APatch",
    "APatch-Next/APatch-Next",
    "Matsuzaka Yuki/FolkPatch",  # will verify via search if wrong
    "JingMatrix/LSPosed",
    "TheHitMan7/ReLSPosed",
    "5ec1cff/KsuWebUIStandalone",
    "DerGoogler/MMRL",
    "MMRLApp/WebUI-X-Portable",
    "KOWX712/Tricky-Addon-Update-Target-List",
    "5ec1cff/TrickyStore",
    "Dr-TSNG/Hide-My-Applist",
    "pwnlogs/Hide-My-Applist",
    "vvb2060/NativeDetector",
    "reveny/Android-Native-Root-Detector",
    "byxiaorun/Ruru",
    "vvb2060/KeyAttestation",
    "RikkaApps/Shizuku",
    "RikkaApps/Sui",
    "iamr0s/Dhizuku",
    "iamr0s/InstallerX",
    "wxxsfxyzm/InstallerX-Revived",
    "MuntashirAkon/AppManager",
    "aistra0528/Hail",
    "samolego/Canta",
    "web1n/StopApp",
    "yangdai-github/ShizukuRunner",
    "BinTianqi/OwnDroid",
    "XayahSuSuSu/Android-DataBackup",
    "Tornaco/Thanox",
    "LibChecker/LibChecker",
    "capntrips/KernelFlasher",
    "topjohnwu/Magisk",
    "HuskyDG/magisk-files",
    "vvb2060/magisk_files",
    # Xposed / LSPosed major repos (sometimes not in Xposed-Modules-Repo or newer)
    "BlackMesa123/KnoxPatch",
    "Xposed-Modules-Repo/com.lt2333.simplicitytools",
    "Xposed-Modules-Repo/com.ocarina.woobox",
    "Xposed-Modules-Repo/com.coderstory.toolkit",
    "Xposed-Modules-Repo/io.github.lsposed.disableflagsecure",
    "Xposed-Modules-Repo/me.hd.wauxv",
    "Xposed-Modules-Repo/com.fkzhang.wechatxposed",
    "Xposed-Modules-Repo/com.sevtinge.hyperceiler",
    "Xposed-Modules-Repo/com.luckyzyx.luckytool",
    "Xposed-Modules-Repo/name.mikanoshi.customiuizer",
    "Xposed-Modules-Repo/dev.lackluster.mihelper",
    "Xposed-Modules-Repo/com.android1500.gpssetter",
    "Xposed-Modules-Repo/com.jozein.xedgepro",
    "Xposed-Modules-Repo/com.davidb.letmedowngrade",
    "Mahmud0808/Iconify",
    "siavash79/PixelXpert",
    "Mahmud0808/ColorBlendr",
    "LSPosed/CorePatch",
    "ReVanced/revanced-manager",
    "inotia00/revanced-manager",
    "ReVanced/GmsCore",
    "gkd-kit/gkd",
    "GuoXiCheng/SKIP",
    # Proxy / VPN / Network FOSS
    "KaringX/karing",
    "KaringX/clashmi",
    "chen08209/FlClash",
    "MetaCubeX/ClashMetaForAndroid",
    "SagerNet/sing-box",
    "MatsuriDayo/NekoBoxForAndroid",
    "dyhkwong/Exclave",
    "xchacha20-poly1305/husi",
    "2dust/v2rayNG",
    "2dust/v2rayN",
    "hiddify/hiddify-app",
    "mihomo-party-org/clash-party",
    "clash-verge-rev/clash-verge-rev",
    "Reqable/reqable-app",
    "emanuele-f/PCAPdroid",
    "celzero/rethink-app",
    "zaneschepke/wgtunnel",
    "amnezia-vpn/amnezia-client",
    "amnezia-vpn/amneziawg-android",
    # Media / Anime / Manga / Bilibili / Music / Reading FOSS
    "Predidit/Kazumi",
    "bggRGjQaUbCoE/PiliPlus",
    "guozhigq/PiliPala",
    "1250422131/bilibilias",
    "xiaye13579/BBLL",
    "aaa1115910/bv",
    "BiliRoamingX/BiliRoamingX",
    "mihonapp/mihon",
    "komikku-app/komikku",
    "null2264/yokai",
    "aniyomiorg/aniyomi",
    "komikku-app/anikku",
    "KotatsuApp/Kotatsu",
    "rebelonion/Dantotsu",
    "RepoDevil/Himitsu",
    "recloudstream/cloudstream",
    "wgh136/venera",
    "gedoor/legado",
    "JunkFood02/Seal",
    "deniscerri/ytdlnis",
    "InfinityLoop1309/PipePipe",
    "polymorphicshade/Tubular",
    "OuterTune/OuterTune",
    "mostafaalagamy/Metrolist",
    "maxrave-dev/SimpMusic",
    "lyswhut/lx-music-mobile",
    "abdallahmehiz/mpvKt",
    "anilbeesetti/nextplayer",
    "Ashinch/ReadYou",
    "OpenListTeam/OpenList",
    # Tools / Sync / Stores / Browsers / Keyboards / Emulators
    "ImranR98/Obtainium",
    "Droid-ify/client",
    "NeoApplications/Neo-Store",
    "localsend/localsend",
    "Catfriend1/syncthing-android",
    "termux/termux-app",
    "termux/termux-x11",
    "fcitx5-android/fcitx5-android",
    "osfans/trime",
    "Helium314/HeliBoard",
    "uazo/cromite",
    "ironfox-oss/IronFox",
    "breezy-weather/breezy-weather",
    "comaps/comaps",
    "brunodev85/winlator",
    "coffincolors/winlator",
    "RPCSX/rpcsx-ui-android",
    "eden-emulator/Releases",
    "azahar-emu/azahar",
    "Vita3K/Vita3K-Android",
    "SSimco/NetherSX2",
    "MovTery/ZalithLauncher",
    "FCL-Team/FoldCraftLauncher",
    "ClassicOldSong/Apollo",
    "ClassicOldSong/moonlight-android",
    "utkarshdalal/GameNative",
    "AnandBibek/UpdateMe",
    "Koodo-Reader/koodo-reader",
    "mudkipme/MoeMemosAndroid",
    "siyuan-note/siyuan",
    "ente-io/ente",
    "immich-app/immich",
    "stratumauth/app",
    "beemdevelopment/Aegis",
    "kunzisoft/KeePassDX",
    "bggRGjQaUbCoE/PiliPlus",
    "Dovecote/BiliYou",
    "fashare2015/BiliYou",
    "yujincheng08/BiliRoaming",
]


def cmd_inspect_curated_github():
    """Query GitHub GraphQL for curated FOSS/Root/Proxy/Anime/Emulator repos & inspect missing APKs."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    st = load_existing_state()

    # Dedupe valid owner/repo strings
    repos = []
    seen = set()
    for r in CURATED_REPOS:
        if " " in r or "/" not in r:
            continue
        k = r.lower()
        if k not in seen:
            seen.add(k)
            repos.append(r)

    meta = {}
    for i in range(0, len(repos), 25):
        chunk = repos[i:i + 25]
        parts = []
        for j, full in enumerate(chunk):
            owner, name = full.split("/", 1)
            parts.append(
                f'r{j}: repository(owner:"{owner}", name:"{name}") {{ '
                'nameWithOwner description stargazerCount '
                'releases(first:2, orderBy:{field:CREATED_AT, direction:DESC}) { '
                'nodes { tagName releaseAssets(first:12) { nodes { name downloadUrl size downloadCount } } } } }'
            )
        q = "query { " + " ".join(parts) + " }"
        res = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"],
                             capture_output=True, text=True, encoding="utf-8")
        if res.returncode != 0 and not res.stdout.strip():
            print(f"chunk {i} failed:", res.stderr[:200])
            continue
        try:
            data = json.loads(res.stdout).get("data") or {}
        except Exception:
            continue
        for v in data.values():
            if v:
                meta[v["nameWithOwner"]] = v

    (WORK / "curated_github_releases.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Resolved {len(meta)}/{len(repos)} curated GitHub repos")

    # Download & aapt2 inspect APKs for repos that have reasonable APK releases (<80MB)
    apks_dir = WORK / "apks_github"
    icons_dir = WORK / "icons_github"
    apks_dir.mkdir(exist_ok=True)
    icons_dir.mkdir(exist_ok=True)

    def pick_any_apk(releases_nodes):
        apks = []
        for rel in releases_nodes:
            for a in rel.get("releaseAssets", {}).get("nodes", []):
                nm = (a.get("name") or "").lower()
                if not nm.endswith(".apk"):
                    continue
                sz = a.get("size", 0)
                if sz <= 0 or sz > 90_000_000:
                    continue
                pref = 0
                if "arm64" in nm or "universal" in nm or "release" in nm:
                    pref += 10
                if "foss" in nm or "fdroid" in nm:
                    pref += 3
                if "x86" in nm or "armeabi" in nm or "tv" in nm:
                    pref -= 5
                if "debug" in nm:
                    pref -= 3
                apks.append((pref, -sz, a))
        if not apks:
            return None
        apks.sort(key=lambda x: (-x[0], -x[1]))
        return apks[0][2]

    def worker(repo_key, v):
        asset = pick_any_apk(v["releases"]["nodes"])
        if not asset:
            return repo_key, {"repo": repo_key, "stars": v["stargazerCount"], "desc": v.get("description", ""), "err": "no_apk"}
        safe = repo_key.replace("/", "__")
        apk_path = apks_dir / f"{safe}.apk"
        ok = _download_file(asset["downloadUrl"], apk_path, timeout=75)
        if not ok:
            return repo_key, {"repo": repo_key, "stars": v["stargazerCount"], "desc": v.get("description", ""), "err": "dl_fail"}
        info = _parse_badging(apk_path)
        pkg = info["pkg"] or ""
        in_cat = pkg in st["bypkg"]
        cat_drw = st["bypkg"][pkg][0][1] if in_cat else ""
        icon_src = ""
        if info["activities"] and pkg:
            out_png = icons_dir / f"{pkg}.png"
            icon_src = _extract_apk_icon(apk_path, info["icons"], out_png)
        return repo_key, {
            "repo": repo_key,
            "stars": v["stargazerCount"],
            "desc": v.get("description", ""),
            "apk_pkg": pkg,
            "label": info["label"],
            "activities": info["activities"],
            "in_catalog": in_cat,
            "cat_drawable": cat_drw,
            "in_custom": pkg in st["custom_pkgs"],
            "icon_src": icon_src,
            "apk_size": asset["size"],
        }

    results = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(worker, k, v) for k, v in meta.items()]
        for f in as_completed(futs):
            k, val = f.result()
            results[k] = val

    (WORK / "curated_github_inspected.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    missing_l = [v for v in results.values() if v.get("activities") and not v.get("in_catalog") and not v.get("in_custom")]
    missing_l.sort(key=lambda x: -x["stars"])
    covered_l = [v for v in results.values() if v.get("activities") and v.get("in_catalog")]
    print(f"Inspected {len(results)} curated repos: {len(missing_l)} MISSING with launcher, {len(covered_l)} already in catalog")
    print("\n--- Curated GitHub FOSS/Root/Proxy/Anime/Emulator MISSING with launcher ---")
    for i, v in enumerate(missing_l, 1):
        print(f"{i:2d}. {v['stars']:6d}* | {v['apk_pkg']:42s} | {v['label'][:20]:20s} | {v['activities'][0]} | {v['icon_src'][:28]}")
    print("\n--- Curated GitHub ALREADY in catalog (check missing activities!) ---")
    cat_comps = set(st["catalog"].get("components", {}).keys())
    new_act_cnt = 0
    for v in covered_l:
        for a in v["activities"]:
            c = f"ComponentInfo{{{v['apk_pkg']}/{a}}}"
            if c not in cat_comps:
                new_act_cnt += 1
                print(f"  NEW ACT: {c} -> {v['cat_drawable']}")
    print(f"Total new activities discovered directly from curated APKs: {new_act_cnt}")


def cmd_rank_foss_stars():
    """Fetch GitHub star counts for uncovered F-Droid/IzzyOnDroid apps that have verified activities in appfilters."""
    st = load_existing_state()
    lookups = load_lookup_appfilters()
    bypkg = st["bypkg"]
    private = st["private"]

    # Collect ALL uncovered F-Droid + IzzyOnDroid apps with GitHub sourceCode (especially in lookups, or updated recently)
    candidates = {}
    for label, fname, base_url in [
        ("fdroid", "fdroid_index_v2.json", "https://f-droid.org/repo"),
        ("izzy", "izzy_index_v2.json", "https://apt.izzysoft.de/fdroid/repo"),
    ]:
        p = WORK / fname
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for pkg, entry in (data.get("packages") or {}).items():
            if pkg in private or pkg in bypkg or pkg in st["custom_pkgs"] or pkg in st["dq_pkgs"]:
                continue
            meta = entry.get("metadata") or {}
            src = (meta.get("sourceCode") or "").strip()
            m = re.match(r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", src)
            if not m:
                continue
            owner, repo = m.group(1), m.group(2).removesuffix(".git")
            name_obj = meta.get("name") or {}
            app_name = name_obj.get("en-US") or name_obj.get("en") or (next(iter(name_obj.values()), "") if isinstance(name_obj, dict) else "")
            icon_obj = meta.get("icon") or {}
            icon_val = icon_obj.get("en-US") or icon_obj.get("en") or (next(iter(icon_obj.values()), None) if isinstance(icon_obj, dict) else None)
            icon_url = (base_url + icon_val["name"]) if isinstance(icon_val, dict) and icon_val.get("name") else ""
            if not icon_url:
                continue
            in_lk = pkg in lookups
            if in_lk or label == "izzy":
                candidates[pkg] = {
                    "pkg": pkg, "repo_src": label, "name": app_name,
                    "gh": f"{owner}/{repo}", "icon_url": icon_url,
                    "acts": [a for a, _ in lookups.get(pkg, [])],
                }

    # Query GitHub stars in batches of 40 via GraphQL
    items = list(candidates.values())
    print(f"Querying GitHub stars for {len(items)} uncovered FOSS apps...")
    stars_map = {}
    for i in range(0, len(items), 40):
        chunk = items[i:i + 40]
        parts = []
        for j, it in enumerate(chunk):
            ow, rp = it["gh"].split("/", 1)
            parts.append(f'r{j}: repository(owner:"{ow}", name:"{rp}") {{ stargazerCount description isArchived }}')
        q = "query { " + " ".join(parts) + " }"
        res = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"],
                             capture_output=True, text=True, encoding="utf-8")
        if not res.stdout.strip():
            continue
        try:
            d = json.loads(res.stdout).get("data") or {}
        except Exception:
            continue
        for j, it in enumerate(chunk):
            v = d.get(f"r{j}")
            if v:
                it["stars"] = v.get("stargazerCount", 0)
                it["desc"] = v.get("description") or ""
                it["archived"] = v.get("isArchived", False)
            else:
                it["stars"] = -1

    ranked = [it for it in items if it.get("stars", 0) >= 200 and not it.get("archived")]
    ranked.sort(key=lambda x: -x["stars"])
    (WORK / "foss_ranked.json").write_text(json.dumps(ranked, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Found {len(ranked)} uncovered F-Droid/Izzy apps with >=200 GitHub stars!")
    for i, it in enumerate(ranked[:65], 1):
        lk = f"{len(it['acts'])}a" if it["acts"] else "  "
        print(f"{i:2d}. {it['stars']:6d}* | {lk} | {it['pkg']:42s} | {it['name'][:22]:22s} | {it['gh']}")


def cmd_reparse_local():
    """Re-inspect all already-downloaded APKs using upgraded manifest+adaptive-icon parser, plus retry top failed downloads."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    st = load_existing_state()
    rel_data = load_json(WORK / "xposed_missing_releases.json", {})
    apks_dir = WORK / "apks_xposed"
    icons_dir = WORK / "icons_xposed"
    icons_dir.mkdir(exist_ok=True)

    # Retry top 45 missing APKs that failed download (gentle concurrency=4, timeout=75)
    top_items = sorted(rel_data.values(), key=lambda v: -v.get("stargazerCount", 0))[:85]
    to_dl = []
    for v in top_items:
        apk_path = apks_dir / f"{v['name']}.apk"
        if not apk_path.exists() or apk_path.stat().st_size < 10000:
            asset = _pick_apk_asset(v["releases"]["nodes"])
            if asset:
                to_dl.append((v["name"], asset["downloadUrl"], apk_path))
    if to_dl:
        print(f"Retrying {len(to_dl)} failed/missing top Xposed APKs (concurrency=4)...")
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(_download_file, url, p, 75) for _, url, p in to_dl]
            for f in as_completed(futs):
                f.result()

    # Now parse ALL local APKs in apks_xposed
    stars_by = {v["name"]: v.get("stargazerCount", 0) for v in rel_data.values()}
    desc_by = {v["name"]: v.get("description", "") for v in rel_data.values()}

    results = {}
    for apk_path in sorted(apks_dir.glob("*.apk")):
        if apk_path.stat().st_size < 10000:
            continue
        repo_pkg = apk_path.stem
        info = _parse_badging(apk_path)
        pkg = info["pkg"] or repo_pkg
        icon_src = ""
        if info["activities"]:
            out_png = icons_dir / f"{pkg}.png"
            icon_src = _extract_apk_icon(apk_path, info["icons"], out_png)
        results[repo_pkg] = {
            "repo_pkg": repo_pkg,
            "apk_pkg": pkg,
            "stars": stars_by.get(repo_pkg, 0),
            "desc": desc_by.get(repo_pkg, ""),
            "label": info["label"],
            "activities": info["activities"],
            "icon_src": icon_src,
        }

    (WORK / "xposed_inspected.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    with_l = [v for v in results.values() if v["activities"] and v["apk_pkg"] not in st["bypkg"] and v["apk_pkg"] not in st["custom_pkgs"]]
    with_l.sort(key=lambda x: -x["stars"])
    print(f"Reparsed {len(results)} local Xposed APKs -> {len(with_l)} UNCOVERED with LAUNCHER activity/alias!")
    for i, v in enumerate(with_l, 1):
        print(f"{i:2d}. {v['stars']:4d}* | {v['apk_pkg']:40s} | {v['label'][:18]:18s} | {v['activities'][0]} | {v['icon_src'][:35]}")


def cmd_audit_aliases():
    """Find verified alias/fork/debug/foss/activity candidates for apps ALREADY in build/catalog.json."""
    st = load_existing_state()
    bypkg = st["bypkg"]
    cat_comps = set(st["catalog"].get("components", {}).keys())
    lookups = load_lookup_appfilters()
    private = st["private"]

    # 1. Check ALL lookup appfilters for packages matching a catalog package via clean flavor suffixes
    #    (e.g. .debug, .foss, .fdroid, .beta, .nightly, .canary, .alpha, .next, .libre, .dev, .pre, .prerelease, .staging, .arm64, .aarch64)
    flavor_sufs = [
        ".debug", ".foss", ".fdroid", ".libre", ".beta", ".nightly", ".canary", ".alpha",
        ".dev", ".pre", ".prerelease", ".staging", ".preview", ".next", ".play", ".github",
        ".release", ".tv", ".lite", ".pro", ".plus", ".arm64", ".aarch64", ".universal",
    ]
    # Also check ALL packages in lookups whose base is in catalog (and belongs to FOSS/root/LSP/proxy/emulator/dev ecosystem)
    # Wait: first check ALL same-package missing activities across F-Droid + Izzy + Xposed + curated APKs!
    foss_pkgs = set()
    foss_names = {}
    for fname in ["fdroid_index_v2.json", "izzy_index_v2.json"]:
        p = WORK / fname
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for pkg, entry in (data.get("packages") or {}).items():
            foss_pkgs.add(pkg)
            nm = (entry.get("metadata") or {}).get("name") or {}
            foss_names[pkg] = nm.get("en-US") or nm.get("en") or (next(iter(nm.values()), "") if isinstance(nm, dict) else "")
    xposed_pkgs = {r["name"] for r in load_json(WORK / "xposed_repos.json", []) if "." in r["name"]}

    # Check ALL suffix-matched packages in lookups AND foss_pkgs whose base is in catalog
    cand_pkgs = (foss_pkgs | xposed_pkgs | set(lookups.keys())) - set(bypkg.keys()) - private - st["custom_pkgs"] - st["dq_pkgs"]
    suf_hits = []
    for pkg in sorted(cand_pkgs):
        for suf in flavor_sufs:
            if pkg.endswith(suf):
                base = pkg[:-len(suf)]
                if base in bypkg and base not in private:
                    drws = [d for _, d, _ in bypkg[base]]
                    primary = max(sorted(set(drws)), key=drws.count)
                    acts = [a for a, _ in lookups.get(pkg, [])]
                    # Also check if pkg is in foss_pkgs / xposed / root keywords
                    is_domain = (pkg in foss_pkgs or base in foss_pkgs or pkg in xposed_pkgs or base in xposed_pkgs
                                 or any(k in pkg.lower() for k in [
                                     "ksu", "kernel", "magisk", "apatch", "lsposed", "xposed", "shizuku", "revanced", "rvx",
                                     "mihon", "tachiyomi", "aniyomi", "kotatsu", "cloudstream", "clash", "v2ray", "sing", "nekobox",
                                     "hiddify", "sagernet", "termux", "dolphin", "ppsspp", "retroarch", "winlator", "eden", "citron",
                                     "vita3k", "yuzu", "sudachi", "azahar", "melonds", "duckstation", "flycast", "cemu", "pojav",
                                     "zalith", "obtainium", "droidify", "fdroid", "localsend", "syncthing", "seal", "ytdl", "newpipe",
                                     "pipepipe", "tubular", "legado", "thanos", "iconify", "pixelxpert", "hyperceiler", "qauxv",
                                     "appmanager", "hail", "canta", "installerx", "mmrl", "adaway", "rethink", "pcap", "bitwarden",
                                     "keepass", "aegis", "ente", "immich", "obsidian", "logseq", "joplin", "siyuan", "cromite",
                                     "ironfox", "fennec", "fcitx", "trime", "heliboard", "florisboard", "breezy", "organicmaps",
                                     "osmand", "mpv", "nextplayer", "outertune", "innertune", "metrolist", "simpmusic", "rimusic",
                                     "spotube", "lxmusic", "ehviewer", "pili", "bili", "dantotsu", "komikku", "yokai", "anikku",
                                     "gkd", "libchecker", "sdmse", "databackup", "owndroid", "blocker", "brevent", "shelter",
                                     "island", "hidemyapplist", "detector", "attestation", "momo", "ruru", "karing", "exclave",
                                 ]))
                    if is_domain and acts:
                        suf_hits.append((pkg, base, suf, primary, acts, foss_names.get(pkg, "")))
                    break

    print(f"Domain flavor/suffix alias hits with verified activities: {len(suf_hits)}")
    for pkg, base, suf, drw, acts, nm in suf_hits[:80]:
        print(f"  {pkg:45s} ({suf}) -> {drw:28s} | {len(acts)} acts | {nm}")

    # Also check ALL packages in lookups matching key root/LSP/proxy/emulator/anime keywords that are NOT in catalog
    kws = [
        "kernelsu", "ksunext", "sukisu", "apatch", "magisk", "lsposed", "lspatch", "xposed", "ksuwebui", "mmrl",
        "shizuku", "dhizuku", "thanos", "hyperceiler", "woobox", "luckytool", "customiuizer", "iconify", "pixelxpert",
        "knoxpatch", "corepatch", "hidemyapplist", "applistdetector", "revanced", "rvx", "mihon", "tachiyomi", "aniyomi",
        "anikku", "komikku", "yokai", "kotatsu", "dantotsu", "himitsu", "cloudstream", "kazumi", "pilipala", "piliplus",
        "bilimiao", "bilibilias", "biliroaming", "clash", "mihomo", "singbox", "sagernet", "nekobox", "v2ray", "karing",
        "hiddify", "exclave", "husi", "surfboard", "termux", "winlator", "dolphinemu", "ppsspp", "retroarch", "eden_emulator",
        "citron_emu", "sudachi", "vita3k", "azahar", "rpcsx", "obtainium", "droidify", "localsend", "syncthing", "ytdl",
        "junkfood.seal", "legado", "qauxv", "wauxv", "wechatxposed", "hookvip", "jshook", "algorithmaide", "gpssetter",
    ]
    kw_missing = []
    for pkg, acts in lookups.items():
        if pkg in bypkg or pkg in private or pkg in st["custom_pkgs"] or pkg in st["dq_pkgs"]:
            continue
        pl = pkg.lower()
        if any(k in pl for k in kws):
            kw_missing.append((pkg, [a for a, _ in acts], acts[0][1] if acts else ""))
    kw_missing.sort()
    print(f"\nKeyword-matched uncovered packages in lookup appfilters: {len(kw_missing)}")
    for pkg, acts, nm in kw_missing[:120]:
        print(f"  {pkg:48s} | {nm[:24]:24s} | {acts[0]}")


def cmd_reparse_github():
    """Parse all local apks_github/ with upgraded manifest+icon extractor, and fetch only key uncovered GitHub APKs."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    st = load_existing_state()
    cat_comps = set(st["catalog"].get("components", {}).keys())
    apks_dir = WORK / "apks_github"
    icons_dir = WORK / "icons_github"
    icons_dir.mkdir(exist_ok=True)

    meta = load_json(WORK / "curated_github_releases.json", {})
    # Key uncovered repos to ensure we have downloaded (skip ones already in catalog)
    priority_uncovered = [
        "SukiSU-Ultra/SukiSU-Ultra", "APatch-Next/APatch-Next", "JingMatrix/LSPosed",
        "TheHitMan7/ReLSPosed", "vvb2060/NativeDetector", "BlackMesa123/KnoxPatch",
        "KaringX/karing", "KaringX/clashmi", "dyhkwong/Exclave", "xchacha20-poly1305/husi",
        "2dust/v2rayN", "Predidit/Kazumi", "1250422131/bilibilias", "xiaye13579/BBLL",
        "aaa1115910/bv", "BiliRoamingX/BiliRoamingX", "RepoDevil/Himitsu",
        "komikku-app/anikku", "null2264/yokai", "web1n/StopApp", "yangdai-github/ShizukuRunner",
        "pwnlogs/Hide-My-Applist", "GuoXiCheng/SKIP", "RPCSX/rpcsx-ui-android",
        "utkarshdalal/GameNative", "AnandBibek/UpdateMe", "Koodo-Reader/koodo-reader",
        "LSPosed/CorePatch", "Xposed-Modules-Repo/com.ocarina.woobox",
        "Xposed-Modules-Repo/me.hd.wauxv", "Xposed-Modules-Repo/com.fkzhang.wechatxposed",
        "Xposed-Modules-Repo/name.mikanoshi.customiuizer", "Xposed-Modules-Repo/com.jozein.xedgepro",
        "Xposed-Modules-Repo/com.davidb.letmedowngrade", "Xposed-Modules-Repo/io.github.lsposed.disableflagsecure",
        "fashare2015/BiliYou", "Dovecote/BiliYou", "yujincheng08/BiliRoaming",
        "ClassicOldSong/moonlight-android", "coffincolors/winlator",
    ]
    to_dl = []
    for k in priority_uncovered:
        # Match case-insensitively in meta
        mk = next((m for m in meta if m.lower() == k.lower()), None)
        if not mk:
            continue
        safe = mk.replace("/", "__")
        apk_path = apks_dir / f"{safe}.apk"
        if apk_path.exists() and apk_path.stat().st_size > 20000:
            continue
        asset = _pick_apk_asset(meta[mk]["releases"]["nodes"])
        if asset:
            to_dl.append((mk, asset["downloadUrl"], apk_path))
    if to_dl:
        print(f"Downloading {len(to_dl)} priority uncovered GitHub APKs...")
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(_download_file, u, p, 60) for _, u, p in to_dl]
            for f in as_completed(futs):
                f.result()

    # Parse every valid APK in apks_github/
    results = {}
    new_acts = []
    for apk_path in sorted(apks_dir.glob("*.apk")):
        if apk_path.stat().st_size < 20000:
            continue
        repo_key = apk_path.stem.replace("__", "/")
        info = _parse_badging(apk_path)
        pkg = info["pkg"] or ""
        if not pkg:
            continue
        in_cat = pkg in st["bypkg"]
        cat_drw = st["bypkg"][pkg][0][1] if in_cat else ""
        icon_src = ""
        if info["activities"] and not in_cat:
            out_png = icons_dir / f"{pkg}.png"
            icon_src = _extract_apk_icon(apk_path, info["icons"], out_png)
        if in_cat:
            for a in info["activities"]:
                c = f"ComponentInfo{{{pkg}/{a}}}"
                if c not in cat_comps:
                    new_acts.append((c, cat_drw, repo_key))
        stars = meta.get(repo_key, {}).get("stargazerCount", 0)
        results[repo_key] = {
            "repo": repo_key, "stars": stars, "apk_pkg": pkg, "label": info["label"],
            "activities": info["activities"], "in_catalog": in_cat, "cat_drawable": cat_drw,
            "in_custom": pkg in st["custom_pkgs"], "icon_src": icon_src,
        }

    (WORK / "curated_github_inspected.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    missing_l = [v for v in results.values() if v["activities"] and not v["in_catalog"] and not v["in_custom"]]
    missing_l.sort(key=lambda x: -x["stars"])
    print(f"Parsed {len(results)} curated GitHub APKs: {len(missing_l)} UNCOVERED with launcher, {len(new_acts)} new acts for catalog apps")
    for i, v in enumerate(missing_l, 1):
        print(f"{i:2d}. {v['stars']:6d}* | {v['apk_pkg']:42s} | {v['label'][:20]:20s} | {v['activities'][0]} | {v['icon_src'][:32]}")
    if new_acts:
        print("\nNew activities for catalog apps:")
        for c, d, rk in new_acts:
            print(f"  {c} -> {d} ({rk})")


# Master list of high-priority uncovered Root / KernelSU / APatch / LSPosed / Xposed / Proxy / Anime / Emulator / FOSS repos
SOURCE_TARGET_REPOS = [
    # Root / KernelSU / APatch / LSPosed ecosystem
    ("SukiSU-Ultra/SukiSU-Ultra", "com.sukisu.ultra", "SukiSU Ultra"),
    ("SukiSU-Ultra/SukiSU-Ultra", "com.shirkneko.sukisu", "SukiSU Ultra"),
    ("APatch-Next/APatch-Next", "me.garfieldhan.apatch.next", "APatch Next"),
    ("MatsuzakaYuki/FolkPatch", "com.folk.apatch", "FolkPatch"),
    ("JingMatrix/LSPosed", "org.lsposed.manager", "LSPosed (JingMatrix)"),
    ("TheHitMan7/ReLSPosed", "io.github.thehitman7.lsposed", "ReLSPosed"),
    ("vvb2060/NativeDetector", "io.github.vvb2060.nativedetector", "Native Detector"),
    ("pwnlogs/Hide-My-Applist", "icu.nullptr.hidemyapplist", "HMA OSS"),
    ("web1n/StopApp", "com.web1n.stopapp", "StopApp"),
    ("yangdai-github/ShizukuRunner", "com.yangdai.shizukurunner", "ShizukuRunner"),
    ("LSPosed/CorePatch", "org.lsposed.corepatch", "CorePatch"),
    ("salvogiangri/KnoxPatch", "io.mesalabs.knoxpatch", "KnoxPatch"),
    ("JingMatrix/ChromeXt", "org.matrix.chromext", "ChromeXt"),
    ("Rve27/RvKernel-Manager", "com.rve.rvkernelmanager", "RvKernel Manager"),
    ("soul-99/SU_IMD", "com.soul_99.suIMD", "IMD"),
    ("GuoXiCheng/SKIP", "com.android.skip", "SKIP"),
    ("AnandBibek/UpdateMe", "com.anandbibek.updateme", "UpdateMe"),
    # Top Xposed modules with launcher icons (source repos where public)
    ("Xposed-Modules-Repo/me.hd.wauxv", "me.hd.wauxv", "WAuxiliary"),
    ("Xposed-Modules-Repo/com.close.hook.ads", "com.close.hook.ads", "AdClose"),
    ("Xposed-Modules-Repo/com.junge.algorithmaide", "com.junge.algorithmaide", "AlgorithmAide"),
    ("Xposed-Modules-Repo/com.flass.layoutinspect", "com.flass.layoutinspect", "LayoutInspect"),
    ("Xposed-Modules-Repo/com.ocarina.woobox", "com.ocarina.woobox", "WooBox ColorOS"),
    ("SimplicityTools/WooBoxForMIUI", "com.lt2333.simplicitytools", "WooBox MIUI"),
    ("LittleTurtle2333/WooBoxForMIUI", "com.lt2333.simplicitytools", "WooBox MIUI"),
    ("HowieHChen/HyperCeiler", "com.sevtinge.hyperceiler", "HyperCeiler"),
    ("Mikanoshi/CustoMIUIzer", "name.mikanoshi.customiuizer", "CustoMIUIzer"),
    ("Lackluster-Dev/HyperHelper", "dev.lackluster.mihelper", "Hyper Helper"),
    ("Android1500/GpsSetter", "com.android1500.gpssetter", "GPS Setter"),
    ("VarunS2002/Xposed-Disable-FLAG_SECURE", "com.varuns2002.disable_flag_secure", "Disable-FLAG_SECURE"),
    ("chsbuffer/ReVancedXposed", "io.github.chsbuffer.revancedxposed", "NexAlloy"),
    ("myflv/NoActive", "cn.myflv.noactive", "NoActive"),
    ("Fansirsqi/Sesame-TK", "fansirsqi.xposed.sesame", "Sesame-TK"),
    ("Xposed-Modules-Repo/ru.mike.updatelocker", "ru.mike.updatelocker", "Update Locker"),
    ("Xposed-Modules-Repo/me.yun.lspilot", "me.yun.lspilot", "LSPilot"),
    ("YifePlayte/MaxFreeForm", "com.yifeplayte.maxfreeform", "MaxFreeForm"),
    ("Xposed-Modules-Repo/com.shatyuka.zhiliao", "com.shatyuka.zhiliao", "Zhiliao 知了"),
    ("ReChronoRain/HyperCeiler", "com.sevtinge.hyperceiler", "HyperCeiler"),
    # Proxy / VPN / Network FOSS
    ("KaringX/karing", "com.nebula.karing", "Karing"),
    ("KaringX/clashmi", "com.karing.clashmi", "Clash Mi"),
    ("ExclaveNetwork/Exclave", "com.github.dyhkwong.sagernet", "Exclave"),
    ("xchacha20-poly1305/husi", "fr.husi", "Husi"),
    ("2dust/v2rayN", "com.v2ray.v2rayn", "v2rayN"),
    ("Leadaxe/LxBox", "com.leadaxe.lxbox", "LxBox"),
    ("heiher/sockstun", "hev.sockstun", "SocksTun"),
    ("strongswan/strongswan", "org.strongswan.android", "strongSwan"),
    ("kittoku/Open-SSTP-Client", "kittoku.osc", "Open SSTP Client"),
    # Anime / Manga / Bilibili / Music / Reading FOSS
    ("Predidit/Kazumi", "com.predidit.kazumi", "Kazumi"),
    ("10miaomiao/bilimiao2", "com.a10miaomiao.bilimiao", "bilimiao"),
    ("1250422131/bilibilias", "com.imcys.bilibilias", "BILIBILIAS"),
    ("xiaye13579/BBLL", "com.tw.bbll", "BBLL"),
    ("aaa1115910/bv", "dev.aaa1115910.bv", "BV"),
    ("BiliRoamingX/BiliRoamingX", "app.revanced.bilibili", "BiliRoamingX"),
    ("listen1/listen1_mobile", "com.listen1.app", "Listen1"),
    ("komikku-app/anikku", "app.anikku", "Anikku"),
    ("null2264/yokai", "xyz.null2264.yokai", "Yokai"),
    ("RepoDevil/Himitsu", "ani.himitsu", "Himitsu"),
    ("Maloy-Android/Muzza", "com.maloy.muzza", "Muzza"),
    ("mu-fazil-vk/FluxTube", "com.fazilvk.fluxtube", "FluxTube"),
    ("mumu-lhl/Ciyue", "org.eu.mumulhl.ciyue", "Ciyue"),
    ("nanihadesuka/NovelDokusha", "my.noveldokusha", "NovelDokusha"),
    ("Mishiranu/Dashchan", "com.mishiranu.dashchan", "Dashchan"),
    ("LeetaoGoooo/RSSAid", "com.gmail.cn.leetao94.rssaid", "RSSAid"),
    ("wangzhishou/OneBox", "com.shifenmiao.app", "OneBox"),
    ("Mobile-Artificial-Intelligence/maid", "com.danemadsen.maid", "Maid"),
    ("ZhuJHua/moodiary", "cn.yooss.moodiary", "Moodiary"),
    # File / Tools / Emulators / FOSS
    ("spieglt/FlyingCarpet", "dev.spiegl.flyingcarpet", "Flying Carpet"),
    ("RPCSX/rpcsx-ui-android", "net.rpcsx", "RPCSX"),
    ("utkarshdalal/GameNative", "app.gamenative", "GameNative"),
    ("LUC4N3X/Levyra-deepsound", "com.luc4n3x.levyra", "Levyra"),
    ("helio-fm/helio-sequencer", "fm.helio", "Helio"),
    ("teamclouday/AndroidMic", "io.github.teamclouday.AndroidMic", "AndroidMic"),
    ("feelfreelinux/octo4a", "com.octo4a", "Octo4a"),
    ("eszdman/PhotonCamera", "com.particlesdevs.photoncamera.app", "PhotonCamera"),
    ("ximeiorg/Xime", "com.kingzcheung.xime", "Xime IME"),
    ("drawpile/Drawpile", "net.drawpile", "Drawpile"),
    ("artcraft-android/pdfcraft-android", "io.github.artcraftandroid.pdfcraft", "PdfCraft"),
    ("Picocrypt-NG/Picocrypt-NG", "io.github.picocrypt_ng.picocrypt_ng", "Picocrypt-NG"),
    ("6c65726f79/Transmissionic", "com.sleroy.transmissionic", "Transmissionic"),
    ("GPLaider/Ventoid", "com.ventoid.app", "Ventoid"),
    ("owenlejeune/ArrMatey", "com.dnfapps.arrmatey", "ArrMatey"),
    ("NaitLee/Cat-Printer", "io.github.naitlee.catprinter", "Cat Printer"),
    ("tanujnotes/Supernova", "com.supernova.launcher", "Supernova Launcher"),
    ("forkgram/forkgram-classic", "org.forkgram.classic", "Forkgram"),
    ("Monica-Pass/Monica-Fdroid", "takagi.ru.monica.fdroid", "Monica"),
]


def _fetch_raw_gh(repo, branch, path):
    """Fetch a single file via gh api contents (fast, uses gh auth)."""
    try:
        res = subprocess.run(
            ["gh", "api", f"repos/{repo}/contents/{path}?ref={branch}", "-H", "Accept: application/vnd.github.raw"],
            capture_output=True, timeout=15, check=False
        )
        if res.returncode == 0 and res.stdout:
            return res.stdout
    except Exception:
        pass
    return None


def _inspect_gh_repo_source(repo: str):
    """Inspect a GitHub repo's tree to find real applicationId, LAUNCHER activity, and icon image URL."""
    try:
        rinfo = gh_api(f"repos/{repo}")
    except Exception as e:
        return {"repo": repo, "err": str(e)[:80]}
    branch = rinfo.get("default_branch") or "main"
    stars = rinfo.get("stargazers_count", 0)
    desc = rinfo.get("description") or ""
    try:
        tree_resp = gh_api(f"repos/{repo}/git/trees/{branch}?recursive=1")
    except Exception as e:
        return {"repo": repo, "stars": stars, "desc": desc, "err": f"tree:{str(e)[:60]}"}
    paths = [t["path"] for t in tree_resp.get("tree", []) if t.get("type") == "blob"]

    # 1. Find AndroidManifest.xml (prefer app/src/main or android/app/src/main)
    manifests = [p for p in paths if p.endswith("AndroidManifest.xml") and "test" not in p.lower() and "debug" not in p.lower()]
    manifests.sort(key=lambda p: (0 if "app/src/main/" in p else 1, len(p)))
    pkg_found = ""
    acts = []
    for mp in manifests[:4]:
        raw = _fetch_raw_gh(repo, branch, mp)
        if not raw:
            continue
        txt = raw.decode("utf-8", errors="replace")
        pm = re.search(r'package\s*=\s*"([^"]+)"', txt)
        if pm and not pkg_found and not pm.group(1).startswith("$"):
            pkg_found = pm.group(1)
        if "android.intent.category.LAUNCHER" in txt:
            for m in re.finditer(r"<activity(?:-alias)?\b([^>]*?)>([\s\S]*?)</activity(?:-alias)?>", txt):
                attrs, body = m.group(1), m.group(2)
                if "android.intent.category.LAUNCHER" in body:
                    an = re.search(r'android:name\s*=\s*"([^"]+)"', attrs)
                    if an:
                        act = an.group(1)
                        if act not in acts:
                            acts.append(act)

    # 2. Check build.gradle(.kts) for applicationId or namespace
    gradles = [p for p in paths if (p.endswith("app/build.gradle") or p.endswith("app/build.gradle.kts") or p.endswith("manager/build.gradle.kts") or p.endswith("build.gradle.kts"))]
    gradles.sort(key=lambda p: (0 if "app/build.gradle" in p else 1, len(p)))
    app_ids = []
    for gp in gradles[:3]:
        raw = _fetch_raw_gh(repo, branch, gp)
        if not raw:
            continue
        txt = raw.decode("utf-8", errors="replace")
        for m in re.finditer(r'applicationId\s*(?:=|\s)\s*["\']([a-zA-Z0-9_.]+)["\']', txt):
            if m.group(1) not in app_ids:
                app_ids.append(m.group(1))
        if not pkg_found:
            nm = re.search(r'namespace\s*(?:=|\s)\s*["\']([a-zA-Z0-9_.]+)["\']', txt)
            if nm:
                pkg_found = nm.group(1)

    final_pkg = app_ids[0] if app_ids else pkg_found
    # Expand relative activity names
    norm_acts = []
    for a in acts:
        if a.startswith(".") and (pkg_found or final_pkg):
            norm_acts.append((pkg_found or final_pkg) + a)
        elif "." not in a and (pkg_found or final_pkg):
            norm_acts.append((pkg_found or final_pkg) + "." + a)
        else:
            norm_acts.append(a)

    # 3. Find best icon PNG/WebP/SVG in repo!
    icon_cands = []
    for p in paths:
        pl = p.lower()
        if not pl.endswith((".png", ".webp", ".svg")):
            continue
        bn = Path(pl).name
        sc = 0
        if "fastlane/" in pl and bn in ("icon.png", "icon.webp"):
            sc += 200
        elif "ic_launcher" in bn or "app_icon" in bn or bn in ("icon.png", "logo.png", "appicon.png", "icon.svg", "logo.svg"):
            sc += 120
        else:
            continue
        if any(x in pl for x in ["background", "monochrome", "splash", "banner", "tv_", "notification", "test/", "adaptive", "round", "debug"]):
            if "foreground" not in bn:
                sc -= 60
        if "xxxhdpi" in pl:
            sc += 50
        elif "xxhdpi" in pl:
            sc += 40
        elif "xhdpi" in pl:
            sc += 30
        elif "assets/" in pl or "images/" in pl or "docs/" in pl:
            sc += 35
        if bn.endswith(".png"):
            sc += 10
        icon_cands.append((sc, p))
    icon_cands.sort(key=lambda x: (-x[0], len(x[1])))
    best_icons = [f"https://raw.githubusercontent.com/{repo}/{branch}/{p}" for _, p in icon_cands[:3]]

    return {
        "repo": repo, "branch": branch, "stars": stars, "desc": desc,
        "pkg": final_pkg, "all_app_ids": app_ids, "manifest_pkg": pkg_found,
        "activities": norm_acts, "icon_urls": best_icons,
    }


def cmd_mine_source_repos():
    """Fast source-tree inspection of SOURCE_TARGET_REPOS via gh api (zero huge APK downloads!)."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    st = load_existing_state()
    lookups = load_lookup_appfilters()

    uniq_repos = []
    seen = set()
    for repo, hint_pkg, label in SOURCE_TARGET_REPOS:
        if repo.lower() not in seen:
            seen.add(repo.lower())
            uniq_repos.append((repo, hint_pkg, label))

    out = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(_inspect_gh_repo_source, r): (r, hp, lb) for r, hp, lb in uniq_repos}
        for f in as_completed(futs):
            r, hp, lb = futs[f]
            res = f.result()
            res["hint_pkg"] = hp
            res["hint_label"] = lb
            pkg = res.get("pkg") or hp
            if pkg in lookups and not res.get("activities"):
                res["activities"] = [a for a, _ in lookups[pkg]]
            res["in_catalog"] = pkg in st["bypkg"]
            res["in_custom"] = pkg in st["custom_pkgs"]
            out[r] = res

    (WORK / "source_repos_inspected.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = [v for v in out.values() if not v.get("err")]
    ok.sort(key=lambda x: -x.get("stars", 0))
    print(f"Inspected {len(uniq_repos)} repos: {len(ok)} resolved cleanly")
    for v in ok:
        pkg = v.get("pkg") or v["hint_pkg"]
        tag = "CAT" if v["in_catalog"] else ("CUS" if v["in_custom"] else "NEW")
        act = v["activities"][0] if v.get("activities") else "?"
        ic = "ICON" if v.get("icon_urls") else "noic"
        print(f"  [{tag}] {v['stars']:6d}* | {pkg:40s} | {v['hint_label'][:18]:18s} | {ic} | {act}")


def cmd_fast_curated():
    """Fast gh-api inspection of priority uncovered non-F-Droid GitHub repos."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    st = load_existing_state()
    lookups = load_lookup_appfilters()

    targets = [
        ("SukiSU-Ultra/SukiSU-Ultra", "com.sukisu.ultra", "SukiSU Ultra"),
        ("MatsuzakaYuki/FolkPatch", "com.folk.apatch", "FolkPatch"),
        ("vvb2060/NativeDetector", "io.github.vvb2060.nativedetector", "Native Detector"),
        ("pwnlogs/Hide-My-Applist", "icu.nullptr.hidemyapplist", "HMA OSS"),
        ("web1n/StopApp", "com.web1n.stopapp", "StopApp"),
        ("yangdai-github/ShizukuRunner", "com.yangdai.shizukurunner", "ShizukuRunner"),
        ("LSPosed/CorePatch", "org.lsposed.corepatch", "CorePatch"),
        ("GuoXiCheng/SKIP", "com.android.skip", "SKIP"),
        ("AnandBibek/UpdateMe", "com.anandbibek.updateme", "UpdateMe"),
        ("KaringX/karing", "com.nebula.karing", "Karing"),
        ("KaringX/clashmi", "com.karing.clashmi", "Clash Mi"),
        ("xchacha20-poly1305/husi", "fr.husi", "Husi"),
        ("2dust/v2rayN", "com.v2ray.v2rayn", "v2rayN"),
        ("Predidit/Kazumi", "com.example.kazumi", "Kazumi"),
        ("1250422131/bilibilias", "com.imcys.bilibilias", "BILIBILIAS"),
        ("xiaye13579/BBLL", "com.tw.bbll", "BBLL"),
        ("aaa1115910/bv", "dev.aaa1115910.bv", "BV"),
        ("BiliRoamingX/BiliRoamingX", "app.revanced.bilibili", "BiliRoamingX"),
        ("komikku-app/anikku", "app.anikku", "Anikku"),
        ("null2264/yokai", "xyz.null2264.yokai", "Yokai"),
        ("RepoDevil/Himitsu", "ani.himitsu", "Himitsu"),
        ("RPCSX/rpcsx-ui-android", "net.rpcsx", "RPCSX"),
        ("utkarshdalal/GameNative", "app.gamenative", "GameNative"),
        ("YifePlayte/MaxFreeForm", "com.yifeplayte.maxfreeform", "MaxFreeForm"),
        ("Fansirsqi/Sesame-TK", "fansirsqi.xposed.sesame", "Sesame-TK"),
        ("chsbuffer/ReVancedXposed", "io.github.chsbuffer.revancedxposed", "NexAlloy"),
        ("myflv/NoActive", "cn.myflv.noactive", "NoActive"),
        ("LittleTurtle2333/WooBoxForMIUI", "com.lt2333.simplicitytools", "WooBox MIUI"),
        ("SimplicityTools/WooBoxForMIUI", "com.lt2333.simplicitytools", "WooBox MIUI"),
        ("OcarinaX/WooBoxForColorOS", "com.ocarina.woobox", "WooBox ColorOS"),
        ("Mikanoshi/CustoMIUIzer", "name.mikanoshi.customiuizer", "CustoMIUIzer"),
        ("Lackluster-Dev/HyperHelper", "dev.lackluster.mihelper", "Hyper Helper"),
        ("Android1500/GpsSetter", "com.android1500.gpssetter", "GPS Setter"),
        ("salvogiangri/KnoxPatch", "io.mesalabs.knoxpatch", "KnoxPatch"),
        ("JingMatrix/ChromeXt", "org.matrix.chromext", "ChromeXt"),
        ("Rve27/RvKernel-Manager", "com.rve.rvkernelmanager", "RvKernel Manager"),
        ("Koodo-Reader/koodo-reader", "com.koodoreader.app", "Koodo Reader"),
        ("ClassicOldSong/Apollo", "com.limelight.apollo", "Apollo"),
        ("mihomo-party-org/clash-party", "com.mihomo.party", "Clash Party"),
        ("ExclaveNetwork/Exclave", "com.github.dyhkwong.sagernet", "Exclave"),
    ]

    out = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(_inspect_gh_repo_source, r): (r, hp, lb) for r, hp, lb in targets}
        for f in as_completed(futs):
            r, hp, lb = futs[f]
            res = f.result()
            res["hint_pkg"] = hp
            res["hint_label"] = lb
            pkg = res.get("pkg") or hp
            if pkg in lookups and not res.get("activities"):
                res["activities"] = [a for a, _ in lookups[pkg]]
            res["in_catalog"] = pkg in st["bypkg"]
            res["in_custom"] = pkg in st["custom_pkgs"]
            out[r] = res

    (WORK / "fast_curated.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = [v for v in out.values() if not v.get("err")]
    ok.sort(key=lambda x: -x.get("stars", 0))
    print(f"Resolved {len(ok)}/{len(targets)} repos:")
    for v in ok:
        pkg = v.get("pkg") or v["hint_pkg"]
        tag = "CAT" if v["in_catalog"] else ("CUS" if v["in_custom"] else "NEW")
        act = v["activities"][0] if v.get("activities") else "?"
        ic = Path(v["icon_urls"][0]).name if v.get("icon_urls") else "noic"
        print(f"  [{tag}] {v['stars']:6d}* | {pkg:40s} | {v['hint_label'][:18]:18s} | {ic[:22]:22s} | {act}")


def cmd_emit_aliases():
    """Emit verified build/extra_sources/root_lsp.json with extra_mappings for catalog apps."""
    st = load_existing_state()
    bypkg = st["bypkg"]
    icons = set(st["catalog"].get("icons", {}).keys())
    cat_comps = set(st["catalog"].get("components", {}).keys())
    private = st["private"]
    lookups = load_lookup_appfilters()

    extra = {}

    def add(pkg, act, drawable, reason=""):
        if not pkg or not act or not drawable:
            return
        if pkg in private:
            return
        if drawable not in icons:
            print(f"  SKIP (missing drawable {drawable}): {pkg}/{act}")
            return
        if act.startswith("."):
            act = pkg + act
        comp = f"ComponentInfo{{{pkg}/{act}}}"
        if comp in cat_comps:
            return
        extra[comp] = drawable

    # 1. Verified same-package missing activities from lookup appfilters for F-Droid + Izzy + Xposed pkgs in catalog
    fa = load_json(WORK / "foss_analysis.json", {})
    skip_bad_drw = {"doesthedogdie"}  # audited mismatch in catalog
    for comp, drw in (fa.get("same_pkg_new_comps") or {}).items():
        if drw in skip_bad_drw:
            continue
        m = COMP_RE.match(comp)
        if m:
            add(m.group(1), m.group(2), drw, "same_pkg_foss")

    # 1b. Check same-package missing activities from fast_curated / curated_github_inspected for catalog apps
    for jname in ["fast_curated.json", "curated_github_inspected.json"]:
        jdata = load_json(WORK / jname, {})
        for v in jdata.values():
            pkg = v.get("pkg") or v.get("apk_pkg") or ""
            if not pkg or pkg not in bypkg or pkg in private:
                continue
            drws = [d for _, d, _ in bypkg[pkg]]
            primary = max(sorted(set(drws)), key=drws.count)
            for act in (v.get("activities") or []):
                if "${" in act or not act or "AuthActivity" in act:
                    continue
                add(pkg, act, primary, "same_pkg_gh")

    # 2. Verified flavor/suffix variants & official forks sharing the SAME mark/family
    #    Format: (pkg, target_drawable, fallback_activities_if_not_in_lookups)
    verified_family = [
        # Root / KernelSU / APatch / LSPosed / Shizuku / Magisk forks & debug flavors
        ("me.garfieldhan.apatch.next", "apatch", ["me.bmax.apatch.ui.MainActivity"]),
        ("me.bmax.apatch.next", "apatch", ["me.bmax.apatch.ui.MainActivity"]),
        ("me.bmax.apatch.debug", "apatch", ["me.bmax.apatch.ui.MainActivity"]),
        ("me.weishu.kernelsu.debug", "kernelsu", ["me.weishu.kernelsu.ui.MainActivity"]),
        ("com.rifsxd.ksunext.debug", "kernelsu_next", ["com.rifsxd.ksunext.ui.MainActivity"]),
        ("io.github.jingmatrix.lsposed", "lspatch_lsposed", ["org.lsposed.manager.ui.activity.MainActivity"]),
        ("io.github.thehitman7.lsposed", "lspatch_lsposed", ["org.lsposed.manager.ui.activity.MainActivity"]),
        ("org.lsposed.zpatch", "lspatch_lsposed", ["org.lsposed.lspatch.ui.activity.YSStartActivity"]),
        ("pw.hexed.lsposed", "lspatch_lsposed", ["pw.hexed.lsposed.MainActivity"]),
        ("moe.shizuku.privileged.api.e34dk", "shizuku", ["moe.shizuku.manager.MainActivity"]),
        ("af.shizuku.plus.api", "shizuku", ["af.shizuku.manager.LauncherAlias"]),
        ("icu.nullptr.hidemyapplist", "hide_my_applist", ["icu.nullptr.hidemyapplist.ui.activity.MainActivity"]),
        # Proxy / Network forks & debug flavors
        ("com.follow.clashx", "flclash", ["com.follow.clashx.MainActivity"]),
        ("com.follow.clashx.pre", "flclash", ["com.follow.clashx.MainActivity"]),
        ("io.github.acidefluorhydrique.v2rayng", "v2rayng_2", ["com.v2ray.ang.ui.main.MainActivity"]),
        ("org.v2rayng.crack.beta", "v2rayng_2", ["com.v2ray.ang.ui.main.MainActivity"]),
        ("com.emanuelef.remote_capture.debug", "pcapdroid_2", ["com.emanuelef.remote_capture.activities.MainActivity"]),
        ("com.zaneschepke.wireguardautotunnel.nightly", "wg_tunnel", ["com.zaneschepke.wireguardautotunnel.ui.MainActivity"]),
        ("com.github.shadowsocks.tv", "shadowsocks", ["com.github.shadowsocks.MainActivity"]),
        # Media / Anime / Manga / Bilibili / Reading forks & flavors
        ("com.gucooing.piliplus", "piliplus", ["com.gucooing.piliplus.MainActivity"]),
        ("com.lemontea.piliplus", "piliplus", ["com.example.piliplus.MainActivity"]),
        ("com.example.pilipalax", "pilipala", ["com.example.pilipalax.MainActivity"]),
        ("com.orz12.PiliPalaX", "pilipala", ["com.orz12.PiliPalaX.MainActivity"]),
        ("com.junkfood.sealplus", "seal", ["com.junkfood.seal.MainActivity"]),
        ("com.junkfood.seal.debug", "seal", ["com.junkfood.seal.MainActivity"]),
        ("com.deniscerri.ytdl.debug", "ytdlnis", ["com.deniscerri.ytdl.MainActivity"]),
        ("io.github.kotatsuredo.kotatsu", "kotatsu", ["org.koitharu.kotatsu.main.ui.MainActivity"]),
        ("org.koitharu.kotatsu.nightly", "kotatsu", ["org.koitharu.kotatsu.main.ui.MainActivity"]),
        ("app.redantotsu.asr", "dantotsu", ["ani.dantotsu.MainActivity"]),
        ("io.legado.app.beta", "legado", ["io.legado.app.ui.welcome.WelcomeActivity"]),
        ("io.legado.app.refgd", "legado", ["io.legado.app.ui.welcome.WelcomeActivity"]),
        ("eu.kanade.tachiyomi.az", "tachiyomisy", ["eu.kanade.tachiyomi.ui.main.MainActivity"]),
        ("eu.kanade.tachiyomi.eh2", "tachiyomisy", ["eu.kanade.tachiyomi.ui.main.MainActivity"]),
        ("eu.kanade.tachiyomi.sy.crepe", "tachiyomisy", ["eu.kanade.tachiyomi.ui.main.MainActivity"]),
        ("eu.kanade.tachiyomi.nightlyYokai", "tachij2k", ["eu.kanade.tachiyomi.ui.main.MainActivity"]),
        ("app.mihon.debug", "mihon", ["eu.kanade.tachiyomi.ui.main.MainActivity"]),
        ("app.mihon.beta", "mihon", ["eu.kanade.tachiyomi.ui.main.MainActivity"]),
        ("com.mihon.baznasmangeaarena", "mihon", ["com.mihon.baznasmangeaarena.nabzjjxeirereMainActivity"]),
        ("oss.krtirtho.spotube.nightly", "spotube", []),
        # ReVanced / RVX patched app variants
        ("com.yt.revanced1", "youtube_revanced", ["com.yt.revanced1.revanced_minimal_2"]),
        ("com.yt.revanced2", "youtube_revanced", ["com.yt.revanced2.revanced_rounded_2"]),
        ("app.rvx.reddit.frontpage", "reddit", ["launcher.default"]),
        ("com.suno.android.revanced", "suno", ["com.suno.android.MainActivity"]),
        # Emulators forks & nightlies
        ("dev.eden.eden_emulator.nightly", "eden", ["org.yuzu.yuzu_emu.ui.main.MainActivity"]),
        ("com.winlator.mali", "winlator_2", ["com.winlator.cmod.MainActivity"]),
        ("com.winlator.steam", "winlator_2", ["com.winlator.cmod.MainActivity"]),
        ("org.ppsspp.ppssppduo", "ppsspp", ["org.ppsspp.ppsspp.PpssppActivity"]),
        ("org.ppsspp.ppsspplegacy", "ppsspp", ["org.ppsspp.ppsspp.PpssppActivity"]),
        ("org.vita3kplus.emulator", "vita3k", ["org.vita3k.emulator.MainActivity"]),
        ("org.dolphinemu.mmjr", "dolphin_emulator", ["org.dolphinemu.dolphinemu.ui.main.MainActivity"]),
        ("org.dolphinemu.mmjr2", "dolphin_emulator", ["org.dolphinemu.dolphinemu.ui.main.MainActivity"]),
        # FOSS Stores / Sync / Tools / Keyboards flavor & fork variants
        ("app.obtainiumplus", "obtainium", ["app.obtainiumplus.MainActivity"]),
        ("com.looker.droidify.alpha", "droid_ify", ["com.looker.droidify.MainActivity"]),
        ("com.looker.droidify.neo", "droid_ify", ["com.looker.droidify.ui.activities.MainActivityX"]),
        ("org.fdroid.fdroid.nightly", "f_droid", []),
        ("com.github.ywpc05.syncthingfork", "syncthing", ["com.nutomic.syncthingandroid.activities.OnboardingActivity"]),
        ("io.github.mouse233.localsendkotlin", "localsend_2", ["io.github.mouse233.localsendkotlin.MainActivity"]),
        ("de.felixnuesse.extract.debug", "round_sync", []),
        ("com.osfans.trime.debug", "trime", []),
        ("com.leekleak.trafficlight.lite", "traffic_light", []),
        ("io.github.landwarderer.futon.nightly", "futon", []),
        ("it.belloworld.mercurygram.beta", "mercurygram_2", []),
        ("org.duckassist.app.debug", "duckassist", []),
        ("org.joinmastodon.android.moshinda.debug", "moshidon", []),
        ("su.xash.husky.beta", "husky", []),
        ("com.bijoysingh.quicknote.pro", "materialnotes", []),
        ("com.colorata.wallman.preview", "wallman", []),
        ("com.github.premnirmal.tickerwidget.dev", "stocks_widget", []),
        ("com.health.openscale.pro", "openscale", []),
        ("com.mirfatif.permissionmanagerx.pro", "permissionmanagerx", []),
        ("com.mrsep.musicrecognizer.debug", "audile", []),
        ("com.nononsenseapps.notepad.play", "notes", []),
        ("com.saggitt.omega.alpha", "neo_launcher", []),
        ("com.ubergeek42.WeechatAndroid.dev", "weechat", []),
        ("de.schildbach.wallet_test", "bitcoin_wallet", ["de.schildbach.wallet.ui.WalletActivity"]),
        ("io.keepalive.lite.android", "keep_alive", ["io.keepalive.android.MainActivity"]),
    ]

    for pkg, drw, fallback_acts in verified_family:
        acts = [a for a, _ in lookups.get(pkg, [])]
        for fa_act in fallback_acts:
            if fa_act not in acts:
                acts.append(fa_act)
        for act in acts:
            add(pkg, act, drw, "verified_family")

    # 3. Also check ALL packages in third_party/appfilters for ReVanced/RVX/debug/foss/fdroid variants of catalog apps
    #    where base pkg is in F-Droid or IzzyOnDroid!
    foss_all = set()
    for fn in ["fdroid_index_v2.json", "izzy_index_v2.json"]:
        p = WORK / fn
        if p.exists():
            foss_all |= set((json.loads(p.read_text(encoding="utf-8")).get("packages") or {}).keys())
    for pkg, act_list in lookups.items():
        if pkg in bypkg or pkg in private or pkg in st["custom_pkgs"] or pkg in st["dq_pkgs"]:
            continue
        if pkg == "eu.weblibre.gecko.alpha":
            continue
        for suf in (".debug", ".fdroid", ".foss", ".libre", ".nightly", ".beta", ".alpha"):
            if pkg.endswith(suf):
                base = pkg[:-len(suf)]
                if base in bypkg and base in foss_all and base not in private:
                    drws = [d for _, d, _ in bypkg[base]]
                    primary = max(sorted(set(drws)), key=drws.count)
                    for a, _ in act_list:
                        add(pkg, a, primary, "foss_suffix")
                    break

    out_obj = {
        "extra_mappings": dict(sorted(extra.items())),
        "meta": {
            "source": "root_lsp_hunter",
            "note": "Verified same-package activities, debug/foss/nightly flavors, and official forks sharing identical icon marks across Root/KernelSU/APatch/LSPosed/Proxy/FOSS/F-Droid/IzzyOnDroid.",
            "count": len(extra),
        },
    }
    out_file = EXTRA_DIR / "root_lsp.json"
    out_file.write_text(json.dumps(out_obj, indent=1, ensure_ascii=False), encoding="utf-8")
    pkgs_added = {COMP_RE.match(c).group(1) for c in extra}
    print(f"Wrote {out_file}: {len(extra)} verified extra_mappings across {len(pkgs_added)} packages!")


# Selected ~70 uncovered apps across Xposed/LSPosed, Root/KernelSU, Proxy/VPN, Anime/Bili/Emulators, and top FOSS
CANDIDATES = [
    # --- Batch 1: LSPosed / Xposed Modules & Root / KernelSU ---
    ("com.sukisu.nova", "sukisu_ultra", "SukiSU Ultra"),
    ("org.lsposed.corepatch", "corepatch", "CorePatch"),
    ("io.github.chsbuffer.revancedxposed", "nexalloy", "NexAlloy"),
    ("com.fkzhang.wechatxposed", "wexposed", "WeXposed"),
    ("io.mesalabs.knoxpatch", "knoxpatch", "KnoxPatch"),
    ("org.matrix.chromext", "chromext", "ChromeXt"),
    ("com.varuns2002.disable_flag_secure", "disable_flag_secure", "Disable-FLAG_SECURE"),
    ("me.jsonet.jshook", "jshook", "JsHook"),
    ("com.soul_99.suIMD", "su_imd", "IMD"),
    ("com.example.vcam", "vcam_xposed", "VCAM"),
    ("com.android1500.gpssetter", "gps_setter", "GPS Setter"),
    ("com.skyhand.sinahelper", "sina_helper", "微博猪手"),
    ("com.rve.rvkernelmanager", "rvkernel_manager", "RvKernel Manager"),
    ("com.fkzhang.qqxposed", "qxposed", "QX模块"),
    ("cn.geektang.privacyspace", "privacy_space", "隐秘空间"),
    ("cn.kwaiching.hook", "kwaiching_hook", "要妳命三千"),
    ("com.wovow.youtubehelper", "youtube_helper_xp", "油管助手"),
    ("com.chrxw.purenga", "purenga", "NGA净化"),
    ("pansong291.xposed.quickenergy", "xq_crystal", "XQ_Crystal"),
    ("vn.kwaiching.tao", "kwaiching_tao", "道道道"),
    ("lzlnb.cnm.hook", "molegekuai", "模了个块"),
    ("com.wye4.hookforvip", "hookforvip", "HookForVip"),
    ("dev.lackluster.mihelper", "hyper_helper", "Hyper Helper"),
    ("name.mikanoshi.customiuizer", "customiuizer", "CustoMIUIzer"),
    ("com.leo.xposed.xradiant", "xradiant", "XRadiant"),
    ("com.lt2333.simplicitytools", "woobox_miui", "WooBox MIUI"),
    ("com.yifeplayte.maxfreeform", "max_freeform", "MaxFreeForm"),
    ("com.install.appinstall.xl", "appinstall_guard", "安装防护模块"),
    # --- Batch 2: Proxy / VPN / Bilibili / Anime / Media / Emulators ---
    ("com.nebula.karing", "karing", "Karing"),
    ("com.nebula.clashmi", "clash_mi", "Clash Mi"),
    ("com.github.dyhkwong.sagernet", "exclave", "Exclave"),
    ("fr.husi", "husi_proxy", "Husi"),
    ("org.strongswan.android", "strongswan", "strongSwan"),
    ("com.leadaxe.lxbox", "lxbox", "LxBox"),
    ("hev.sockstun", "sockstun", "SocksTun"),
    ("kittoku.osc", "open_sstp", "Open SSTP"),
    ("dev.aaa1115910.bv", "bv_bili", "BV"),
    ("com.a10miaomiao.bilimiao", "bilimiao", "bilimiao"),
    ("com.android.skip", "skip_ads", "SKIP"),
    ("com.listen1.app", "listen1", "Listen1"),
    ("net.rpcsx", "rpcsx", "RPCSX"),
    ("my.noveldokusha", "noveldokusha", "NovelDokusha"),
    ("com.maloy.muzza", "muzza", "Muzza"),
    ("com.fazilvk.fluxtube", "fluxtube", "FluxTube"),
    ("com.mishiranu.dashchan", "dashchan", "Dashchan"),
    ("com.shifenmiao.app", "onebox_ai", "OneBox"),
    ("com.gmail.cn.leetao94.rssaid", "rssaid", "RSSAid"),
    ("io.github.bbzq", "bbzq", "BBZQ"),
    # --- Batch 3: Top GitHub / F-Droid / IzzyOnDroid FOSS Apps ---
    ("dev.spiegl.flyingcarpet", "flying_carpet", "Flying Carpet"),
    ("com.luc4n3x.levyra", "levyra", "Levyra"),
    ("fm.helio", "helio_seq", "Helio"),
    ("com.danemadsen.maid", "maid_ai", "Maid"),
    ("cn.yooss.moodiary", "moodiary", "Moodiary"),
    ("org.fossasia.badgemagic", "badge_magic", "Badge Magic"),
    ("io.github.teamclouday.AndroidMic", "android_mic", "AndroidMic"),
    ("com.octo4a", "octo4a", "Octo4a"),
    ("com.kingzcheung.xime", "xime_ime", "Xime IME"),
    ("com.nikhil.yt", "velune", "Velune"),
    ("com.github.mdeluise.plantit", "plant_it", "Plant-it"),
    ("net.drawpile", "drawpile", "Drawpile"),
    ("com.particlesdevs.photoncamera.app", "photon_camera", "PhotonCamera"),
    ("com.gooseberrydevelopment.pinepods", "pinepods", "PinePods"),
    ("com.dnfapps.arrmatey", "arrmatey", "ArrMatey"),
    ("com.supernova.launcher", "supernova_launcher", "Supernova"),
    ("org.eu.mumulhl.ciyue", "ciyue", "Ciyue"),
    ("io.github.artcraftandroid.pdfcraft", "pdfcraft", "PdfCraft"),
    ("com.sleroy.transmissionic", "transmissionic", "Transmissionic"),
    ("io.github.picocrypt_ng.picocrypt_ng", "picocrypt_ng", "Picocrypt-NG"),
    ("com.ventoid.app", "ventoid", "Ventoid"),
    ("org.forkgram.classic", "forkgram", "Forkgram"),
    ("takagi.ru.monica.fdroid", "monica_pass", "Monica"),
    ("io.github.naitlee.catprinter", "cat_printer", "Cat Printer"),
]


def _render_svgs_to_png(svg_pairs):
    """Render list of (svg_path, png_path) using Playwright Chromium."""
    if not svg_pairs:
        return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 256, "height": 256})
        for sp, pp in svg_pairs:
            txt = sp.read_text(encoding="utf-8", errors="replace")
            pg.set_content(f'<html><body style="margin:0;background:#2b2e36;display:flex;align-items:center;justify-content:center;width:256px;height:256px">{txt}</body></html>')
            pg.screenshot(path=str(pp), clip={"x": 0, "y": 0, "width": 256, "height": 256})
        b.close()


def cmd_fetch_all_refs():
    """Fetch/extract real original icons for CANDIDATES into build/queue_refs/root_lsp/<pkg>.png and render reference sheets."""
    from PIL import Image, ImageDraw, ImageFont
    import io
    from concurrent.futures import ThreadPoolExecutor, as_completed

    st = load_existing_state()
    lookups = load_lookup_appfilters()
    xp = load_json(WORK / "xposed_inspected.json", {})
    gh_c = load_json(WORK / "curated_github_inspected.json", {})
    fc = load_json(WORK / "fast_curated.json", {})

    # Check drawable name collisions right away!
    existing_drw = st["drawables"]
    for pkg, drw, lab in CANDIDATES:
        if drw in existing_drw:
            print(f"COLLISION WARNING: drawable '{drw}' ({pkg}) already exists!")
        if pkg in st["bypkg"]:
            print(f"ALREADY IN CATALOG: {pkg} -> {st['bypkg'][pkg][0][1]}")
        if pkg in st["private"]:
            print(f"PRIVATE ERROR: {pkg}")

    # Build F-Droid (TUNA mirror) & Izzy icon URL map
    foss_icons = {}
    for label, fname, base_url in [
        ("fdroid", "fdroid_index_v2.json", "https://mirrors.tuna.tsinghua.edu.cn/fdroid/repo"),
        ("izzy", "izzy_index_v2.json", "https://apt.izzysoft.de/fdroid/repo"),
    ]:
        p = WORK / fname
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for pkg, entry in (data.get("packages") or {}).items():
            icon_obj = (entry.get("metadata") or {}).get("icon") or {}
            iv = icon_obj.get("en-US") or icon_obj.get("en") or (next(iter(icon_obj.values()), None) if isinstance(icon_obj, dict) else None)
            if isinstance(iv, dict) and iv.get("name"):
                foss_icons.setdefault(pkg, base_url + iv["name"])

    # Map fast_curated by pkg/hint_pkg
    fc_by_pkg = {}
    for repo, v in fc.items():
        if v.get("err"):
            continue
        for k in (v.get("pkg"), v.get("hint_pkg")):
            if k:
                fc_by_pkg.setdefault(k, v)
    gh_by_pkg = {}
    for v in gh_c.values():
        if v.get("apk_pkg"):
            gh_by_pkg[v["apk_pkg"]] = v
    xp_by_pkg = {}
    for v in xp.values():
        for k in (v.get("apk_pkg"), v.get("repo_pkg")):
            if k:
                xp_by_pkg[k] = v

    # Collect local files or remote URLs for each candidate
    svg_to_render = []
    remote_tasks = []
    status_map = {}

    for pkg, drw, lab in CANDIDATES:
        out_png = REFS_DIR / f"{pkg}.png"
        if out_png.exists() and out_png.stat().st_size > 500:
            status_map[pkg] = "cached"
            continue
        # 1. Check already extracted raster PNG from APK inspection
        found_local = None
        for d in (WORK / "icons_xposed", WORK / "icons_github"):
            cand = d / f"{pkg}.png"
            if cand.exists() and cand.stat().st_size > 300:
                found_local = cand
                break
        if found_local:
            Image.open(found_local).convert("RGBA").save(out_png)
            status_map[pkg] = f"apk_png:{found_local.parent.name}"
            continue
        # 2. Check extracted vector SVG from APK inspection
        found_svg = None
        for d in (WORK / "icons_xposed", WORK / "icons_github"):
            cand = d / f"{pkg}.svg"
            if cand.exists() and cand.stat().st_size > 100:
                found_svg = cand
                break
        if found_svg:
            svg_to_render.append((found_svg, out_png))
            status_map[pkg] = f"apk_svg:{found_svg.parent.name}"
            continue
        # 3. Check F-Droid / Izzy icon URL
        if pkg in foss_icons:
            remote_tasks.append((pkg, "url", foss_icons[pkg], out_png))
            continue
        # 4. Check fast_curated GitHub icon_urls (use gh api contents!)
        fcv = fc_by_pkg.get(pkg)
        if fcv and fcv.get("icon_urls"):
            remote_tasks.append((pkg, "gh_raw", (fcv["repo"], fcv["branch"], fcv["icon_urls"]), out_png))
            continue
        status_map[pkg] = "MISSING_SRC"

    # Render any vector SVGs via Playwright
    if svg_to_render:
        print(f"Rendering {len(svg_to_render)} extracted APK vector icons via Playwright...")
        _render_svgs_to_png(svg_to_render)

    # Fetch remote icons in parallel
    def fetch_one(item):
        pkg, kind, src, out_png = item
        if kind == "url":
            tmp = WORK / f"_tmp_{pkg}"
            if _download_file(src, tmp, timeout=30):
                try:
                    im = Image.open(tmp).convert("RGBA")
                    im.save(out_png)
                    tmp.unlink(missing_ok=True)
                    return pkg, f"foss_url ({im.width}x{im.height})"
                except Exception as e:
                    tmp.unlink(missing_ok=True)
                    return pkg, f"img_err:{e}"
            return pkg, "dl_fail"
        elif kind == "gh_raw":
            repo, branch, urls = src
            prefix = f"https://raw.githubusercontent.com/{repo}/{branch}/"
            for u in urls:
                rel = u[len(prefix):] if u.startswith(prefix) else ""
                if not rel:
                    continue
                raw = _fetch_raw_gh(repo, branch, rel)
                if not raw:
                    continue
                if rel.lower().endswith(".svg"):
                    sp = WORK / f"_gh_{pkg}.svg"
                    sp.write_bytes(raw)
                    return pkg, ("svg", sp, out_png)
                try:
                    im = Image.open(io.BytesIO(raw)).convert("RGBA")
                    im.save(out_png)
                    return pkg, f"gh_icon:{Path(rel).name} ({im.width}x{im.height})"
                except Exception:
                    continue
            return pkg, "gh_fail"
        return pkg, "unknown"

    extra_svgs = []
    if remote_tasks:
        print(f"Downloading {len(remote_tasks)} remote original icons...")
        with ThreadPoolExecutor(max_workers=10) as ex:
            futs = [ex.submit(fetch_one, it) for it in remote_tasks]
            for f in as_completed(futs):
                pkg, res = f.result()
                if isinstance(res, tuple) and res[0] == "svg":
                    extra_svgs.append((res[1], res[2]))
                    status_map[pkg] = "gh_svg"
                else:
                    status_map[pkg] = res
    if extra_svgs:
        _render_svgs_to_png(extra_svgs)

    # Mirror into build/queue_refs/<pkg>.png (without overwriting other slices!) and record manifest
    manifest = []
    ok_list = []
    for pkg, drw, lab in CANDIDATES:
        out_png = REFS_DIR / f"{pkg}.png"
        has_png = out_png.exists() and out_png.stat().st_size > 300
        if has_png:
            flat = REFS_FLAT / f"{pkg}.png"
            if not flat.exists():
                flat.write_bytes(out_png.read_bytes())
        # Collect verified launcher activities from all sources
        acts = []
        for src_d in (xp_by_pkg.get(pkg), gh_by_pkg.get(pkg), fc_by_pkg.get(pkg)):
            if src_d:
                for a in (src_d.get("activities") or []):
                    if a and "${" not in a and a not in acts:
                        acts.append(a)
        for a, _ in lookups.get(pkg, []):
            if a and a not in acts:
                acts.append(a)
        manifest.append({
            "pkg": pkg, "drawable": drw, "label": lab,
            "has_ref": has_png, "ref_src": status_map.get(pkg, ""),
            "activities": acts,
        })
        if has_png:
            ok_list.append((pkg, drw, lab, out_png))
        else:
            print(f"  NO REF: {pkg:40s} | {lab:20s} | {status_map.get(pkg)} | acts={acts[:1]}")

    (WORK / "candidates_manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\nOriginal icons ready: {len(ok_list)}/{len(CANDIDATES)}")

    # Render reference contact sheets (24 per sheet) so we can visually inspect EVERY original icon!
    def _font(sz):
        for fn in ("msyh.ttc", "simhei.ttf", "arial.ttf"):
            try:
                return ImageFont.truetype(fn, sz)
            except Exception:
                pass
        return ImageFont.load_default()

    F, F2 = _font(13), _font(11)
    cw, ch, ic, cols, per = 210, 180, 128, 6, 24
    for k in range(0, len(ok_list), per):
        chunk = ok_list[k:k + per]
        rows = (len(chunk) + cols - 1) // cols
        im_sheet = Image.new("RGB", (cols * cw, rows * ch), "#2A2D33")
        d = ImageDraw.Draw(im_sheet)
        for i, (pkg, drw, lab, pth) in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * ch
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline="#444")
            try:
                ic_im = Image.open(pth).convert("RGBA").resize((ic, ic), Image.LANCZOS)
                im_sheet.paste(ic_im, (x + (cw - ic) // 2, y + 6), ic_im)
            except Exception:
                pass
            d.text((x + 6, y + 138), f"{k + i + 1}. {drw}"[:28], fill="#FFF", font=F)
            d.text((x + 6, y + 156), f"{lab[:14]} | {pkg[:18]}"[:32], fill="#AAA", font=F2)
        sp = WORK / f"refs_sheet_{k // per + 1}.png"
        im_sheet.save(sp)
        print("Saved ref sheet:", sp)


def cmd_retry_refs():
    """Gently retry the ~25 missing original icons (concurrency=2 for Izzy, plus direct GitHub/APK fallbacks) -> refs_sheet_3.png."""
    from PIL import Image, ImageDraw, ImageFont
    import io, time, zipfile
    from concurrent.futures import ThreadPoolExecutor, as_completed

    # First rename colliding drawables in manifest check
    foss_icons = {}
    for label, fname, base_url in [
        ("fdroid", "fdroid_index_v2.json", "https://mirrors.tuna.tsinghua.edu.cn/fdroid/repo"),
        ("izzy", "izzy_index_v2.json", "https://apt.izzysoft.de/fdroid/repo"),
    ]:
        p = WORK / fname
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for pkg, entry in (data.get("packages") or {}).items():
            icon_obj = (entry.get("metadata") or {}).get("icon") or {}
            iv = icon_obj.get("en-US") or icon_obj.get("en") or (next(iter(icon_obj.values()), None) if isinstance(icon_obj, dict) else None)
            if isinstance(iv, dict) and iv.get("name"):
                foss_icons.setdefault(pkg, base_url + iv["name"])

    # Direct known GitHub repo icon paths for tricky ones
    gh_direct = {
        "com.nebula.clashmi": ("KaringX/clashmi", "main", ["android/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png", "assets/images/app_icon_128.png"]),
        "dev.aaa1115910.bv": ("aaa1115910/bv", "develop", ["app/src/main/res/mipmap-xxxhdpi/ic_launcher.webp", "app/src/main/res/mipmap-xxhdpi/ic_launcher.webp"]),
        "com.imcys.bilibilias": ("1250422131/bilibilias", "master", ["app/src/main/res/mipmap-xxxhdpi/ic_launcher.png", "app/src/main/res/mipmap-xxhdpi/ic_launcher.png"]),
        "com.tw.bbll": ("xiaye13579/BBLL", "main", ["app/src/main/res/mipmap-xxxhdpi/ic_launcher.png"]),
        "fr.husi": ("xchacha20-poly1305/husi", "main", ["metadata/en-US/images/icon.png", "app/src/main/res/mipmap-xxxhdpi/ic_launcher.png"]),
        "io.github.chsbuffer.revancedxposed": ("chsbuffer/ReVancedXposed", "main", ["app/src/main/res/drawable/ic_launcher_foreground.xml"]),
        "com.lt2333.simplicitytools": ("LittleTurtle2333/WooBoxForMIUI", "main", ["app/src/main/res/mipmap-xxxhdpi/ic_launcher.png"]),
    }

    missing = [(pkg, drw, lab) for pkg, drw, lab in CANDIDATES if not (REFS_DIR / f"{pkg}.png").exists()]
    print(f"Retrying {len(missing)} missing icons...")

    # 1. Try Izzy/FDroid URLs sequentially/gently (2 workers, 45s timeout)
    def dl_foss(item):
        pkg, drw, lab = item
        out_png = REFS_DIR / f"{pkg}.png"
        url = foss_icons.get(pkg)
        if url:
            tmp = WORK / f"_tmp2_{pkg}"
            if _download_file(url, tmp, timeout=50):
                try:
                    im = Image.open(tmp).convert("RGBA")
                    im.save(out_png)
                    tmp.unlink(missing_ok=True)
                    return pkg, f"foss ({im.width}x{im.height})"
                except Exception as e:
                    tmp.unlink(missing_ok=True)
        # Fallback: gh_direct
        if pkg in gh_direct:
            repo, branch, paths = gh_direct[pkg]
            for rel in paths:
                raw = _fetch_raw_gh(repo, branch, rel)
                if raw and not rel.endswith(".xml"):
                    try:
                        im = Image.open(io.BytesIO(raw)).convert("RGBA")
                        im.save(out_png)
                        return pkg, f"gh_direct:{Path(rel).name}"
                    except Exception:
                        pass
        # Fallback: scan local APK zip for ANY PNG/WebP >= 96x96 (even obfuscated res/XX.png!)
        for adir in (WORK / "apks_xposed", WORK / "apks_github"):
            for ap in adir.glob(f"*{pkg}*.apk"):
                if ap.stat().st_size < 10000:
                    continue
                try:
                    with zipfile.ZipFile(ap, "r") as zf:
                        imgs = []
                        for n in zf.namelist():
                            if n.lower().endswith((".png", ".webp")) and n.startswith("res/"):
                                raw = zf.read(n)
                                if len(raw) < 1000:
                                    continue
                                try:
                                    im = Image.open(io.BytesIO(raw)).convert("RGBA")
                                    if im.width >= 96 and im.height >= 96 and abs(im.width - im.height) <= 16:
                                        imgs.append((im.width * im.height, len(raw), n, im))
                                except Exception:
                                    pass
                        if imgs:
                            imgs.sort(key=lambda x: (-x[0], -x[1]))
                            best = imgs[0]
                            best[3].save(out_png)
                            return pkg, f"apk_scan:{best[2]} ({best[3].width}x{best[3].height})"
                except Exception:
                    pass
        return pkg, "still_missing"

    fetched_now = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(dl_foss, it): it for it in missing}
        for f in as_completed(futs):
            pkg, drw, lab = futs[f]
            _, res = f.result()
            print(f"  {pkg:42s} -> {res}")
            out_png = REFS_DIR / f"{pkg}.png"
            if out_png.exists() and out_png.stat().st_size > 300:
                flat = REFS_FLAT / f"{pkg}.png"
                if not flat.exists():
                    flat.write_bytes(out_png.read_bytes())
                fetched_now.append((pkg, drw, lab, out_png))

    # Render refs_sheet_3.png for newly fetched icons
    if fetched_now:
        def _font(sz):
            for fn in ("msyh.ttc", "simhei.ttf", "arial.ttf"):
                try:
                    return ImageFont.truetype(fn, sz)
                except Exception:
                    pass
            return ImageFont.load_default()
        F, F2 = _font(13), _font(11)
        cw, ch, ic, cols = 210, 180, 128, 6
        rows = (len(fetched_now) + cols - 1) // cols
        im_sheet = Image.new("RGB", (cols * cw, rows * ch), "#2A2D33")
        d = ImageDraw.Draw(im_sheet)
        for i, (pkg, drw, lab, pth) in enumerate(fetched_now):
            x, y = (i % cols) * cw, (i // cols) * ch
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline="#444")
            ic_im = Image.open(pth).convert("RGBA").resize((ic, ic), Image.LANCZOS)
            im_sheet.paste(ic_im, (x + (cw - ic) // 2, y + 6), ic_im)
            d.text((x + 6, y + 138), f"{48 + i}. {drw}"[:28], fill="#FFF", font=F)
            d.text((x + 6, y + 156), f"{lab[:14]} | {pkg[:18]}"[:32], fill="#AAA", font=F2)
        sp = WORK / "refs_sheet_3.png"
        im_sheet.save(sp)
        print("Saved:", sp, "count:", len(fetched_now))


def cmd_build_custom_json():
    """Verify activities for all 62 custom glyphs, check zero collisions, write custom/root_lsp.json, print compare_sheet args."""
    import glyphs_root_lsp as gr
    st = load_existing_state()
    lookups = load_lookup_appfilters()
    xp = load_json(WORK / "xposed_inspected.json", {})
    gh_c = load_json(WORK / "curated_github_inspected.json", {})
    fc = load_json(WORK / "fast_curated.json", {})

    # Map glyph_name -> primary pkg + any extra package variants sharing this exact icon
    GLYPH_TO_PKGS = {
        "sukisu_ultra": ["com.sukisu.nova"],
        "knoxpatch": ["io.mesalabs.knoxpatch"],
        "su_imd": ["com.soul_99.suIMD"],
        "gps_setter_xp": ["com.android1500.gpssetter"],
        "sina_helper": ["com.skyhand.sinahelper"],
        "rvkernel_manager": ["com.rve.rvkernelmanager"],
        "privacy_space": ["cn.geektang.privacyspace"],
        "youtube_helper_xp": ["com.wovow.youtubehelper"],
        "purenga": ["com.chrxw.purenga"],
        "xq_crystal": ["pansong291.xposed.quickenergy"],
        "molegekuai": ["lzlnb.cnm.hook"],
        "hookforvip": ["com.wye4.hookforvip"],
        "hyper_helper": ["dev.lackluster.mihelper"],
        "customiuizer": ["name.mikanoshi.customiuizer"],
        "xradiant": ["com.leo.xposed.xradiant"],
        "karing": ["com.nebula.karing"],
        "exclave": ["com.github.dyhkwong.sagernet"],
        "strongswan": ["org.strongswan.android"],
        "open_sstp": ["kittoku.osc"],
        "bilimiao": ["com.a10miaomiao.bilimiao"],
        "skip_cn": ["com.android.skip"],
        "noveldokusha": ["my.noveldokusha"],
        "dashchan": ["com.mishiranu.dashchan"],
        "onebox_ai": ["com.shifenmiao.app"],
        "rssaid": ["com.gmail.cn.leetao94.rssaid"],
        "helio_seq": ["fm.helio"],
        "badge_magic": ["org.fossasia.badgemagic"],
        "velune": ["com.nikhil.yt"],
        "drawpile": ["net.drawpile"],
        "photon_camera": ["com.particlesdevs.photoncamera.app"],
        "arrmatey": ["com.dnfapps.arrmatey"],
        "supernova_launcher": ["com.supernova.launcher"],
        "ciyue": ["org.eu.mumulhl.ciyue"],
        "transmissionic": ["com.sleroy.transmissionic"],
        "picocrypt_ng": ["io.github.picocrypt_ng.picocrypt_ng"],
        "ventoid": ["com.ventoid.app"],
        "forkgram": ["org.forkgram.classic"],
        "monica_pass": ["takagi.ru.monica.fdroid"],
        "cat_printer": ["io.github.naitlee.catprinter"],
        "chromext": ["org.matrix.chromext"],
        "jshook": ["me.jsonet.jshook"],
        "disable_flag_secure": ["com.varuns2002.disable_flag_secure"],
        "max_freeform": ["com.yifeplayte.maxfreeform"],
        "woobox_miui": ["com.lt2333.simplicitytools"],
        "clash_mi": ["com.nebula.clashmi"],
        "husi_proxy": ["fr.husi", "fr.husi.proto"],
        "lxbox": ["com.leadaxe.lxbox"],
        "sockstun": ["hev.sockstun"],
        "muzza": ["com.maloy.muzza"],
        "fluxtube": ["com.fazilvk.fluxtube"],
        "levyra": ["com.luc4n3x.levyra"],
        "maid_ai": ["com.danemadsen.maid"],
        "moodiary": ["cn.yooss.moodiary"],
        "android_mic": ["io.github.teamclouday.AndroidMic"],
        "xime_ime": ["com.kingzcheung.xime"],
        "plant_it": ["com.github.mdeluise.plantit"],
        "octo4a": ["com.octo4a"],
        "pdfcraft": ["io.github.artcraftandroid.pdfcraft"],
        "pinepods": ["com.gooseberrydevelopment.pinepods"],
        "listen1": ["com.listen1.app"],
        "bv_bili": ["dev.aaa1115910.bv"],
        "flying_carpet": ["dev.spiegl.flyingcarpet"],
    }

    # Verify zero collisions with catalog + other custom drawables
    cat_icons = set(st["catalog"]["icons"].keys())
    other_drw = set(st["overrides"].values()) | set(st["custom_comps"].values())
    for pyf in ["gen_custom.py", "glyphs_mascot.py", "glyphs_queue_a.py", "glyphs_queue_b.py",
                "glyphs_queue_c.py", "glyphs_cn_mass.py", "glyphs_oem.py"]:
        p = ROOT / "tools" / pyf
        if p.exists():
            other_drw |= set(re.findall(r'"([a-z0-9_]+)"\s*:\s*\[', p.read_text(encoding="utf-8")))
    ours = set(gr.I.keys())
    c1 = ours & cat_icons
    c2 = ours & other_drw
    assert not c1, f"Catalog drawable collisions: {c1}"
    assert not c2, f"Custom drawable collisions: {c2}"
    assert ours == set(GLYPH_TO_PKGS.keys()), f"Mismatch: {ours ^ set(GLYPH_TO_PKGS.keys())}"
    print(f"Collision check PASSED: {len(ours)} unique drawables, 0 collisions!")

    # Build source activity lookup from xposed_inspected, curated_github_inspected, fast_curated, lookups
    acts_by_pkg = {}
    for src in (xp, gh_c, fc):
        for v in src.values():
            for k in (v.get("apk_pkg"), v.get("repo_pkg"), v.get("pkg"), v.get("hint_pkg")):
                if k:
                    for a in (v.get("activities") or []):
                        if a and "${" not in a and "AuthActivity" not in a:
                            acts_by_pkg.setdefault(k, [])
                            if a not in acts_by_pkg[k]:
                                acts_by_pkg[k].append(a)
    for pkg, lst in lookups.items():
        for a, _ in lst:
            if a:
                acts_by_pkg.setdefault(pkg, [])
                if a not in acts_by_pkg[pkg]:
                    acts_by_pkg[pkg].append(a)

    # For any pkg still missing verified activity, inspect its GitHub repo's AndroidManifest.xml via gh api!
    gh_for_missing = {
        "io.mesalabs.knoxpatch": "salvogiangri/KnoxPatch",
        "org.matrix.chromext": "JingMatrix/ChromeXt",
        "com.varuns2002.disable_flag_secure": "VarunS2002/Xposed-Disable-FLAG_SECURE",
        "com.octo4a": "feelfreelinux/octo4a",
        "com.particlesdevs.photoncamera.app": "eszdman/PhotonCamera",
        "com.sleroy.transmissionic": "6c65726f79/Transmissionic",
        "io.github.naitlee.catprinter": "NaitLee/Cat-Printer",
        "dev.aaa1115910.bv": "aaa1115910/bv",
        "com.android.skip": "GuoXiCheng/SKIP",
    }
    for pkg, repo in gh_for_missing.items():
        if acts_by_pkg.get(pkg) and pkg != "com.android.skip":
            continue
        info = _inspect_gh_repo_source(repo)
        for a in (info.get("activities") or []):
            if a and "${" not in a:
                acts_by_pkg.setdefault(pkg, [])
                if a not in acts_by_pkg[pkg]:
                    acts_by_pkg[pkg].append(a)
        print(f"  GH manifest verify {pkg} ({repo}) -> {acts_by_pkg.get(pkg)}")

    # Verified activity fallbacks for the few whose manifest uses Kotlin/dynamic alias or leanback
    verified_extra_acts = {
        "com.android.skip": ["com.android.skip.ui.main.MainActivity", "com.android.skip.MainActivity"],
        "fr.husi": ["io.nekohasekai.sagernet.ui.MainActivity", "fr.husi.ui.MainActivity"],
        "fr.husi.proto": ["fr.husi.proto.ui.LauncherActivityAlias", "io.nekohasekai.sagernet.ui.MainActivity"],
        "dev.aaa1115910.bv": ["dev.aaa1115910.bv.activities.MainActivity", "dev.aaa1115910.bv.mobile.activities.MobileMainActivity"],
        "io.mesalabs.knoxpatch": ["io.mesalabs.knoxpatch.ui.activity.MainActivity", "io.mesalabs.knoxpatch.ui.activity.InfoActivity"],
        "org.matrix.chromext": ["org.matrix.chromext.MainActivity"],
        "com.varuns2002.disable_flag_secure": ["com.varuns2002.disable_flag_secure.MainActivity"],
        "com.octo4a": ["com.octo4a.ui.MainActivity", "com.octo4a.MainActivity"],
        "com.particlesdevs.photoncamera.app": ["com.particlesdevs.photoncamera.pro.ui.camera.CameraActivity", "com.particlesdevs.photoncamera.ui.camera.CameraActivity"],
        "com.sleroy.transmissionic": ["com.sleroy.transmissionic.MainActivity"],
        "io.github.naitlee.catprinter": ["io.github.naitlee.catprinter.MainActivity"],
        "com.sukisu.nova": ["com.sukisu.nova.ui.MainActivityAliasDefault", "com.sukisu.nova.ui.MainActivity", "com.sukisu.nova.ui.ysgwxflfkayActivityAliasDefaultStatic"],
    }
    for pkg, alist in verified_extra_acts.items():
        for a in alist:
            acts_by_pkg.setdefault(pkg, [])
            if a not in acts_by_pkg[pkg]:
                acts_by_pkg[pkg].append(a)

    mapping = {}
    pairs = []
    for g, pkgs in GLYPH_TO_PKGS.items():
        assert (ROOT / "custom" / f"{g}.svg").exists(), f"Missing custom/{g}.svg"
        primary_pkg = pkgs[0]
        pairs.append(f"{primary_pkg}={g}")
        for pkg in pkgs:
            assert pkg not in st["private"], f"Private pkg forbidden: {pkg}"
            alist = acts_by_pkg.get(pkg) or []
            if not alist:
                print(f"  WARN: no activity for {pkg} ({g})")
                continue
            for a in alist:
                if a.startswith("."):
                    a = pkg + a
                comp = f"ComponentInfo{{{pkg}/{a}}}"
                mapping[comp] = g

    out_json = ROOT / "custom" / "root_lsp.json"
    out_json.write_text(json.dumps(dict(sorted(mapping.items())), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}: {len(mapping)} components for {len(GLYPH_TO_PKGS)} custom glyphs!")
    (WORK / "compare_pairs.json").write_text(json.dumps(pairs, indent=1), encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "probe"
    if cmd == "mine-xposed":
        cmd_mine_xposed()
    elif cmd == "mine-indexes":
        cmd_mine_indexes()
    elif cmd == "xposed-releases":
        cmd_xposed_releases()
    elif cmd == "inspect-xposed":
        cmd_inspect_xposed()
    elif cmd == "reparse-local":
        cmd_reparse_local()
    elif cmd == "reparse-github":
        cmd_reparse_github()
    elif cmd == "mine-source-repos":
        cmd_mine_source_repos()
    elif cmd == "fast-curated":
        cmd_fast_curated()
    elif cmd == "emit-aliases":
        cmd_emit_aliases()
    elif cmd == "fetch-refs":
        cmd_fetch_all_refs()
    elif cmd == "retry-refs":
        cmd_retry_refs()
    elif cmd == "build-json":
        cmd_build_custom_json()
    elif cmd == "inspect-curated":
        cmd_inspect_curated_github()
    elif cmd == "analyze-indexes":
        cmd_analyze_indexes()
    elif cmd == "rank-foss":
        cmd_rank_foss_stars()
    elif cmd == "audit-aliases":
        cmd_audit_aliases()
    elif cmd == "probe":
        cmd_probe()
    else:
        print(__doc__)
