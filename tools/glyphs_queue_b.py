"""Design-queue slice b (coverage_report rows #25-#48): glyphs redrawn from the apps' real icons."""
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # 25 T3出行: three-face "cube" clover split by a Y gap, each face with a notch
    "t3go_cn": [P("M43 55 L78 35 L96 48 L114 35 L149 55 L96 85 Z"),
                P("M32 74 L85 104 V166 L32 135 V118 L48 104 L32 90 Z"),
                P("M160 74 L107 104 V166 L160 135 V118 L144 104 L160 90 Z")],
    # 26 厦门航空: egret swoosh (slender outstretched neck/beak left, angular wing top-right, forked tail)
    "xiamenair_cn": [P("M20 64 C52 80 78 96 96 92 L114 66 H172 L140 104 L168 134 "
                       "C140 144 112 144 84 128 C54 112 36 88 20 64 Z")],
    # 27 四川航空: ring, soaring gull on top, three river waves below
    "sichuanair_cn": [C(96, 96, 72),
                      P("M46 66 C68 54 84 62 96 74 C108 62 124 54 146 62", 10),
                      P("M36 106 C70 86 112 122 156 98", 10), P("M38 126 C72 106 114 142 154 118", 10),
                      P("M48 146 C76 128 112 158 144 138", 10)],
    # 28 智行火车票: bullet-train 3/4 nose pointing lower-left with windshield, headlights, side window, curved rail
    "zhixing_cn": [P("M26 114 C24 80 54 54 96 52 H120 C144 52 164 72 170 100 V112 C170 122 162 128 150 130 "
                     "L52 138 C36 140 28 130 26 114 Z"),
                   P("M44 96 C50 76 68 68 92 68 L98 86 C78 88 58 92 44 96 Z", 10),
                   P("M112 70 H142 L152 88 H112 Z", 10),
                   D(46, 118, 4.5), D(70, 118, 4.5),
                   P("M34 156 Q98 164 164 144")],
    # 29 高铁管家: sleek streamlined high-speed train nose diving right-down over perspective rails
    "gtgj_cn": [P("M24 72 L94 60 C128 60 156 84 170 116 C172 126 164 134 146 134 H78 C52 134 32 118 24 98"),
                P("M106 78 C126 82 142 94 152 110 L118 112 C110 102 106 90 106 78 Z", 10),
                P("M34 86 L90 82", 10),
                P("M34 154 L162 156 M68 138 L52 168", 10)],
    # 30 AcFun: Kazumi-style AC娘 with sculpted plump twin buns, flowing ribbons, layered bob & bright chibi eyes
    "acfun_cn": [
        # Plump iconic twin Chinese hair buns + flowing ribbon tails
        P("M60 54 C48 26 18 32 18 62 C18 82 32 92 46 92", 9.2),
        P("M132 54 C144 26 174 32 174 62 C174 82 160 92 146 92", 9.2),
        P("M30 90 C22 106 22 120 30 130 M162 90 C170 106 170 120 162 130", 8.6),
        # Smooth bob crown + inward-curling bob hair framing face
        P("M56 62 C68 34 124 34 136 62", 9.4),
        P("M56 62 C42 84 38 122 46 156 C52 152 56 144 58 132", 9.2),
        P("M136 62 C150 84 154 122 146 156 C140 152 136 144 134 132", 9.2),
        # Iconic M-parted wispy curved bangs lifted cleanly ABOVE eyes
        P("M50 86 C60 74 68 62 74 52 C76 68 84 80 96 86 C108 80 116 68 118 52 C124 62 132 74 142 86", 9.0),
        # Soft plump chibi chin
        P("M54 120 C60 144 76 156 96 156 C116 156 132 144 138 120", 9.4),
        # Bright wide-set chibi eyes with generous breathing room
        P("M59 108 C65 98 78 98 84 106", 9.0), E(71, 119, 8.8, 11.2, 8.8),
        P("M108 106 C114 98 127 98 133 108", 9.0), E(121, 119, 8.8, 11.2, 8.8),
        # Sweet tiny smile + crisp sailor collar
        P("M87 140 Q96 146 105 140", 8.5),
        P("M76 156 L66 170 L96 162 L126 170 L116 156", 9.0),
    ],
    # 31 斗鱼: dynamic cartoon Douyu shark with dorsal fin, bright eye & bold toothy grin hugging a sleek rocket
    "douyu_cn": [
        P("M24 84 C36 44 74 28 110 34 L132 18 C144 28 146 44 138 56 C158 72 166 104 152 134 C144 148 134 152 128 140 C130 124 128 114 118 106", 9.6),
        P("M24 84 C44 102 74 110 106 100 C118 96 126 88 130 78", 9.4),
        P("M60 96 L74 84 L88 98 L102 84", 8.2),
        C(68, 62, 13, 9.0), D(72, 62, 5.2),
        P("M34 122 C54 116 84 122 106 138 L94 162 C68 164 44 148 34 122 Z", 9.4),
        C(66, 139, 6.5, 7.6),
        P("M102 144 L126 156 M96 158 L116 170", 8.6),
    ],
    # 32 咪咕视频: bold Migu M - left stem + upper-left arm, sweeping lower-left to top-right slash, right stem
    "migu_video_cn": [P("M42 118 V40 L84 74", 15), P("M46 152 L150 40 V152", 15)],
    # 33 搜狐视频: 狐 (fox) with proper 竖提 in 瓜
    "sohu_video_cn": [P("M60 34 C52 46 42 54 28 60", 10),
                      P("M34 40 C56 62 62 92 56 120 C52 140 44 150 34 158", 10),
                      P("M54 96 C46 110 36 120 24 128", 10),
                      P("M156 28 C134 36 112 40 90 42", 10),
                      P("M92 42 V100 C92 128 84 146 70 164", 10),
                      P("M118 52 V140 L134 126", 10), P("M130 104 L140 116", 9),
                      P("M150 46 V128 C150 146 158 156 170 160", 10)],
    # 34 腾讯动漫: wide fluffy-haired girl with tilted penguin beret on upper-left and chick on bottom-right
    "qq_comic_cn": [P("M30 72 C32 42 58 22 86 24 C112 26 128 40 128 62 Z"),
                    D(62, 46, 4), D(86, 42, 4), P("M70 54 H82", 8),
                    P("M42 74 C24 96 20 124 38 142 C46 148 52 144 56 138", 10),
                    P("M128 64 C150 80 160 104 148 124", 10),
                    P("M48 86 L68 74 L80 90 L98 72 L112 90 L132 82", 10),
                    P("M52 104 C54 134 72 150 94 150 C114 150 130 136 134 110", 10),
                    D(74, 114, 6.5), D(110, 114, 6.5), P("M84 128 C88 138 98 138 102 128 Z", 8),
                    C(152, 152, 18, 10), D(148, 148, 4.5)],
    # 35 快看漫画: italic 快! matching the dynamic tilted 快看! wordmark
    "kuaikan_cn": [K(-8,
                     P("M44 36 V160"), P("M26 72 L30 96 M62 68 L68 82", 10),
                     P("M78 62 H124 V100"), P("M70 100 H136"), P("M102 40 V100 C98 128 88 146 70 160"),
                     P("M106 114 C116 134 128 148 140 156"), P("M162 44 V120"), D(162, 150, 9))],
    # 36 漫画台: Kazumi-style fluffy round-eared chibi with true 4-pt sparkle-star eyes peeking over open comic book
    "manhuatai_cn": [
        # Cute plump round ears + arched headband crown
        P("M50 56 C34 36 48 16 70 24 C80 28 82 38 78 46", 9.2),
        P("M142 56 C158 36 144 16 122 24 C112 28 110 38 114 46", 9.2),
        P("M76 42 Q96 32 116 42", 9.2),
        # Fluffy side hair with playful cheek-tuft flicks
        P("M50 56 C34 70 28 94 34 112 L24 120 C32 126 40 128 46 126", 9.2),
        P("M142 56 C158 70 164 94 158 112 L168 120 C160 126 152 128 146 126", 9.2),
        # 3-tuft soft curved bangs lifted cleanly ABOVE starry eyes
        P("M46 80 C56 70 64 58 72 48 C74 64 84 76 96 80 C94 68 98 56 104 48 C110 64 122 74 146 80", 9.0),
        # Soft cheeks curving into open comic book
        P("M48 114 C50 128 56 136 64 140 M144 114 C142 128 136 136 128 140", 9.0),
        # Two crisp curved 4-point sparkle-star eyes with generous breathing room
        P("M72 95 Q75 107 86 110 Q75 113 72 125 Q69 113 58 110 Q69 107 72 95 Z", 8.2),
        P("M120 95 Q123 107 134 110 Q123 113 120 125 Q117 113 106 110 Q117 107 120 95 Z", 8.2),
        # Cute happy mouth + sleek arched open comic book
        P("M90 130 Q96 135 102 130", 8.0),
        P("M24 144 Q60 132 96 146 Q132 132 168 144 V170 Q132 158 96 172 Q60 158 24 170 Z", 9.2),
        P("M96 146 V172", 8.8),
    ],
    # 37 EhViewer: serif "Eh"
    "ehviewer_cn": [P("M40 50 V144"), P("M28 50 H96 V62", 10), P("M40 96 H82 M82 86 V106", 10),
                    P("M28 144 H98 V130", 10), P("M126 40 V144"), P("M114 40 H126", 10),
                    P("M126 98 C132 86 142 80 152 80 C162 80 166 88 166 100 V144"),
                    P("M114 144 H138 M154 144 H174", 10)],
    # 38 腾讯文档: document with folded top-right corner and prominent slanted T
    "tencent_docs_cn": [P("M34 30 H126 L158 62 V150 A12 12 0 0 1 146 162 H46 A12 12 0 0 1 34 150 V42 A12 12 0 0 1 34 30 Z"),
                        P("M126 30 V62 H158", 10), P("M54 86 L138 70"), P("M100 58 L86 146")],
    # 39 石墨文档: bold 石 matching pack optical weight
    "shimo_cn": [P("M34 44 H158", 15), P("M98 44 C84 90 60 124 30 152", 15), P("M76 102 H152 V158 H76 Z", 15)],
    # 40 中国广电: globe with opposing diagonal signal bands sweeping across
    "cbn_cn": [C(96, 96, 72),
               P("M60 34 C96 42 134 72 162 118", 10), P("M88 26 C120 38 148 64 166 96", 10),
               P("M30 74 C58 120 96 150 132 158", 10), P("M26 96 C44 128 72 154 104 166", 10)],
    # 41 浦发银行: bold scaled interlocked rounded "pd" ribbon mark
    "spdb_cn": [P("M34 158 V88 C34 60 54 48 76 52 C98 56 104 78 96 98 C88 116 68 122 50 116", 15),
                P("M158 34 V104 C158 132 138 144 116 140 C94 136 88 114 96 94 C104 76 124 70 142 76", 15)],
    # 42 兴业银行: continuous oval coin ring spiraling inward into a V hook
    "cib_cn": [P("M134 62 C110 46 66 48 44 68 C22 88 26 118 52 134 C82 150 130 146 154 122 "
                 "C168 106 164 88 146 84 L96 116 L74 96"),
               P("M64 86 C74 70 106 68 128 76", 10)],
    # 43 国家反诈中心: badge shield with 3 stars, crossed swords with hilts, and ribbon bar
    "antifraud_cn": [P("M96 22 C116 34 140 38 164 36 V92 C164 132 136 158 96 172 C56 158 28 132 28 92 V36 "
                       "C52 38 76 34 96 22 Z"),
                     D(76, 56, 4.5), D(96, 50, 6), D(116, 56, 4.5),
                     P("M74 114 L118 70 M118 114 L74 70 M72 100 L86 114 M120 100 L106 114", 10),
                     P("M58 138 H134", 10)],
    # 44 招商证券: balanced 招
    "cmschina_cn": [P("M24 68 H68"), P("M46 32 V154 C46 162 40 166 32 160"), P("M24 128 L70 104"),
                    P("M86 40 H156 V78 C156 90 148 94 134 92"), P("M118 42 C116 68 104 88 82 102"),
                    P("M90 112 H154 V156 H90 Z")],
    # 45 东方财富: three wide, bold sweeping fan blades with clean breathing room
    "eastmoney_cn": [P("M22 52 C56 54 84 42 104 22 C96 64 68 90 26 92 C20 80 18 64 22 52 Z", 11),
                     P("M46 124 C84 104 118 68 142 26 C138 78 112 120 66 144 C52 142 46 134 46 124 Z", 11),
                     P("M98 164 C132 136 156 96 168 52 C172 102 152 148 116 172 C106 172 98 168 98 164 Z", 11)],
    # 46 HTX: tall flame and small drop
    "htx_cn": [P("M90 22 C102 46 126 62 120 94 C116 112 100 118 96 136 C94 148 98 158 108 166 "
                 "C68 166 42 142 42 110 C42 78 68 64 80 48 C86 40 90 32 90 22 Z"),
               P("M146 92 C164 112 164 144 140 158 C122 166 110 150 116 134 C122 118 140 110 146 92 Z")],
    # 47 imToken: single continuous whale-tail wave spiraling inward on the left
    "imtoken_cn": [P("M74 88 C80 74 66 62 50 68 C30 74 26 104 42 124 C60 148 108 150 140 124 "
                     "C160 108 168 80 168 54 C140 54 114 70 98 96 C90 110 74 116 58 108")],
    # 48 文心一言 (文小言): ring around voice-wave bars
    "wenxin_cn": [C(96, 96, 72), P("M54 88 V104 M74 64 V88 M74 104 V128 M96 54 V96 M96 112 V138 "
                                   "M118 64 V88 M118 104 V128 M138 88 V104", 10)],
}

if __name__ == "__main__":
    import sys
    only = set(sys.argv[1:])
    for name, els in I.items():
        if only and name not in only:
            continue
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" fill="none" viewBox="0 0 192 192">'
               + "".join(els) + "</svg>\n")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print("wrote", len(only) or len(I))
