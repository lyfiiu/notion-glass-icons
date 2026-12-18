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
    # QQ飞车: Kazumi-style sporty Xiao Ju in jaunty tilted racing cap with flowing twin side locks
    "qq_speed_cn": [
        # Jaunty slightly-tilted sporty racing cap crown + chevron badge + clean single-arch visor
        P("M42 70 C40 34 66 18 96 20 C124 22 148 38 148 70", 9.4),
        P("M82 48 L96 36 L110 48", 8.6),
        P("M22 80 C52 58 140 58 170 80", 9.4),
        # Dynamic wind-swept twin side locks
        P("M42 82 C28 102 22 130 26 156 C36 152 44 140 48 124", 9.2),
        P("M150 82 C164 102 170 130 166 156 C156 152 148 140 144 124", 9.2),
        # Soft wispy 3-tuft bangs cleanly spaced below visor & ABOVE eyes
        P("M48 92 C58 84 68 74 74 68 C76 80 84 90 94 94 C98 84 104 74 108 68 C114 80 126 88 144 92", 8.8),
        # Soft plump chibi chin
        P("M50 120 C56 146 74 158 96 158 C118 158 136 146 142 120", 9.4),
        # Big cheerful bright anime eyes with generous breathing room
        P("M58 109 C65 101 78 101 84 109", 9.0), E(71, 120, 9, 11, 8.8),
        P("M108 109 C114 101 127 101 134 109", 9.0), E(121, 120, 9, 11, 8.8),
        # Cheerful smile + sporty V-collar
        P("M86 141 Q96 148 106 141", 8.5),
        P("M58 172 L76 158 L96 168 L116 158 L134 172", 9.0),
    ],
    # 火影忍者: Kazumi-style heroic Naruto with curved spiky hair, open Konoha headband, sharp eyes & whiskers
    "naruto_kihan": [
        # Dynamic sweeping curved blonde hair spikes lifted cleanly above headband
        P("M36 68 C30 52 28 38 36 28 C46 34 54 42 60 48 C62 32 70 20 80 16 C84 28 88 38 94 44 C100 30 108 18 118 16 C122 30 124 40 128 48 C136 40 146 32 156 28 C164 38 162 52 156 68", 9.2),
        # Open roomy curved Konoha shinobi headband + crisp airy Konoha leaf spiral
        P("M36 68 Q96 52 156 68", 9.2),
        P("M42 96 Q96 82 150 96", 9.2),
        P("M85 81 C86 71 101 70 103 78 C105 86 92 87 91 81 L111 73", 7.4),
        # Cheek-framing side locks + crisp anime jawline
        P("M40 72 C32 94 34 112 44 124 M152 72 C160 94 158 112 148 124", 9.0),
        P("M48 100 C50 134 70 156 96 160 C122 156 142 134 144 100", 9.4),
        # Fierce determined wide-set anime eyes with generous breathing room
        P("M58 109 L84 115", 9.0), E(72, 123, 8.2, 8.5, 8.4),
        P("M134 109 L108 115", 9.0), E(120, 123, 8.2, 8.5, 8.4),
        # Signature cheek whiskers spaced cleanly outward + confident smirk + ninja collar
        P("M46 132 L62 134 M50 144 L66 144", 7.8),
        P("M146 132 L130 134 M142 144 L126 144", 7.8),
        P("M85 145 Q96 151 107 144", 8.4),
        P("M62 172 L76 156 M130 172 L116 156", 9.0),
    ],
    # 蛋仔派对: Kazumi-style adorable plump Eggy with top antenna, waving stubby arms, bright eyes & curved overalls
    "eggy_party": [
        # Signature bouncy top antenna + knob
        P("M96 42 V28", 9.0), C(96, 22, 6, 8.2),
        # Plump smooth Eggy oval body
        P("M96 42 C130 42 152 74 152 114 C152 148 128 166 96 166 C64 166 40 148 40 114 C40 74 62 42 96 42 Z", 9.8),
        # Joyful stubby waving arms on both sides
        P("M44 96 C26 90 20 74 30 68 C38 64 46 74 48 82", 9.2),
        P("M148 96 C166 90 172 74 162 68 C154 64 146 74 144 82", 9.2),
        # Wide-set adorable oval eyes + happy little smile
        E(76, 88, 6.5, 9, 8.8), E(116, 88, 6.5, 9, 8.8),
        P("M86 106 Q96 114 106 106", 8.4),
        # Iconic curved shorts/overalls rim + center emblem bar
        P("M44 128 C70 140 122 140 148 128", 9.4),
        P("M88 148 H104", 8.6),
    ],
    # 第五人格: Kazumi-style Gothic chibi Gardener in wide straw hat with airy button eyes
    "identity_v": [
        # Wide-brim straw hat crown + gently arched brim lifted cleanly
        P("M56 60 C56 28 74 18 96 18 C118 18 136 28 136 60", 9.2),
        P("M20 70 C52 50 140 50 172 70 C144 82 48 82 20 70 Z", 9.0),
        # Soft side bob hair peeking out cleanly under brim
        P("M42 78 C30 102 28 134 38 158 C46 154 50 144 52 132", 9.2),
        P("M150 78 C162 102 164 134 154 158 C146 154 142 144 140 132", 9.2),
        # Soft parted bangs cleanly ABOVE button eyes
        P("M50 88 C60 80 68 74 76 72 C78 82 86 90 96 92 C106 90 114 82 116 72 C124 74 132 80 142 88", 8.8),
        # Soft chibi chin
        P("M52 118 C58 144 74 156 96 156 C118 156 134 144 140 118", 9.4),
        # Signature Gothic-cute button eyes with crisp airy tiny X stitches
        C(71, 117, 13, 8.4), P("M67.5 113.5 L74.5 120.5 M74.5 113.5 L67.5 120.5", 5.6),
        C(121, 117, 13, 8.4), P("M117.5 113.5 L124.5 120.5 M124.5 113.5 L117.5 120.5", 5.6),
        # Gentle smile + crisp apron-dress collar
        P("M86 140 Q96 145 106 140", 8.4),
        P("M76 156 L66 170 L96 162 L126 170 L116 156", 9.0),
    ],
    # 阴阳师: Kazumi-style hime-cut Kagura with airy cherry blossom hair flower, bright anime eyes & kimono V-collar
    "onmyoji_cn": [
        # Airy 4-petal cherry/camellia hair flower at upper-left
        P("M44 22 C54 22 58 34 52 42 C62 40 68 50 58 58 C50 64 44 58 44 52 C44 58 38 64 30 58 C20 50 26 40 36 42 C30 34 34 22 44 22 Z", 8.2),
        # Smooth crown + sleek long outer hair flowing down cleanly
        P("M62 30 C74 24 85 22 96 22 C142 22 166 52 168 114 C170 142 166 160 158 170", 9.4),
        P("M32 64 C26 82 24 102 24 114 C22 142 26 160 34 170", 9.4),
        # Classic hime-cut cheek-framing locks + crisp 3-tuft blunt fringe ABOVE eyes
        P("M46 80 V132 C46 146 50 156 56 162", 9.2),
        P("M146 80 V132 C146 146 142 156 136 162", 9.2),
        P("M48 86 H72 L77 62 L83 86 H109 L115 62 L120 86 H144", 9.0),
        # Soft chibi jawline
        P("M50 120 C56 146 74 156 96 156 C118 156 136 146 142 120", 9.4),
        # Large expressive wide-set anime eyes
        P("M56 105 C64 96 78 96 86 105", 9.2), E(71, 117, 9.5, 11.5, 8.8),
        P("M106 105 C114 96 128 96 136 105", 9.2), E(121, 117, 9.5, 11.5, 8.8),
        # Delicate gentle smile + authentic crossed kimono V-collar
        P("M88 139 Q96 144 104 139", 8.4),
        P("M74 156 L96 172 L118 156", 9.0),
        P("M54 172 L76 160 M138 172 L116 160", 9.0),
    ],
    # 恋与深空: Kazumi-style handsome anime male lead with layered swept fringe, sleek eyes & twinkling star
    "lysk_love": [
        # Twinkling 4-point star at upper-left
        P("M32 20 Q34 32 46 34 Q34 36 32 48 Q30 36 18 34 Q30 32 32 20 Z", 7.8),
        # Layered windswept anime hair silhouette
        P("M42 108 C34 74 44 38 74 26 C96 18 126 22 146 42 C164 60 166 94 156 124 C150 136 144 142 138 144", 9.4),
        P("M42 108 C42 122 46 134 54 142", 9.0),
        # Swept layered multi-tuft fringe cleanly ABOVE eyes
        P("M48 92 C60 80 72 62 84 42 C82 66 92 84 106 90 C106 74 112 60 120 48 C124 68 134 82 148 92", 9.0),
        # Clean refined anime jawline
        P("M52 114 C56 140 76 154 96 156 C116 154 136 140 140 114", 9.4),
        # Charismatic wide-set anime eyes
        P("M58 106 C66 99 78 99 86 105", 9.0), E(73, 116, 8.5, 9.5, 8.6),
        P("M106 105 C114 99 126 99 134 106", 9.0), E(119, 116, 8.5, 9.5, 8.6),
        # Subtle calm smile + crisp V-neck jacket collar
        P("M87 138 Q96 143 105 138", 8.2),
        P("M56 172 L76 156 L96 170 L116 156 L136 172", 9.2),
    ],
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
    # CSDN: adorable programmer monkey with hair tuft, round ears, heart-dip hairline, round glasses & bright eyes
    "csdn_monkey": [
        P("M96 34 C92 22 104 18 110 28 C134 32 152 54 152 94 C152 134 128 160 96 160 C64 160 40 134 40 94 C40 56 62 34 96 34 Z", 9.6),
        P("M42 74 C22 72 18 106 38 114", 9.4),
        P("M150 74 C170 72 174 106 154 114", 9.4),
        P("M52 72 C64 56 84 54 96 66 C108 54 128 56 140 72", 8.6),
        C(73, 98, 17, 9.2), C(119, 98, 17, 9.2), P("M90 98 H102", 9.0),
        D(73, 98, 5.2), D(119, 98, 5.2),
        P("M82 130 Q96 142 110 130", 8.8),
    ],
    # 牛客: code brackets around a page, cow horns on top
    "nowcoder": [P("M58 40 C42 36 34 26 36 16 M134 40 C150 36 158 26 156 16", 10),
                 P("M52 78 L28 102 L52 126 M140 78 L164 102 L140 126"),
                 R(66, 50, 60, 104, 10), P("M80 88 H110 M80 110 H100", 10), P("M112 124 L100 136", 10)],
    # 李跳跳: Kazumi-style friendly smiling long-haired girl portrait
    "li_tiaotiao_cn": [
        # Smooth flowing long hair crown & outer locks
        P("M96 22 C48 22 26 56 24 112 C22 138 26 156 36 168", 9.4),
        P("M96 22 C144 22 166 56 168 112 C170 138 166 156 156 168", 9.4),
        P("M48 84 C44 114 46 140 54 162", 9.2),
        P("M144 84 C148 114 146 140 138 162", 9.2),
        # Graceful side-parted sweeping bangs cleanly ABOVE eyes
        P("M48 86 C64 78 78 62 88 44 C94 64 104 78 116 84 C118 72 122 60 126 50 C130 66 136 78 144 86", 9.0),
        # Warm soft chibi jawline
        P("M50 120 C58 144 74 154 96 154 C118 154 134 144 142 120", 9.4),
        # Bright warm wide-set anime eyes
        P("M58 106 C66 96 78 96 84 105", 9.2), E(71, 117, 9, 11, 8.8),
        P("M108 105 C114 96 126 96 134 106", 9.2), E(121, 117, 9, 11, 8.8),
        # Sweet gentle smile + smooth curved collar & shoulders
        P("M85 137 Q96 145 107 137", 8.6),
        P("M44 170 C58 158 76 156 96 164 C116 156 134 158 148 170", 9.2),
    ],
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
