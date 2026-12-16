"""Design-queue slice a (rows #1-#24): glyphs for popular Chinese apps (192x192, Lawnicons line style)."""
import math
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def star(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for k in range(2 * n):
        r = ro if k % 2 == 0 else ri
        a = math.radians(rot + k * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return "M" + " L".join(f"{_f(x)} {_f(y)}" for x, y in pts) + " Z"


def scallop(cx, cy, r, n, bulge, rot=-90):
    """Closed scalloped ring (lion mane / cloud): n outward arcs between points on a circle."""
    pts = [(cx + r * math.cos(math.radians(rot + k * 360 / n)),
            cy + r * math.sin(math.radians(rot + k * 360 / n))) for k in range(n)]
    chord = 2 * r * math.sin(math.pi / n)
    ar = chord / 2 * bulge
    d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
    for k in range(1, n + 1):
        x, y = pts[k % n]
        d += f" A{_f(ar)} {_f(ar)} 0 0 1 {_f(x)} {_f(y)}"
    return d + " Z"


I = {
    # 1 抖音火山版: Douyin note rising out of a flame
    "douyin_huoshan": [P("M106 88 A26 26 0 1 1 80 62"), P("M106 88 V20 C106 38 126 56 150 56"),
                       P("M26 168 C22 148 30 128 44 116 C46 130 52 140 62 142 C70 138 80 138 90 140 "
                         "C96 128 110 118 126 112 C126 126 132 136 142 138 C146 130 150 124 156 120 "
                         "C166 134 170 150 166 168 Z")],
    # 2 西瓜视频: rounded seed shape (circle with a pointed bottom-right corner) and play triangle
    "xigua_video": [P("M164 96 A68 68 0 1 0 96 164 H146 A18 18 0 0 0 164 146 Z"),
                    P("M82 70 L126 96 L82 122 Z")],
    # 3 虎扑: the brush character 虎
    "hupu": [P("M88 22 V46 M88 34 H122"), P("M48 54 H150 L140 68"),
             P("M48 54 V98 C48 128 40 150 24 166"),
             P("M66 82 H132 M92 66 V100 Q92 108 102 108 H134"),
             P("M84 122 C84 144 74 158 58 168 M84 122 H116 V154 Q116 166 128 166 H160 V152")],
    # 4 百度极速版: Baidu paw print with "du" in the palm, plus a speed bolt
    "baidu_lite": [P("M96 94 C118 94 128 116 146 128 C162 140 158 166 134 166 C120 166 110 160 96 160 "
                     "C82 160 72 166 58 166 C34 166 30 140 46 128 C64 116 74 94 96 94 Z"),
                   GR(-20, 54, 88, E(54, 88, 12, 16)), E(82, 50, 13, 18), E(116, 50, 13, 18),
                   GR(20, 144, 88, E(144, 88, 12, 16)),
                   C(84, 140, 9, 10), P("M93 122 V150", 10), P("M106 130 V141 Q106 150 114 150 Q122 150 122 141 M122 130 V150", 10),
                   P("M42 22 L28 44 H42 L34 62", 10)],
    # 5 Soul: the "Soul" wordmark
    "soul_app": [P("M56 72 C54 66 48 62 40 62 C31 62 24 67 24 76 C24 94 58 88 58 110 C58 121 50 128 40 128 "
                   "C32 128 25 124 22 116"),
                 C(84, 110, 17), P("M114 94 V112 Q114 128 129 128 Q144 128 144 112 V94 M144 112 V128"),
                 P("M164 56 V128")],
    # 6 陌陌: round chat bubble with a square tail, two upright eyes
    "momo_cn": [P("M150 119 A64 64 0 1 0 119 150 V164 H158 A6 6 0 0 0 164 158 V119 Z"),
                P("M72 80 V98", 20), P("M108 80 V98", 20)],
    # 7 QQ空间: five-point star with a bold Z inside
    "qzone": [P(star(96, 98, 80, 44)), P("M64 80 H128 L68 118 H124")],
    # 8 最右: smiling octopus with sleepy slanted eyes
    "zuiyou": [P("M58 136 C32 120 26 86 40 60 C56 32 98 22 128 36 C158 50 170 88 158 120"),
               P("M58 136 C60 152 72 164 86 158 M84 144 C90 160 108 168 118 156 "
                 "M112 140 C122 156 144 158 152 146 M134 132 C150 142 168 136 166 122 C164 120 162 120 158 120"),
               P("M64 96 L84 80 M104 84 L124 66", 10), P("M88 120 Q108 128 124 110", 10)],
    # 9 皮皮虾: blob face with > < eyes and a big smile
    "pipixia": [C(68, 74, 24), C(124, 64, 24),
                P("M50 90 C44 112 42 140 40 166 C72 164 122 160 148 140 C166 124 162 100 146 82"),
                P("M60 64 L76 74 L60 84", 10), P("M132 54 L116 64 L132 74", 10),
                P("M84 116 Q104 134 124 112")],
    # 10 知乎日报: open ring
    "zhihu_daily": [P("M112 38 A60 60 0 1 0 154 78")],
    # 11 苏宁易购: Suning lion head with scalloped mane
    "suning": [P(scallop(96, 98, 64, 9, 1.3)), C(96, 104, 36),
               P("M70 82 L62 66 L80 72 M122 82 L130 66 L112 72", 10),
               D(82, 98, 7), D(110, 98, 7), P("M88 112 H104 L96 120 Z", 8),
               P("M96 120 V126 M82 124 Q88 132 96 126 Q104 132 110 124", 8)],
    # 12 当当: the two rounded 当 marks (three dots over a reversed C with a bar)
    "dangdang": [D(40, 56, 8), P("M64 42 V64"), D(86, 56, 8),
                 P("M34 80 H60 A32 32 0 0 1 60 144 H34"), P("M24 112 H68"),
                 D(108, 56, 8), P("M132 42 V64"), D(156, 56, 8),
                 P("M108 80 H130 A32 32 0 0 1 130 144 H108"), P("M104 112 H140")],
    # 13 淘宝特价版: 淘 above the "特价版" strip
    "taobao_tejia": [P("M32 34 L44 46 M26 70 L38 80 M26 124 L42 98"),
                     P("M80 24 L64 52 M72 42 H152 V108 Q152 122 136 120"),
                     P("M94 54 L84 68 H130 M80 88 H132 M106 68 V112 M82 96 V114 H130 V96", 10),
                     R(28, 140, 136, 30, 15, 10), P("M58 155 H72 M90 155 H104 M122 155 H136", 10)],
    # 14 点淘: TV-like rounded "C" with two antennae and a play triangle
    "diantao": [P("M154 76 V64 Q154 44 134 44 H58 Q38 44 38 64 V136 Q38 156 58 156 H134 Q154 156 154 136 V124"),
                P("M72 44 L60 24 M120 44 L132 24"), P("M84 76 L120 100 L84 124 Z", 10)],
    # 15 京东到家 / 京东秒送: JD dog Joy, winking, mouth open
    "jd_miaosong": [P("M58 64 C70 50 82 46 96 46 C110 46 122 50 134 64 C146 80 148 104 140 124 "
                       "C132 144 116 154 96 154 C76 154 60 144 52 124 C44 104 46 80 58 64 Z"),
                     P("M60 62 C40 60 24 80 28 112 C30 128 38 138 48 132 C54 128 54 116 52 106"),
                     P("M132 62 C152 60 168 80 164 112 C162 128 154 138 144 132 C138 128 138 116 140 106"),
                     D(78, 90, 7), P("M106 92 Q114 82 122 92", 10), D(96, 106, 8),
                     P("M72 118 Q96 148 120 118 Z", 10), P("M88 132 Q96 124 104 132", 8)],
    # 16 叮咚买菜: round red radish face with two leaves forming a heart
    "dingdong_maicai": [P("M96 70 C130 70 156 92 156 120 C156 148 128 166 96 166 C64 166 36 148 36 120 "
                          "C36 92 62 70 96 70 Z"),
                        P("M96 70 C88 48 64 34 46 44 C58 60 76 68 96 70 C116 68 134 60 146 44 C128 34 104 48 96 70"),
                        D(74, 114, 7), D(118, 114, 7), P("M84 132 Q96 142 108 132", 10)],
    # 17 朴朴超市: the character 朴
    "pupu_market": [P("M28 70 H96 M62 26 V168 M62 76 C54 108 42 130 24 146 M66 94 L90 114"),
                    P("M126 26 V168 M130 80 C146 88 158 98 166 110")],
    # 18 美团买菜 -> 小象超市 (com.meituan.retail.v.android): green elephant mascot head
    "xiaoxiang_market": [P("M62 56 C50 36 22 40 22 70 C22 96 40 112 60 108"),
                         P("M130 56 C142 36 170 40 170 70 C170 96 152 112 132 108"),
                         P("M60 108 C54 80 70 46 96 46 C122 46 138 80 132 108 C128 122 116 126 110 132 "
                           "V150 C110 162 122 166 130 158"),
                         P("M82 132 C76 126 66 122 60 108"), D(80, 88, 7), D(112, 88, 7)],
    # 19 淘宝联盟: infinity sign drawn as a chain of dots
    "taobao_union": ['<path stroke="#000" stroke-width="16" stroke-linecap="round" stroke-dasharray="0 23" '
                     'd="M96 96 C118 62 168 58 168 96 C168 134 118 130 96 96 C74 62 24 58 24 96 C24 134 74 130 96 96"/>'],
    # 20 喜茶: HEYTEA bowl-cut profile sipping from a /-tilted cup
    "heytea": [P("M100 48 C112 24 146 22 164 44 C178 62 174 96 144 114"),
               P("M100 48 L130 74 C144 68 152 82 140 92 L134 92 L144 114", 10),
               P("M100 48 C94 58 88 64 80 70 Q76 74 84 80 L98 92 L82 96 C82 110 92 120 108 122 L106 158"),
               P("M104 66 Q112 72 120 70", 10),
               P("M144 114 C138 126 140 142 144 158"),
               P("M48 76 L70 94 L46 124 Q42 128 36 124 L24 114 Q20 110 24 106 Z", 10),
               P("M52 118 L78 152")],
    # 21 霸王茶姬: opera lady with pompom headdress
    "chagee": [C(96, 30, 12), C(64, 40, 12), C(128, 40, 12), C(42, 64, 11), C(150, 64, 11),
               P("M54 82 Q96 60 138 82", 10),
               P("M64 90 C62 126 76 154 96 156 C116 154 130 126 128 90"),
               P("M74 112 Q82 120 90 112 M102 112 Q110 120 118 112", 8), P("M90 136 H102", 10),
               P("M54 86 C42 114 48 146 30 168 M138 86 C150 114 144 146 162 168")],
    # 22 海底捞: italic "Hi" inside an open ring
    "haidilao_cn": [P("M52 148 A66 66 0 1 1 76 160"),
                    K(-14, P("M70 64 V136 M70 100 H112 M112 64 V136 M138 98 V136"), D(138, 72, 8))],
    # 23 曹操出行: outlined block "C"
    "caocao": [P("M152 32 H74 Q34 32 34 72 V120 Q34 160 74 160 H152 V130 H82 Q64 130 64 112 V80 "
                 "Q64 62 82 62 H152 Z")],
    # 24 花小猪打车: side-view piglet riding on two wheels
    "huaxiaozhu": [P("M46 98 C46 74 72 58 104 58 C136 58 160 74 160 98 C160 112 156 122 148 128 "
                     "A18 18 0 0 0 116 132 H86 A18 18 0 0 0 54 128 C50 122 46 110 46 98 Z"),
                   E(34, 100, 10, 16, 10), C(70, 142, 10, 10), C(132, 142, 10, 10),
                   P("M80 64 L72 42 L98 58", 10), D(68, 88, 6),
                   P("M160 92 C172 88 174 74 166 72 C158 72 158 82 170 84", 8)],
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
