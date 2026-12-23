"""Custom line-art glyphs for GitHub Issue #4 Batch A community requests (13 icons, 192x192, Notion stroke style).

Run:
  python tools/glyphs_issues_4a.py              # write all 13 custom/<name>.svg
  python tools/glyphs_issues_4a.py name1 name2  # write only named glyphs
"""
import sys
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # 1. 79GHz道闸雷达调试软件 (com.sstk.stj79): barrier gate tower + rounded dome + radar square + raised striped boom arm
    "stj79_radar": [
        P("M24 156 H168", 10.6),
        P("M42 156 V50 H86 V156", 10.4),
        P("M36 50 C36 32 92 32 92 50 Z", 10.2),
        R(53, 74, 22, 24, 4, 8.6),
        P("M86 102 H108 A8 8 0 0 1 116 110 V156", 10.0),
        D(101, 121, 4.4),
        P("M116 112 L162 66 V94 L116 140", 9.8),
        P("M139 90 V117", 8.8),
    ],

    # 2. 豆包无水印解析 (com.doubao.d): cute Kazumi-style Doubao bob-hair girl + cozy scarf + crisp watermark-removal sparkle
    "doubao_nowm": [
        # Soft side-parted bob hair framing face cleanly + cute peeking right ear
        P("M94 24 C56 24 30 54 28 106 C28 128 34 144 46 150 C44 134 44 116 48 98", 9.4),
        P("M94 24 C132 24 154 52 156 102 C156 124 152 138 140 148", 9.4),
        P("M156 96 C168 94 170 110 156 116", 9.0),
        # Sweeping asymmetrical side-parted bangs ABOVE eyes + plump chibi chin
        P("M46 98 C56 64 84 48 110 46 C126 56 138 74 146 96", 9.0),
        P("M50 104 C54 136 74 148 96 148 C118 148 136 136 142 104", 9.2),
        # Big bright Kazumi-style Doubao eyes + lashes + gentle warm smile
        P("M58 96 Q72 86 84 96", 8.6), E(72, 106, 9, 11, 8.6),
        P("M108 96 Q120 86 134 96", 8.6), E(120, 106, 9, 11, 8.6),
        P("M88 130 Q96 137 104 130", 8.2),
        # Cozy tucked scarf below chin + crisp clean-parse sparkle at top-right
        P("M64 150 Q96 168 128 150 M76 160 L96 170 L116 160", 8.8),
        P("M154 24 Q156 36 168 38 Q156 40 154 52 Q152 40 140 38 Q152 36 154 24 Z", 6.2),
    ],

    # 3. 海康停车管家 (com.hikvision.parkop.hik): bold cloud formed by central P parking loop + curled left & right cloud wings
    "hik_parking": [
        P("M76 146 V80 A28 28 0 1 1 104 108", 12.2),
        P("M62 146 C34 148 22 128 24 108 C26 90 42 82 58 88", 11.8),
        P("M102 146 H142 C164 146 172 126 168 108 C164 92 148 86 134 92", 11.8),
    ],

    # 4. 恒信办公 (com.sco.dms.business): bold slanted dynamic calligraphic "车" (Hengxin Auto / Office brand mark)
    "hengxin_office": [
        P("M34 52 H158", 12.4),
        P("M80 28 L42 104 H152", 12.4),
        P("M26 134 H150", 12.4),
        P("M108 66 L94 166", 12.4),
    ],

    # 5. 快抖去水印 (com.zzx.kuaidou): bold download arrow above crisp camera lens & media bar (fast watermark-free save)
    "kuaidou_nowm": [
        P("M76 28 H116 V72 H138 L96 112 L54 72 H76 Z", 10.4),
        R(40, 122, 112, 44, 12, 10.4),
        C(96, 144, 12, 9.2),
        P("M126 134 H136", 8.8),
    ],

    # 6. 取件婆婆 (com.sidutech.express): adorable Kazumi-style granny w/ tied headscarf, round glasses, warm smile & parcel box
    "qujian_popo": [
        # Wide flaring headscarf silhouette + cute knot ties at neck
        P("M30 98 C32 48 58 24 96 24 C134 24 160 48 162 98 C148 118 124 124 96 124 C68 124 44 118 30 98 Z", 9.2),
        # Inner curved face hairline + soft cheeks
        P("M52 78 C54 48 72 38 96 38 C120 38 138 48 140 78", 8.6),
        # Big airy round granny glasses + bridge + gentle eyes
        C(72, 83, 17, 8.4), C(120, 83, 17, 8.4), P("M89 81 Q96 77 103 81", 8.4),
        D(72, 84, 4.6), D(120, 84, 4.6),
        # Warm granny smile
        P("M88 106 Q96 113 104 106", 8.0),
        # Clean parcel box held in front with top flap & packing tape mark
        R(44, 130, 104, 40, 8, 9.2),
        P("M96 130 V146 M68 142 H82", 8.4),
    ],

    # 7. 润月石图标 (lola.round.new): smooth pebble circle enclosing luminous crescent moon + shimmering star
    "runyueshi_icons": [
        C(96, 96, 70, 11.2),
        P("M106 54 A38 38 0 1 0 132 124 A30 30 0 1 1 106 54 Z", 10.6),
        P("M126 60 Q128 71 138 73 Q128 75 126 86 Q124 75 114 73 Q124 71 126 60 Z", 7.4),
    ],

    # 8. 三星功能扩展 (com.samsung.feature.extension): One UI squircle frame + interlocking puzzle-extension plus module
    "samsung_feature_ext": [
        P("M112 28 H64 A36 36 0 0 0 28 64 V128 A36 36 0 0 0 64 164 H128 A36 36 0 0 0 164 128 V86", 11.0),
        P("M148 26 V66 M128 46 H168", 11.2),
        R(56, 68, 32, 32, 9, 10.0),
        R(56, 112, 32, 32, 9, 10.0),
        R(100, 112, 32, 32, 9, 10.0),
    ],

    # 9. 三星净化 (com.aistudio.oneuituner.kxpzqm): One UI rounded shield + sweeping purification broom/sparkle
    "samsung_purify": [
        P("M96 24 L156 46 V94 C156 134 130 158 96 170 C62 158 36 134 36 94 V46 Z", 10.8),
        P("M96 58 Q100 90 128 94 Q100 98 96 130 Q92 98 64 94 Q92 90 96 58 Z", 9.6),
        D(126, 66, 6.0),
    ],

    # 10. 什锦铺 (com.fqapp.fqapp): open book with crisp pages, dangling ribbon bookmark & floating play triangle above
    "shijinpu": [
        P("M82 26 L116 44 L82 62 Z", 9.8),
        P("M96 86 C76 74 52 72 30 78 V146 C52 140 76 142 96 154 C116 142 140 140 162 146 V78 C140 72 116 74 96 86 Z", 10.4),
        P("M96 86 V154", 9.8),
        P("M122 146 V170 L132 162 L142 170 V146", 9.2),
    ],

    # 11. 实时窗 (com.locnall.KimGiSa / LiveBridge): twin-tower suspension bridge arch + waveform bars over live capsule pill
    "livebridge_now": [
        P("M24 104 Q96 74 168 104", 10.4),
        P("M68 38 V106 M124 38 V106", 10.4),
        P("M44 64 V92 M96 66 V84 M148 64 V92", 9.8),
        R(26, 122, 140, 38, 19, 10.4),
        C(50, 141, 8, 9.0),
        P("M82 141 H142", 9.4),
    ],

    # 12. 实时窗增强 (com.nowbridge.oneui / NowBridge): bold rainbow arch bridge + central solid orb + crisp rounded Now Bar underneath
    "nowbridge_oneui": [
        P("M32 108 C32 52 62 34 96 34 C130 34 160 52 160 108", 13.0),
        D(96, 94, 15.0),
        P("M28 142 H164", 13.6),
    ],

    # 13. 遥测组件清理 (com.eynnzerr.telemetrycleaner): 3 tapering telemetry log bars + bold 4-point clean sparkle on right
    "telemetry_cleaner": [
        P("M30 56 H112", 12.4),
        P("M30 96 H96", 12.4),
        P("M30 136 H82", 12.4),
        P("M138 64 Q141 97 166 102 Q141 107 138 140 Q135 107 110 102 Q135 97 138 64 Z", 9.6),
    ],
}


def main():
    only = set(sys.argv[1:])
    wrote = 0
    for name, els in I.items():
        if only and name not in only:
            continue
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" fill="none" viewBox="0 0 192 192">'
               + "".join(els) + "</svg>\n")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        wrote += 1
    print("wrote", wrote)


if __name__ == "__main__":
    main()
