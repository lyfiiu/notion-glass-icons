"""v1.1.4 custom glyphs: Google Antigravity + GitHub Issues #8 & #9 (15 icons, 192x192 Notion line style).

Run: python tools/glyphs_v114.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glyph_prims import P, C, E, D, R, G, T  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # 1. Google Antigravity (com.google.android.apps.antigravity):
    # Exact official floating organic A-arch extracted from base.apk (res/Tp.png)
    "antigravity": [
        P(
            "M96 30 C116 30 128 60 142 100 C150 124 160 140 166 150 "
            "C170 158 164 166 154 162 C138 156 128 134 118 118 "
            "C110 105 103 100 96 100 C89 100 82 105 74 118 "
            "C64 134 54 156 38 162 C28 166 22 158 26 150 "
            "C32 140 42 124 50 100 C64 60 76 30 96 30 Z",
            12,
        ),
    ],

    # 2. 超实惠加速 (com.chaoshihui, Clash-based proxy accelerator):
    # Bold tilted orbit ring with a crisp central turbo lightning bolt
    "chaoshihui": [
        P("M148 54 A68 68 0 1 0 160 112", 12),
        P("M108 26 L66 98 H100 L84 166 L132 88 H98 Z", 11),
    ],

    # 3. 东东电竞 (cn.ddegame.ddapp):
    # Real Mi Store ref: sharp domed esports hood w/ outward pointed cat ears & swept visor
    "dongdong_esports": [
        # Main domed hood + lower curved chin/jaw silhouette
        P(
            "M28 134 C42 74 62 44 96 44 C130 44 150 74 164 134 "
            "C144 154 120 160 96 160 C72 160 48 154 28 134 Z",
            11,
        ),
        # Flared outward pointed cat ears perched on the upper hood flanks
        P("M44 92 L36 38 L78 52 M148 92 L156 38 L114 52", 11),
        # Swept arched visor opening + vertical center hood seam + inner hair/eye flourish
        P("M34 132 C66 96 126 96 158 132", 11),
        P("M96 46 V104 M80 108 C92 114 102 124 106 138", 10),
    ],

    # 4. 动漫共和国 (com.sdmnfowa.soad.p1):
    # Real official OmoFun/动漫共和国 ref: tilted soft egg outline + large sunny yolk circle on right
    "anime_republic": [
        P(
            "M102 34 C142 32 168 62 164 100 C160 138 126 162 84 160 "
            "C46 158 24 134 28 98 C32 60 62 36 102 34 Z",
            12,
        ),
        C(112, 98, 36, 11),
    ],

    # 5. 界环 (com.superhexa.anchor):
    # Real Mi Store ref: bold nested concentric hexagon ring (flat left/right vertices top/bottom)
    "superhexa_jiehuan": [
        P("M96 24 L158 60 V132 L96 168 L34 132 V60 Z", 12),
        P("M96 62 L126 79 V113 L96 130 L66 113 V79 Z", 11),
    ],

    # 6. 网飞猫 (com.ncatC200000V261119.T180216):
    # Real ref: sleek curled red-cat C silhouette with tall perky twin cat ears at top
    "ncat_film": [
        P(
            "M144 68 C134 52 124 44 122 26 C110 34 102 42 94 46 "
            "C86 40 78 30 68 24 C66 44 54 60 42 78 "
            "C28 98 30 134 54 152 C78 168 124 166 146 144 "
            "C154 136 148 122 136 124 C118 128 96 128 84 114 "
            "C74 102 82 82 102 78 C118 75 132 82 142 82 "
            "C150 82 152 74 144 68 Z",
            11,
        ),
    ],

    # 7. 星黎 (com.stellae.world, Star + Dawn):
    # Sweeping horizon dawn arc beneath a bold radiant 4-point star + companion dot star
    "xingli_world": [
        P(
            "M96 28 Q102 74 144 80 Q102 86 96 132 "
            "Q90 86 48 80 Q90 74 96 28 Z",
            11,
        ),
        P("M26 154 Q96 116 166 154", 12),
        D(144, 42, 7),
    ],

    # 8. 雪豹速清 (com.idaodan.clean.master):
    # Real Wandoujia ref: tilted sweeping broom w/ wide flared bristles & sleek speed/leopard swoosh
    "xuebao_clean": [
        P("M112 26 L98 66", 12),
        P("M60 66 H134 C138 98 144 130 154 162 H42 C48 130 54 98 60 66 Z", 11),
        P("M56 96 H138", 10),
        P("M66 138 Q92 114 126 136", 10),
        P("M114 148 L120 162 M82 148 L78 162", 10),
    ],

    # 9. Amalor (me.acardia.amalor):
    # Sleek stylized geometric A crest with floating diamond core
    "amalor": [
        P("M34 158 L96 30 L158 158", 12),
        P("M60 116 L96 92 L132 116", 11),
        P("M96 120 L114 140 L96 160 L78 140 Z", 10),
    ],

    # 10. Aurora (com.aurora.cleanup — launcher alias ORANGE_CAT):
    # Cute Kazumi-style chubby orange cat head w/ tabby forehead stripes & cleaning sparkle
    "aurora_cleanup": [
        P(
            "M44 74 L38 34 L72 54 C86 50 106 50 120 54 L154 34 L148 74 "
            "C160 92 162 118 148 138 C134 156 116 162 96 162 "
            "C76 162 58 156 44 138 C30 118 32 92 44 74 Z",
            10,
        ),
        # Cute tabby forehead stripes
        P("M96 54 V74 M78 58 L82 72 M114 58 L110 72", 9),
        # Big cute oval eyes + cat ω mouth + whiskers
        C(72, 108, 10, 9),
        C(120, 108, 10, 9),
        P("M82 132 Q89 140 96 132 Q103 140 110 132", 9),
        P("M24 110 L42 112 M168 110 L150 112", 9),
    ],

    # 11. Hide Thanox (com.hidethanox.module):
    # Lawnicons Thanox shield + lightning bolt with a bold diagonal stealth hide-slash
    "hide_thanox": [
        P(
            "M96 24 C118 28 140 34 156 40 V106 C156 130 132 148 96 168 "
            "C60 148 36 130 36 106 V40 C52 34 74 28 96 24 Z",
            11,
        ),
        P("M102 52 V82 H122 L90 128 V96 H70 Z", 10),
        P("M28 28 L164 164", 12),
    ],

    # 12. NoActive (cn.myflv.noactive):
    # Real official app.myflv.cn/logo.svg: crisp bold 6-armed geometric freezer snowflake
    "noactive": [
        P("M96 26 V166 M35 61 L157 131 M157 61 L35 131", 11),
        P("M76 42 L96 60 L116 42 M76 150 L96 132 L116 150", 10),
        P("M40 86 L62 76 L58 52 M152 106 L130 116 L134 140", 10),
        P("M134 52 L130 76 L152 86 M58 140 L62 116 L40 106", 10),
    ],

    # 13. Xyner (cn.xyner.tools, Xyner Nova):
    # Unmistakable symmetric bold geometric X with a crisp Nova 4-point sparkle nestled on right
    "xyner_tools": [
        P("M34 38 L142 154 M142 38 L34 154", 12),
        P("M154 76 Q157 92 172 96 Q157 100 154 116 Q151 100 136 96 Q151 92 154 76 Z", 9),
    ],

    # 14. 灯塔专业版 (com.alipictures.moviepro):
    # Real Mi Store ref: iconic lighthouse tower (pointed beacon roof, lantern window, tapered stripes, base arc)
    "dengta_pro": [
        P("M64 60 L96 26 L128 60 Z", 11),
        P("M68 60 V84 H124 V60", 11),
        D(96, 72, 6),
        P("M72 84 L58 158 H134 L120 84", 11),
        P("M66 112 H126 M62 136 H130", 10),
        P("M34 158 H158", 11),
    ],

    # 15. bdFun (com.aritxonly.bdfun):
    # Real ref: cute rounded TV w/ bunny-ear antennae, tilted orbit ring & bold play/bd charm
    "bdfun": [
        P("M74 56 L58 32 M118 56 L134 32", 11),
        R(38, 56, 116, 86, 22, 11),
        P("M84 82 L116 99 L84 116 Z", 10),
        P("M26 118 C16 142 54 162 108 152 C152 144 174 116 166 96", 10),
    ],
}


def main():
    only = set(sys.argv[1:])
    wrote = 0
    for name, els in I.items():
        if only and name not in only:
            continue
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" fill="none" viewBox="0 0 192 192">'
            + "".join(els)
            + "</svg>\n"
        )
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        wrote += 1
    print(f"wrote {wrote} SVGs to {OUT}")


if __name__ == "__main__":
    main()
