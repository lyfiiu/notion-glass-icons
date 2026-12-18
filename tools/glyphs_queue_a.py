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
    # 8 最右: plump tilted smiling octopus with mischievous slanted eyes & 4 clean curled tentacles
    "zuiyou": [
        P("M56 128 C28 112 24 72 44 46 C66 20 110 18 138 38 C164 58 168 96 148 122", 9.8),
        P("M56 128 C48 148 62 162 76 152 C80 166 100 170 110 154 C122 166 142 160 144 144 C156 146 168 134 158 122 C154 118 150 120 148 122", 9.6),
        P("M58 88 L86 70 M104 70 L132 52", 10.0),
        P("M78 112 C94 128 118 118 130 98", 9.6),
        P("M126 94 L136 102", 8.2),
    ],
    # 9 皮皮虾: jauntily tilted Pipixia blob with twin big rounded eye-bumps, crisp > < eyes & cheeky grin
    "pipixia": [
        C(66, 68, 25, 9.6), C(122, 56, 25, 9.6),
        P("M44 80 C34 106 30 134 32 156 C34 166 44 168 62 164 L138 148 C158 142 166 124 160 98 C156 84 150 74 144 68", 9.8),
        P("M56 58 L76 68 L56 78", 9.2), P("M132 46 L112 56 L132 66", 9.2),
        P("M82 114 C90 136 114 134 122 108", 9.4),
    ],
    # 10 知乎日报: open ring
    "zhihu_daily": [P("M112 38 A60 60 0 1 0 154 78")],
    # 11 苏宁易购: adorable Suning Xiao Shizi lion with lush fluffy cloud mane & generous bright face
    "suning": [
        # Lush organic 8-lobe fluffy lion mane
        P("M96 22 C112 20 124 28 128 38 C144 36 158 48 156 64 C168 74 172 94 162 110 C168 128 158 148 140 152 C132 166 110 172 96 164 C82 172 60 166 52 152 C34 148 24 128 30 110 C20 94 24 74 36 64 C34 48 48 36 64 38 C68 28 80 20 96 22 Z", 9.6),
        # Generous expressive lion face + peeking rounded ears
        P("M58 72 C52 54 66 44 78 56 Q96 50 114 56 C126 44 140 54 134 72 C146 86 146 114 134 130 C122 144 110 148 96 148 C82 148 70 144 58 130 C46 114 46 86 58 72 Z", 9.2),
        # Bright wide-set happy eyes + cute button nose & ω smile
        E(76, 94, 6.5, 8.5, 8.6), E(116, 94, 6.5, 8.5, 8.6),
        D(96, 112, 5.2),
        P("M80 126 Q88 134 96 126 Q104 134 112 126", 8.6),
    ],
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
    # 15 京东到家 / 京东秒送: adorable winking JD Puppy Joy with wide floppy ears & spacious joyful open grin
    "jd_miaosong": [
        # Wide smooth joyful puppy head
        P("M96 40 C128 40 146 64 146 98 C146 134 126 158 96 158 C66 158 46 134 46 98 C46 64 64 40 96 40 Z", 9.6),
        # Big joyful flaring floppy ears
        P("M52 64 C30 62 18 82 22 108 C24 124 34 130 44 122", 9.4),
        P("M140 64 C162 62 174 82 170 108 C168 124 158 130 148 122", 9.4),
        # Bright oval left eye + playful happy winking right eye
        E(74, 86, 6.5, 8.5, 8.8),
        P("M108 88 Q118 76 128 88", 9.0),
        # Cute rounded puppy nose + airy joyful open smile
        E(96, 104, 7, 4.8, 8.0),
        P("M72 120 Q96 146 120 120 Q96 124 72 120 Z", 8.8),
    ],
    # 16 叮咚买菜: round red radish face with two leaves forming a heart
    "dingdong_maicai": [P("M96 70 C130 70 156 92 156 120 C156 148 128 166 96 166 C64 166 36 148 36 120 "
                          "C36 92 62 70 96 70 Z"),
                        P("M96 70 C88 48 64 34 46 44 C58 60 76 68 96 70 C116 68 134 60 146 44 C128 34 104 48 96 70"),
                        D(74, 114, 7), D(118, 114, 7), P("M84 132 Q96 142 108 132", 10)],
    # 17 朴朴超市: the character 朴
    "pupu_market": [P("M28 70 H96 M62 26 V168 M62 76 C54 108 42 130 24 146 M66 94 L90 114"),
                    P("M126 26 V168 M130 80 C146 88 158 98 166 110")],
    # 18 小象超市 (com.meituan.retail.v.android): adorable plump baby elephant with big fan ears, hair tuft & open curled trunk
    "xiaoxiang_market": [
        # Big plush rounded baby-elephant fan ears
        P("M58 58 C42 32 18 44 20 78 C22 108 38 122 56 116", 9.6),
        P("M134 58 C150 32 174 44 172 78 C170 108 154 122 136 116", 9.6),
        # Cute top tuft + plump smooth head + bold joyful upward-curling trunk
        P("M96 46 C94 34 104 28 110 34", 8.6),
        P("M56 116 C50 86 64 46 96 46 C128 46 142 86 136 116 C132 132 120 140 108 142", 9.6),
        P("M56 116 C60 134 72 144 86 146 C86 164 108 172 126 164 C140 158 146 144 136 134", 9.6),
        # Bright wide-set happy eyes + sweet little smile cleanly above trunk
        E(78, 90, 6.5, 9, 8.8), E(114, 90, 6.5, 9, 8.8),
        P("M86 116 Q96 123 106 116", 8.4),
    ],
    # 19 淘宝联盟: infinity sign drawn as a chain of dots
    "taobao_union": ['<path stroke="#000" stroke-width="16" stroke-linecap="round" stroke-dasharray="0 23" '
                     'd="M96 96 C118 62 168 58 168 96 C168 134 118 130 96 96 C74 62 24 58 24 96 C24 134 74 130 96 96"/>'],
    # 20 喜茶: crisp iconic HEYTEA bowl-cut side-profile boy sipping from tilted cheese-tea cup
    "heytea": [
        # Full round bowl-cut hair dome + smooth diagonal brow hairline & neat ear
        P("M78 48 C96 18 144 18 164 46 C178 68 174 108 144 126", 9.8),
        P("M78 48 C98 62 114 72 128 80 C140 76 148 90 138 100 L144 126", 9.4),
        # Iconic cute rounded left-facing profile: smooth brow, cute upturned nose, lips sipping rim, plump chin & neck
        P("M78 48 C74 60 70 70 62 78 C58 82 60 88 68 90 C76 92 78 98 76 106 C76 120 88 130 106 130 L108 168", 9.8),
        # Back of neck curving cleanly down to shoulder
        P("M144 126 C138 140 140 154 144 168", 9.8),
        # Calm happy curved sipping eye
        P("M90 78 Q100 86 110 80", 9.2),
        # Sleek 45-degree tilted cheese-tea cup pressed right to his lips + arm cradling cup
        P("M46 76 L72 98 L40 142 Q34 148 26 142 L18 134 Q12 128 18 120 Z", 9.6),
        P("M52 132 L78 168", 9.6),
    ],
    # 21 霸王茶姬: refined airy CHAGEE Peking Opera lady with 5-pompom headdress & graceful upturned phoenix eyes
    "chagee": [
        # Symmetrical spaced 5-pompom crown headdress arch (airy at 72px!)
        C(96, 26, 10.5, 8.6), C(62, 38, 10.5, 8.6), C(130, 38, 10.5, 8.6),
        C(38, 64, 10, 8.6), C(154, 64, 10, 8.6),
        # Graceful headdress brow arch + curled temple waves & flowing silk ribbons
        P("M52 80 C68 60 124 60 140 80", 9.2),
        P("M52 80 C40 94 42 112 50 120 C42 138 36 156 26 170", 9.2),
        P("M140 80 C152 94 150 112 142 120 C150 138 156 156 166 170", 9.2),
        # Refined tapered opera face & chin
        P("M56 90 C56 128 74 154 96 156 C118 154 136 128 136 90", 9.4),
        # Graceful arched upturned phoenix eyes (generous forehead & cheek breathing room!)
        P("M64 112 C72 100 84 100 90 111", 9.0),
        P("M102 111 C108 100 120 100 128 112", 9.0),
        # Delicate cherry lips + sleek high-neck collar curve
        P("M88 136 Q96 142 104 136", 8.8),
        P("M54 170 C70 160 122 160 138 170", 9.2),
    ],
    # 22 海底捞: italic "Hi" inside an open ring
    "haidilao_cn": [P("M52 148 A66 66 0 1 1 76 160"),
                    K(-14, P("M70 64 V136 M70 100 H112 M112 64 V136 M138 98 V136"), D(138, 72, 8))],
    # 23 曹操出行: outlined block "C"
    "caocao": [P("M152 32 H74 Q34 32 34 72 V120 Q34 160 74 160 H152 V130 H82 Q64 130 64 112 V80 "
                 "Q64 62 82 62 H152 Z")],
    # 24 花小猪打车: plump joyful piggy-car zooming left with perky ear, round snout, happy eye, curly tail & crisp wheels
    "huaxiaozhu": [
        # Plump joyful piggy-car body
        P("M44 104 C42 70 70 46 106 46 C140 46 164 68 164 100 C164 118 156 130 144 134 M114 138 H84 M54 134 C46 128 44 118 44 104", 9.8),
        # Cute rounded piggy snout + nostril
        P("M44 92 C26 90 22 104 24 114 C26 124 36 128 48 124", 9.6),
        D(34, 108, 4.2),
        # Perky folded ear + happy smiling eye + cheerful cheek smile + curly tail
        P("M76 52 L66 28 C80 26 94 36 100 48", 9.4),
        P("M64 88 Q74 78 84 88", 9.2),
        P("M68 110 Q80 120 92 110", 8.6),
        P("M162 88 C176 82 178 66 168 64 C158 62 158 76 172 78", 8.4),
        # Two crisp generous wheels with hub dots
        C(68, 144, 15, 9.6), C(130, 144, 15, 9.6),
        D(68, 144, 4.5), D(130, 144, 4.5),
    ],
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
