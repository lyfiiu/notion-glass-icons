"""Custom line-art glyphs for GitHub Issue #1 community requests (12 icons, 192x192, Notion stroke style).

Run:
  python tools/glyphs_issues_1.py              # write all 12 custom/<name>.svg
  python tools/glyphs_issues_1.py name1 name2  # write only named glyphs
"""
import sys
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # 1. 补全计划One II (com.nurke.perfectoneii): One UI squircle pebble enclosing bold "1" + Roman "II"
    "perfect_one_ii": [
        R(24, 24, 144, 144, 46, 11.2),
        P("M56 76 L74 60 V132 M58 132 H88", 11.0),
        P("M112 62 V130 M134 62 V130 M104 62 H142 M104 130 H142", 10.4),
    ],

    # 2. 光影边框 (com.dengziwl.bk): minimalist tall architectural arch/gate casting diagonal perspective shadow
    "guangying_border": [
        P("M34 164 V32 A6 6 0 0 1 40 26 H110 A6 6 0 0 1 116 32 V164 H90 V62 H60 V164 Z", 10.6),
        P("M116 164 L168 122 Q172 118 166 118 H116", 9.8),
    ],

    # 3. 小天才 (com.okii.watch.global / com.xtc.watch): curved telephone handset + smiling speech bubble
    "xiaotiancai_watch": [
        P("M42 50 C32 48 22 64 22 86 C22 130 58 168 104 168 C120 168 128 158 124 148 "
          "C120 136 104 128 92 128 C84 128 80 132 76 130 C64 122 54 110 50 96 "
          "C48 90 54 86 56 78 C58 66 52 52 42 50 Z", 10.2),
        P("M98 86 C92 76 90 64 94 52 C100 32 120 22 140 26 C160 30 174 50 170 72 "
          "C166 94 146 108 124 106 C113 105 103 101 88 103 C94 96 98 91 98 86 Z", 10.2),
        P("M112 64 Q132 85 152 64", 9.6),
    ],

    # 4. 星调 (io.github.oneuicontrol.app): pill toggle capsule + left sparkle + right round thumb with 4-point star
    "oneui_control": [
        R(20, 52, 152, 88, 44, 11.0),
        P("M54 80 Q56 94 69 96 Q56 98 54 112 Q52 98 39 96 Q52 94 54 80 Z", 8.2),
        C(128, 96, 32, 10.0),
        P("M128 84 Q129 95 140 96 Q129 97 128 108 Q127 97 116 96 Q127 95 128 84 Z", 5.8),
    ],

    # 5. 云析 (com.yunx.app): fluffy cloud + bold checkmark emerging from base + crisp "X" at bottom-right
    "yunxi_app": [
        P("M50 122 C28 122 18 106 20 86 C22 68 36 56 54 54 C62 32 84 20 108 24 "
          "C132 28 146 46 146 68 C162 72 170 88 166 104 C164 112 156 118 146 120", 10.8),
        P("M56 122 L80 146 L124 94", 11.4),
        P("M126 132 L164 168 M164 132 L126 168", 10.8),
    ],

    # 6. AEGIS 模块冲突检测 (com.aegis.mcs): bold heraldic Aegis shield enclosing geometric "A" + conflict scan bar
    "aegis_mcs": [
        P("M96 22 L158 46 V94 C158 134 130 158 96 172 C62 158 34 134 34 94 V46 Z", 10.8),
        P("M68 130 L96 58 L124 130", 10.6),
        P("M60 104 H132", 10.2),
    ],

    # 7. CFreezer (nep.timeline.cfreezer): bold rounded C/F capsule hook + circular dot underneath
    "cfreezer": [
        P("M144 32 A16 16 0 0 1 144 64 H84 A16 16 0 0 0 84 96 H114 "
          "A16 16 0 0 1 114 128 H84 A48 48 0 0 1 84 32 Z", 10.4),
        C(96, 156, 14, 10.4),
    ],

    # 8. Doula (io.github.jhihhe.doula): rounded media square enclosing bold play triangle + playback timeline scrubber
    "doula_app": [
        R(30, 30, 132, 132, 24, 11.0),
        P("M78 56 L124 86 L78 116 Z", 10.4),
        P("M56 138 H136", 9.4),
        D(102, 138, 6.5),
    ],

    # 9. DSH Go (io.github.ccch1mneyyy.dsh_app): graceful DeepSeek whale with twin tail flukes + floating orb
    "dsh_go": [
        P("M66 72 C74 52 96 38 120 32 C124 32 124 42 114 58 C100 78 82 78 76 86 "
          "C70 94 78 106 94 112 C112 118 138 114 152 124 C158 128 154 138 142 146 "
          "C126 156 106 160 90 160 C60 160 36 144 36 116 C36 100 48 86 62 76", 10.2),
        P("M66 72 C60 54 44 52 34 56 C38 70 48 78 62 76", 9.8),
        C(138, 86, 21, 10.0),
    ],

    # 10. MeiloX (com.neoruaa.meilox): continuous U/C ring flowing up into slanted musical note + notehead
    "meilox": [
        P("M62 64 C32 82 32 136 68 156 C104 174 152 152 154 106 C155 86 148 56 138 28 L88 48 L100 112", 11.0),
        P("M93 70 L142 50", 10.0),
        GR(-18, 86, 116, E(86, 116, 16, 12, 10.4)),
    ],

    # 11. OnePower (com.oneui.onepower): open One UI power ring + bold central lightning bolt
    "onepower": [
        P("M130 55 A58 58 0 1 1 62 55", 11.4),
        P("M106 24 L74 96 H102 L86 138 L120 76 H94 Z", 9.8),
    ],

    # 12. WeBox (dev.webox.app): isometric 3D cube box integrated with a bold geometric "W" ribbon
    "webox_app": [
        P("M96 26 L158 60 V132 L96 166 L34 132 V60 Z", 11.0),
        P("M34 60 L66 112 L96 80 L126 112 L158 60", 10.6),
        P("M96 118 V166", 10.6),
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
