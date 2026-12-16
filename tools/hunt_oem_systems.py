"""Audit & maximize OEM/ROM system-app coverage and dynamic calendars across ALL Android systems.

Covers 14 Android OEM & ROM ecosystems:
  Samsung One UI, Xiaomi HyperOS / MIUI, Huawei HarmonyOS / EMUI, Honor MagicOS,
  OPPO ColorOS / OnePlus OxygenOS / Realme UI, vivo OriginOS / FuntouchOS / iQOO,
  Google Pixel / AOSP / LineageOS / GrapheneOS / CalyxOS, Nothing OS, Motorola,
  Sony Xperia, ASUS ZenUI, Meizu Flyme, Nubia RedMagic / ZTE MyOS, Lenovo ZUI.

Usage:
  python tools/hunt_oem_systems.py fetch   # cache open-source appfilter.xml lookup files in scratch
  python tools/hunt_oem_systems.py build   # generate build/extra_sources/oem_systems.json
  python tools/hunt_oem_systems.py audit   # print detailed per-OEM coverage audit

Notes:
  - Only factual ComponentInfo{pkg/activity} and <calendar> metadata are harvested from external
    appfilter.xml files; zero third-party artwork is imported.
  - All private packages (custom/overrides_private.json) are strictly excluded.
  - All target drawables are verified to exist in build/catalog.json.
"""
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(os.environ.get("COVERAGE_SCRATCH") or os.environ.get("NI_SCRATCH") or (ROOT / "work"))
CACHE = SCRATCH / "oem_appfilters"
CATALOG = ROOT / "build" / "catalog.json"
OUT_JSON = ROOT / "build" / "extra_sources" / "oem_systems.json"

COMP_RE = re.compile(r"^ComponentInfo\{([^/{}\s]+)/([^/{}\s]+)\}$")

# Public open-source appfilter.xml files used strictly for ComponentInfo{pkg/act} lookup (ZERO artwork)
LOOKUP_REPOS = [
    ("oblatum_reborn", "Oblatum/Oblatum-IconPack-Reborn", ["main", "master"], ["app/src/main/assets/appfilter.xml"]),
    ("oblatum_orig", "Oblatum/Oblatum_IconPack", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("meta_icon_pack", "pzcn/Meta-Icon-Pack", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("smartisan_leilei", "Leilei332/smartisan-icon-pack", ["master", "main"], ["app/src/main/res/xml/appfilter.xml"]),
    ("smartisan_frowhy", "frowhy/SmartisanIconpack-app", ["master", "main"], ["smartisan/assets/appfilter.xml"]),
    ("zooiconpack", "masonyan/zooiconpack", ["master", "main"], ["app/src/main/res/xml/appfilter.xml"]),
    ("butanediol_oblatum", "Butanediol/oblatum", ["master", "main"], ["app/src/main/res/xml/appfilter.xml"]),
    ("oneui_icons", "KuatoDev/OneUI-Icons", ["main", "master"], ["app/src/main/res/xml/appfilter.xml"]),
    ("monotone", "gaurav712/monotone-icons", ["main", "master"], ["app/src/main/res/xml/appfilter.xml"]),
    ("ios_iconpack", "SysAdminDoc/iOSIconPack", ["main", "master"], ["app/src/main/assets/appfilter.xml"]),
    ("coolapk_iconpack", "liubaoyua/CoolapkIconPack", ["master", "main"], ["app/src/main/res/xml/appfilter.xml"]),
    ("h2icons", "lanx-x/H2Icons", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("paimon_iconpack", "sakumuc/Paimon-IconPack", ["main", "master"], ["app/src/main/res/xml/appfilter.xml"]),
    ("8os_iconpack", "Sonic853/8OS-IconPack", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("oneseries", "HowieHChen/OneSeriesStarter", ["master", "main"], ["app/src/main/res/xml/appfilter.xml"]),
    ("lawnicons_moto", "Moto-Icons/lawniconsMoto", ["main", "develop"], ["app/assets/appfilter.xml"]),
    ("appfilter_coll", "a-random-package/AppFilter", ["master", "main"], ["appfilter.xml"]),
    ("mbestyle", "meolunr/MBEStyle", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("baimestyle", "ommiao/BaiMeStyle", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("pinkbee", "Butanediol/PinkBeeIconPack", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("mistiness", "cjycsm/mistiness-iconpack", ["master", "main"], ["MistinessIconpack/app/src/main/assets/appfilter.xml"]),
    ("minma_next", "Kdroidwin/Minma-Icon-Pack-NEXT", ["main", "master"], ["app/src/main/assets/appfilter.xml"]),
    ("cashew", "ca1o5r/Cashew-Icon-Pack", ["main", "master"], ["app/src/main/res/xml/appfilter.xml"]),
    ("popcons", "Wil-Design/Popcons", ["main", "master"], ["app/src/main/assets/appfilter.xml"]),
    ("snow", "baitmooth/snow", ["main", "master"], ["app/src/main/assets/appfilter.xml"]),
    ("gemini_origin", "kaiser10669-svg/gemini-origin-os", ["main", "master"], ["app/assets/appfilter.xml"]),
    ("raphael", "srvraj311/Raphael-Icon-Pack", ["master", "main"], ["app/src/main/assets/appfilter.xml"]),
    ("win95", "sindriax/win95-mode", ["main", "master"], ["app/src/main/res/xml/appfilter.xml"]),
]

OEMS = {
    "samsung": ("com.samsung.", "com.sec.android.", "com.sec.app.", "com.osp.app.signin"),
    "xiaomi": ("com.miui.", "com.xiaomi.", "com.mi.", "com.mipay.", "com.duokan.", "com.mfashiongallery."),
    "huawei": ("com.huawei.", "com.hicloud.", "com.vmall.", "com.android.hw", "com.android.mediacenter"),
    "honor": ("com.hihonor.", "com.honor."),
    "oplus": (
        "com.coloros.", "com.oplus.", "com.oppo.", "com.heytap.", "com.oneplus.",
        "com.nearme.", "com.realme.", "net.oneplus.", "com.finshell.", "com.redteamobile.",
    ),
    "vivo": ("com.vivo.", "com.bbk.", "com.iqoo.", "com.android.bbk", "com.android.BBK"),
    "google_aosp": (
        "com.google.android.", "com.android.", "org.lineageos.",
        "app.grapheneos.", "org.calyxos.", "org.cyanogenmod.",
    ),
    "nothing": ("com.nothing.",),
    "motorola": ("com.motorola.",),
    "sony": ("com.sonyericsson.", "com.sonymobile.", "com.sony.", "jp.co.sony."),
    "asus": ("com.asus.",),
    "meizu": ("com.meizu.", "com.flyme."),
    "nubia_zte": ("cn.nubia.", "com.nubia.", "com.zte.", "com.redmagic."),
    "lenovo_zui": ("com.zui.", "com.lenovo."),
}

# Packages that must NOT be auto-enriched via same-package heuristics without activity checks
SKIP_PACKAGES = {
    "com.android.vending.billing.InAppBillingService.CLON",
    "com.android.vending.billing.InAppBillingService.COIN",
    "com.android.vending.billing.InAppBillingService.CRAC",
    "com.android.vending.billing.InAppBillingService.LACK",
    "com.android.vending.billing.InAppBillingService.LOCK",
    "com.android.vending.billing.InAppBillingService.LUCK",
    "com.sec.android.app.sbrowser.webapk.w023324fde89e7c5013b28977944493501",
    "com.sec.android.app.sbrowser.webapk.w066d5829b14814f2a2a98c5dd06b54791",
}

# Substrings in activity names that indicate non-launcher / bogus / unrelated entries to ignore
SKIP_ACT_SUBSTRS = (
    "fortnite",
    "recentsactivity",
    "setupwizard",
    "maindummyactivity",
    "fullStackTraceActivity".lower(),
    "webapk.shell_apk",
    "testactivity",
)

# Curated verified OEM system packages (missing from build/catalog.json) -> exact verified catalog drawable
OEM_PKG_MAP = {
    # --- Samsung One UI ---
    "com.samsung.android.alarmclocknew": "generic_clock",
    "com.samsung.android.app.clockpack": "generic_clock",
    "com.samsung.android.app.compass": "generic_compass",
    "com.samsung.android.app.music": "samsung_music",
    "com.samsung.android.app.music.chn": "samsung_music",
    "com.samsung.android.app.myfiles": "generic_files",
    "com.samsung.android.app.sbrowser": "samsung_internet",
    "com.samsung.android.app.settings": "generic_settings",
    "com.samsung.android.app.soundrecorder": "generic_voice_recorder_waves",
    "com.samsung.android.app.weather": "samsung_weather",
    "com.samsung.android.calculator": "generic_calculator_minus_multi_plus_equal",
    "com.samsung.android.camera": "samsung_camera",
    "com.samsung.android.gallery": "generic_gallery",
    "com.samsung.android.incallui": "generic_dialer",
    "com.samsung.android.myfiles": "generic_files",
    "com.samsung.android.onlinevideo": "samsung_video_player",
    "com.samsung.android.settings": "generic_settings",
    "com.samsung.android.shealth": "samsung_health",
    "com.samsung.android.sm": "samsung_device_care",
    "com.samsung.android.weather": "samsung_weather",
    "com.samsung.app.fmradio": "generic_fm_radio",
    "com.samsung.helphub": "samsung_tips",
    "com.samsung.kidsplay": "samsung_kids",
    "com.samsung.music": "samsung_music",
    "com.samsung.vvmapp": "generic_voicemail",
    "com.sec.android.app.clock": "generic_clock",
    "com.sec.android.app.clockpackagechina": "generic_clock",
    "com.sec.android.app.fmradio": "generic_fm_radio",
    "com.sec.android.app.latin.launcher.calendar": "themed_icon_calendar_31",
    "com.sec.android.app.memo": "samsung_notes",
    "com.sec.android.app.snotebook": "samsung_notes",
    "com.sec.android.app.videoplayer": "samsung_video_player",
    "com.sec.android.calendar": "themed_icon_calendar_31",
    "com.sec.android.quickmemo": "samsung_notes",
    "com.sec.android.usermanualwebview": "samsung_tips",
    "com.sec.android.widgetapp.diotek.smemo": "samsung_notes",
    # --- Xiaomi HyperOS / MIUI ---
    "com.duokan.reades": "duokan",
    "com.mi.global.mimover": "mi_mover",
    "com.mi.misupport": "hyperos_services_and_feedback",
    "com.miui.backup.transfer": "mi_mover",
    "com.miui.calendar": "themed_icon_calendar_31",
    "com.miui.clock": "generic_clock",
    "com.miui.fmradio": "generic_fm_radio",
    "com.miui.home": "launcher",
    "com.miui.lockv4": "one_tap_lock_screen",
    "com.miui.miuibbs": "xiaomi_community",
    "com.miui.phone": "generic_dialer",
    "com.miui.securityadd": "gameturbo",
    "com.miui.settings": "generic_settings",
    "com.miui.virtualsim": "oroaming",
    "com.miui.voiceassistProxy": "mi_ai",
    "com.xiaomi.bbs": "xiaomi_community",
    "com.xiaomi.gamecenter.pad": "hyperos_games",
    "com.xiaomi.loan": "mi_finance",
    "com.xiaomi.mitv.phone.tvassistant": "mi_remote",
    "com.xiaomi.notes": "generic_notes",
    "com.xiaomi.settings": "generic_settings",
    "com.xiaomi.skywork.gallery": "generic_gallery",
    "com.xiaomi.xiaoailite": "mi_ai",
    "com.android.mi.email": "generic_email",
    "com.android.mifileexplorer": "hyperos_file_manager",
    # --- Huawei HarmonyOS / EMUI ---
    "com.huawei.android.StkLauncher": "sim_toolkit",
    "com.huawei.android.ds": "cloud",
    "com.huawei.android.remotecontrol": "huawei_findmyphone",
    "com.huawei.bone": "huawei_health",
    "com.huawei.cloud": "cloud",
    "com.huawei.cmh1c.oversea": "huawei_freebuds",
    "com.huawei.fans": "my_huawei",
    "com.huawei.gamecenter": "huawei_gamecenter",
    "com.huawei.global": "vmall",
    "com.huawei.himovie.local": "huawei_video",
    "com.huawei.hisuite": "backup",
    "com.huawei.hnreader": "huawei_reader",
    "com.huawei.hwonekeylock": "one_tap_lock_screen",
    "com.huawei.magnifier": "magnifier",
    "com.huawei.message": "messages",
    "com.huawei.remoteassistant": "huawei_phoneservice",
    "com.huawei.trustspace": "huawei_optimizer",
    "com.huawei.vdrive": "cloud",
    "com.huawei.videoeditor": "video_editor",
    "com.huawei.wings.ota": "huawei_software_update",
    # --- Honor MagicOS ---
    "com.hihonor.android.honorsuite": "device_clone",
    "com.hihonor.devicefinder": "find_my_device_fmd",
    "com.hihonor.devicemanager": "hihonor_systemmanager",
    "com.hihonor.satellite": "satellite",
    "com.hihonor.browser": "browser",
    "com.hihonor.dialer": "generic_dialer",
    "com.hihonor.hidisk": "cloud",
    "com.hihonor.himovie": "video",
    "com.hihonor.music": "honor_music_player",
    "com.hihonor.reader": "books",
    # --- OPPO ColorOS / OnePlus OxygenOS / Realme UI ---
    "com.coloros.bbs": "oppo_community",
    "com.coloros.camera": "generic_camera",
    "com.coloros.findphone.client": "find_my_device_fmd",
    "com.coloros.launcher": "launcher",
    "com.coloros.speechassist": "breeno",
    "com.coloros.videoeditor": "video_editor",
    "com.coloros.wallet": "finshell_wallet",
    "com.coloros.yoli": "oppo_video",
    "com.nearme.browser": "internet_browser",
    "com.nearme.play": "quick_game",
    "com.oneplus.camerb": "generic_camera",
    "com.oneplus.card": "wallet",
    "com.oneplus.clock": "generic_clock",
    "com.oneplus.market": "heytap_app_market",
    "com.oneplus.opbackup": "software_update",
    "com.oneplus.opbugreport": "feedback",
    "com.oneplus.security": "oneplus_phone_manager",
    "com.oneplus.settings": "generic_settings",
    "com.oplus.aiassistant": "breeno",
    "com.oplus.aipaper": "generic_notes",
    "com.oplus.phonemanagerlite": "oneplus_phone_manager",
    "com.oplus.safecenter": "phone_manager",
    "com.oplus.videoeditor": "video_editor",
    "com.oppo.LockNow": "one_tap_lock_screen",
    "com.oppo.alarmclock": "generic_clock",
    "com.oppo.backuprestore": "clone_phone",
    "com.oppo.book": "heytap_reader",
    "com.oppo.calendar": "themed_icon_calendar_31",
    "com.oppo.compass": "generic_compass",
    "com.oppo.filemanager": "generic_files",
    "com.oppo.flashlight": "generic_flashlight",
    "com.oppo.launcher": "launcher",
    "com.oppo.ohome": "smart_home",
    "com.oppo.ota": "software_update",
    "com.oppo.reader": "heytap_reader",
    "com.oppo.speechassist": "breeno",
    "com.oppo.video": "oppo_video",
    "com.oppo.weather": "coloros_weather",
    "com.realme.calculator": "generic_calculator_minus_multi_plus_equal",
    "com.realme.camera": "generic_camera",
    "com.realme.compass": "generic_compass",
    "net.oneplus.camera": "generic_camera",
    "net.oneplus.launcher": "launcher",
    "net.oneplus.music": "oppo_music",
    # --- vivo OriginOS / FuntouchOS / iQOO ---
    "com.bbk.iqoo.feedback": "vivo_feedback",
    "com.iqoo.website.gp": "iqoo_store",
    "com.vivo.alarm": "generic_clock",
    "com.vivo.calendar": "themed_icon_calendar_31",
    "com.vivo.camera": "generic_camera",
    "com.vivo.filemanager": "generic_files",
    "com.vivo.launcher": "launcher",
    "com.vivo.minigamecenter": "vivo_game_space",
    "com.vivo.note": "vivo_notes",
    "com.vivo.remoteplugin": "mi_remote",
    "com.vivo.symmetry": "generic_gallery",
    "com.vivo.video": "video",
    # --- Google Pixel / AOSP / LineageOS / GrapheneOS / CalyxOS ---
    "com.android.FileManager.Activity": "generic_files",
    "com.android.asuscamera": "generic_camera",
    "com.android.backup": "backup",
    "com.android.bips": "generic_printer",
    "com.android.calculator12": "generic_calculator_minus_multi_plus_equal",
    "com.android.camerabq": "generic_camera",
    "com.android.compass": "generic_compass",
    "com.android.customization": "themes",
    "com.android.development": "generic_shell",
    "com.android.dualliststk": "sim_toolkit",
    "com.android.gallery": "generic_gallery",
    "com.android.hisiliconsetting": "generic_settings",
    "com.android.htcdialer": "generic_dialer",
    "com.android.keyguard": "one_tap_lock_screen",
    "com.android.launcherEx": "launcher",
    "com.android.printspooler": "generic_printer",
    "com.android.providers.downloads": "generic_download_arrow",
    "com.android.qrdfileexplorer": "generic_files",
    "com.android.rk": "generic_files",
    "com.android.samsung.downloadpage": "generic_download_arrow",
    "com.android.settings_ex": "generic_settings",
    "com.android.smemo": "generic_notes",
    "com.android.soundrecorder2": "generic_voice_recorder_waves",
    "com.android.stk1": "sim_toolkit",
    "com.android.stkII": "sim_toolkit",
    "com.android.stklauncher": "sim_toolkit",
    "com.android.stklct": "sim_toolkit",
    "com.android.stksim2": "sim_toolkit",
    "com.android.systemmanager": "security",
    "com.android.tv.settings": "generic_settings",
    "com.android.utk": "sim_toolkit",
    "com.android.videoeditor": "video_editor",
    "com.android.voicedialer": "generic_dialer",
    "com.android.wallpaper.livepicker": "google_wallpapers",
    "com.android.wallpaperbackup": "google_wallpapers",
    "com.android.wallpapercropper": "google_wallpapers",
    "com.android.yepvieoplayer": "video",
    "com.google.android.Google.Camera": "generic_camera",
    "com.google.android.GoogleCamera.morphe": "generic_camera",
    "com.google.android.GoogleCameraEgo": "generic_camera",
    "com.google.android.GoogleCameraMOD": "generic_camera",
    "com.google.android.GoogleCameraP3": "generic_camera",
    "com.google.android.GoogleCameraSan": "generic_camera",
    "com.google.android.GoogleCameraX9": "generic_camera",
    "com.google.android.Pixel2ModUrnyx05": "generic_camera",
    "com.google.android.apps.barx": "google_gemini",
    "com.google.android.apps.calculator": "generic_calculator_minus_multi_plus_equal",
    "com.google.android.apps.gmoney": "google_wallet",
    "com.google.android.apps.inputmethod.zhuyin": "gboard",
    "com.google.android.apps.nexuslauncher": "pixel_launcher",
    "com.google.android.apps.recoder": "generic_voice_recorder_waves",
    "com.google.android.apps.restore": "backup",
    "com.google.android.apps.youtube.gaming": "youtube",
    "com.google.android.bluetooth": "bluetooth",
    "com.google.android.browser": "browser",
    "com.google.android.clone": "generic_dialer",
    "com.google.android.finsky": "google_play_store",
    "com.google.android.fmradio": "generic_fm_radio",
    "com.google.android.overlay.modules.documentsui": "generic_files",
    "com.google.android.videoeditor": "video_editor",
    "com.google.android.voicesearch": "google_assistant",
    "com.google.android.youtube.tvkids": "youtube",
    "org.cyanogenmod.theme.chooser2": "themes",
    # --- Nothing OS ---
    "com.nothing.calculator": "generic_calculator_minus_multi_plus_equal",
    "com.nothing.recorder": "nothing_recorder",
    "com.nothing.wallpaper": "nothing_wallpapers",
    "com.nothing.wallpapersstub": "nothing_wallpapers",
    # --- Motorola ---
    "com.motorola.MotGallery3": "generic_gallery",
    "com.motorola.actions": "moto",
    "com.motorola.blur.conversations": "messages",
    "com.motorola.blur.email": "generic_email",
    "com.motorola.blur.messaging": "messages",
    "com.motorola.blur.music": "music",
    "com.motorola.calendar": "themed_icon_calendar_31",
    "com.motorola.cameraone_1": "generic_camera",
    "com.motorola.ccc": "software_update",
    "com.motorola.filemanager": "generic_files",
    "com.motorola.fmradio": "generic_fm_radio",
    "com.motorola.gallery": "generic_gallery",
    "com.motorola.gamehub": "moto_gametime",
    "com.motorola.health": "generic_heart",
    "com.motorola.motocare": "moto_device_help",
    "com.motorola.motoemail": "generic_email",
    "com.motorola.motofmradio": "generic_fm_radio",
    "com.motorola.motomovershortcut": "moto_migrate",
    "com.motorola.personalize": "themes",
    "com.motorola.phone": "generic_dialer",
    "com.motorola.vvm": "generic_voicemail",
    # --- Sony Xperia ---
    "com.sony.nfx.app.calendar": "themed_icon_calendar_31",
    "com.sony.nfx.app.email": "generic_email",
    "com.sony.snei.mu.phone": "sony_music",
    "com.sony.walkman.mediaplayers": "sony_music",
    "com.sonyericsson.androidapp.lunarcalendar": "themed_icon_calendar_31",
    "com.sonyericsson.androidapp.recorder": "generic_voice_recorder_waves",
    "com.sonyericsson.calendar": "themed_icon_calendar_31",
    "com.sonyericsson.notes": "generic_notes",
    "com.sonymobile.browser": "browser",
    "com.sonymobile.cta": "security",
    "com.sonymobile.notes": "generic_notes",
    "com.sonymobile.smartoptimizer": "security",
    # --- ASUS ZenUI ---
    "com.asus.android.fmradio": "generic_fm_radio",
    "com.asus.browser": "browser",
    "com.asus.calendar.watchcalendar": "themed_icon_calendar_31",
    "com.asus.email": "generic_email",
    "com.asus.ephoto": "asus_gallery",
    "com.asus.filemanages": "asus_file_manager",
    "com.asus.fmradio": "generic_fm_radio",
    "com.asus.message": "messages",
    "com.asus.music": "music",
    "com.asus.quickmemo": "generic_notes",
    "com.asus.systemupdate": "software_update",
    "com.asus.task": "tasks",
    # --- Meizu Flyme ---
    "com.meizu.backup": "backup",
    "com.meizu.feedback": "feedback",
    "com.meizu.flyme.calendar": "themed_icon_calendar_31",
    "com.meizu.flyme.dsgame": "generic_games",
    "com.meizu.flyme.find": "find_my_device_fmd",
    "com.meizu.flyme.flymebbs": "generic_browser",
    "com.meizu.flyme.gamecenter": "generic_games",
    "com.meizu.flyme.mall": "app_market",
    "com.meizu.flyme.scanner": "scanner",
    "com.meizu.flyme.toolbox": "generic_compass",
    "com.meizu.flyme.update": "software_update",
    "com.meizu.flyme.wallet": "wallet",
    "com.meizu.media.ebook": "books",
    "com.meizu.mzbbs": "generic_browser",
    "com.meizu.mznfcpay": "wallet",
    "com.meizu.net.pedometer": "generic_heart",
    "com.meizu.notes": "generic_notes",
    "com.meizu.smarthome": "smart_home",
    "com.meizu.store": "app_market",
    # --- Nubia RedMagic / ZTE MyOS ---
    "cn.nubia.browser": "browser",
    "cn.nubia.calculator2.preset": "generic_calculator_minus_multi_plus_equal",
    "cn.nubia.calendar.preset": "themed_icon_calendar_31",
    "cn.nubia.control": "mi_remote",
    "cn.nubia.email": "generic_email",
    "cn.nubia.fmradio.preset": "generic_fm_radio",
    "cn.nubia.mms": "messages",
    "cn.nubia.music.preset": "music",
    "cn.nubia.neostore": "app_market",
    "cn.nubia.scanner": "scanner",
    "cn.nubia.thememanager": "themes",
    "cn.nubia.v5light.preset": "generic_flashlight",
    "cn.nubia.video": "video",
    "cn.nubia.weather": "weather",
    "com.zte.backup.mmi": "backup",
    "com.zte.halo.app": "ai",
    "com.zte.mf.dialer": "generic_dialer",
    "com.zte.smarthome.abroad": "zte_smart_home",
    "com.zte.zdm": "software_update",
    "com.zte.ztelocknow": "one_tap_lock_screen",
    # --- Lenovo ZUI ---
    "com.lenovo.FileBrowser": "generic_files",
    "com.lenovo.FileBrowser.Pad": "generic_files",
    "com.lenovo.StkSelection": "sim_toolkit",
    "com.lenovo.android.calendar": "themed_icon_calendar_31",
    "com.lenovo.anyshare.gpt": "shareit",
    "com.lenovo.app.Calendar": "themed_icon_calendar_31",
    "com.lenovo.browser": "browser",
    "com.lenovo.calculator": "generic_calculator_minus_multi_plus_equal",
    "com.lenovo.calendar": "themed_icon_calendar_31",
    "com.lenovo.calendar2": "themed_icon_calendar_31",
    "com.lenovo.calendar_row": "themed_icon_calendar_31",
    "com.lenovo.camera": "generic_camera",
    "com.lenovo.compass": "generic_compass",
    "com.lenovo.ee.legionspace": "generic_games",
    "com.lenovo.email": "generic_email",
    "com.lenovo.fm": "generic_fm_radio",
    "com.lenovo.gallery": "generic_gallery",
    "com.lenovo.gameworldphone": "generic_games",
    "com.lenovo.launcher": "launcher",
    "com.lenovo.legionzone": "generic_games",
    "com.lenovo.leos.cloud.sync": "cloud",
    "com.lenovo.lfh.smartscanner": "scanner",
    "com.lenovo.music": "music",
    "com.lenovo.office": "documents",
    "com.lenovo.ota": "software_update",
    "com.lenovo.recorder": "generic_voice_recorder_waves",
    "com.lenovo.security": "security",
    "com.lenovo.themecenter": "themes",
    "com.lenovo.video": "video",
    "com.lenovo.videoplayer": "video",
    "com.zui.browser": "browser",
    "com.zui.clone": "phone_clone",
    "com.zui.email": "generic_email",
    "com.zui.launcher": "launcher",
    "com.zui.mms": "messages",
    "com.zui.safecenter": "security",
}

# Verified real OEM system-app components (modern HyperOS / MagicOS / ColorOS / OriginOS / Flyme / AOSP / etc.)
VERIFIED_OEM_SEEDS = {
    # Honor MagicOS
    "ComponentInfo{com.hihonor.calendar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.hihonor.calendar/com.hihonor.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.hihonor.contacts/com.android.contacts.activities.DialtactsActivity}": "generic_dialer",
    "ComponentInfo{com.hihonor.contacts/com.android.contacts.activities.PeopleActivity}": "generic_contacts",
    "ComponentInfo{com.hihonor.dialer/com.android.contacts.activities.DialtactsActivity}": "generic_dialer",
    "ComponentInfo{com.hihonor.browser/com.hihonor.browser.Main2Activity}": "browser",
    "ComponentInfo{com.hihonor.browser/com.honor.browser.Main2Activity}": "browser",
    "ComponentInfo{com.hihonor.hidisk/com.hihonor.hidisk.filemanager.FileManager}": "honor_files",
    "ComponentInfo{com.hihonor.himovie/com.hihonor.himovie.ui.MainActivity}": "video",
    "ComponentInfo{com.hihonor.music/com.hihonor.music.MainActivity}": "honor_music_player",
    "ComponentInfo{com.hihonor.reader/com.hihonor.reader.MainActivity}": "books",
    # Huawei HarmonyOS / EMUI
    "ComponentInfo{com.huawei.contacts/com.android.contacts.activities.DialtactsActivity}": "generic_dialer",
    "ComponentInfo{com.huawei.contacts/com.android.contacts.activities.PeopleActivity}": "generic_contacts",
    "ComponentInfo{com.huawei.calendar/com.huawei.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.huawei.himovie/com.huawei.himovie.ui.MainActivity}": "huawei_video",
    # Xiaomi HyperOS / MIUI
    "ComponentInfo{com.xiaomi.calendar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.xiaomi.calendar/com.xiaomi.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.miui.gallery/com.miui.gallery.activity.HomePageActivity}": "generic_gallery",
    "ComponentInfo{com.android.contacts/com.android.contacts.activities.TwelveKeyDialer}": "generic_dialer",
    "ComponentInfo{com.android.contacts/com.android.contacts.activities.PeopleActivity}": "generic_contacts",
    "ComponentInfo{com.android.fileexplorer/com.android.fileexplorer.FileExplorerTabActivity}": "hyperos_file_manager",
    "ComponentInfo{com.android.thememanager/com.android.thememanager.ThemeResourceTabActivity}": "miui_themes_store",
    "ComponentInfo{com.android.updater/com.android.updater.MainActivity}": "software_update",
    # OPPO ColorOS / OnePlus OxygenOS / Realme UI
    "ComponentInfo{com.coloros.calendar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.coloros.calendar/com.coloros.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.oplus.calendar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.oplus.calendar/com.oplus.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.oneplus.calendar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.oplus.dialer/com.android.dialer.DialtactsActivity}": "generic_dialer",
    "ComponentInfo{com.oplus.camera/com.oplus.camera.Camera}": "generic_camera",
    "ComponentInfo{com.coloros.gallery3d/com.coloros.gallery3d.app.MainActivity}": "oppo_photos",
    # vivo OriginOS / FuntouchOS / iQOO (verified from live OriginOS device dump)
    "ComponentInfo{com.android.BBKClock/com.android.BBKClock.Timer}": "generic_clock",
    "ComponentInfo{com.android.bbk.lockscreen3/com.android.bbk.lockscreen3.LockScreenActivity}": "vivo_lock",
    "ComponentInfo{com.android.bbkcalculator/com.android.bbkcalculator.Calculator}": "generic_calculator_minus_multi_plus_equal",
    "ComponentInfo{com.android.bbkmusic/com.android.bbkmusic.WidgetToTrackActivity}": "music",
    "ComponentInfo{com.android.bbksoundrecorder/com.android.activity.ReclistActivity}": "generic_voice_recorder_waves",
    "ComponentInfo{com.android.camera/com.android.camera.CameraActivity}": "generic_camera",
    "ComponentInfo{com.android.contacts/com.android.contacts.DialtactsContactsEntryActivity}": "generic_contacts",
    "ComponentInfo{com.android.contacts/com.android.dialer.TwelveKeyDialer}": "generic_dialer",
    "ComponentInfo{com.android.filemanager/com.android.filemanager.FileManagerActivity}": "generic_files",
    "ComponentInfo{com.bbk.appstore/com.bbk.appstore.ui.AppStore}": "vivo_app_store",
    "ComponentInfo{com.bbk.calendar/com.bbk.calendar.MainActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.bbk.theme/com.bbk.theme.Theme}": "themes_by_vivo",
    "ComponentInfo{com.iqoo.secure/com.iqoo.secure.MainActivity}": "imanager",
    "ComponentInfo{com.vivo.Tips/com.vivo.Tips.MainActivity}": "vivo_tips",
    "ComponentInfo{com.vivo.ai.copilot/com.vivo.ai.copilot.transfer.EmptyLauncherActivity}": "vivo_bluelm_copilot",
    "ComponentInfo{com.vivo.browser/com.vivo.browser.BrowserActivity}": "vivo_browser",
    "ComponentInfo{com.vivo.compass/com.vivo.compass.CalibrationActivity}": "generic_compass",
    "ComponentInfo{com.vivo.easyshare/com.vivo.easyshare.activity.SplashScreenActivity}": "easyshare",
    "ComponentInfo{com.vivo.email/com.vivo.email.activity.Welcome}": "vivo_email",
    "ComponentInfo{com.vivo.gallery/com.android.gallery3d.vivo.GalleryTabActivity}": "generic_gallery",
    "ComponentInfo{com.vivo.game/com.vivo.game.ui.LogoActivity}": "vivo_game_space",
    "ComponentInfo{com.vivo.health/com.vivo.health.main.activity.GuideActivity}": "vivo_health",
    "ComponentInfo{com.vivo.smartremote/com.vivo.smartremote.ui.MainActivity}": "mi_remote",
    "ComponentInfo{com.vivo.space/com.vivo.space.ui.LogoActivity}": "vivo_com",
    "ComponentInfo{com.vivo.symmetry/com.vivo.symmetry.launch.SplashActivity}": "generic_gallery",
    "ComponentInfo{com.vivo.translator/com.vivo.translator.view.activity.MainActivity}": "vivo_translator",
    "ComponentInfo{com.vivo.vhome/com.vivo.vhome.ui.VHomeActivity}": "vivo_jovi_inlife",
    "ComponentInfo{com.vivo.vtouch/com.wibo.bigbang.ocr.ui.SplashActivity}": "vivo_jovi_scan",
    "ComponentInfo{com.vivo.wallet/com.vivo.wallet.StartPageActivity}": "vivo_wallet",
    "ComponentInfo{com.vivo.weather/com.vivo.weather.WeatherMain}": "vivo_weather",
    # Meizu Flyme (verified incl. Meizu 21 Pro Flyme 11 launcher.xml dump)
    "ComponentInfo{com.meizu.flyme.calendar/com.meizu.flyme.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.meizu.flyme.calendar/com.meizu.flyme.calendar.module.main.MainActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.android.calendar/com.meizu.flyme.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.android.alarmclock/com.meizu.flyme.alarmclock.DeskClock}": "generic_clock",
    "ComponentInfo{com.android.browser/com.android.browser.BrowserLaunchActivity}": "browser",
    "ComponentInfo{com.flyme.meizu.store/com.meizu.store.splash.SplashActivity}": "app_market",
    "ComponentInfo{com.flyme.videoclips/com.flyme.videoclips.activity.HomeWeexActivity}": "video_editor",
    "ComponentInfo{com.meizu.filemanager/com.meizu.flyme.filemanager.activity.HomeActivity}": "generic_files",
    "ComponentInfo{com.meizu.flyme.flymebbs/com.meizu.myplus.ui.splash.SplashActivity}": "generic_browser",
    "ComponentInfo{com.meizu.flyme.gamecenter/com.meizu.flyme.gamecenter.activity.GameMainActivity}": "generic_games",
    "ComponentInfo{com.meizu.media.camera/com.meizu.media.camera.CameraLauncher}": "generic_camera",
    "ComponentInfo{com.meizu.media.music/com.meizu.media.music.MusicActivity}": "meizu_music",
    "ComponentInfo{com.meizu.media.video/com.meizu.media.video.VideoMainActivity}": "video",
    "ComponentInfo{com.meizu.mznfcpay/com.meizu.mznfcpay.homepage.HomeActivity}": "wallet",
    "ComponentInfo{com.meizu.smarthome/com.meizu.smarthome.MainActivity}": "smart_home",
    # Samsung One UI
    "ComponentInfo{com.samsung.android.calendar/com.samsung.android.app.calendar.activity.MainActivity}": "themed_icon_calendar_31",
    "ComponentInfo{com.samsung.android.calendar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    # Nothing OS
    "ComponentInfo{com.nothing.camera/com.nothing.camera.CameraActivity}": "nothing_camera",
    "ComponentInfo{com.nothing.gallery/com.nothing.gallery.MainActivity}": "nothing_gallery",
    "ComponentInfo{com.nothing.weather/com.nothing.weather.MainActivity}": "nothing_weather",
    "ComponentInfo{com.nothing.soundrecorder/com.nothing.soundrecorder.MainActivity}": "nothing_recorder",
    # LineageOS / GrapheneOS / CalyxOS / AOSP
    "ComponentInfo{org.lineageos.etar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{org.calyxos.etar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
    "ComponentInfo{ws.xsoh.etar/com.android.calendar.AllInOneActivity}": "themed_icon_calendar_31",
}

# Verified OEM & major calendar components guaranteed to get dynamic <calendar prefix="themed_icon_calendar_" />
VERIFIED_CALENDAR_SEEDS = [
    # Google / AOSP / LineageOS / CalyxOS / GrapheneOS / Etar
    "ComponentInfo{com.google.android.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.google.android.calendar/com.android.calendar.LaunchActivity}",
    "ComponentInfo{com.android.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.android.calendar/com.android.calendar.homepage.AllInOneActivity}",
    "ComponentInfo{com.android.calendar/com.android.calendar.LaunchActivity}",
    "ComponentInfo{com.android.calendar/com.android.calendar.SplashActivity}",
    "ComponentInfo{com.android.calendar/com.android.calendar.MonthActivity}",
    "ComponentInfo{com.android.calendar/com.android.calendar.AgendaActivity}",
    "ComponentInfo{com.android.calendar.go/com.android.calendar.go.homepage.AllInOneActivity}",
    "ComponentInfo{org.lineageos.etar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{org.calyxos.etar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{ws.xsoh.etar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.crdroid.etar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.libremobileos.etar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{org.leafos.etar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{foundation.e.calendar/com.android.calendar.AllInOneActivity}",
    # Samsung One UI
    "ComponentInfo{com.samsung.android.calendar/com.samsung.android.app.calendar.activity.MainActivity}",
    "ComponentInfo{com.samsung.android.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.samsung.android.calendar/com.samsung.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.samsung.android.calendar/com.samsung.android.calendar.main.MainActivity}",
    "ComponentInfo{com.sec.android.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.sec.android.app.latin.launcher.calendar/com.sec.android.app.latin.launcher.calendar.Launcher}",
    # Xiaomi HyperOS / MIUI
    "ComponentInfo{com.xiaomi.calendar/com.android.calendar.homepage.AllInOneActivity}",
    "ComponentInfo{com.xiaomi.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.xiaomi.calendar/com.xiaomi.calendar.AllInOneActivity}",
    "ComponentInfo{com.miui.calendar/com.miui.calendar.MainActivity}",
    "ComponentInfo{com.mi.calendar.agenda/com.icalendar.os.activity.SplashScreenActivity}",
    "ComponentInfo{com.mi.calendar.agenda/com.mi.calendar.agenda.activity.SplashhhhActivity}",
    # Huawei HarmonyOS / EMUI
    "ComponentInfo{com.huawei.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.huawei.calendar/com.huawei.calendar.AllInOneActivity}",
    # Honor MagicOS
    "ComponentInfo{com.hihonor.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.hihonor.calendar/com.hihonor.calendar.AllInOneActivity}",
    # OPPO ColorOS / OnePlus OxygenOS / Realme UI
    "ComponentInfo{com.coloros.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.coloros.calendar/com.coloros.calendar.AllInOneActivity}",
    "ComponentInfo{com.coloros.calendar/com.coloros.calendar.MainActivity}",
    "ComponentInfo{com.oplus.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.oplus.calendar/com.oplus.calendar.AllInOneActivity}",
    "ComponentInfo{com.oneplus.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.oneplus.calendar/com.oneplus.calendar.MainActivity}",
    "ComponentInfo{com.oppo.calendar/com.oppo.calendar.activity.CalendarActivity}",
    # vivo OriginOS / FuntouchOS / iQOO
    "ComponentInfo{com.bbk.calendar/com.bbk.calendar.MainActivity}",
    "ComponentInfo{com.vivo.calendar/com.vivo.calendar.MainActivity}",
    # Meizu Flyme
    "ComponentInfo{com.meizu.flyme.calendar/com.meizu.flyme.calendar.AllInOneActivity}",
    "ComponentInfo{com.meizu.flyme.calendar/com.meizu.flyme.calendar.module.main.MainActivity}",
    "ComponentInfo{com.android.calendar/com.meizu.flyme.calendar.AllInOneActivity}",
    "ComponentInfo{com.android.calendar/com.meizu.flyme.calendar.module.main.AllInOneActivity}",
    "ComponentInfo{com.android.calendar/com.meizu.flyme.calendar.module.main.MainActivity}",
    # Motorola
    "ComponentInfo{com.motorola.cn.calendar/com.motorola.cn.calendar.AllInOneActivity}",
    "ComponentInfo{com.motorola.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.motorola.calendar/com.motorola.calendar.LaunchActivity}",
    # Sony Xperia
    "ComponentInfo{com.sonymobile.calendar/com.sonymobile.calendar.LaunchActivity}",
    "ComponentInfo{com.sonyericsson.calendar/com.sonyericsson.calendar.monthview.MonthViewActivity}",
    "ComponentInfo{com.sonyericsson.androidapp.lunarcalendar/com.sonyericsson.androidapp.lunarcalendar.CalendarActivity}",
    "ComponentInfo{com.sony.nfx.app.calendar/com.android.calendar.AllInOneActivity}",
    # ASUS ZenUI
    "ComponentInfo{com.asus.calendar/com.android.calendar.AllInOneActivity}",
    "ComponentInfo{com.asus.calendar.watchcalendar/com.asus.calendar.watchcalendar.LaunchActivity}",
    # Nubia RedMagic / ZTE MyOS
    "ComponentInfo{cn.nubia.calendar.preset/cn.nubia.calendar.AllInOneActivity}",
    "ComponentInfo{cn.nubia.calendar.preset/cn.nubia.calendar.CTAStartActivity}",
    # Lenovo ZUI
    "ComponentInfo{com.zui.calendar/com.zui.calendar.AllInOneActivity}",
    "ComponentInfo{com.zui.calendar/com.zui.calendar.MainActivity}",
    "ComponentInfo{com.lenovo.calendar/com.lenovo.calendar.AllInOneActivity}",
    "ComponentInfo{com.lenovo.calendar/com.lenovo.calendar.SplashActivity}",
    "ComponentInfo{com.lenovo.android.calendar/com.lenovo.android.calendar.SplashActivity}",
    "ComponentInfo{com.lenovo.app.Calendar/com.lenovo.app.Calendar.MonthActivityNew}",
    "ComponentInfo{com.lenovo.calendar2/com.lenovo.calendar2.SplashActivity}",
    "ComponentInfo{com.lenovo.calendar_row/com.lenovo.calendar_row.SplashActivity}",
    # Transsion / Tecno / Infinix / Itel
    "ComponentInfo{com.transsion.calendar/com.android.calendar.AllInOneActivity}",
]


def classify_oem(pkg: str):
    for oem, prefs in OEMS.items():
        if any(pkg.startswith(p) for p in prefs):
            return oem
    return None


def norm_comp(c: str):
    c = (c or "").strip()
    if c.startswith("ComponentInfo{{"):
        c = "ComponentInfo{" + c[len("ComponentInfo{{"):]
    m = COMP_RE.match(c)
    if not m:
        return None
    pkg, act = m.groups()
    if act.startswith("."):
        act = pkg + act
    if any(ch in pkg or ch in act for ch in ("/", ":", "\\", " ", "{", "}")):
        return None
    if len(pkg) < 4 or "." not in pkg:
        return None
    return f"ComponentInfo{{{pkg}/{act}}}", pkg, act


def private_packages():
    p = ROOT / "custom" / "overrides_private.json"
    if not p.exists():
        return set()
    return set(json.loads(p.read_text(encoding="utf-8")).keys())


def disambiguate_activity(pkg: str, act: str, default_drawable: str):
    """Handle multi-activity OEM system packages accurately so Phone != Contacts, Camera != Gallery, etc."""
    al = act.lower()
    pl = pkg.lower()

    if any(sub in al for sub in SKIP_ACT_SUBSTRS):
        return None

    # Combined Camera + Gallery packages (e.g. com.zui.cameragallery)
    if pkg == "com.zui.cameragallery":
        cls = al.rsplit(".", 1)[-1]
        if "gallery" in cls:
            return "generic_gallery"
        if "camera" in cls:
            return "generic_camera"
        return None

    # Combined Contacts + Dialer packages across OEMs
    if any(k in pl for k in ("contacts", "ideafriend", "blur")) and not pl.endswith(("email", "messaging", "conversations", "music", "news")):
        if any(k in al for k in ("dial", "twelvekey", "calllog", "speeddial", "phoneactivity", "callactivity")):
            return "nubia_phone" if pl.startswith("cn.nubia.") else "generic_dialer"
        if any(k in al for k in ("people", "contact", "identities")):
            if pl.startswith("cn.nubia."):
                return "nubia_contacts"
            if pl.startswith("com.samsung."):
                return "samsung_contacts"
            return "generic_contacts"
        if pl == "com.motorola.blur":
            if "alarm" in al or "clock" in al:
                return "generic_clock"
            return None

    # AOSP Music sometimes houses MovieListActivity
    if pkg == "com.android.music":
        if "movie" in al or "video" in al:
            return "video"
        return "music"

    # SystemUI shortcuts (flashlight vs one-tap lock; skip Recents)
    if pkg == "com.android.systemui":
        if "lock" in al:
            return "one_tap_lock_screen"
        if "torch" in al or "flash" in al:
            return "generic_flashlight"
        return None

    # Google QuickSearchBox (Search vs Assistant vs Lens)
    if pkg == "com.google.android.googlequicksearchbox":
        if "opa" in al or "assistant" in al:
            return "google_assistant"
        if "lens" in al:
            return "google_lens"
        if "voice" in al:
            return "google_assistant"
        return "google"

    # Google Play Services
    if pkg == "com.google.android.gms":
        if "settings" in al:
            return "google"
        return None

    # MIUI Security Center / SecurityAdd (Game Turbo vs Cleaner vs Security)
    if pkg in ("com.miui.securitycenter", "com.miui.securityadd"):
        if "gamebooster" in al:
            return "gameturbo"
        if "clean" in al:
            return "hyperos_cleaner"
        return "hyperos_security_manager"

    # Nubia Launcher bundles CleanUpIcon shortcut
    if pkg == "cn.nubia.launcher":
        if "cleanup" in al:
            return "zte_cleanup"
        return "launcher"

    # Avoid propagating broken third-party mis-mappings from catalog on same-pkg enrichment
    BAD_PROPAGATE = {"apple_music", "yandex_mail", "camera_fv_5", "realme_store", "vivo_themes", "v_appstore", "allsaints_music", "jiocinema", "generic_player"}
    if default_drawable in BAD_PROPAGATE:
        if "music" in pl:
            return "music"
        if "video" in pl:
            return "video"
        if "gallery" in pl:
            return "generic_gallery"
        if "email" in pl or "mail" in pl:
            return "generic_email"
        return None

    return default_drawable


def pick_pkg_drawable(pkg: str, drawables: set, icons: dict):
    """Choose the best representative drawable for an OEM package already in catalog.json."""
    # Prefer Lawnicons source over Arcticons, and avoid obviously mismatched drawables
    BAD = {"apple_music", "yandex_mail", "camera_fv_5", "allsaints_music", "jiocinema", "vsmart_calendar", "morphe", "braille_de", "developerwidget"}
    pool = [d for d in sorted(drawables) if d not in BAD] or sorted(drawables)
    # Prefer exact OEM-named or Lawnicons glyph
    def rank(d):
        src = icons.get(d, {}).get("source", "")
        is_lawn = 0 if src == "lawnicons" else 1
        is_generic = 1 if d.startswith("generic_") else 0
        return (is_lawn, is_generic, d)
    return sorted(pool, key=rank)[0]


def iter_lookup_xmls():
    files = [
        SCRATCH / "lawn" / "lawnicons-develop" / "app" / "assets" / "appfilter.xml",
        SCRATCH / "arc" / "Arcticons-main" / "app" / "src" / "main" / "assets" / "appfilter.xml",
        SCRATCH / "arc" / "Arcticons-main" / "newicons" / "appfilter.xml",
    ]
    files += sorted((ROOT / "third_party" / "appfilters").glob("*.xml"))
    if CACHE.exists():
        files += sorted(CACHE.glob("*.xml"))
    return [f for f in files if f.exists()]


def cmd_fetch():
    CACHE.mkdir(parents=True, exist_ok=True)

    def fetch_one(item):
        name, repo, branches, paths = item
        dst = CACHE / f"{name}.xml"
        if dst.exists() and dst.stat().st_size > 1000:
            return f"cached  {name:20s} {dst.stat().st_size:>9d} B"
        for br in branches:
            for p in paths:
                url = f"https://raw.githubusercontent.com/{repo}/{br}/{p}"
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                    data = urllib.request.urlopen(req, timeout=12).read()
                    if len(data) > 500 and b"<" in data[:200]:
                        dst.write_bytes(data)
                        return f"fetched {name:20s} {len(data):>9d} B  ({repo}@{br})"
                except Exception:
                    pass
        return f"FAILED  {name:20s} ({repo})"

    with ThreadPoolExecutor(10) as ex:
        for line in ex.map(fetch_one, LOOKUP_REPOS):
            print(line, flush=True)


def load_base_components(cat_icons: dict):
    """Load base Lawnicons + Arcticons components so build() is 100% idempotent even after coverage.py merges."""
    base = {}
    base_xmls = [
        SCRATCH / "lawn" / "lawnicons-develop" / "app" / "assets" / "appfilter.xml",
        SCRATCH / "arc" / "Arcticons-main" / "app" / "src" / "main" / "assets" / "appfilter.xml",
        SCRATCH / "arc" / "Arcticons-main" / "newicons" / "appfilter.xml",
    ]
    for p in base_xmls:
        if not p.exists():
            continue
        try:
            tree = etree.parse(str(p), etree.XMLParser(recover=True, remove_comments=True, huge_tree=True))
        except Exception:
            continue
        root = tree.getroot()
        if root is None:
            continue
        for el in root.iter("item"):
            r = norm_comp(el.get("component"))
            d = (el.get("drawable") or "").strip().replace("-", "_")
            if not r or not d:
                continue
            nc = r[0]
            if nc not in base:
                # resolve canonical catalog drawable if renamed, else keep if in cat_icons
                if d in cat_icons:
                    base[nc] = d
    return base


def build_data():
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    cat_icons = cat["icons"]
    cat_comps = cat["components"]
    base_comps = load_base_components(cat_icons)
    # Fall back to cat_comps only if scratch checkouts aren't present
    if not base_comps:
        base_comps = cat_comps
    priv = private_packages()

    # Verify all hardcoded drawables exist in catalog.json
    missing_refs = sorted(
        {d for d in list(OEM_PKG_MAP.values()) + list(VERIFIED_OEM_SEEDS.values()) if d not in cat_icons}
    )
    if missing_refs:
        raise SystemExit(f"ERROR: target drawables missing from catalog.json: {missing_refs}")
    for day in range(1, 32):
        if f"themed_icon_calendar_{day}" not in cat_icons:
            raise SystemExit(f"ERROR: missing themed_icon_calendar_{day} in catalog.json")

    cat_by_pkg = {}
    for c, d in base_comps.items():
        r = norm_comp(c)
        if r:
            cat_by_pkg.setdefault(r[1], set()).add(d)
    # Include catalog drawable names for packages in base_comps whose drawables were suffixed/normalized
    for c, d in cat_comps.items():
        if c in base_comps:
            r = norm_comp(c)
            if r:
                cat_by_pkg.setdefault(r[1], set()).add(d)

    extra_mappings = {}
    calendars_set = set()

    # 1. Seed verified dynamic calendars + ensure static fallback in extra_mappings if not in base
    for c in VERIFIED_CALENDAR_SEEDS:
        r = norm_comp(c)
        if not r:
            continue
        nc, pkg, _act = r
        if pkg in priv:
            continue
        calendars_set.add(nc)
        if nc not in base_comps:
            extra_mappings[nc] = "themed_icon_calendar_31"

    # 2. Seed verified modern OEM system components
    for c, d in VERIFIED_OEM_SEEDS.items():
        r = norm_comp(c)
        if not r:
            continue
        nc, pkg, _act = r
        if pkg in priv or nc in base_comps:
            continue
        extra_mappings[nc] = d

    # 3. Mine all local + cached appfilter.xml files
    for xml_path in iter_lookup_xmls():
        try:
            tree = etree.parse(
                str(xml_path),
                etree.XMLParser(recover=True, remove_comments=True, huge_tree=True),
            )
        except Exception:
            continue
        root = tree.getroot()
        if root is None:
            continue

        # 3a. Dynamic <calendar> tags (all apps, normalized, excluding private)
        for el in root.iter("calendar"):
            r = norm_comp(el.get("component"))
            if not r:
                continue
            nc, pkg, _act = r
            if pkg in priv:
                continue
            calendars_set.add(nc)
            if nc not in base_comps and nc not in extra_mappings:
                extra_mappings[nc] = "themed_icon_calendar_31"

        # 3b. OEM <item> entries
        for el in root.iter("item"):
            r = norm_comp(el.get("component"))
            if not r:
                continue
            nc, pkg, act = r
            if pkg in priv or pkg in SKIP_PACKAGES:
                continue
            oem = classify_oem(pkg)
            if not oem:
                continue
            if nc in base_comps or nc in extra_mappings:
                continue

            # Tier 2: curated missing OEM system package
            if pkg in OEM_PKG_MAP:
                target = disambiguate_activity(pkg, act, OEM_PKG_MAP[pkg])
                if target and target in cat_icons:
                    extra_mappings[nc] = target
                    if target == "themed_icon_calendar_31":
                        calendars_set.add(nc)
                continue

            # Special multi-activity package not in OEM_PKG_MAP
            if pkg == "com.zui.cameragallery":
                target = disambiguate_activity(pkg, act, "")
                if target and target in cat_icons:
                    extra_mappings[nc] = target
                continue

            # Tier 1: same-package verified activity alias enrichment
            if pkg in cat_by_pkg:
                rep = pick_pkg_drawable(pkg, cat_by_pkg[pkg], cat_icons)
                target = disambiguate_activity(pkg, act, rep)
                if target and target in cat_icons:
                    extra_mappings[nc] = target
                    if "calendar" in pkg.lower() and "themed_icon_calendar_" in target:
                        calendars_set.add(nc)

    # Also promote existing base OEM calendar components to dynamic calendars
    for c, d in base_comps.items():
        r = norm_comp(c)
        if not r:
            continue
        nc, pkg, _act = r
        if pkg in priv:
            continue
        if classify_oem(pkg) and ("calendar" in pkg.lower() or pkg.endswith(".etar")):
            if d in ("calendar", "calendar_31", "google_calendar", "calendar_google_31") or d.startswith("themed_icon_calendar_"):
                calendars_set.add(nc)

    calendars = [
        {"component": c, "prefix": "themed_icon_calendar_"}
        for c in sorted(calendars_set)
    ]
    return {
        "extra_mappings": dict(sorted(extra_mappings.items())),
        "calendars": calendars,
    }, cat, base_comps


CUSTOM_OUT_JSON = ROOT / "custom" / "oem_systems.json"

# Custom OEM glyphs drawn in tools/glyphs_oem.py (22 SVGs in custom/<name>.svg)
CUSTOM_OEM_GLYPH_PKGS = {
    "com.hihonor.appmarket": "honor_app_market",
    "com.hihonor.android.thememanager": "honor_themes",
    "com.huawei.hisuite": "huawei_hisuite",
    "com.mipay.wallet": "xiaomi_wallet",
    "com.xiaomi.scanner": "xiaomi_scanner",
    "com.miui.notes": "miui_notes",
    "com.xiaomi.notes": "miui_notes",
    "com.miui.compass": "miui_compass",
    "com.miui.fm": "miui_fm_radio",
    "com.miui.fmradio": "miui_fm_radio",
    "com.coloros.videoeditor": "coloros_soloop",
    "com.oplus.videoeditor": "coloros_soloop",
    "com.oplus.games": "oplus_games",
    "com.oplus.gamespace": "oplus_games",
    "com.coloros.filemanager": "coloros_files",
    "com.coloros.note": "coloros_notes",
    "com.oplus.aipaper": "coloros_notes",
    "com.coloros.calculator": "coloros_calc",
    "com.realme.calculator": "coloros_calc",
    "com.coloros.screenrecorder": "coloros_screenrec",
    "com.oneplus.deskclock": "oneplus_clock",
    "com.oneplus.clock": "oneplus_clock",
    "net.oneplus.deskclock": "oneplus_clock",
    "com.android.VideoPlayer": "vivo_ivideo",
    "com.meizu.flyme.flymebbs": "meizu_community",
    "com.meizu.mzbbs": "meizu_community",
    "com.meizu.smarthome": "meizu_lipro",
    "com.motorola.camera3": "moto_camera3",
    "com.asus.calculator": "asus_calc",
    "com.asus.deskclock": "asus_clock",
    "com.asus.soundrecorder": "asus_recorder",
}

# Verified broken/wrong-OEM mappings in catalog.json fixed cleanly via custom/oem_systems.json
CATALOG_OEM_FIX_PKGS = {
    "com.meizu.mstore": "app_market",               # catalog wrongly mapped to realme_store
    "com.meizu.customizecenter": "themes",          # catalog wrongly mapped to vivo_themes
    "com.meizu.media.gallery": "generic_gallery",   # catalog wrongly mapped to camera_fv_5
    "com.huawei.email": "generic_email",            # catalog wrongly mapped to yandex_mail
    "com.huawei.music.local": "huawei_music",       # catalog wrongly mapped to apple_music
    "com.heytap.mall": "oppo_store",                # catalog wrongly mapped some acts to v_appstore
    "com.zte.videoplayer": "video",                 # catalog wrongly mapped stock act to jiocinema
    "com.zte.weather": "weather",                   # catalog wrongly mapped HomeActivity to huawei_weather
    "com.hihonor.android.remotecontroller": "huawei_remotecontroller",  # catalog used Xiaomi miremote
}

CATALOG_OEM_FIX_COMPS = {
    "ComponentInfo{com.android.music/com.android.music.TrackBrowserActivity}": "music",  # catalog used apple_music
}


def build_custom_oem(data, cat):
    """Build custom/oem_systems.json mapping all verified components for custom OEM glyphs + catalog fixes."""
    priv = private_packages()
    cat_icons = cat["icons"]
    custom_svgs = {p.stem for p in (ROOT / "custom").glob("*.svg")}

    # Verify all custom OEM SVGs & catalog fix drawables exist
    for g in set(CUSTOM_OEM_GLYPH_PKGS.values()):
        if g not in custom_svgs:
            raise SystemExit(f"ERROR: custom OEM glyph SVG missing: custom/{g}.svg")
    for g in set(CATALOG_OEM_FIX_PKGS.values()) | set(CATALOG_OEM_FIX_COMPS.values()):
        if g not in cat_icons and g not in custom_svgs:
            raise SystemExit(f"ERROR: catalog fix drawable missing: {g}")

    all_target_pkgs = {**CUSTOM_OEM_GLYPH_PKGS, **CATALOG_OEM_FIX_PKGS}
    out = {}

    # Gather every verified component for target packages from catalog + extra_mappings
    for c in list(cat["components"].keys()) + list(data["extra_mappings"].keys()):
        r = norm_comp(c)
        if not r:
            continue
        nc, pkg, act = r
        if pkg in priv or pkg not in all_target_pkgs:
            continue
        if any(sub in act.lower() for sub in SKIP_ACT_SUBSTRS):
            continue
        out[nc] = all_target_pkgs[pkg]

    for c, g in CATALOG_OEM_FIX_COMPS.items():
        r = norm_comp(c)
        if r and r[1] not in priv:
            out[r[0]] = g

    # Validate zero collisions with overrides.json / other custom/*.json component keys
    other_comps = set()
    for p in sorted((ROOT / "custom").glob("*.json")):
        if p.name in ("oem_systems.json", "overrides_private.json"):
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(d, dict):
            other_comps.update(d.keys())
    collisions = sorted(set(out.keys()) & other_comps)
    if collisions:
        raise SystemExit(f"ERROR: component collision with other custom/*.json: {collisions[:10]}")

    return dict(sorted(out.items()))


def cmd_build():
    data, cat, base_comps = build_data()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    custom_oem = build_custom_oem(data, cat)
    CUSTOM_OUT_JSON.write_text(json.dumps(custom_oem, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT_JSON}: {len(data['extra_mappings'])} extra_mappings, {len(data['calendars'])} calendars")
    print(f"wrote {CUSTOM_OUT_JSON}: {len(custom_oem)} components ({len(set(CUSTOM_OEM_GLYPH_PKGS.values()))} custom glyphs + {len(CATALOG_OEM_FIX_PKGS)} catalog OEM fixes)")
    print_audit(data, {"components": base_comps})


def print_audit(data, cat):
    cat_comps = cat["components"]
    extra = data["extra_mappings"]
    by_oem = {o: {"cat_pkgs": set(), "cat_comps": 0, "add_pkgs": set(), "add_comps": 0, "cals": 0} for o in OEMS}

    for c in cat_comps:
        r = norm_comp(c)
        if not r:
            continue
        o = classify_oem(r[1])
        if o:
            by_oem[o]["cat_pkgs"].add(r[1])
            by_oem[o]["cat_comps"] += 1

    for c in extra:
        r = norm_comp(c)
        if not r:
            continue
        o = classify_oem(r[1])
        if o:
            if r[1] not in by_oem[o]["cat_pkgs"]:
                by_oem[o]["add_pkgs"].add(r[1])
            by_oem[o]["add_comps"] += 1

    for cal in data["calendars"]:
        r = norm_comp(cal["component"])
        if not r:
            continue
        o = classify_oem(r[1])
        if o:
            by_oem[o]["cals"] += 1

    print(f"\n{'OEM':12s} {'CatPkg':>7s} {'+NewPkg':>8s} {'CatComp':>8s} {'+NewComp':>9s} {'DynCal':>7s}")
    tot_cp = tot_np = tot_cc = tot_nc = tot_cal = 0
    for o in OEMS:
        b = by_oem[o]
        print(
            f"{o:12s} {len(b['cat_pkgs']):7d} {len(b['add_pkgs']):8d} "
            f"{b['cat_comps']:8d} {b['add_comps']:9d} {b['cals']:7d}"
        )
        tot_cp += len(b["cat_pkgs"])
        tot_np += len(b["add_pkgs"])
        tot_cc += b["cat_comps"]
        tot_nc += b["add_comps"]
        tot_cal += b["cals"]
    print(f"{'TOTAL OEM':12s} {tot_cp:7d} {tot_np:8d} {tot_cc:8d} {tot_nc:9d} {tot_cal:7d}")
    print(f"Total dynamic calendars (OEM + 3rd-party): {len(data['calendars'])}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "fetch":
        cmd_fetch()
    elif cmd == "build":
        cmd_build()
    elif cmd == "audit":
        data, _cat, base_comps = build_data()
        print_audit(data, {"components": base_comps})
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
