"""Custom OEM core system app glyphs (192x192, black #000 strokes, round caps/joins).

Covers missing, generic-placeholder, or mis-mapped core system apps across Honor MagicOS,
Huawei HarmonyOS, Xiaomi HyperOS/MIUI, OPPO ColorOS/OnePlus OxygenOS/Realme UI,
vivo OriginOS, Meizu Flyme, Motorola, and ASUS ZenUI.

Usage:
  python tools/glyphs_oem.py [name ...]
"""
import math
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


I = {
    # 1. Honor App Market (com.hihonor.appmarket): bold smiling U-handle at top + crisp "App" below
    "honor_app_market": [
        # Bold wide U-handle band (matches the signature thick white U-arc of Honor App Market)
        P("M46 32 H68 A28 28 0 0 0 124 32 H146 A50 50 0 0 1 46 32 Z", 11),
        # Crisp "App" wordmark centered below
        P("M34 152 L54 102 L74 152 M41 136 H67", 11),
        P("M90 120 V164 M90 126 A14 14 0 1 1 90 144", 11),
        P("M132 120 V164 M132 126 A14 14 0 1 1 132 144", 11),
    ],
    # 2. Honor Themes (com.hihonor.android.thememanager): upright wide paintbrush w/ wavy paint line & hole
    "honor_themes": [
        P("M40 34 Q40 24 50 24 H142 Q152 24 152 34 L146 94 Q144 106 130 108 L115 110 "
          "Q109 112 109 120 L114 148 A18 18 0 0 1 78 148 L83 120 Q83 112 77 110 "
          "L62 108 Q48 106 46 94 Z", 12),
        P("M44 68 Q70 78 96 68 Q122 58 148 68", 10),
        C(96, 148, 9, 8.5),
    ],
    # 3. Huawei HiSuite (com.huawei.hisuite): wide faceted origami bird/wing mark
    "huawei_hisuite": [
        P("M24 34 L62 104 L52 152 L114 156 L166 108 L158 58 L96 66 Z", 12),
        P("M24 34 L76 82 L158 58", 10),
        P("M76 82 L52 152 M76 82 L114 156 M106 72 L166 108", 9.5),
    ],
    # 4. Xiaomi Wallet / Mi Pay (com.mipay.wallet): rounded pocket wallet w/ dipped lip & stacked cards
    "xiaomi_wallet": [
        R(24, 34, 144, 126, 22, 12),
        P("M24 94 C56 94 68 120 96 120 C124 120 136 94 168 94", 12),
        P("M40 74 H152", 10),
        P("M52 54 H140", 10),
    ],
    # 5. Xiaomi AI Scanner (com.xiaomi.scanner): 4 rounded viewfinder brackets + horizontal laser line
    "xiaomi_scanner": [
        P("M32 66 V48 Q32 32 48 32 H66", 12),
        P("M126 32 H144 Q160 32 160 48 V66", 12),
        P("M32 126 V144 Q32 160 48 160 H66", 12),
        P("M126 160 H144 Q160 160 160 144 V126", 12),
        P("M24 96 H168", 12),
    ],
    # 6. HyperOS / MIUI Notes (com.miui.notes): notepad page with distinct header band & 3 ruled lines
    "miui_notes": [
        R(32, 24, 128, 144, 20, 12),
        P("M32 62 H160", 12),
        P("M56 92 H136 M56 118 H136 M56 144 H116", 10),
    ],
    # 7. HyperOS / MIUI Compass (com.miui.compass): compass ring, top North triangle, hub & E/S/W ticks
    "miui_compass": [
        C(96, 96, 70, 12),
        P("M96 36 L83 58 H109 Z", 10),
        C(96, 98, 20, 11),
        D(96, 98, 7),
        P("M144 96 H156 M36 96 H48 M96 144 V156", 10),
    ],
    # 8. HyperOS / MIUI FM Radio (com.miui.fm): antenna tower stem + 2 concentric open broadcast arcs
    "miui_fm_radio": [
        P("M96 166 V106", 12),
        C(96, 94, 12, 11),
        P("M70 122 A38 38 0 1 1 122 122", 12),
        P("M52 146 A66 66 0 1 1 140 146", 12),
    ],
    # 9. ColorOS Soloop (com.coloros.videoeditor): stacked SO / L▷▷P with twin play triangles
    "coloros_soloop": [
        # Top row: S + O (with clean inner glint arc)
        P("M78 36 C72 28 62 26 52 26 C38 26 30 33 30 43 C30 53 42 56 56 58 "
          "C72 60 80 65 80 76 C80 86 70 92 54 92 C42 92 32 88 26 80", 11),
        C(130, 58, 30, 11),
        P("M132 42 A14 14 0 0 1 146 56", 8),
        # Bottom row: italic L + two sharp right-pointing play triangles (▷▷) + P
        K(-9,
          P("M24 110 V162 H48", 10),
          P("M62 110 L98 136 L62 162 Z", 10),
          P("M106 110 L142 136 L106 162 Z", 10),
          P("M152 162 V110 H166 A13 13 0 0 1 166 136 H152", 10)),
    ],
    # 10. OPlus / ColorOS / OxygenOS Games (com.oplus.games): pill gamepad w/ + D-pad & slanted 2-dot pill
    "oplus_games": [
        R(18, 50, 156, 92, 46, 12),
        P("M58 76 V116 M38 96 H78", 12),
        GR(-45, 130, 96, R(98, 78, 64, 36, 18, 9)),
        D(117, 109, 6),
        D(143, 83, 6),
    ],
    # 11. ColorOS My Files (com.coloros.filemanager): layered folder with top-left tab & inner sheet edge
    "coloros_files": [
        P("M26 52 Q26 36 42 36 H76 L90 52 H150 Q166 52 166 68 V142 Q166 158 150 158 "
          "H42 Q26 158 26 142 Z", 12),
        P("M42 78 H150", 10),
    ],
    # 12. ColorOS Notes (com.coloros.note): diagonal pencil pointing down-left over ruled notepad lines
    "coloros_notes": [
        P("M134 32 L160 58 L76 142 L38 154 L50 116 Z", 12),
        P("M116 50 L142 76", 10),
        P("M50 116 L76 142", 10),
        P("M28 52 H84 M28 84 H62 M116 154 H164", 9),
    ],
    # 13. ColorOS / Realme Calculator (com.coloros.calculator): 2x2 circles with +, -, x, bold =
    "coloros_calc": [
        C(54, 54, 34, 9.5),
        P("M54 41 V67 M41 54 H67", 9.5),
        C(138, 54, 34, 9.5),
        P("M125 54 H151", 9.5),
        C(54, 138, 34, 9.5),
        P("M44 128 L64 148 M64 128 L44 148", 9.5),
        C(138, 138, 34, 12),
        P("M126 131 H150 M126 145 H150", 9.5),
    ],
    # 14. ColorOS Screen Recorder (com.coloros.screenrecorder): rounded camcorder w/ center record dot
    "coloros_screenrec": [
        R(22, 50, 106, 92, 18, 12),
        D(75, 96, 15),
        P("M128 78 L168 56 V136 L128 114 Z", 12),
    ],
    # 15. OnePlus / OxygenOS Clock (com.oneplus.deskclock): clean dial w/ 12 o'clock slim hand & 4 o'clock bold hand
    "oneplus_clock": [
        C(96, 96, 70, 11),
        P("M96 40 V96", 10),
        P("M96 96 L142 114", 14),
        D(96, 96, 8),
    ],
    # 16. vivo iVideo / Video (com.android.VideoPlayer): rounded play triangle inside progress ring
    "vivo_ivideo": [
        C(96, 96, 68, 9),
        P("M96 28 A68 68 0 0 1 160 118", 14),
        P("M78 64 L132 96 L78 128 Z", 12),
    ],
    # 17. Meizu Flyme Community (com.meizu.flyme.flymebbs): 3-blade swirling vortex + inner geometric "m"
    "meizu_community": [
        C(96, 96, 74, 11),
        C(96, 96, 42, 9.5),
        P("M96 22 A58 58 0 0 1 138 96", 9),
        P("M160 133 A58 58 0 0 1 75 132", 9),
        P("M32 133 A58 58 0 0 1 75 60", 9),
        # Meizu geometric "m" centered with generous breathing room inside inner circle
        P("M76 111 V81 H110 Q116 81 116 87 V111 M96 81 V111", 9.5),
    ],
    # 18. Meizu lipro Smart Home (com.meizu.smarthome): clean geometric "lipro" wordmark
    "meizu_lipro": [
        P("M24 62 V124", 11),
        P("M44 82 V124", 11),
        D(44, 62, 6.5),
        P("M66 82 V146 M66 94 A17 17 0 1 1 66 112", 11),
        P("M118 124 V82 M118 96 Q118 82 132 82", 11),
        C(152, 103, 18, 11),
    ],
    # 19. Motorola Moto Camera 3 (com.motorola.camera3): compact camera w/ top-left bump & offset double lens
    "moto_camera3": [
        P("M44 54 V42 H76 V54", 12),
        R(24, 54, 144, 96, 18, 12),
        D(146, 74, 6.5),
        C(100, 102, 30, 11),
        C(100, 102, 13, 10),
    ],
    # 20. ASUS Calculator (com.asus.calculator): rounded 3-pane calculator (+, -, tall =)
    "asus_calc": [
        R(32, 26, 128, 140, 18, 12),
        P("M96 26 V166 M32 96 H96", 10),
        P("M64 49 V75 M51 62 H77", 10),
        P("M51 131 H77", 10),
        P("M114 88 H142 M114 106 H142", 10),
    ],
    # 21. ASUS Clock (com.asus.deskclock): clean dial with 12 o'clock and 7:30 hands
    "asus_clock": [
        C(96, 96, 70, 11),
        P("M96 42 V96 L62 130", 13),
        D(96, 96, 7),
    ],
    # 22. ASUS Sound Recorder (com.asus.soundrecorder): studio mic in U-cradle inside clean circle
    "asus_recorder": [
        C(96, 96, 70, 10),
        R(78, 46, 36, 58, 18, 11),
        P("M62 84 V94 A34 34 0 0 0 130 94 V84", 11),
        P("M96 128 V148", 11),
    ],
}


def write_all(only=()):
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for name, els in I.items():
        if only and name not in only:
            continue
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" '
            'fill="none" viewBox="0 0 192 192">' + "".join(els) + "</svg>\n"
        )
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        n += 1
    return n


if __name__ == "__main__":
    import sys
    only = set(sys.argv[1:])
    print("wrote", write_all(only), "OEM custom SVGs to", OUT)
