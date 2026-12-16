"""Design-queue slice C glyphs (coverage rows #49-#71). Run: python tools/glyphs_queue_c.py [names]."""
import math
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR, BUBBLE  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"


def _rays(ox, oy, specs, w=12):
    """Strokes radiating from (ox, oy): specs = [(angle_deg, r_in, r_out), ...] (0 = right, -90 = up)."""
    d = []
    for a, r1, r2 in specs:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.append(f"M{ox + r1 * c:.1f} {oy + r1 * s:.1f} L{ox + r2 * c:.1f} {oy + r2 * s:.1f}")
    return P(" ".join(d), w)


def _spokes(cx, cy, n, r1, r2, off=0, w=10):
    return _rays(cx, cy, [(off + i * 360 / n, r1, r2) for i in range(n)], w)


I = {
    # 穿越火线: italic "CF" emblem inside a crosshair
    "crossfire_cf": [C(96, 96, 62, 10), P("M96 22 V44 M96 148 V170 M22 96 H44 M148 96 H170", 10),
                     K(-10, P("M90 74 C82 66 60 66 58 96 C60 126 82 126 90 118"),
                        P("M108 122 V70 H136 M108 96 H130"))],
    # QQ飞车: girl in a baseball cap
    "qq_speed_cn": [P("M48 82 C48 50 70 34 96 34 C122 34 144 50 144 82"),
                    P("M26 88 Q96 70 166 88 Q170 100 160 104 Q96 90 32 104 Q22 100 26 88 Z"),
                    C(96, 58, 9, 10),
                    P("M56 104 C56 140 74 160 96 160 C118 160 136 140 136 104"),
                    E(78, 124, 7, 10, 10), E(114, 124, 7, 10, 10), P("M88 146 Q96 151 104 146", 8),
                    P("M54 112 C38 112 24 126 20 148 C36 146 48 138 54 126"),
                    P("M138 112 C154 112 168 126 172 148 C156 146 144 138 138 126")],
    # 火影忍者: Naruto's spiky hair, Konoha leaf headband, whiskers
    "naruto_kihan": [P("M44 66 L34 30 L62 46 L74 20 L92 44 L110 18 L120 46 L146 26 L148 66"),
                     R(40, 62, 112, 36, 10),
                     P("M104 72 C96 68 86 72 88 80 C90 88 102 88 106 80 L118 72 L112 90", 9),
                     P("M52 100 C52 142 72 166 96 166 C120 166 140 142 140 100"),
                     P("M70 114 L84 120 M122 114 L108 120", 10),
                     P("M50 128 H72 M52 142 H72 M142 128 H120 M140 142 H120", 8)],
    # 蛋仔派对: egg buddy with side ear-lobes and shorts
    "eggy_party": [P("M96 28 C128 28 152 66 152 108 C152 146 128 166 96 166 C64 166 40 146 40 108 C40 66 64 28 96 28 Z"),
                   P("M46 62 C28 64 24 96 40 102 M146 62 C164 64 168 96 152 102", 10),
                   D(80, 84, 7), D(112, 84, 7), P("M88 100 Q96 106 104 100", 8),
                   P("M42 124 C70 136 122 136 150 124", 10)],
    # 第五人格: straw hat, button eyes, stitched mouth
    "identity_v": [P("M60 70 C60 42 76 28 96 28 C116 28 132 42 132 70"),
                   P("M22 78 C40 64 152 64 170 78 C152 92 40 92 22 78 Z"),
                   P("M58 92 C56 134 74 162 96 162 C118 162 136 134 134 92"),
                   C(78, 114, 12, 10), C(116, 114, 12, 10),
                   P("M74 110 L82 118 M82 110 L74 118 M112 110 L120 118 M120 110 L112 118", 8),
                   P("M82 142 H110 M88 136 V148 M96 136 V148 M104 136 V148", 8)],
    # 阴阳师: hime-cut girl with hair flower
    "onmyoji_cn": [P("M42 164 V86 C42 52 64 30 96 30 C128 30 150 52 150 86 V164"),
                   P("M58 84 H134"),
                   P("M62 86 C62 124 76 146 96 146 C116 146 130 124 130 86"),
                   E(80, 108, 6, 9, 8), E(112, 108, 6, 9, 8), E(96, 130, 5, 7, 8),
                   C(140, 42, 7, 8), _spokes(140, 42, 5, 13, 22, -90, 8)],
    # 恋与深空: male lead three-quarter portrait with messy fringe and a star
    "lysk_love": [P("M50 104 C40 60 64 32 100 32 C134 32 158 58 148 104"),
                  P("M108 34 C104 62 92 84 70 100 M134 44 C132 68 122 88 104 100", 10),
                  P("M64 100 C66 134 80 152 100 154 C120 152 134 134 140 100"),
                  P("M80 120 Q88 114 96 120 M110 120 Q118 114 126 120", 9),
                  P("M84 154 L76 172 M118 152 L126 172"),
                  P("M30 22 C31 30 33 32 40 33 C33 34 31 36 30 44 C29 36 27 34 20 33 C27 32 29 30 30 22 Z", 8)],
    # 学堂在线: four perspective page frames (open book)
    "xuetangx": [P("M34 38 L84 50 V88 L34 80 Z"), P("M34 104 L84 110 V154 L34 144 Z"),
                 P("M158 38 L108 50 V88 L158 80 Z"), P("M158 104 L108 110 V154 L158 144 Z")],
    # 扇贝单词: hand-drawn fan of strokes (scallop)
    "shanbay_words": [_rays(62, 146, [(-104, 34, 100), (-84, 40, 116), (-64, 44, 108), (-45, 46, 118),
                                      (-26, 46, 104), (-8, 44, 106), (12, 40, 80)])],
    # 墨墨背单词: ink owl with two big eyes looking right
    "maimemo": [P("M40 34 L72 58 C88 54 104 54 120 58 L152 34 C162 68 164 102 158 132 "
                  "C150 160 122 168 96 168 C70 168 42 160 34 132 C28 102 30 68 40 34 Z"),
                C(68, 110, 21), C(124, 104, 24), D(78, 110, 9), D(134, 104, 10)],
    # CSDN: monkey with round glasses
    "csdn_monkey": [C(96, 100, 54), C(34, 104, 13, 10), C(158, 104, 13, 10),
                    P("M96 84 C86 68 62 72 62 98 C62 128 78 144 96 144 C114 144 130 128 130 98 C130 72 106 68 96 84 Z", 10),
                    C(80, 102, 12, 8), C(112, 102, 12, 8), P("M92 102 H100", 8),
                    P("M84 128 Q96 136 108 128", 8), P("M88 48 Q96 38 104 48", 8)],
    # 牛客: code brackets around a page, cow horns on top
    "nowcoder": [P("M58 40 C42 36 34 26 36 16 M134 40 C150 36 158 26 156 16", 10),
                 P("M52 78 L28 102 L52 126 M140 78 L164 102 L140 126"),
                 R(66, 50, 60, 104, 10), P("M80 88 H110 M80 110 H100", 10), P("M112 124 L100 136", 10)],
    # 李跳跳: long-haired girl portrait
    "li_tiaotiao_cn": [P("M52 138 C42 110 46 88 48 72 C50 42 72 26 96 26 C120 26 142 42 144 72 C146 88 150 110 140 138"),
                       P("M70 70 C66 100 76 120 96 122 C116 120 126 100 122 70"),
                       P("M70 72 C86 66 96 56 102 46 C108 60 114 68 122 72", 10),
                       P("M88 122 V136 M104 122 V136", 10),
                       P("M34 168 C38 148 60 138 96 138 C132 138 154 148 158 168")],
    # 快递100: italic "100" with a smile
    "kuaidi100": [K(-12, P("M54 46 V122"), E(94, 84, 16, 38), E(144, 84, 16, 38)),
                  P("M44 146 Q100 172 156 138")],
    # 安居客: house with roof
    "anjuke": [P("M22 94 L96 32 L170 94"), P("M48 76 V160 H144 V76"), P("M82 160 V122 H110 V160")],
    # 智联招聘: italic 聘
    "zhaopin_pin": [K(-10,
                      P("M28 44 H76 M38 44 V138 M66 44 V164 M38 76 H66 M38 106 H66 M24 144 L76 128"),
                      R(94, 38, 56, 50, 4), P("M122 28 V88 M94 63 H150"),
                      P("M88 110 H162 M108 110 L100 134 H148 C148 158 140 168 118 164"))],
    # 前程无忧 51job: hand sign (U with tall finger, two fingers, curled thumb)
    "job51": [P("M56 104 C56 142 74 164 100 164 C126 164 140 146 140 120 V34"),
              P("M98 40 V96 M118 30 V96"),
              P("M56 104 C58 86 74 80 86 92")],
    # 猎聘: speech bubble with 猎
    "liepin": [P("M96 22 C138 22 170 52 170 92 C170 130 138 158 96 158 C84 158 72 156 62 150 L26 166 "
                 "L38 132 C28 120 22 106 22 92 C22 52 54 22 96 22 Z"),
               P("M50 62 C56 68 62 74 66 80 M68 60 C68 92 60 112 48 124 M52 98 L66 90", 9),
               P("M88 68 H134 M102 58 V84 M120 58 V84 M84 84 H138", 9),
               R(94, 96, 32, 28, 4, 9), P("M94 110 H126", 9)],
    # 美柚: grapefruit slice with heart centre
    "meiyou_seeyou": [P("M26 132 C22 76 56 40 96 40 C136 40 170 76 166 132 C142 142 50 142 26 132 Z"),
                      _rays(96, 128, [(-160, 26, 60), (-128, 26, 72), (-96, 26, 78), (-64, 26, 74), (-32, 26, 62)], 10),
                      P("M96 130 C84 122 84 108 91 108 C94 108 96 111 96 113 C96 111 98 108 101 108 C108 108 108 122 96 130 Z", 8)],
    # 平安好医生: chat bubble with "+" and a smiling bubble
    "pingan_doctor": [P("M114 70 A44 44 0 0 0 70 28 A44 44 0 0 0 28 72 C28 84 32 94 40 102 L32 124 L58 112 C62 114 66 115 70 116"),
                      P("M70 54 V88 M53 71 H87"),
                      C(128, 128, 36), D(116, 122, 6), D(140, 122, 6), P("M114 138 Q128 150 142 138", 10)],
    # e代驾: open "e" ring with centre hub and bar
    "edaijia": [P("M110 96 H156 A60 60 0 1 0 138.4 138.4"), C(96, 96, 12, 10)],
    # 货拉拉: italic 货 with speed lines
    "huolala": [K(-10,
                  P("M66 30 L48 60 M60 46 V82"),
                  P("M90 36 V66 C90 76 96 80 106 80 H132 M130 38 L90 58"),
                  P("M60 92 H134 V136 M60 92 V136 M96 104 V128"),
                  P("M86 140 L62 164 M108 140 L132 164")),
                P("M20 108 H38 M24 124 H42", 10)],
    # 闪送: ring with dot (i) and lightning bolt
    "shansong": [P("M117.2 41.7 A62 62 0 1 0 157.1 89.2"), D(144, 60, 9),
                 P("M108 62 L74 108 H100 L88 144 L124 94 H98 Z", 10)],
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
