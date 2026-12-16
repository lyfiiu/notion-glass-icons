"""Open-source Android icon pack & appfilter harvester for Notion Glass Icons.

Harvests:
  1. New compatible monochrome/line-art SVGs & VectorDrawables (Apache-2.0, MIT,
     CC0-1.0, CC BY 4.0, CC BY-SA 4.0) for apps not yet in build/catalog.json,
     converted to 192x192 #000 line-art in build/extra_svgs/packs/ with outer-frame
     stripping, adaptive stroke width (10 / 8.5 / 7), and Playwright raster
     crispness/clump filtering.
  2. Strict, verified ComponentInfo{pkg/activity} enrichment from 65+ open-source
     icon pack appfilters and public icon-request databases into extra_mappings
     (mapping to existing build/catalog.json drawables without bloating drawables).

Outputs:
  build/extra_svgs/packs/<drawable>.svg
  build/extra_sources/packs.json
  build/extra_sources/packs_audit.json  (sample & stats summary for verifier)

Usage:
  python tools/hunt_packs.py [--scratch <path>] [--no-raster]
"""
import concurrent.futures
import html
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
import zipfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
CUSTOM = ROOT / "custom"
BUILD = ROOT / "build"
CATALOG = BUILD / "catalog.json"
OUT_SVGS = BUILD / "extra_svgs" / "packs"
OUT_JSON = BUILD / "extra_sources" / "packs.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage as cov  # noqa: E402

SVGNS = "http://www.w3.org/2000/svg"
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
COMP_RE = re.compile(r"^ComponentInfo\{([^/{}\s]+)/([^/{}\s]+)\}$")

# ------------------------------------------------------------------ source registry

# Verified licenses & attributions (cleared by @publisher in board #90)
SOURCE_META = {
    # Bucket 1: Artwork + Mappings (CC BY-SA 4.0 compatible)
    "lawnicons_head": {
        "repo": "https://github.com/LawnchairLauncher/lawnicons",
        "license": "Apache-2.0",
        "attribution": "Lawnicons contributors / Lawnchair Launcher team (develop HEAD)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "lawnicons_prs": {
        "repo": "https://github.com/LawnchairLauncher/lawnicons",
        "license": "Apache-2.0",
        "attribution": "Lawnicons contributors (open pull requests)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "arcticons_prs": {
        "repo": "https://github.com/Arcticons-Team/Arcticons",
        "license": "CC-BY-SA-4.0",
        "attribution": "Arcticons Team (Donnnno) and contributors (open pull requests; icons CC BY-SA 4.0)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "meowicons": {
        "repo": "https://github.com/kittentunamikan1/meowicons",
        "license": "Apache-2.0",
        "attribution": "Meowicons contributors (Lawnicons fork)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "cayicons_revived": {
        "repo": "https://github.com/ShionKanagawa/cayicons_revived",
        "license": "Apache-2.0",
        "attribution": "Cayicons / cayicons_revived contributors (derived from caiyi0577/cayicons, Apache-2.0)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "lawnicons_moto": {
        "repo": "https://github.com/Moto-Icons/lawniconsMoto",
        "license": "Apache-2.0",
        "attribution": "Moto-Icons / lawniconsMoto contributors",
        "artwork_allowed": True,
        "tier": 0,
    },
    "puffericons": {
        "repo": "https://github.com/KZacharski/PufferIcons",
        "license": "Apache-2.0",
        "attribution": "KZacharski / PufferIcons contributors",
        "artwork_allowed": True,
        "tier": 0,
    },
    "saricons": {
        "repo": "https://github.com/SARRAF-5757/Saricons",
        "license": "Apache-2.0",
        "attribution": "SARRAF-5757 / Saricons contributors",
        "artwork_allowed": True,
        "tier": 0,
    },
    "lawnicons_flumpy": {
        "repo": "https://github.com/flumpyflarb/lawnicons",
        "license": "Apache-2.0",
        "attribution": "flumpyflarb / Lawnicons fork contributors",
        "artwork_allowed": True,
        "tier": 0,
    },
    "lawnicons_unofficial": {
        "repo": "https://github.com/Unofficial-Life/lawnicons",
        "license": "Apache-2.0",
        "attribution": "Unofficial-Life / Lawnicons fork contributors",
        "artwork_allowed": True,
        "tier": 0,
    },
    "adaptkons": {
        "repo": "https://github.com/TolLescnq7/Adaptkons",
        "license": "Apache-2.0",
        "attribution": "TolLescnq7 / Adaptkons contributors",
        "artwork_allowed": True,
        "tier": 0,
    },
    "monotone_icons": {
        "repo": "https://codeberg.org/gaurav712/monotone-icons",
        "license": "MIT",
        "attribution": "Copyright (c) 2025 Gaurav Kumar Yadav (Monotonic Icons)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "simple_icons": {
        "repo": "https://github.com/simple-icons/simple-icons",
        "license": "CC0-1.0",
        "attribution": "Simple Icons contributors (CC0 1.0 Universal)",
        "artwork_allowed": True,
        "tier": 0,
    },
    "selfhst_icons": {
        "repo": "https://github.com/selfhst/icons",
        "license": "CC-BY-4.0",
        "attribution": "selfh.st/icons contributors (CC BY 4.0)",
        "artwork_allowed": True,
        "tier": 0,
    },

    # Bucket 2A: Permissive / CC-BY / CC-BY-SA / CC0 mappings_only (ZERO artwork imported)
    "lawnicons_prev": {"repo": "https://github.com/LawnchairLauncher/lawnicons", "license": "Apache-2.0", "attribution": "Lawnicons contributors (appfilter_previous.xml, mappings only)", "artwork_allowed": False, "tier": 0},
    "lawnicons_fld": {"repo": "https://github.com/Fldicoahkiin/lawnicons", "license": "Apache-2.0", "attribution": "Fldicoahkiin/lawnicons (mappings only)", "artwork_allowed": False, "tier": 0},
    "lawnicons_superdragon": {"repo": "https://github.com/SuperDragonXD/lawnicons", "license": "Apache-2.0", "attribution": "SuperDragonXD/lawnicons (mappings only)", "artwork_allowed": False, "tier": 0},
    "monocons": {"repo": "https://github.com/k4ustu3h/monocons-android", "license": "Apache-2.0", "attribution": "k4ustu3h/monocons-android (mappings only; no artwork imported)", "artwork_allowed": False, "tier": 0},
    "void_ui": {"repo": "https://github.com/angusm99/VOID_UI_Android", "license": "MIT", "attribution": "Copyright (c) 2026 Angus M. (VOID_UI_Android, mappings only)", "artwork_allowed": False, "tier": 0},
    "lucidy_icons": {"repo": "https://github.com/wized2/LucidyIcons", "license": "MIT", "attribution": "Copyright (c) 2026 Mudasir Wazir / Project Endroid (LucidyIcons, mappings only)", "artwork_allowed": False, "tier": 0},
    "delta": {"repo": "https://github.com/Delta-Icons/android", "license": "Apache-2.0", "attribution": "Delta Icons (app/assets Apache-2.0; mappings only, CC BY-NC-ND icons excluded)", "artwork_allowed": False, "tier": 0},
    "cuscon": {"repo": "https://github.com/MiepHD/cuscon", "license": "Apache-2.0", "attribution": "MiepHD/cuscon (mappings only)", "artwork_allowed": False, "tier": 0},
    "oblatum": {"repo": "https://github.com/Oblatum/Oblatum_IconPack", "license": "CC-BY-4.0", "attribution": "Oblatum IconPack (appfilter CC BY 4.0; mappings only, CC BY-NC-ND icons excluded)", "artwork_allowed": False, "tier": 0},
    "oblatum_reborn": {"repo": "https://github.com/Oblatum/Oblatum-IconPack-Reborn", "license": "CC-BY-SA-4.0", "attribution": "Oblatum-IconPack-Reborn (mappings only)", "artwork_allowed": False, "tier": 0},
    "oblatum_butanediol": {"repo": "https://github.com/Butanediol/oblatum", "license": "CC-BY-4.0", "attribution": "Butanediol/oblatum (mappings only)", "artwork_allowed": False, "tier": 0},
    "meta_icon_pack": {"repo": "https://github.com/pzcn/Meta-Icon-Pack", "license": "CC-BY-SA-4.0", "attribution": "pzcn/Meta-Icon-Pack (mappings only)", "artwork_allowed": False, "tier": 0},
    "h_styles": {"repo": "https://github.com/LuoJuly/H-Styles_Icon_Packs", "license": "CC-BY-SA-4.0", "attribution": "LuoJuly/H-Styles_Icon_Packs (mappings only)", "artwork_allowed": False, "tier": 0},
    "minma_next": {"repo": "https://github.com/Kdroidwin/Minma-Icon-Pack-NEXT", "license": "Apache-2.0", "attribution": "Kdroidwin/Minma-Icon-Pack-NEXT (mappings only)", "artwork_allowed": False, "tier": 0},
    "corebuilds": {"repo": "https://github.com/brevityA/CoreBuildsApps", "license": "MIT", "attribution": "brevityA/CoreBuildsApps (mappings only)", "artwork_allowed": False, "tier": 0},
    "amphetamine": {"repo": "https://github.com/PrunedNeuron/Amphetamine", "license": "CC-BY-SA-4.0", "attribution": "PrunedNeuron/Amphetamine (mappings only)", "artwork_allowed": False, "tier": 0},
    "greatfreedom": {"repo": "https://github.com/elelinux/GreatFreedom", "license": "Apache-2.0", "attribution": "elelinux/GreatFreedom (mappings only)", "artwork_allowed": False, "tier": 0},
    "materialos": {"repo": "https://github.com/materialos/android-icon-pack", "license": "CC-BY-4.0", "attribution": "MaterialOS Android Icon Pack (mappings only)", "artwork_allowed": False, "tier": 0},
    "phosphor_android": {"repo": "https://github.com/phosphor-icons/android", "license": "CC-BY-SA-4.0", "attribution": "Phosphor Icons for Android (mappings only)", "artwork_allowed": False, "tier": 0},
    "papirus_android": {"repo": "https://github.com/PapirusDevelopmentTeam/papirus_icons", "license": "Apache-2.0", "attribution": "Papirus Development Team (mappings only)", "artwork_allowed": False, "tier": 0},
    "circo": {"repo": "https://github.com/Mookiies/CircoIconPack", "license": "Apache-2.0", "attribution": "Mookiies/CircoIconPack (mappings only)", "artwork_allowed": False, "tier": 0},
    "material_glass": {"repo": "https://github.com/PitchedApps/Material-Glass", "license": "Apache-2.0", "attribution": "PitchedApps/Material-Glass (mappings only)", "artwork_allowed": False, "tier": 0},
    "ios_icon_pack": {"repo": "https://github.com/SysAdminDoc/iOSIconPack", "license": "MIT", "attribution": "SysAdminDoc/iOSIconPack (mappings only)", "artwork_allowed": False, "tier": 0},
    "dollphone": {"repo": "https://gitlab.com/haleyhalcyon/dollphone", "license": "Apache-2.0", "attribution": "Haley Halcyon / Dollphone Icon Pack (mappings only)", "artwork_allowed": False, "tier": 0},
    "h2icons": {"repo": "https://github.com/lanx-x/H2Icons", "license": "MIT", "attribution": "lanx-x/H2Icons (mappings only)", "artwork_allowed": False, "tier": 0},
    "oneseries": {"repo": "https://github.com/HowieHChen/OneSeriesStarter", "license": "Apache-2.0", "attribution": "HowieHChen/OneSeriesStarter (mappings only)", "artwork_allowed": False, "tier": 0},
    "smooty": {"repo": "https://github.com/xbloker/smooty", "license": "Apache-2.0", "attribution": "xbloker/smooty (mappings only)", "artwork_allowed": False, "tier": 0},
    "cyberpunk_icons": {"repo": "https://github.com/privatgt/AndroidCyberpankIcons", "license": "BSD-3-Clause", "attribution": "privatgt/AndroidCyberpankIcons (mappings only)", "artwork_allowed": False, "tier": 0},
    "iconix": {"repo": "https://github.com/cueco/iconix", "license": "Apache-2.0", "attribution": "cueco/iconix (mappings only)", "artwork_allowed": False, "tier": 0},
    "coolapk_iconpack": {"repo": "https://github.com/liubaoyua/CoolapkIconPack", "license": "Apache-2.0", "attribution": "liubaoyua/CoolapkIconPack (mappings only)", "artwork_allowed": False, "tier": 0},
    "smartisan_leilei": {"repo": "https://github.com/Leilei332/smartisan-icon-pack", "license": "Apache-2.0", "attribution": "Leilei332/smartisan-icon-pack (mappings only)", "artwork_allowed": False, "tier": 0},
    "zooiconpack": {"repo": "https://github.com/masonyan/zooiconpack", "license": "Apache-2.0", "attribution": "masonyan/zooiconpack (mappings only)", "artwork_allowed": False, "tier": 0},
    "paimon_iconpack": {"repo": "https://github.com/sakumuc/Paimon-IconPack", "license": "Apache-2.0", "attribution": "sakumuc/Paimon-IconPack (mappings only)", "artwork_allowed": False, "tier": 0},
    "8os_iconpack": {"repo": "https://github.com/Sonic853/8OS-IconPack", "license": "Apache-2.0", "attribution": "Sonic853/8OS-IconPack (mappings only)", "artwork_allowed": False, "tier": 0},
    "hydra_icons": {"repo": "https://github.com/vaimalaviya1233/hydra", "license": "CC0-1.0", "attribution": "vaimalaviya1233/hydra (mappings only)", "artwork_allowed": False, "tier": 0},
    "gruvbox_mobile": {"repo": "https://github.com/sabarinathan1611/gruvbox-mobile-icons", "license": "Apache-2.0", "attribution": "sabarinathan1611/gruvbox-mobile-icons (mappings only)", "artwork_allowed": False, "tier": 0},
    "saber_theme": {"repo": "https://github.com/Platinum-Saber/Saber-Theme", "license": "Apache-2.0", "attribution": "Platinum-Saber/Saber-Theme (mappings only)", "artwork_allowed": False, "tier": 0},
    "akiba_os": {"repo": "https://github.com/Sakayanagi911/akiba-os-android-theme", "license": "MIT", "attribution": "Sakayanagi911/akiba-os-android-theme (mappings only)", "artwork_allowed": False, "tier": 0},
    "hyper_monet": {"repo": "https://github.com/VincentAzz/HyperMonetIconTheme", "license": "Apache-2.0", "attribution": "VincentAzz/HyperMonetIconTheme (mappings only)", "artwork_allowed": False, "tier": 0},

    # Bucket 2B: GPL FOSS appfilters & public request DBs (factual pkg/activity lookups ONLY; zero artwork/code)
    "arcticons_combined": {"repo": "https://arcticons.com/assets/combined_appfilter.json", "license": "CC-BY-SA-4.0 / GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Arcticons Team (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "arcticons_crowdsource": {"repo": "https://github.com/Arcticons-Team/Crowdsource_Appfilter", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Arcticons Crowdsource_Appfilter (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "arcticons_requests": {"repo": "https://arcticons.com/assets/requests.json", "license": "CC-BY-SA-4.0 / GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Arcticons Requests DB (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "arcticons_updatable": {"repo": "https://arcticons.com/assets/updatable.json", "license": "CC-BY-SA-4.0 / GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Arcticons Updatable DB (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "lawnicons_requests": {"repo": "https://github.com/LawnchairLauncher/lawnicons-requests-dashboard", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Lawnicons Requests Dashboard (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "monocons_requests": {"repo": "https://github.com/k4ustu3h/monocons-requests-dashboard", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Monocons Requests Dashboard (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "frost": {"repo": "https://github.com/dkanada/frost", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "dkanada/frost (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "snow": {"repo": "https://github.com/baitmooth/snow", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "baitmooth/snow (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "ameixa": {"repo": "https://gitlab.com/xphnx/ameixa", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "xphnx/ameixa (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "ameixa_foss_vagi": {"repo": "https://github.com/vaginessa/Ameixa-FOSS-Icons", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "vaginessa/Ameixa-FOSS-Icons (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "mbestyle": {"repo": "https://github.com/meolunr/MBEStyle", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "meolunr/MBEStyle (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "popcons": {"repo": "https://github.com/Wil-Design/Popcons", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Wil-Design/Popcons (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "cashew": {"repo": "https://github.com/ca1o5r/Cashew-Icon-Pack", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "ca1o5r/Cashew-Icon-Pack (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "baimestyle": {"repo": "https://github.com/ommiao/BaiMeStyle", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "ommiao/BaiMeStyle (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "sorcery": {"repo": "https://github.com/sorcererxw/SorceryIconPack", "license": "GPL-2.0 (factual pkg/activity lookup only)", "attribution": "sorcererxw/SorceryIconPack (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "ubuntu_touch_icons": {"repo": "https://github.com/Rminsh/Ubuntu_touch_iconPack", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "Rminsh/Ubuntu_touch_iconPack (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "lumineage": {"repo": "https://github.com/lixkote/LumineageIcons", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "lixkote/LumineageIcons (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "matrixcoderain": {"repo": "https://github.com/atifdag/matrixcoderain", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "atifdag/matrixcoderain (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "xperia_icons": {"repo": "https://github.com/josezurita/XperiaIcons", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "josezurita/XperiaIcons (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
    "theia_icons": {"repo": "https://github.com/varlesh/theia-icon-theme", "license": "GPL-3.0 (factual pkg/activity lookup only)", "attribution": "varlesh/theia-icon-theme (factual ComponentInfo lookup only)", "artwork_allowed": False, "tier": 1},
}

GENERIC_DRAWABLES = {
    "app", "apps", "default", "generic", "generic_app", "generic_player", "unknown", "other", "misc",
    "browser", "internet", "web", "camera", "gallery", "photos", "photo", "album", "video", "videos",
    "player", "media", "music", "audio", "radio", "fm_radio", "fmradio", "sound", "recorder", "voice_recorder",
    "phone", "dialer", "call", "contacts", "people", "messages", "messaging", "sms", "mms", "chat", "mail", "email",
    "calendar", "clock", "alarm", "timer", "stopwatch", "calculator", "calc", "compass", "weather", "flashlight", "torch",
    "settings", "files", "file_manager", "filemanager", "my_files", "downloads", "download", "documents", "notes", "note", "memo",
    "store", "market", "app_store", "appstore", "play_store", "themes", "theme", "wallpapers", "wallpaper",
    "game", "games", "game_center", "game_space", "folder", "drawer", "launcher", "home", "keyboard",
    "bank", "banking", "wallet", "pay", "payment", "finance", "money", "shopping", "shop", "news", "book", "books", "reader", "ebook",
    "health", "fitness", "map", "maps", "navigation", "gps", "transit", "bus", "train", "flight", "travel", "taxi",
    "security", "antivirus", "cleaner", "boost", "battery", "backup", "clone", "transfer", "share", "remote", "tv", "cast",
    "vpn", "proxy", "terminal", "shell", "code", "editor", "office", "pdf", "scanner", "qr", "barcode", "translate", "dictionary",
    "sim", "sim_toolkit", "stk", "system", "update", "updater", "feedback", "help", "tips", "support", "tools", "utility", "utilities",
    "icon", "blank", "empty", "placeholder", "lookup", "bulb", "hair", "android", "draw", "api", "flag", "gauge", "bot", "briefcase",
    "all_apps", "app_drawer", "app_icon", "ic_launcher", "icon_pack", "themed_icon_calendar",
    *list("abcdefghijklmnopqrstuvwxyz"),
}

COMMON_BRAND_WORDS = {
    "smart", "now", "square", "boost", "metro", "origin", "stellar", "tide", "vega", "aqua",
    "shortcut", "sway", "nfc", "speedtest", "iconify", "starship", "overcast", "fluke", "spark",
    "mint", "bolt", "wave", "dash", "core", "edge", "prime", "link", "sync", "flow", "pulse",
    "orbit", "atlas", "apex", "nova", "aura", "zen", "echo", "halo", "iris", "luna", "opus",
    "pico", "solo", "velo", "vibe", "zero", "home", "notes", "mail", "chat", "music", "video",
    "cloud", "drive", "files", "search", "browser", "camera", "gallery", "weather", "calendar",
    "clock", "radio", "books", "news", "games", "store", "market", "wallet", "bank", "money",
    "health", "fitness", "maps", "travel", "food", "shop", "tools", "remote", "cast", "vault",
    "shield", "guard", "clean", "focus", "track", "plan", "list", "task", "todo", "time", "date",
    "text", "code", "docs", "sheet", "slide", "form", "draw", "paint", "photo", "editor", "studio",
    "player", "viewer", "reader", "writer", "scanner", "finder", "helper", "manager", "monitor",
    "control", "server", "client", "portal", "panel", "board", "hub", "box", "pod", "cube", "grid",
    "line", "ring", "star", "moon", "sun", "fire", "wind", "leaf", "tree", "bird", "bear", "wolf",
    "fox", "cat", "dog", "lion", "tiger", "eagle", "hawk", "owl", "bee", "ant", "pocket", "stash",
    "conduit", "ontime", "haven", "counter", "java", "canvas", "zed", "mermaid", "monica", "flint",
    "postal", "python", "convoy", "plus", "pro", "lite", "mini", "max", "ultra", "super", "mega",
    "hyper", "meta", "omni", "auto", "easy", "fast", "quick", "pure", "open", "free", "simple",
    "clear", "light", "dark", "blue", "red", "green", "black", "white", "gold", "silver", "pink",
    "orange", "purple", "violet", "amber", "ruby", "jade", "opal", "pearl", "coral", "ivory",
    "space", "world", "earth", "globe", "planet", "comet", "astro", "cosmo", "solar", "lunar",
    "craft", "forge", "works", "labs", "tech", "soft", "ware", "byte", "bit", "pixel", "logic",
    "matrix", "vector", "tensor", "nexus", "vertex", "vortex", "prism", "flash", "flame", "storm",
    "frost", "snow", "rain", "mist", "fog", "sky", "sea", "ocean", "river", "lake", "peak", "hill",
    "park", "zone", "spot", "base", "camp", "nest", "hive", "den", "dock", "port", "gate", "bridge",
    "path", "road", "way", "route", "trail", "step", "leap", "jump", "wing", "sail", "helm", "mast",
    "deck", "hull", "play", "show", "view", "look", "watch", "lens", "zoom", "snap", "shot", "clip",
    "reel", "film", "tape", "disc", "disk", "card", "chip", "key", "lock", "safe", "seal", "stamp",
    "mark", "sign", "tag", "pin", "dot", "bar", "cap", "hat", "cup", "mug", "pot", "pan", "jar",
    "bag", "pack", "kit", "set", "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "first", "next", "signal", "telegram", "discord", "slack", "notion", "linear",
    "target", "chase", "delta", "united", "shell", "total", "orange", "virgin", "sprint", "boost",
    "cricket", "metro", "mint", "visible", "square", "stripe", "clover", "toast", "ripple", "tron",
    "iota", "nano", "icon", "dash", "waves", "civic", "status", "trust", "coin", "cash", "credit",
    "quest", "arena", "clash", "forge", "guild", "realm", "crown", "royal", "noble", "titan",
    "atlas", "hydra", "phoenix", "dragon", "panda", "koala", "otter", "robin", "raven", "falcon",
    "swift", "rust", "ruby", "perl", "dart", "julia", "scala", "elixir", "crystal", "nim", "zig",
    "alpine", "arch", "debian", "fedora", "ubuntu", "gentoo", "nixos", "opensuse", "manjaro",
    "docker", "podman", "caddy", "nginx", "apache", "redis", "mongo", "mysql", "sqlite", "kafka",
    "spark", "flink", "beam", "airflow", "consul", "nomad", "vault", "packer", "vagrant", "ansible",
    "puppet", "chef", "salt", "helm", "istio", "envoy", "traefik", "kong", "tyk", "krakend",
    "ghost", "strapi", "directus", "payload", "sanity", "prism", "prisma", "drizzle", "supabase",
    "convex", "turso", "neon", "planetscale", "render", "fly", "railway", "vercel", "netlify",
    "expo", "ionic", "capacitor", "cordova", "electron", "tauri", "flutter", "react", "angular",
    "vue", "svelte", "solid", "qwik", "astro", "remix", "nuxt", "gatsby", "vite", "webpack",
    "esbuild", "rollup", "parcel", "babel", "swc", "eslint", "prettier", "biome", "jest", "vitest",
    "mocha", "cypress", "playwright", "selenium", "appium", "postman", "insomnia", "bruno", "hoppscotch",
    "swagger", "openapi", "graphql", "apollo", "relay", "trpc", "grpc", "protobuf", "thrift",
    "avro", "parquet", "arrow", "duckdb", "clickhouse", "pinot", "druid", "trino", "presto",
    "tableau", "looker", "metabase", "superset", "redash", "grafana", "prometheus", "loki", "tempo",
    "jaeger", "zipkin", "sentry", "datadog", "splunk", "elastic", "kibana", "logstash", "beats",
    "fluentd", "vector", "graylog", "nagios", "zabbix", "icinga", "checkmk", "netdata", "glances",
    "portainer", "rancher", "lens", "k9s", "argo", "flux", "tekton", "jenkins", "travis", "circleci",
    "gitlab", "bitbucket", "gitea", "forgejo", "gogs", "phabricator", "gerrit", "mercurial", "subversion",
    "fossil", "perforce", "plastic", "bazaar", "darcs", "pijul", "jujutsu",
    "adobe", "canva", "figma", "sketch", "framer", "webflow", "wix", "squarespace", "shopify",
    "woocommerce", "magento", "prestashop", "opencart", "bigcommerce", "stripe", "paypal", "venmo",
    "klarna", "affirm", "afterpay", "adyen", "braintree", "worldpay", "fiserv", "chase", "citi",
    "hsbc", "barclays", "lloyds", "natwest", "santander", "bbva", "ing", "rabobank", "abnamro",
    "revolut", "monzo", "starling", "n26", "bunq", "wise", "remitly", "xoom", "westernunion",
    "moneygram", "skrill", "neteller", "payoneer", "airwallex", "mercury", "brex", "ramp", "divvy",
    "expensify", "concur", "coupa", "workday", "gusto", "rippling", "deel", "remote", "oyster",
    "bamboohr", "greenhouse", "lever", "ashby", "icims", "taleo", "successfactors", "adp",
}
# Note: keep distinctive multi-char tech/app brands that DO have real Android apps out of COMMON_BRAND_WORDS
ALLOW_DISTINCTIVE_BRANDS = {
    "datadog", "sentry", "grafana", "portainer", "metabase", "postman", "bruno", "strapi",
    "ghost", "gitea", "forgejo", "gitlab", "bitbucket", "canva", "figma", "framer", "shopify",
    "klarna", "affirm", "afterpay", "revolut", "monzo", "starling", "bunq", "remitly", "payoneer",
    "expensify", "workday", "gusto", "rippling", "bamboohr", "paychex", "seatgeek", "autozone",
    "backblaze", "rottentomatoes", "tinkercad", "strongswan", "postmates", "grandfrais", "pixabay",
    "ifixit", "runkeeper", "platzi", "saudia", "umami", "fubo", "odoo", "kueski", "sonicwall",
    "acestream", "clipcascade", "ecowitt", "pinepods", "alternativeto", "pangolin", "papra",
    "plezy", "kohls", "jula", "glinet", "kibana", "splunk", "zabbix", "netdata", "supabase",
    "vercel", "netlify", "railway", "jenkins", "rancher", "ansible", "vagrant", "traefik",
}
COMMON_BRAND_WORDS -= ALLOW_DISTINCTIVE_BRANDS

SAFE_PKG_SUFFIXES = (
    ".pro", ".paid", ".plus", ".lite", ".beta", ".alpha", ".nightly", ".debug", ".dev", ".canary",
    ".foss", ".fdroid", ".free", ".hd", ".pad", ".tablet", ".cn", ".tw", ".hk", ".jp", ".kr", ".in",
    ".global", ".intl", ".gp", ".play", ".china", ".xiaomi", ".huawei", ".samsung", ".oppo", ".vivo",
    ".miui", ".honor", ".legacy", ".classic", ".v2", ".app", ".android", ".mobile", ".go", ".arm64",
    ".full", ".donate", ".premium", ".vip", ".standard", ".release", ".unofficial",
    ".intune", ".revanced", ".morphe", ".work",
    "pro", "lite", "beta", "hd", "cn", "gp", "free", "paid", "foss", "plus",
)

# Verified, unambiguous, visually crisp brand apps for Simple Icons (CC0-1.0) and selfhst/icons (CC-BY-4.0)
VERIFIED_SIMPLE_ICONS = {
    "aircall", "ameba", "backblaze", "betfair", "ghostfolio", "godaddy", "guitarpro",
    "hootsuite", "humhub", "ifixit", "intercom", "invoiceninja", "kueski", "librarything",
    "odoo", "onestream", "opensea", "paddypower", "pangolin", "pixabay",
    "platzi", "rarible", "revenuecat", "rottentomatoes", "tacobell", "thumbtack",
    "trainerroad", "umami", "zaim",
}
VERIFIED_SELFHST_ICONS = {
    "blinko", "crowdstrike", "evcc", "jula", "kiosk-satellite", "kohls",
    "openlist", "papra", "planning-center", "rachio", "seerr", "silentsuite",
    "t3-code", "trilium-notes", "yacreader",
}
# Visually audited skip list (generic icons, clumped micro-text/dense marks, hairline, or custom-drawn)
VISUAL_SKIP_DRAWABLES = {
    "voidcaller", "didi_qingju", "douyu", "houmo", "huawei_welink", "hupu_games",
    "my_nanjing", "netease_youdao_dictionary", "wandoujia", "xyz_notes", "yitao",
    "zhanglecaifutong", "n_player", "smartisan_calendar", "wh_40k",
}
REV_PKG_SUFFIXES = (".free", ".lite", ".beta", ".pro", ".gp", ".cn", ".global", ".android", ".app", ".mobile")
BAD_ACT_TOKENS = ("icon_disguise", "disguise", "widget", "shortcut", "testactivity", "debugactivity", ".null")


def is_generic_drawable(d: str) -> bool:
    if not d or len(d) <= 2:
        return True
    d0 = re.sub(r"(_\d+|_alt|_dark|_light|_mono|_line|_outline|_icon|_app|_themed)$", "", d.lower())
    if d0 in GENERIC_DRAWABLES:
        return True
    if any(d0.startswith(p) for p in (
        "letter_", "number_", "alphabet_", "symbol_", "folder_", "generic_", "ic_folder",
        "ic_generic", "lucidy_", "themed_icon_calendar", "clock_", "calendar_",
    )):
        return True
    return False


def norm_comp(c: str):
    m = COMP_RE.match(c.strip())
    if not m:
        return None
    pkg, act = m.group(1), m.group(2)
    if act.startswith("."):
        act = pkg + act
    if " " in pkg or " " in act or "." not in pkg or len(pkg) < 4 or len(act) < 4:
        return None
    al = act.lower()
    if any(b in al for b in BAD_ACT_TOKENS):
        return None
    if pkg in ("android", "com.android.systemui"):
        return None
    return f"ComponentInfo{{{pkg}/{act}}}", pkg, act


def norm_name(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def is_pure_ascii_label(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    # Allow ASCII + common Latin accents (e.g. é, ü) + punctuation, reject CJK/Cyrillic/Greek/Arabic/etc.
    for ch in s:
        if ord(ch) > 127:
            cat = unicodedata.category(ch)
            name = unicodedata.name(ch, "")
            if cat.startswith("L") and "LATIN" not in name:
                return False
    return True


def private_packages() -> set:
    priv = set()
    pf = CUSTOM / "overrides_private.json"
    if pf.exists():
        priv |= set(json.loads(pf.read_text(encoding="utf-8")).keys())
    for f in [CUSTOM / "overrides.json", CUSTOM / "extra_components.json"] + sorted(CUSTOM.glob("queue_*.json")):
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for k, v in data.items():
                if v == "generic_player":
                    m = COMP_RE.match(k)
                    priv.add(m.group(1) if m else k)
    return priv


def existing_custom_drawables() -> set:
    used = {p.stem for p in CUSTOM.glob("*.svg")}
    for name in ("overrides.json", "extra_components.json", "cn_mass.json", "root_lsp.json", "oem_systems.json"):
        p = CUSTOM / name
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                used |= {str(v).replace("-", "_") for k, v in data.items() if not k.startswith("_") and isinstance(v, str)}
    return used


def existing_custom_pkgs() -> set:
    pkgs = set()
    for name in ("overrides.json", "extra_components.json", "cn_mass.json", "root_lsp.json", "oem_systems.json"):
        p = CUSTOM / name
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for k in data:
                    if k.startswith("_"):
                        continue
                    m = COMP_RE.match(k)
                    pkgs.add(m.group(1) if m else k)
    for p in sorted(CUSTOM.glob("queue_*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for k in data:
                if k.startswith("_"):
                    continue
                m = COMP_RE.match(k)
                pkgs.add(m.group(1) if m else k)
    return pkgs


# ------------------------------------------------------------------ SVG / VectorDrawable conversion

_DARK_COLORS = {"#000", "#000000", "black", "#1c1b1f", "#111", "#222", "#333", "currentcolor"}
_LIGHT_COLORS = {"#fff", "#ffffff", "white", "#f6f6f6", "#eee", "#f5f5f5"}


def _is_colored(val: str) -> bool:
    if not val:
        return False
    v = val.strip().lower()
    if v in ("none", "transparent", "inherit", "currentcolor") or v in _DARK_COLORS or v in _LIGHT_COLORS:
        return False
    if v.startswith("url("):
        return True
    if v.startswith("#"):
        h = v[1:]
        if len(h) == 8:  # AARRGGBB or RRGGBBAA
            h = h[2:]
        elif len(h) in (3, 4):
            h = "".join(c * 2 for c in h[:3])
        if len(h) == 6:
            try:
                r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
                # Grayscale is monochrome; colored (high saturation) is rejected
                return (max(r, g, b) - min(r, g, b)) > 30
            except ValueError:
                return True
    return False


def _svg_has_disqualifiers(svg_bytes: bytes) -> bool:
    low = svg_bytes[:4000].lower()
    if b"<image" in low or b"<text" in low or b"<lineargradient" in low or b"<radialgradient" in low or b"<filter" in low:
        return True
    return False


def normalize_native_lawn_svg(svg_bytes: bytes):
    """Validate and normalize a Lawnicons-style 192x192 monochrome stroked SVG.
    Returns (svg_str, kind) or (None, reason)."""
    if _svg_has_disqualifiers(svg_bytes):
        return None, "disqualified_tag"
    try:
        root = etree.fromstring(svg_bytes, etree.XMLParser(recover=True, remove_comments=True, huge_tree=True))
        if root is None:
            return None, "parse_err"
    except Exception:
        return None, "parse_err"
    # Check colors & stroke/fill presence
    has_stroke = False
    fill_only_shapes = 0
    total_shapes = 0
    for el in root.iter():
        tag = el.tag.split("}")[-1] if isinstance(el.tag, str) else ""
        if tag in ("linearGradient", "radialGradient", "image", "text", "tspan", "foreignObject"):
            return None, "disqualified_el"
        for attr in ("fill", "stroke"):
            if _is_colored(el.get(attr)):
                return None, "colored"
        if tag in cov.SHAPES:
            total_shapes += 1
            st = (el.get("stroke") or "").strip().lower()
            fl = (el.get("fill") or "").strip().lower()
            if st and st != "none":
                has_stroke = True
            elif fl and fl != "none":
                fill_only_shapes += 1
    if total_shapes == 0:
        return None, "empty"
    if not has_stroke:
        return None, "fill_only"

    # Parse viewBox
    vbs = root.get("viewBox") or root.get("viewbox")
    if vbs:
        vb = [float(x) for x in re.split(r"[\s,]+", vbs.strip())[:4]]
    else:
        vb = [0.0, 0.0, cov._num(root.get("width"), 192.0), cov._num(root.get("height"), 192.0)]
    if vb[2] <= 0 or vb[3] <= 0:
        return None, "bad_vb"

    # If already 192x192 native Lawnicons SVG with NO CSS <style>/inline style/rgb(), keep verbatim.
    # Otherwise run through convert_monochrome_svg() so render.py:glyph_inner() recolors every stroke cleanly!
    txt_raw = svg_bytes.decode("utf-8", errors="replace").strip()
    has_css = ("<style" in txt_raw.lower()) or ('style="' in txt_raw.lower()) or ("rgb(" in txt_raw.lower())
    if not has_css and abs(vb[0]) < 0.01 and abs(vb[1]) < 0.01 and abs(vb[2] - 192.0) < 0.5 and abs(vb[3] - 192.0) < 0.5:
        if 'viewBox=' not in txt_raw and 'viewbox=' not in txt_raw:
            txt_raw = txt_raw.replace("<svg ", '<svg viewBox="0 0 192 192" ', 1)
        return txt_raw, "native192"

    # Non-192 or CSS-styled stroked SVG -> convert via explicit-attribute converter
    return convert_monochrome_svg(svg_bytes, stroke=10.5, outline_filled=False)


def convert_monochrome_svg(svg_bytes: bytes, stroke=10.0, outline_filled=False):
    """Convert any monochrome SVG (black OR white strokes/fills, any viewBox) to 192x192 #000 line art.
    Strips redundant outer frames and centers into [22, 170]."""
    if _svg_has_disqualifiers(svg_bytes):
        return None, "disqualified"
    try:
        root = etree.fromstring(svg_bytes, etree.XMLParser(recover=True, remove_comments=True, huge_tree=True))
        if root is None:
            return None, "parse_err"
    except Exception:
        return None, "parse_err"
    for el in root.iter():
        tag = el.tag.split("}")[-1] if isinstance(el.tag, str) else ""
        if tag in ("linearGradient", "radialGradient", "image", "text", "tspan", "foreignObject"):
            return None, "disqualified_el"
        for attr in ("fill", "stroke"):
            if _is_colored(el.get(attr)):
                return None, "colored"

    vbs = root.get("viewBox") or root.get("viewbox")
    if vbs:
        vb = [float(x) for x in re.split(r"[\s,]+", vbs.strip())[:4]]
    else:
        vb = [0.0, 0.0, cov._num(root.get("width"), 24.0), cov._num(root.get("height"), 24.0)]
    if vb[2] <= 0 or vb[3] <= 0:
        return None, "bad_vb"

    rules = cov._parse_css(root)

    def _visible(color):
        if color is None:
            return False
        c = color.strip().lower()
        return c not in ("none", "transparent", "") and not c.startswith("url(")

    items = []

    def walk(el, inherited, out):
        tag = cov._local(el.tag)
        if tag in ("defs", "style", "title", "desc", "metadata", "clipPath", "mask", "symbol", "pattern") or not tag:
            return
        props = dict(inherited)
        props.pop("opacity", None)
        props.update(rules.get("tag:" + tag, {}))
        for cls in (el.get("class") or "").split():
            props.update(rules.get(cls, {}))
        for k in cov.INHERIT | {"opacity"}:
            if el.get(k) is not None:
                props[k] = el.get(k)
        if el.get("style"):
            props.update(cov._decl(el.get("style")))
        if props.get("display") == "none" or props.get("visibility") == "hidden" or cov._num(props.get("opacity"), 1) < 0.05:
            return
        if tag in ("svg", "g", "a"):
            kids = []
            for ch in el:
                walk(ch, {k: v for k, v in props.items() if k in cov.INHERIT}, kids)
            if not kids:
                return
            tr = el.get("transform") if tag != "svg" else None
            if tr:
                out.append({"group": tr, "kids": kids})
            else:
                out.extend(kids)
            return
        if tag not in cov.SHAPES:
            return
        sw = cov._num(props.get("stroke-width"), 1.0)
        has_stroke = _visible(props.get("stroke")) and sw > 0 and cov._num(props.get("stroke-opacity"), 1) > 0.05
        # SVG default fill is black when neither fill nor stroke is specified
        fill_raw = props.get("fill")
        if fill_raw is None:
            has_fill = not has_stroke
        else:
            has_fill = _visible(fill_raw) and cov._num(props.get("fill-opacity"), 1) > 0.05
        if not has_stroke and not has_fill:
            return
        attrs = {k: el.get(k) for k in cov.GEOM if el.get(k) is not None}
        if "fill-rule" in props:
            attrs["fill-rule"] = props["fill-rule"]
        if has_stroke:
            attrs["fill"] = "#000" if (has_fill and not outline_filled) else "none"
            attrs["stroke"] = "#000"
            attrs["sw_rel"] = 1.0
        elif has_fill:
            if outline_filled:
                attrs["fill"] = "none"
                attrs["stroke"] = "#000"
                attrs["sw_rel"] = 1.0
            else:
                attrs["fill"] = "#000"
                attrs["stroke"] = "none"
        out.append({"tag": tag, "attrs": attrs})

    walk(root, {}, items)
    if not items:
        return None, "empty"

    # Compute geometry bbox to check aspect ratio & fit cleanly to [22, 170]
    bb = cov._bbox(items, vb)
    if not bb:
        return None, "no_bbox"
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    if bw <= 1e-4 or bh <= 1e-4:
        return None, "zero_bbox"
    aspect = max(bw / bh, bh / bw)
    if outline_filled and aspect > 2.2:
        return None, "wide_wordmark"

    # Strip redundant outer frame if stroked
    frames = [i for i, it in enumerate(items) if cov._is_frame(it, vb)]
    if frames:
        rest = [it for i, it in enumerate(items) if i not in frames]
        fb = cov._bbox([items[frames[0]]], vb)
        cb = cov._bbox(rest, vb) if rest else None
        if rest and fb and cb:
            m = 0.04 * vb[2]
            inside = cb[0] > fb[0] + m and cb[1] > fb[1] + m and cb[2] < fb[2] - m and cb[3] < fb[3] - m
            fw, fh = fb[2] - fb[0], fb[3] - fb[1]
            cw0, ch0 = cb[2] - cb[0], cb[3] - cb[1]
            substantial = min(cw0 / fw, ch0 / fh) >= 0.3 and max(cw0 / fw, ch0 / fh) >= 0.5
            if inside and substantial:
                items = rest
                bb = cb
                bw, bh = cw0, ch0

    target = 148.0  # [22, 170]
    scale = target / max(bw, bh)
    tx = 96.0 - (bb[0] + bw / 2.0) * scale
    ty = 96.0 - (bb[1] + bh / 2.0) * scale
    sw_local = stroke / scale
    body = cov._ser(items, sw_local)
    svg = (
        f'<svg xmlns="{SVGNS}" width="192" height="192" viewBox="0 0 192 192" fill="none">'
        f'<g transform="translate({tx:.3f} {ty:.3f}) scale({scale:.5f})" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
    )
    return svg, ("outlined" if outline_filled else "converted")


def convert_vector_drawable(xml_bytes: bytes, stroke=10.0, allow_fill_only=False):
    """Convert an Android VectorDrawable XML (<vector>) to 192x192 #000 line-art SVG."""
    try:
        root = etree.fromstring(xml_bytes, etree.XMLParser(recover=True, remove_comments=True))
        if root is None or cov._local(root.tag) != "vector":
            return None, "not_vector"
    except Exception:
        return None, "parse_err"
    vw = cov._num(root.get(ANDROID_NS + "viewportWidth"), 24.0)
    vh = cov._num(root.get(ANDROID_NS + "viewportHeight"), 24.0)
    if vw <= 0 or vh <= 0:
        return None, "bad_vp"

    has_any_stroke = False
    parts = []

    def walk(el):
        nonlocal has_any_stroke
        tag = cov._local(el.tag)
        if tag == "group":
            tparts = []
            gtx = cov._num(el.get(ANDROID_NS + "translateX"), 0.0)
            gty = cov._num(el.get(ANDROID_NS + "translateY"), 0.0)
            rot = cov._num(el.get(ANDROID_NS + "rotation"), 0.0)
            px = cov._num(el.get(ANDROID_NS + "pivotX"), 0.0)
            py = cov._num(el.get(ANDROID_NS + "pivotY"), 0.0)
            sx = cov._num(el.get(ANDROID_NS + "scaleX"), 1.0)
            sy = cov._num(el.get(ANDROID_NS + "scaleY"), 1.0)
            if gtx or gty:
                tparts.append(f"translate({gtx} {gty})")
            if rot:
                tparts.append(f"rotate({rot} {px} {py})")
            if sx != 1.0 or sy != 1.0:
                tparts.append(f"translate({px} {py}) scale({sx} {sy}) translate({-px} {-py})")
            inner = "".join(walk(ch) for ch in el)
            if not inner:
                return ""
            return f'<g transform="{" ".join(tparts)}">{inner}</g>' if tparts else inner
        if tag == "path":
            d = el.get(ANDROID_NS + "pathData")
            if not d:
                return ""
            sc = el.get(ANDROID_NS + "strokeColor") or ""
            sw = cov._num(el.get(ANDROID_NS + "strokeWidth"), 0.0)
            fc = el.get(ANDROID_NS + "fillColor") or ""
            if _is_colored(sc) or _is_colored(fc):
                return "__COLORED__"
            has_s = bool(sc and sw > 0 and sc.lower() not in ("#00000000", "@android:color/transparent", "none"))
            has_f = bool(fc and fc.lower() not in ("#00000000", "@android:color/transparent", "none"))
            if has_s:
                has_any_stroke = True
                return f'<path d="{d}" fill="none" stroke="#000" stroke-width="{sw}"/>'
            if has_f and allow_fill_only:
                return f'<path d="{d}" fill="#000" stroke="none"/>'
        return ""

    body = "".join(walk(ch) for ch in root)
    if "__COLORED__" in body or not body or (not has_any_stroke and not allow_fill_only):
        return None, "no_stroke_or_colored"
    raw_svg = f'<svg xmlns="{SVGNS}" width="{vw}" height="{vh}" viewBox="0 0 {vw} {vh}" fill="none">{body}</svg>'
    return convert_monochrome_svg(raw_svg.encode("utf-8"), stroke=stroke, outline_filled=False)


# ------------------------------------------------------------------ Raster crispness & adaptive stroke gate

def raster_quality_gate(candidates: dict):
    """Evaluate candidate SVGs via Chromium batch rasterization.

    candidates: {key: {"svg_by_w": {w: svg_str}, "outlined": bool, "native": bool}}
    Returns: {key: (best_svg, chosen_w, metrics)} for passing SVGs only.
    """
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright

    # Build flat list of (key, tag, svg_str)
    # For native Lawnicons SVGs: only render at 128px to verify non-empty, not solid blob, not clipped
    # For converted/outlined SVGs: render at w in (10.0, 8.5, 7.0) dilated by 1.5x plus base to pick adaptive stroke and reject clumped outlines!
    PX = 128
    GRID = 10
    PER = GRID * GRID
    DIL = 1.5

    flat = []
    lengths = {}
    for k, info in candidates.items():
        if info["native"]:
            flat.append((k, "check", info["svg_by_w"][12.0]))
        else:
            # Compute stroke length once from base 8.5 SVG
            w_ref = next(iter(info["svg_by_w"]))
            try:
                L = cov._stroke_length(info["svg_by_w"][w_ref])
            except Exception:
                L = 0.0
            lengths[k] = L
            for w, s in info["svg_by_w"].items():
                flat.append((k, f"base_{w}", s))
                if L > 0:
                    flat.append((k, f"dil_{w}", cov._scale_sw(s, f=DIL)))

    print(f"raster_quality_gate: rendering {len(flat)} checks for {len(candidates)} icons...", flush=True)
    metrics = {}  # (k, tag) -> (ink_frac, border_ink, ink_px)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": GRID * PX, "height": GRID * PX})
        for start in range(0, len(flat), PER):
            chunk = flat[start:start + PER]
            body = "".join(
                re.sub(
                    r"<svg ",
                    f'<svg style="position:absolute;left:{(i % GRID) * PX}px;top:{(i // GRID) * PX}px" ',
                    s.replace('width="192" height="192"', f'width="{PX}" height="{PX}"'),
                    count=1,
                )
                for i, (_, _, s) in enumerate(chunk)
            )
            pg.set_content(f'<html><body style="margin:0;background:#fff;position:relative">{body}</body></html>')
            im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert("L"), dtype=np.float32)
            for i, (k, tag, _) in enumerate(chunk):
                x, y = (i % GRID) * PX, (i // GRID) * PX
                cell = (255.0 - im[y:y + PX, x:x + PX]) / 255.0
                ink_px = float(cell.sum())
                ink_frac = ink_px / (PX * PX)
                # Border check (outermost 2px)
                border = float(cell[:2, :].max() + cell[-2:, :].max() + cell[:, :2].max() + cell[:, -2:].max())
                metrics[(k, tag)] = (ink_frac, border, ink_px)
        b.close()

    sc = (PX / 192.0) ** 2
    passed = {}
    rejected = {}
    for k, info in candidates.items():
        if info["native"]:
            ink_frac, border, _ = metrics[(k, "check")]
            if ink_frac < 0.012:
                rejected[k] = f"empty({ink_frac:.3f})"
            elif ink_frac > 0.34:
                rejected[k] = f"blob({ink_frac:.3f})"
            else:
                passed[k] = (info["svg_by_w"][12.0], 12.0, {"ink": round(ink_frac, 4)})
            continue

        L = lengths.get(k, 0.0)
        ws = sorted(info["svg_by_w"].keys(), reverse=True)
        # Pick largest stroke width w that stays cleanly separated and not blobby
        best = None
        for w in ws:
            ink_frac, border, ink_px = metrics[(k, f"base_{w}")]
            if ink_frac < 0.012 or ink_frac > 0.30:
                continue
            if L > 0:
                _, _, dil_px = metrics[(k, f"dil_{w}")]
                sep_ratio = dil_px / (L * w * DIL * sc)
            else:
                sep_ratio = 0.0
            # Threshold: outlined filled logos need slightly stricter separation (>= 0.56) so double lines don't clump
            thr = 0.56 if info["outlined"] else 0.50
            if sep_ratio >= thr:
                best = (w, sep_ratio, ink_frac)
                break
        if best is None and not info["outlined"]:
            # For natively stroked icons (e.g. Arcticons PRs / Monotone / Cayicons stroked), keep thinnest step if not blobby
            w = ws[-1]
            ink_frac, border, _ = metrics[(k, f"base_{w}")]
            if 0.012 <= ink_frac <= 0.28:
                best = (w, 0.0, ink_frac)
        if best is None:
            w = ws[-1]
            ink_frac, _, _ = metrics[(k, f"base_{w}")]
            dil_px = metrics.get((k, f"dil_{w}"), (0, 0, 0))[2]
            sr = dil_px / (L * w * DIL * sc) if L > 0 else 0.0
            rejected[k] = f"clumped_or_blob(ink={ink_frac:.3f},sep={sr:.3f})"
        else:
            w, sr, ink_frac = best
            passed[k] = (info["svg_by_w"][w], w, {"ink": round(ink_frac, 4), "sep": round(sr, 3)})

    print(f"raster_quality_gate: passed={len(passed)}, rejected={len(rejected)}", flush=True)
    return passed, rejected


# ------------------------------------------------------------------ Parsers

def parse_appfilter_xml_bytes(data: bytes):
    out = []
    try:
        root = etree.fromstring(data, etree.XMLParser(recover=True, remove_comments=True))
        if root is None:
            return out
    except Exception:
        return out
    for e in root.iter("item"):
        r = norm_comp(e.get("component") or "")
        if not r:
            continue
        d = (e.get("drawable") or "").strip().lower()
        n = html.unescape((e.get("name") or "").strip())
        out.append((r[0], r[1], r[2], d, n))
    return out


def parse_pr_appfilter_patch(patch: str):
    """Extract added <item component=... drawable=... name=.../> lines from a unified diff."""
    out = []
    for line in patch.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        cm = re.search(r'component="([^"]+)"', line)
        dm = re.search(r'drawable="([^"]+)"', line)
        nm = re.search(r'name="([^"]+)"', line)
        if cm and dm:
            r = norm_comp(cm.group(1))
            if r:
                out.append((r[0], r[1], r[2], dm.group(1).strip().lower(), html.unescape(nm.group(1).strip()) if nm else ""))
    return out


def parse_requests_json(p: Path):
    out = []
    data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
    if isinstance(data, dict) and isinstance(data.get("apps"), list):
        for a in data["apps"]:
            cn = (a.get("componentName") or "").strip()
            if "/" not in cn:
                continue
            r = norm_comp(f"ComponentInfo{{{cn}}}")
            if r:
                out.append((r[0], r[1], r[2], "", (a.get("label") or "").strip(), int(a.get("requestCount") or 1)))
    elif isinstance(data, list):
        for a in data:
            if not isinstance(a, dict):
                continue
            cn = (a.get("componentInfo") or a.get("component") or "").strip()
            if "/" not in cn:
                continue
            if not cn.startswith("ComponentInfo{"):
                cn = f"ComponentInfo{{{cn}}}"
            r = norm_comp(cn)
            if r:
                out.append((r[0], r[1], r[2], (a.get("drawable") or "").strip().lower(), (a.get("appName") or "").strip(), 1))
    return out


# ------------------------------------------------------------------ Strict brand matching (Simple Icons & selfhst)

def strict_brand_vendor_match(pkg: str, brand_norm: str, slug_norm: str, dom: str = "") -> bool:
    if len(brand_norm) < 4:
        return False
    if brand_norm in COMMON_BRAND_WORDS:
        return False
    segs = [norm_name(s) for s in pkg.split(".")]
    if len(segs) < 2:
        return False
    tld, vendor = segs[0], segs[1]
    app_seg = segs[2] if len(segs) >= 3 else ""
    valid_tlds = {"com", "org", "net", "io", "app", "tv", "co", "ai", "dev", "me", "de", "fr", "uk", "jp", "cn", "in", "br", "ru", "eu", "ch", "nl", "se", "au", "ca", "es", "it", "pl", "xyz"}
    if tld not in valid_tlds:
        return False
    if vendor == brand_norm or vendor == slug_norm or (dom and len(dom) >= 4 and vendor == dom):
        return True
    if len(brand_norm) >= 6 and app_seg and (app_seg == brand_norm or app_seg == slug_norm):
        return True
    return False


def si_slug(title: str) -> str:
    s = title.lower()
    for a, b in [("+", "plus"), (".", "dot"), ("&", "and"), ("đ", "d"), ("ħ", "h"), ("ı", "i"), ("ĸ", "k"), ("ŀ", "l"), ("ł", "l"), ("ß", "ss"), ("ŧ", "t")]:
        s = s.replace(a, b)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", s)


# ------------------------------------------------------------------ Main pipeline

def main():
    scratch_arg = None
    no_raster = False
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == "--scratch":
            scratch_arg = Path(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--no-raster":
            no_raster = True
            i += 1
        else:
            i += 1

    scratch = scratch_arg or Path(os.environ.get("COVERAGE_SCRATCH") or os.environ.get("NI_SCRATCH") or (ROOT / "work"))
    packs_dir = scratch / "packs"
    af_dir = packs_dir / "appfilters"
    zips_dir = packs_dir / "zips"
    fetched_dir = packs_dir / "fetched_svgs"

    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    # Filter to BASE Lawnicons + Arcticons icons only so hunt_packs.py is 100% idempotent
    # even after coverage.py merges packs.json into build/catalog.json!
    cat_icons = {d: v for d, v in cat["icons"].items() if v.get("source") in ("lawnicons", "arcticons")}
    base_af_comps = set()
    for base_af in [
        scratch / "lawn" / "lawnicons-develop" / "app" / "assets" / "appfilter.xml",
        scratch / "arc" / "Arcticons-main" / "app" / "src" / "main" / "assets" / "appfilter.xml",
        scratch / "arc" / "Arcticons-main" / "newicons" / "appfilter.xml",
    ]:
        if base_af.exists():
            for c, _pkg, _act, _d, _nm in parse_appfilter_xml_bytes(base_af.read_bytes()):
                base_af_comps.add(c)
    if base_af_comps:
        cat_comps = {c: d for c, d in cat["components"].items() if d in cat_icons and c in base_af_comps}
    else:
        cat_comps = {c: d for c, d in cat["components"].items() if d in cat_icons}
    priv_pkgs = private_packages()
    custom_drawables = existing_custom_drawables()
    custom_pkgs = existing_custom_pkgs()

    # Build canonical catalog package -> drawable map
    pkg_items = {}
    for c, d in cat_comps.items():
        m = COMP_RE.match(c)
        if m:
            pkg_items.setdefault(m.group(1), []).append((d, cat_icons[d]["source"]))
    cat_pkgs = set(pkg_items.keys())

    canon_pkg = {}
    multi_pkg = {}
    for pkg, items in pkg_items.items():
        if pkg in priv_pkgs:
            continue
        ds = [d for d, _ in items]
        bases = {re.sub(r"_\d+$", "", d) for d in ds}
        if len(bases) == 1:
            canon_pkg[pkg] = max(set(ds), key=lambda x: (ds.count(x), -len(x)))
        else:
            lawn_ds = [d for d, s in items if s == "lawnicons"]
            arc_ds = [d for d, s in items if s == "arcticons"]
            if len({re.sub(r"_\d+$", "", d) for d in lawn_ds}) == 1 and len({re.sub(r"_\d+$", "", d) for d in arc_ds}) <= 1:
                canon_pkg[pkg] = max(set(lawn_ds), key=lambda x: (lawn_ds.count(x), -len(x)))
            else:
                multi_pkg[pkg] = set(ds)

    print(f"Catalog loaded: {len(cat_icons)} icons, {len(cat_comps)} comps, {len(cat_pkgs)} pkgs "
          f"({len(canon_pkg)} single-app, {len(multi_pkg)} multi-app); {len(priv_pkgs)} private excluded", flush=True)

    # -------------------------------------------------------------- Phase 1: Collect ALL appfilters & request DBs
    # Ordered: permissive/CC (tier 0) first, GPL factual lookups (tier 1) second
    af_sources = []
    for p in sorted(af_dir.glob("*.xml")):
        sid = p.stem
        if sid not in SOURCE_META:
            continue
        af_sources.append((SOURCE_META[sid]["tier"], sid, "xml", p))
    for sid, p in [
        ("arcticons_combined", ROOT / "third_party" / "appfilters" / "arcticons_combined.xml"),
        ("arcticons_requests", ROOT / "third_party" / "appfilters" / "arcticons_requests.xml"),
        ("arcticons_updatable", packs_dir / "arcticons_updatable.json"),
        ("lawnicons_requests", af_dir / "lawnicons_requests.json"),
        ("monocons_requests", af_dir / "monocons_requests.json"),
    ]:
        if p.exists():
            af_sources.append((SOURCE_META[sid]["tier"], sid, p.suffix[1:], p))
    af_sources.sort(key=lambda x: (x[0], x[1]))

    parsed_packs = {}  # sid -> list of (c, pkg, act, d, name)
    all_uncovered_by_pkg = {}  # pkg -> {"comps": set(), "labels": [(cnt, lbl)], "sources": set()}
    all_comps_by_pkg = {}  # pkg -> [(c, sid)]

    for tier, sid, kind, p in af_sources:
        if kind == "xml":
            rows = parse_appfilter_xml_bytes(p.read_bytes())
            parsed_packs[sid] = rows
            for c, pkg, act, d, name in rows:
                if pkg in priv_pkgs:
                    continue
                all_comps_by_pkg.setdefault(pkg, []).append((c, sid))
                if pkg not in cat_pkgs:
                    rec = all_uncovered_by_pkg.setdefault(pkg, {"comps": set(), "labels": [], "sources": set()})
                    rec["comps"].add(c)
                    rec["sources"].add(sid)
                    if name:
                        rec["labels"].append((1, name))
        else:
            rows = parse_requests_json(p)
            parsed_packs[sid] = [(c, pkg, act, d, name) for c, pkg, act, d, name, _ in rows]
            for c, pkg, act, d, name, cnt in rows:
                if pkg in priv_pkgs:
                    continue
                all_comps_by_pkg.setdefault(pkg, []).append((c, sid))
                if pkg not in cat_pkgs:
                    rec = all_uncovered_by_pkg.setdefault(pkg, {"comps": set(), "labels": [], "sources": set()})
                    rec["comps"].add(c)
                    rec["sources"].add(sid)
                    if name:
                        rec["labels"].append((cnt, name))

    # -------------------------------------------------------------- Phase 2: Component enrichment (extra_mappings)
    extra_mappings = {}  # comp -> existing catalog drawable
    mapping_source = {}  # comp -> (sid, tier_rule)
    source_mapping_counts = {}

    def record_mapping(c, target_draw, sid, rule):
        if c in cat_comps or c in extra_mappings:
            return False
        if target_draw not in cat_icons:
            return False
        pkg = COMP_RE.match(c).group(1)
        if pkg in priv_pkgs:
            return False
        extra_mappings[c] = target_draw
        mapping_source[c] = (sid, rule)
        source_mapping_counts[sid] = source_mapping_counts.get(sid, 0) + 1
        return True

    # Tier 1 & 2: Exact same-package activity enrichment (permissive/CC first, then GPL facts)
    for tier, sid, kind, _ in af_sources:
        for c, pkg, act, d_ext, name in parsed_packs.get(sid, []):
            if c in cat_comps or c in extra_mappings or pkg in priv_pkgs:
                continue
            if pkg in canon_pkg:
                record_mapping(c, canon_pkg[pkg], sid, "same_pkg")
            elif pkg in multi_pkg and d_ext and d_ext in multi_pkg[pkg]:
                record_mapping(c, d_ext, sid, "same_multi_exact_draw")

    # Tier 3: Strict icon-pack co-mapping consensus (curated icon packs only, never request lists)
    REQUEST_SIDS = {"arcticons_requests", "arcticons_combined", "arcticons_updatable", "lawnicons_requests", "monocons_requests"}
    co_samples = []
    for tier, sid, kind, _ in af_sources:
        if sid in REQUEST_SIDS:
            continue
        by_draw = {}
        for c, pkg, act, d_ext, name in parsed_packs.get(sid, []):
            if pkg in priv_pkgs or not d_ext or d_ext == "lookup":
                continue
            by_draw.setdefault(d_ext, []).append((c, pkg, name))
        for d_ext, items in by_draw.items():
            if is_generic_drawable(d_ext):
                continue
            pkgs = {pkg for _, pkg, _ in items}
            if len(pkgs) < 2 or len(pkgs) > 40:
                continue
            known_draws = {pkg: canon_pkg[pkg] for pkg in pkgs if pkg in canon_pkg}
            if not known_draws:
                continue
            # Require 100% agreement on base catalog drawable
            bases = {re.sub(r"_\d+$", "", v) for v in known_draws.values()}
            if len(bases) != 1:
                continue
            vals = list(known_draws.values())
            target_draw = max(set(vals), key=lambda x: (vals.count(x), -len(x)))
            if is_generic_drawable(target_draw):
                continue
            d_clean = re.sub(r"[^a-z0-9]", "", d_ext)
            t_clean = re.sub(r"[^a-z0-9]", "", target_draw)
            tok_ok = len(d_clean) >= 4 and (d_clean in t_clean or t_clean in d_clean)
            for c, pkg, name in items:
                if c in cat_comps or c in extra_mappings or pkg in cat_pkgs or pkg in custom_pkgs:
                    continue
                parts = pkg.split(".")
                vendor_ok = any(
                    kp.split(".")[:2] == parts[:2]
                    and len(parts) >= 2
                    and parts[1] not in ("android", "google", "app", "mobile", "apps", "miui", "samsung", "huawei", "oppo", "vivo")
                    for kp in known_draws
                )
                if tok_ok or vendor_ok:
                    if record_mapping(c, target_draw, sid, f"co_map:{d_ext}"):
                        if len(co_samples) < 50:
                            co_samples.append((c, target_draw, sid, d_ext))

    # Tier 4: Strict package-flavor/region suffix equivalence
    suffix_samples = []
    for tier, sid, kind, _ in af_sources:
        for c, pkg, act, d_ext, name in parsed_packs.get(sid, []):
            if c in cat_comps or c in extra_mappings or pkg in cat_pkgs or pkg in custom_pkgs or pkg in priv_pkgs:
                continue
            matched = None
            for suf in SAFE_PKG_SUFFIXES:
                if suf.startswith(".") and pkg.endswith(suf):
                    base = pkg[:-len(suf)]
                    if base in canon_pkg and not is_generic_drawable(canon_pkg[base]):
                        matched = (base, canon_pkg[base], suf)
                        break
                elif not suf.startswith(".") and pkg.endswith(suf) and len(pkg) - len(suf) >= 8:
                    base = pkg[:-len(suf)]
                    if base in canon_pkg and not is_generic_drawable(canon_pkg[base]):
                        matched = (base, canon_pkg[base], suf)
                        break
            if not matched:
                for suf in REV_PKG_SUFFIXES:
                    cand = pkg + suf
                    if cand in canon_pkg and not is_generic_drawable(canon_pkg[cand]):
                        matched = (cand, canon_pkg[cand], "rev:" + suf)
                        break
            if matched:
                base, target_draw, rule = matched
                if record_mapping(c, target_draw, sid, f"suffix:{rule}"):
                    if len(suffix_samples) < 50:
                        suffix_samples.append((c, target_draw, sid, base, rule))

    # Propagate newly mapped packages to all other components of the SAME package across all sources!
    mapped_new_pkgs = {}
    for c, d in extra_mappings.items():
        pkg = COMP_RE.match(c).group(1)
        if pkg not in cat_pkgs:
            mapped_new_pkgs.setdefault(pkg, d)
    propagated = 0
    for pkg, target_draw in mapped_new_pkgs.items():
        for c, sid in all_comps_by_pkg.get(pkg, []):
            if record_mapping(c, target_draw, sid, "same_mapped_pkg"):
                propagated += 1

    print(f"Extra mappings summary: total={len(extra_mappings)} "
          f"(same_pkg={sum(1 for _, r in mapping_source.values() if r.startswith('same_pkg') or r == 'same_multi_exact_draw')}, "
          f"co_map={sum(1 for _, r in mapping_source.values() if r.startswith('co_map:'))}, "
          f"suffix={sum(1 for _, r in mapping_source.values() if r.startswith('suffix:'))}, "
          f"propagated={propagated})", flush=True)

    # -------------------------------------------------------------- Phase 3: Harvest NEW monochrome artwork
    # Only for packages NOT in cat_pkgs, NOT in custom_pkgs, NOT already mapped by extra_mappings, NOT private!
    already_covered_pkgs = cat_pkgs | custom_pkgs | set(mapped_new_pkgs.keys()) | priv_pkgs
    used_drawable_names = set(cat_icons.keys()) | custom_drawables

    def alloc_drawable_name(raw_name: str, src_tag: str = "") -> str:
        base = cov._res_name(raw_name)
        if base in cov.JAVA_KW:
            base += "_icon"
        n = base
        if n in used_drawable_names and src_tag:
            n = cov._res_name(f"{base}_{src_tag}")
        k = 2
        while n in used_drawable_names:
            n = f"{base}_{k}"
            k += 1
        used_drawable_names.add(n)
        return n

    # Candidate artwork dict: key -> {
    #   "source": sid, "raw_name": stem, "comps": {c: name}, "pkgs": set(),
    #   "svg_by_w": {w: svg_str}, "outlined": bool, "native": bool, "app_name": str
    # }
    artwork_candidates = {}
    claimed_new_pkgs = set()

    def register_candidate(sid, stem, comps_list, svg_by_w, native=False, outlined=False, app_name=""):
        # Keep only components whose pkg is not already covered or claimed by a higher-priority artwork source
        valid = [(c, pkg, nm) for c, pkg, nm in comps_list if pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs]
        if not valid:
            return False
        if is_generic_drawable(stem) or stem in VISUAL_SKIP_DRAWABLES:
            return False
        key = f"{sid}::{stem}"
        if key in artwork_candidates:
            return False
        pkgs = {pkg for _, pkg, _ in valid}
        claimed_new_pkgs.update(pkgs)
        best_name = app_name or next((nm for _, _, nm in valid if nm), "")
        artwork_candidates[key] = {
            "source": sid,
            "raw_name": stem,
            "comps": {c: nm for c, _, nm in valid},
            "pkgs": pkgs,
            "svg_by_w": svg_by_w,
            "native": native,
            "outlined": outlined,
            "app_name": best_name,
        }
        return True

    # 3.1: lawnicons_head (Apache-2.0, native 192x192 stroke-12)
    lh_zip = zips_dir / "lawnicons_head.zip"
    if lh_zip.exists():
        zf = zipfile.ZipFile(lh_zip)
        svg_entries = {Path(n).stem.lower(): n for n in zf.namelist() if "/svgs/" in n and n.endswith(".svg")}
        by_d = {}
        for c, pkg, act, d, nm in parsed_packs.get("lawnicons_head", []):
            by_d.setdefault(d, []).append((c, pkg, nm))
        cnt = 0
        for d, items in sorted(by_d.items()):
            if d not in svg_entries:
                continue
            if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                continue
            svg_txt, kind = normalize_native_lawn_svg(zf.read(svg_entries[d]))
            if svg_txt:
                if register_candidate("lawnicons_head", d, items, {12.0: svg_txt}, native=(kind == "native192"), outlined=False):
                    cnt += 1
        print(f"Source lawnicons_head: {cnt} candidate icons", flush=True)

    # 3.2: lawnicons_prs (Apache-2.0, open PRs with appfilter diffs)
    prs_json = packs_dir / "prs" / "lawnicons_prs.json"
    if prs_json.exists():
        prs = json.loads(prs_json.read_text(encoding="utf-8"))
        cnt = 0
        for pr in prs:
            if not pr.get("has_af") or not pr.get("af_patch"):
                continue
            rows = parse_pr_appfilter_patch(pr["af_patch"])
            by_d = {}
            for c, pkg, act, d, nm in rows:
                by_d.setdefault(d, []).append((c, pkg, nm))
            for d, items in sorted(by_d.items()):
                svg_p = fetched_dir / "lawnicons_prs" / f"pr{pr['number']}__{d}.svg"
                if not svg_p.exists():
                    continue
                if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                    continue
                svg_txt, kind = normalize_native_lawn_svg(svg_p.read_bytes())
                if svg_txt:
                    if register_candidate("lawnicons_prs", d, items, {12.0: svg_txt}, native=(kind == "native192"), outlined=False):
                        cnt += 1
        print(f"Source lawnicons_prs: {cnt} candidate icons", flush=True)

    # 3.3: arcticons_prs (CC BY-SA 4.0, open PRs #3797 / #3792)
    aprs_json = packs_dir / "prs" / "arcticons_prs.json"
    if aprs_json.exists():
        aprs = json.loads(aprs_json.read_text(encoding="utf-8"))
        cnt = 0
        for pr in aprs:
            rows = parse_pr_appfilter_patch(pr.get("af_patch", ""))
            by_d = {}
            for c, pkg, act, d, nm in rows:
                by_d.setdefault(d, []).append((c, pkg, nm))
            for d, items in sorted(by_d.items()):
                svg_p = fetched_dir / "arcticons_prs" / f"pr{pr['number']}__{d}.svg"
                if not svg_p.exists():
                    continue
                if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                    continue
                raw = svg_p.read_text(encoding="utf-8", errors="replace")
                vers = {}
                for w in (10.0, 8.5, 7.0):
                    s, _ = cov.convert_text(raw, stroke=w)
                    if s:
                        vers[w] = s
                if vers:
                    if register_candidate("arcticons_prs", d, items, vers, native=False, outlined=False):
                        cnt += 1
        print(f"Source arcticons_prs: {cnt} candidate icons", flush=True)

    # 3.4: meowicons, lawnicons_flumpy, lawnicons_unofficial, adaptkons (Apache-2.0 Lawnicons forks, fetched_svgs)
    for sid in ("meowicons", "lawnicons_flumpy", "lawnicons_unofficial", "adaptkons"):
        sdir = fetched_dir / sid
        if not sdir.exists():
            continue
        by_d = {}
        for c, pkg, act, d, nm in parsed_packs.get(sid, []):
            by_d.setdefault(d, []).append((c, pkg, nm))
        cnt = 0
        for d, items in sorted(by_d.items()):
            svg_p = sdir / f"{d}.svg"
            if not svg_p.exists():
                continue
            if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                continue
            svg_txt, kind = normalize_native_lawn_svg(svg_p.read_bytes())
            if svg_txt:
                if register_candidate(sid, d, items, {12.0: svg_txt}, native=(kind == "native192"), outlined=False):
                    cnt += 1
        print(f"Source {sid}: {cnt} candidate icons", flush=True)

    # 3.5: lawnicons_moto, puffericons, saricons (Apache-2.0 zips, native stroked only)
    for sid, zname in [("lawnicons_moto", "lawnicons_moto.zip"), ("puffericons", "puffericons.zip"), ("saricons", "saricons.zip")]:
        zp = zips_dir / zname
        if not zp.exists():
            continue
        zf = zipfile.ZipFile(zp)
        svg_entries = {Path(n).stem.lower(): n for n in zf.namelist() if "/svgs/" in n and n.endswith(".svg")}
        by_d = {}
        if sid in parsed_packs:
            for c, pkg, act, d, nm in parsed_packs[sid]:
                by_d.setdefault(d, []).append((c, pkg, nm))
        else:
            # saricons uses grayscale_icon_map.xml (package only, resolve real component from all_comps_by_pkg)
            gmaps = [n for n in zf.namelist() if n.endswith("grayscale_icon_map.xml")]
            for gm in gmaps:
                root = etree.fromstring(zf.read(gm), etree.XMLParser(recover=True))
                if root is None:
                    continue
                for e in root.iter("icon"):
                    pkg = (e.get("package") or "").strip()
                    d = (e.get("drawable") or "").replace("@drawable/", "").strip().lower()
                    nm = (e.get("name") or "").strip()
                    if pkg and d and pkg in all_comps_by_pkg:
                        for c, _ in all_comps_by_pkg[pkg][:3]:
                            by_d.setdefault(d, []).append((c, pkg, nm))
        cnt = 0
        for d, items in sorted(by_d.items()):
            if d not in svg_entries:
                continue
            if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                continue
            svg_txt, kind = normalize_native_lawn_svg(zf.read(svg_entries[d]))
            if svg_txt:
                if register_candidate(sid, d, items, {12.0: svg_txt}, native=(kind == "native192"), outlined=False):
                    cnt += 1
        print(f"Source {sid}: {cnt} candidate icons", flush=True)

    # 3.6: monotone_icons (MIT, pure monoline VectorDrawables, Codeberg)
    mz = zips_dir / "monotone_icons.zip"
    if mz.exists():
        zf = zipfile.ZipFile(mz)
        vd_entries = {Path(n).stem.lower(): n for n in zf.namelist() if "/drawable" in n and n.endswith(".xml")}
        af_entries = [n for n in zf.namelist() if n.endswith("appfilter.xml")]
        by_d = {}
        for af in af_entries:
            root = etree.fromstring(zf.read(af), etree.XMLParser(recover=True))
            if root is None:
                continue
            for e in root.iter("item"):
                c_raw = (e.get("component") or "").strip()
                d = (e.get("drawable") or "").strip().lower()
                if not d:
                    continue
                r = norm_comp(c_raw)
                if r:
                    by_d.setdefault(d, []).append((r[0], r[1], ""))
                elif c_raw.startswith("ComponentInfo{") and "/" not in c_raw:
                    pkg = c_raw[len("ComponentInfo{"):-1].strip()
                    if pkg in all_comps_by_pkg:
                        for c, _ in all_comps_by_pkg[pkg][:3]:
                            by_d.setdefault(d, []).append((c, pkg, ""))
        cnt = 0
        for d, items in sorted(by_d.items()):
            if d not in vd_entries:
                continue
            if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                continue
            vers = {}
            raw = zf.read(vd_entries[d])
            for w in (10.0, 8.5, 7.0):
                s, _ = convert_vector_drawable(raw, stroke=w, allow_fill_only=False)
                if s:
                    vers[w] = s
            if vers:
                if register_candidate("monotone_icons", d, items, vers, native=False, outlined=False):
                    cnt += 1
        print(f"Source monotone_icons: {cnt} candidate icons", flush=True)

    # 3.7: cayicons_revived (Apache-2.0 Chinese Lawnicons fork: native stroked first, then clean outlined filled!)
    cz = zips_dir / "cayicons_revived.zip"
    if cz.exists():
        zf = zipfile.ZipFile(cz)
        svg_entries = {Path(n).stem.lower(): n for n in zf.namelist() if "/svgs/" in n and n.endswith(".svg")}
        by_d = {}
        for c, pkg, act, d, nm in parsed_packs.get("cayicons_revived", []):
            by_d.setdefault(d, []).append((c, pkg, nm))
        cnt_stroke, cnt_out = 0, 0
        for d, items in sorted(by_d.items()):
            if d not in svg_entries:
                continue
            if not any(pkg not in already_covered_pkgs and pkg not in claimed_new_pkgs for _, pkg, _ in items):
                continue
            raw = zf.read(svg_entries[d])
            svg_txt, kind = normalize_native_lawn_svg(raw)
            if svg_txt and kind == "native192":
                if register_candidate("cayicons_revived", d, items, {12.0: svg_txt}, native=True, outlined=False):
                    cnt_stroke += 1
            else:
                # Non-192 cayicons SVGs are mostly filled silhouettes (sometimes with both fill & stroke)
                # Outline them cleanly (fill="none") so they render as crisp line art instead of white blobs!
                vers = {}
                for w in (8.5, 7.0):
                    s, _ = convert_monochrome_svg(raw, stroke=w, outline_filled=True)
                    if s:
                        vers[w] = s
                if vers and register_candidate("cayicons_revived", d, items, vers, native=False, outlined=True):
                    cnt_out += 1
        print(f"Source cayicons_revived: {cnt_stroke} stroked + {cnt_out} outlined candidates", flush=True)

    # 3.8: simple_icons (CC0-1.0, STRICT reverse-DNS vendor-verified uncovered brands, crisp outline conversion)
    si_zip = packs_dir / "simple-icons.zip"
    if si_zip.exists():
        zsi = zipfile.ZipFile(si_zip)
        si_svgs = {Path(n).stem: n for n in zsi.namelist() if "/icons/" in n and n.endswith(".svg")}
        data_f = [n for n in zsi.namelist() if n.endswith("simple-icons.json")][0]
        raw = json.loads(zsi.read(data_f).decode("utf-8"))
        si_list = raw if isinstance(raw, list) else raw.get("icons", [])
        brand_by_norm = {}
        for it in si_list:
            slug = it.get("slug") or si_slug(it["title"])
            if slug not in si_svgs:
                continue
            title = it["title"]
            nt = norm_name(title)
            if len(nt) < 4:
                continue
            src_url = it.get("source") or ""
            dom = ""
            m = re.search(r"https?://(?:www\.)?([^/]+)", src_url)
            if m:
                host = m.group(1).lower()
                if host not in ("github.com", "commons.wikimedia.org", "en.wikipedia.org", "cdn.worldvectorlogo.com", "seeklogo.com", "worldvectorlogo.com", "upload.wikimedia.org"):
                    parts = host.split(".")
                    dom = parts[-2] if len(parts) >= 2 else parts[0]
            brand_by_norm.setdefault(nt, (slug, title, dom))

        by_slug = {}
        for pkg, rec in all_uncovered_by_pkg.items():
            if pkg in already_covered_pkgs or pkg in claimed_new_pkgs or not rec["labels"]:
                continue
            # Pick highest-vote label
            lbl = max(rec["labels"], key=lambda x: x[0])[1]
            if not is_pure_ascii_label(lbl):
                continue
            nl = norm_name(lbl)
            if nl not in brand_by_norm:
                continue
            slug, title, dom = brand_by_norm[nl]
            if strict_brand_vendor_match(pkg, nl, slug, dom):
                for c in sorted(rec["comps"]):
                    by_slug.setdefault(slug, []).append((c, pkg, title))

        cnt = 0
        for slug, items in sorted(by_slug.items()):
            if slug not in VERIFIED_SIMPLE_ICONS:
                continue
            raw_svg = zsi.read(si_svgs[slug])
            vers = {}
            for w in (8.5, 7.0):
                s, _ = convert_monochrome_svg(raw_svg, stroke=w, outline_filled=True)
                if s:
                    vers[w] = s
            if vers:
                if register_candidate("simple_icons", slug, items, vers, native=False, outlined=True, app_name=items[0][2]):
                    cnt += 1
        print(f"Source simple_icons (CC0-1.0): {cnt} strict vendor-verified brand candidates", flush=True)

    # 3.9: selfhst_icons (CC BY 4.0, STRICT reverse-DNS vendor-verified uncovered FOSS/homelab brands, -dark.svg)
    sh_idx = packs_dir / "selfhst_index.json"
    if sh_idx.exists():
        sh_data = json.loads(sh_idx.read_text(encoding="utf-8"))
        sh_by_norm = {}
        for it in sh_data:
            if it.get("SVG") != "Yes" or it.get("Dark") != "Yes":
                continue
            name, ref = it["Name"], it["Reference"]
            nt = norm_name(name)
            if len(nt) >= 4:
                sh_by_norm.setdefault(nt, (ref, name))

        by_ref = {}
        for pkg, rec in all_uncovered_by_pkg.items():
            if pkg in already_covered_pkgs or pkg in claimed_new_pkgs or not rec["labels"]:
                continue
            lbl = max(rec["labels"], key=lambda x: x[0])[1]
            if not is_pure_ascii_label(lbl):
                continue
            nl = norm_name(lbl)
            if nl not in sh_by_norm:
                continue
            ref, name = sh_by_norm[nl]
            if strict_brand_vendor_match(pkg, nl, norm_name(ref)):
                for c in sorted(rec["comps"]):
                    by_ref.setdefault(ref, []).append((c, pkg, name))

        # Fetch missing -dark.svg files into fetched_svgs/selfhst_icons/
        sh_dir = fetched_dir / "selfhst_icons"
        sh_dir.mkdir(parents=True, exist_ok=True)
        to_dl = [ref for ref in sorted(by_ref) if not (sh_dir / f"{ref}-dark.svg").exists()]
        if to_dl:
            print(f"Fetching {len(to_dl)} selfhst/icons monochrome -dark.svg files...", flush=True)
            def _dl_sh(ref):
                dst = sh_dir / f"{ref}-dark.svg"
                u = f"https://raw.githubusercontent.com/selfhst/icons/main/svg/{ref}-dark.svg"
                p = subprocess.run(["curl.exe", "-sSL", "--fail", "--max-time", "20", "-o", str(dst), u], capture_output=True)
                if p.returncode != 0 or not dst.exists() or dst.stat().st_size < 50 or b"<svg" not in dst.read_bytes()[:400].lower():
                    dst.unlink(missing_ok=True)
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
                list(ex.map(_dl_sh, to_dl))

        cnt = 0
        for ref, items in sorted(by_ref.items()):
            if ref not in VERIFIED_SELFHST_ICONS:
                continue
            svg_p = sh_dir / f"{ref}-dark.svg"
            if not svg_p.exists():
                continue
            raw_svg = svg_p.read_bytes()
            vers = {}
            for w in (8.5, 7.0):
                s, _ = convert_monochrome_svg(raw_svg, stroke=w, outline_filled=True)
                if s:
                    vers[w] = s
            if vers:
                if register_candidate("selfhst_icons", ref, items, vers, native=False, outlined=True, app_name=items[0][2]):
                    cnt += 1
        print(f"Source selfhst_icons (CC-BY-4.0): {cnt} strict vendor-verified brand candidates", flush=True)

    # -------------------------------------------------------------- Phase 4: Raster crispness & adaptive stroke gate
    print(f"\nTotal candidate new artwork icons before raster gate: {len(artwork_candidates)}", flush=True)
    if no_raster:
        passed = {k: (next(iter(v["svg_by_w"].values())), next(iter(v["svg_by_w"].keys())), {}) for k, v in artwork_candidates.items()}
        rejected = {}
    else:
        passed, rejected = raster_quality_gate(artwork_candidates)

    # Write passing SVGs to build/extra_svgs/packs/
    OUT_SVGS.mkdir(parents=True, exist_ok=True)
    for old in OUT_SVGS.glob("*.svg"):
        old.unlink()

    icons_out = {}
    comps_out = {}
    names_out = {}
    source_icon_counts = {}
    source_comp_counts = {}
    new_pkg_to_drawable = {}

    for key in sorted(passed):
        info = artwork_candidates[key]
        svg_str, chosen_w, metrics = passed[key]
        sid = info["source"]
        dname = alloc_drawable_name(info["raw_name"], sid.split("_")[0] if sid != "lawnicons_head" else "")
        dst = OUT_SVGS / f"{dname}.svg"
        dst.write_text(svg_str, encoding="utf-8")
        icons_out[dname] = {"svg": str(dst.resolve()), "source": sid}
        source_icon_counts[sid] = source_icon_counts.get(sid, 0) + 1
        if info["app_name"]:
            names_out[dname] = info["app_name"]
        for c, nm in sorted(info["comps"].items()):
            if c not in cat_comps and c not in extra_mappings and c not in comps_out:
                comps_out[c] = dname
                source_comp_counts[sid] = source_comp_counts.get(sid, 0) + 1
                pkg = COMP_RE.match(c).group(1)
                new_pkg_to_drawable.setdefault(pkg, dname)

    # Tier 5: Enrich our newly added pack icons with ALL additional ComponentInfo{pkg/act} from all 65+ sources!
    tier5_added = 0
    for pkg, dname in new_pkg_to_drawable.items():
        for c, sid in all_comps_by_pkg.get(pkg, []):
            if c not in cat_comps and c not in extra_mappings and c not in comps_out:
                comps_out[c] = dname
                source_mapping_counts[sid] = source_mapping_counts.get(sid, 0) + 1
                tier5_added += 1

    # -------------------------------------------------------------- Phase 5: Build licenses manifest & emit packs.json
    licenses_out = {}
    contributing_sids = set(source_icon_counts.keys()) | set(source_comp_counts.keys()) | set(source_mapping_counts.keys())
    for sid in sorted(contributing_sids):
        meta = SOURCE_META[sid]
        n_icons = source_icon_counts.get(sid, 0)
        n_maps = source_mapping_counts.get(sid, 0) + source_comp_counts.get(sid, 0)
        licenses_out[sid] = {
            "repo": meta["repo"],
            "license": meta["license"],
            "attribution": meta["attribution"],
            "artwork_used": n_icons > 0,
            "mappings_only": n_icons == 0,
            "icons_added": n_icons,
            "components_added": n_maps,
        }

    # Final safety assertions
    assert not any(COMP_RE.match(c).group(1) in priv_pkgs for c in comps_out), "Private pkg leak in components!"
    assert not any(COMP_RE.match(c).group(1) in priv_pkgs for c in extra_mappings), "Private pkg leak in extra_mappings!"
    assert all(d in icons_out for d in comps_out.values()), "Dangling drawable in components!"
    assert all(d in cat_icons for d in extra_mappings.values()), "Dangling catalog drawable in extra_mappings!"
    assert all(Path(v["svg"]).exists() for v in icons_out.values()), "Missing SVG file!"
    assert all(not (v["artwork_used"] and not SOURCE_META[k]["artwork_allowed"]) for k, v in licenses_out.items()), "Disallowed artwork source!"

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "icons": dict(sorted(icons_out.items())),
        "components": dict(sorted(comps_out.items())),
        "extra_mappings": dict(sorted(extra_mappings.items())),
        "names": dict(sorted(names_out.items())),
        "licenses": licenses_out,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    # Save audit summary in scratch for quick inspection
    audit = {
        "totals": {
            "new_icons": len(icons_out),
            "new_icon_components": len(comps_out),
            "extra_mappings": len(extra_mappings),
            "total_new_components": len(comps_out) + len(extra_mappings),
            "new_packages_covered": len({COMP_RE.match(c).group(1) for c in (set(comps_out) | set(extra_mappings)) if COMP_RE.match(c).group(1) not in cat_pkgs}),
            "tier5_new_icon_aliases": tier5_added,
            "raster_rejected": len(rejected),
        },
        "by_source_icons": dict(sorted(source_icon_counts.items(), key=lambda x: -x[1])),
        "by_source_mappings": dict(sorted(source_mapping_counts.items(), key=lambda x: -x[1])),
        "rejected_sample": dict(list(sorted(rejected.items()))[:40]),
        "co_map_samples": co_samples[:30],
        "suffix_samples": suffix_samples[:30],
    }
    (packs_dir / "packs_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== PACKS.JSON SUMMARY ===")
    print(json.dumps(audit["totals"], indent=2))
    print("New icons by source:", audit["by_source_icons"])
    print("Top mapping sources:", dict(list(audit["by_source_mappings"].items())[:20]))
    print(f"Wrote {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes) and {len(icons_out)} SVGs in {OUT_SVGS}")


if __name__ == "__main__":
    main()
