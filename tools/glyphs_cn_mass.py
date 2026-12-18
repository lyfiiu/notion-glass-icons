"""Popular CN App Store + top global apps custom glyphs (96 icons, 192x192, Lawnicons stroke style).

Run:
  python tools/glyphs_cn_mass.py              # write all custom/<name>.svg
  python tools/glyphs_cn_mass.py name1 name2  # write only named glyphs
"""
import math
import sys
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR, CAT_HEAD, BUBBLE, BOOK_OPEN, BOOK_LOW, PETAL  # noqa: F401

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


def poly(cx, cy, r, n, rot=-90):
    pts = []
    for k in range(n):
        a = math.radians(rot + k * 360 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return "M" + " L".join(f"{_f(x)} {_f(y)}" for x, y in pts) + " Z"


def rays(ox, oy, specs, w=12):
    d = []
    for a, r1, r2 in specs:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.append(f"M{_f(ox + r1 * c)} {_f(oy + r1 * s)} L{_f(ox + r2 * c)} {_f(oy + r2 * s)}")
    return P(" ".join(d), w)


def spokes(cx, cy, n, r1, r2, off=-90, w=10):
    return rays(cx, cy, [(off + i * 360 / n, r1, r2) for i in range(n)], w)


def _vortex_arcs(cx, cy, r_in, r_out, n=6, rot=-90, w=11):
    els = []
    for k in range(n):
        a0 = math.radians(rot + k * 360 / n)
        a1 = math.radians(rot + (k + 0.85) * 360 / n)
        am = math.radians(rot + (k + 0.25) * 360 / n)
        x0, y0 = cx + r_in * math.cos(a0), cy + r_in * math.sin(a0)
        xm, ym = cx + (r_in + r_out) * 0.56 * math.cos(am), cy + (r_in + r_out) * 0.56 * math.sin(am)
        x1, y1 = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
        els.append(P(f"M{_f(x0)} {_f(y0)} Q{_f(xm)} {_f(ym)} {_f(x1)} {_f(y1)}", w))
    return els


I = {
    # ==================== BATCH 1: Chinese Banks, Finance & Gov (24) ====================
    # 1. 交通银行: bold angled 'b' enclosing a clean open 'C' coin loop
    "bankcomm_cn": [
        P("M46 108 V46 L82 22 V62 C118 56 150 76 150 108 C150 138 126 162 96 162 C64 162 46 138 46 108 Z", 13),
        P("M134 94 A26 26 0 1 0 134 128", 12),
    ],
    # 2. 邮储银行: China Post geometric wild-goose wing '中' mark
    "psbc_cn": [
        P("M100 30 H168 L154 54 H84", 12),
        P("M34 80 H156 M24 108 H102", 12),
        P("M118 108 H156 L142 138 H108", 12),
        P("M100 30 L64 162 H102 L126 80", 12),
    ],
    # 3. 中信银行: symmetric circular CITIC architectural seal
    "citic_bank_cn": [
        C(96, 96, 68, 12),
        P("M82 30 V162 M110 30 V162", 10),
        P("M64 56 A36 40 0 0 0 64 136 M50 78 V114", 10),
        P("M128 56 A36 40 0 0 1 128 136 M142 78 V114", 10),
    ],
    # 4. 中国光大银行: 'Bank' with striped B
    "ceb_bank_cn": [
        P("M20 64 H50 C60 64 64 70 64 78 C64 86 60 92 50 92 H20 M20 92 H54 C64 92 68 100 68 110 C68 120 62 126 52 126 H20", 10),
        P("M20 64 V126 M20 78 H48 M20 110 H52", 9),
        C(92, 111, 14, 10), P("M106 96 V126", 10),
        P("M122 126 V96 M122 106 C122 98 128 96 134 96 C140 96 144 100 144 108 V126", 10),
        P("M158 66 V126 M174 96 L158 111 L174 126", 10),
    ],
    # 5. 民生银行: open ribbon 'S' forming a central horizontal diamond
    "cmbc_bank_cn": [
        P("M148 52 C142 32 116 26 92 26 C64 26 42 38 42 56 C42 72 60 80 96 96 C132 112 150 120 150 136 C150 154 128 166 100 166 C76 166 50 160 44 140", 13),
        P("M64 96 L96 76 L128 96 L96 116 Z", 11),
    ],
    # 6. 平安口袋银行: 2x2 '平安 / 银行'
    "pingan_bank_cn": [
        P("M34 32 H82 M30 62 H86 M58 32 V86 M40 44 L46 54 M76 44 L70 54", 9),
        P("M134 26 V36 M110 46 V38 H160 V46 M132 48 L120 74 L152 84 M146 58 C142 74 128 84 110 86 M108 62 H162", 9),
        P("M36 106 L26 126 M32 122 H50 M28 138 H50 M38 122 V162 L52 152", 8.5),
        P("M58 108 H84 V134 H58 Z M58 121 H84 M58 134 V162 L72 154 M70 138 L86 162", 8.5),
        P("M122 106 L108 122 M124 124 L106 142 M116 134 V164", 9),
        P("M136 110 H162 M132 130 H166 M152 130 V158 Q152 164 142 162", 9),
    ],
    # 7. 广发银行: 3D chamfered prism triangle emblem
    "cgb_bank_cn": [
        P("M88 30 H104 L164 134 L156 148 H36 L28 134 Z", 11),
        P("M96 68 L128 122 H64 Z", 10),
        P("M96 30 V68 M32 141 L64 122 M160 141 L128 122", 10),
    ],
    # 8. 华夏银行: Huaxia dragon 'C' curling around square coin hole
    "hxb_bank_cn": [
        P("M134 46 C122 30 100 26 82 32 C48 44 30 78 36 114 C42 148 74 166 108 164 C132 162 148 150 158 132", 13),
        P("M134 46 C144 38 152 44 150 56 C146 64 134 66 122 60 M116 32 L126 22", 10),
        R(84, 78, 36, 36, 6, 12),
    ],
    # 9. 宁波银行: golden sphere with intersecting lotus/orbital curves
    "nbcb_bank_cn": [
        C(96, 96, 66, 12),
        P("M34 78 C64 56 116 56 156 80", 11),
        P("M38 122 C74 88 124 84 160 112", 11),
        P("M76 32 C98 68 96 122 68 156", 11),
        P("M114 34 C132 76 124 128 96 162", 11),
    ],
    # 10. 建行生活: '建行 / 生活' above arched white base
    "ccb_life_cn": [
        P("M56 34 H82 V58 H56 M52 46 H86 M54 70 H84 M69 26 V82 M32 42 H44 L36 62 H44 C42 74 36 82 28 86 M32 68 C46 80 64 86 88 86", 8.5),
        P("M122 30 L108 46 M124 48 L106 66 M116 58 V86 M134 34 H160 M130 54 H164 M150 54 V82 Q150 86 140 84", 8.5),
        P("M42 100 L34 118 M40 112 H80 M38 126 H78 M32 142 H84 M58 96 V142", 8.5),
        P("M108 102 L116 110 M106 120 L114 128 M106 144 L116 132 M132 100 L158 96 M126 116 H164 M145 100 V126", 8.5),
        R(130, 126, 30, 18, 3, 8.5),
        P("M28 166 Q96 144 164 166", 10),
    ],
    # 11. 买单吧: '单' with a checkmark forming the top V
    "maidanba_cn": [
        P("M64 42 L92 70 L132 24", 13),
        R(48, 70, 96, 52, 14, 12),
        P("M48 96 H144 M38 144 H154 M96 96 V168", 12),
    ],
    # 12. 浦大喜奔: bold iconic gift-ribbon bow above crisp spaced '喜奔' (no overlapping cross)
    "spdbccc_cn": [
        # Bold gift bow on top
        P("M96 54 C74 26 42 32 48 56 C54 74 78 66 96 54 C118 26 150 32 144 56 C138 74 114 66 96 54 Z", 11),
        P("M82 64 L54 84 M110 64 L138 84", 10),
        # Clean spaced '喜' (bottom-left) + '奔' (bottom-right)
        P("M34 102 H80 M57 92 V114 M28 116 H86 M38 128 H76 V140 H38 Z M34 150 H80 V166 H34 Z", 8.5),
        P("M108 106 H164 M136 92 C132 114 120 126 106 132 M138 112 L166 132 M108 144 H166 M124 132 V166 M150 132 V166", 8.5),
    ],
    # 13. 兴业生活: joyful abstract jumping figure (dot head + raised U arms + arched legs)
    "cib_xyk_cn": [
        C(96, 44, 14, 13),
        P("M38 64 C52 106 140 106 154 64", 16),
        P("M46 158 C64 114 128 114 146 158", 16),
    ],
    # 14. 发现精彩: crisp central hexagon with 6 swirling shutter/vortex arcs
    "faxian_jingcai": [
        P(poly(96, 96, 26, 6, rot=-90), 12),
        *_vortex_arcs(96, 96, 26, 70, n=6, rot=-90, w=11),
    ],
    # 15. 雪球: diagonal split-circle snowball logo with twin > < arcs
    "xueqiu_cn": [
        P("M134 42 A66 66 0 1 0 112 160", 13),
        P("M148 54 A66 66 0 0 1 124 156", 13),
        P("M60 54 L94 86 Q102 94 94 102 L60 134", 13),
        P("M142 74 L118 96 Q110 104 118 112 L140 134", 13),
    ],
    # 16. 富途牛牛: iconic geometric Futu bull profile (sweeping left horn, diagonal brow, plump snout, detached right horn & bold eye)
    "futu_niuniu": [
        P("M24 108 H50 L70 72 C42 64 40 34 92 22 C68 38 68 52 84 62 L130 88 C144 96 146 110 138 122 L114 156 C104 170 84 168 74 154 V168", 10.2),
        P("M148 92 C164 98 168 82 164 62 C178 86 172 122 146 120", 10.0),
        C(86, 104, 14, 9.8),
    ],
    # 17. 中信证券: enlarged roomy CITIC seal above clean standalone italic 'e' badge
    "citics_cn": [
        C(96, 70, 48, 11),
        P("M84 24 V116 M108 24 V116", 9.5),
        P("M70 44 A26 26 0 0 0 70 96 M122 44 A26 26 0 0 1 122 96", 9.5),
        K(-12, P("M86 152 H130 C130 136 120 130 108 130 C94 130 86 140 86 152 C86 164 96 170 114 170 C122 170 128 168 132 163", 10.5)),
    ],
    # 18. 平安证券: 2x2 '平安 / 证券'
    "pingan_stock_cn": [
        P("M34 32 H82 M30 62 H86 M58 32 V86 M40 44 L46 54 M76 44 L70 54", 9),
        P("M134 26 V36 M110 46 V38 H160 V46 M132 48 L120 74 L152 84 M146 58 C142 74 128 84 110 86 M108 62 H162", 9),
        P("M36 108 L42 116 M28 128 H44 V158 L54 148 M56 112 H86 M72 112 V158 M60 132 V158 M52 158 H88", 8.5),
        P("M116 106 L124 114 M154 106 L146 114 M114 120 H158 M108 134 H164 M136 102 C132 124 120 138 106 146 M140 124 L164 146", 8.5),
        P("M118 146 H152 C152 160 148 164 138 162 M134 138 C132 152 124 160 112 164", 8.5),
    ],
    # 19. 蚂蚁财富: round ant head with twin antennae + rising chart inside ring
    "ant_fortune_cn": [
        C(96, 110, 54, 12),
        P("M64 62 L52 30 M114 58 L128 28", 12),
        P("M126 98 A32 32 0 1 0 124 126", 10),
        P("M72 122 L88 106 L102 116 L128 92 M116 90 H130 V104", 10),
    ],
    # 20. 一木记账: larger crisp '一 木' above clean open book & angled pencil
    "yimu_bill": [
        P("M28 56 H80", 12),
        P("M102 52 H162 M132 26 V84 M132 54 L106 82 M132 54 L158 82", 11),
        P("M96 112 C78 100 50 98 28 104 V156 C50 150 78 152 96 164 C114 152 142 150 164 156 V104 C142 98 114 100 96 112 Z", 11),
        P("M96 112 V164", 10),
        P("M122 142 L152 106", 10),
    ],
    # 21. 鲨鱼记账: chunky bold rounded '¥' matching original optical weight
    "shark_jizhang": [
        P("M46 30 L96 86 L146 30 M96 86 V164 M46 104 H146 M46 134 H146", 22),
    ],
    # 22. 国家医保服务平台: bold italic 'CHS'
    "china_nhsa": [
        K(-14,
          P("M68 74 C60 66 44 66 36 74 C28 82 28 110 36 118 C44 126 60 126 68 118", 13),
          P("M84 66 V126 M116 66 V126 M84 96 H116", 13),
          P("M164 74 C158 66 138 66 134 76 C130 88 166 90 164 110 C162 126 138 126 130 116", 13)),
    ],
    # 23. 国家政务服务平台: national emblem (wreath circle + Tiananmen + 5 stars)
    "china_zwfw": [
        C(96, 96, 68, 11),
        P("M52 132 H140 M60 132 V108 H132 V132 M48 108 L62 94 H130 L144 108 M78 132 V116 M96 132 V116 M114 132 V116", 9),
        P(star(96, 62, 16, 7), 8),
        D(62, 76, 5), D(74, 52, 5), D(118, 52, 5), D(130, 76, 5),
        P("M80 156 H112", 10),
    ],
    # 24. 随申办: Shanghai Oriental Pearl Tower with 'e' middle sphere
    "suishenban_sh": [
        P("M96 20 V36", 11),
        C(96, 46, 10, 10),
        P("M96 56 V66", 10),
        P("M72 94 H120 A26 26 0 1 0 116 114", 12),
        P("M96 122 V166 M76 120 L46 166 M116 120 L146 166", 12),
        P("M60 156 Q96 142 132 156", 10),
    ],

    # ==================== BATCH 2: Chinese AI, Productivity, Cloud & News (24) ====================
    # 25. 腾讯元宝: round badge with plump ingot face (bold pill eye + winking '<' eye)
    "tencent_yuanbao": [
        C(96, 96, 68, 12),
        P("M58 46 C38 72 44 124 78 138 C116 154 154 128 152 92 C150 68 128 62 114 74 C102 84 82 82 70 70 C62 62 58 54 58 46 Z", 11),
        P("M82 96 V116", 12),
        P("M118 96 L104 106 L118 116", 11),
    ],
    # 26. 秘塔AI搜索: bold geometric 'Λ' + tilted 'i'
    "metaso_ai": [
        P("M30 148 L72 44 L114 148", 16),
        D(120, 52, 11),
        P("M134 90 L160 148", 16),
    ],
    # 27. 即梦AI: 4-point star mascot with cute horse head rising from top
    "jimeng_ai": [
        P("M72 82 L26 102 L72 126 L58 166 L100 142 L148 164 L132 118 L166 86 L124 78", 12),
        P("M72 82 C72 52 84 26 104 26 L114 40 C128 40 138 50 134 62 C130 72 116 74 106 70", 12),
        P("M90 32 L80 20", 10),
        D(110, 52, 5.5),
    ],
    # 28. 海螺AI: rounded-corner conch shell contour with inner spiral
    "hailuo_ai": [
        P("M158 96 A62 62 0 1 0 96 158 H140 A18 18 0 0 0 158 140 Z", 13),
        P("M132 114 A36 36 0 1 1 124 76 C134 92 124 114 104 118 C86 122 74 108 76 92 C78 80 90 74 100 80 C108 86 106 98 96 100", 11),
    ],
    # 29. 猫箱: sleek adorable cat peeking over crisp rounded card with big curious eyes looking left & hugging paw
    "maoxiang_ai": [
        R(28, 98, 136, 66, 18, 9.6),
        P("M36 98 V56 C36 42 42 28 50 26 C58 24 68 36 78 44 H106 C116 36 126 24 134 26 C142 28 148 42 148 56 C156 68 160 82 160 98", 9.6),
        C(68, 74, 11.5, 8.6), D(64, 74, 4.8),
        C(112, 74, 11.5, 8.6), D(108, 74, 4.8),
        P("M164 118 H140 C130 118 126 128 130 136 C134 142 144 142 164 140", 9.2),
    ],
    # 30. 番茄ToDo: clean faceted geometric tomato with bold leafy calyx
    "tomato_todo_cn": [
        P("M96 54 L140 66 L158 102 L142 146 L96 164 L50 146 L34 102 L52 66 Z", 12),
        P("M96 54 V24 M96 54 L68 34 M96 54 L124 36 M96 54 L72 68 M96 54 L120 68", 11),
        P("M52 66 L78 118 L96 164 M140 66 L114 118 L96 164 M78 118 H114", 9),
    ],
    # 31. 幕布: twin clean vertical dumbbells flanking central dot
    "mubu_cn": [
        C(44, 46, 17, 12), C(44, 146, 17, 12), P("M44 63 V129", 15),
        C(148, 46, 17, 12), C(148, 146, 17, 12), P("M148 63 V129", 15),
        D(96, 96, 16),
    ],
    # 32. 115: giant swooshing '5' with clean separated '115' left
    "netdisk_115": [
        P("M162 32 H98 L88 82 C110 70 162 78 162 118 C162 156 124 168 82 158", 15),
        P("M22 98 V124 M40 98 V124", 10),
        P("M56 98 H74 M56 98 V111 H72 V124 H56", 9),
    ],
    # 33. 联通云盘: cloud outline enclosing a small house
    "wo_cloud_cn": [
        P("M56 146 H142 A28 28 0 0 0 144 90 A46 46 0 0 0 58 76 A34 34 0 0 0 56 146 Z", 12),
        P("M74 112 L96 92 L118 112 V132 H74 Z", 10),
    ],
    # 34. 一刻相册: stylized 'k' (rounded leaf stem + diagonal petal + circle dot)
    "yike_photo": [
        P("M50 32 C76 32 88 58 88 94 V160 C62 160 50 134 50 98 Z", 12),
        P("M88 98 C94 64 116 42 142 34 C148 64 134 94 102 114", 12),
        C(128, 136, 22, 12),
    ],
    # 35. 阿里云: rounded bracket cloud emblem '[ - ]'
    "aliyun_cn": [
        P("M68 48 H44 A18 18 0 0 0 26 66 V126 A18 18 0 0 0 44 144 H68", 16),
        P("M124 48 H148 A18 18 0 0 1 166 66 V126 A18 18 0 0 1 148 144 H124", 16),
        P("M76 96 H116", 16),
    ],
    # 36. 飞牛 fnOS: stylized ox/bull head with curved horns and layered cheek wings
    "feiniu_fnos": [
        P("M34 46 C30 72 44 82 64 82 H130 C150 82 162 72 158 46", 12),
        P("M64 82 V146 C64 158 80 160 88 148 L96 134 V112 H126 C138 112 146 102 146 82", 12),
        P("M96 134 H122", 12),
    ],
    # 37. 稀土掘金: three nested downward chevrons
    "juejin_cn": [
        P("M80 46 L96 62 L112 46", 14),
        P("M56 72 L96 110 L136 72", 14),
        P("M30 98 L96 158 L162 98", 14),
    ],
    # 38. 即刻: bold J with diagonal bottom-left chamfer
    "jike_cn": [
        P("M94 30 H128 V116 C128 148 106 164 70 164 L54 146 C76 144 94 134 94 112 Z", 12),
    ],
    # 39. 知识星球: open ring with detached planet dot top-right
    "zsxq_cn": [
        P("M112 34 A64 64 0 1 0 158 108", 16),
        D(144, 54, 14),
    ],
    # 40. 脉脉: clean geometric '脉'
    "maimai_cn": [
        P("M38 38 V154 M38 38 H74 V154 M38 78 H74 M38 114 H74", 11),
        P("M102 42 H152 M126 62 V154 M100 84 C102 114 98 136 88 154 M154 70 L134 96 M130 98 L160 154", 11),
    ],
    # 41. 有道翻译官: smooth closed left-facing parrot head with bold hooked beak, crest and big eye
    "youdao_trans_cn": [
        P("M64 56 C32 76 32 118 58 136 L78 118 L58 148 C72 164 108 170 134 156 C158 142 158 104 140 72 C148 62 154 50 156 36 C132 26 90 28 64 56 Z", 12),
        P("M64 56 C86 64 114 68 140 72", 10),
        C(104, 96, 20, 11), D(108, 94, 7),
    ],
    # 42. 百度翻译: speech bubble containing '译'
    "baidu_trans_cn": [
        P("M96 28 C136 28 164 54 164 90 C164 126 136 152 96 152 C82 152 70 148 60 142 L32 158 L44 128 C34 116 28 104 28 90 C28 54 56 28 96 28 Z", 12),
        P("M62 60 L70 68 M54 80 H72 V116 L82 106", 9.5),
        P("M92 60 H130 C122 76 106 88 88 94 M98 68 C108 80 120 88 136 94", 9.5),
        P("M90 108 H134 M112 92 V128", 9.5),
    ],
    # 43. 人民日报: crisp 2x2 stacked '人民 / 日报'
    "people_daily_cn": [
        # 人 (top-left)
        P("M58 26 C56 56 44 76 28 88 M54 52 L84 86", 10),
        # 民 (top-right)
        P("M112 28 H158 V48 H112 V86 L132 76 M112 64 H160 M136 48 C140 68 150 82 164 88", 9.5),
        # 日 (bottom-left)
        R(38, 108, 42, 54, 4, 10), P("M38 135 H80", 10),
        # 报 (bottom-right)
        P("M106 126 H128 M118 104 V166 M136 108 H162 V126 H136 V166 M138 140 H162 L136 164 M138 144 L166 166", 9),
    ],
    # 44. 澎湃新闻: bold expressive '澎湃' with open interior spacing in 澎
    "thepaper_cn": [
        # 澎 (left, open spacing)
        P("M22 50 L30 58 M20 82 L28 90 M22 146 L32 118", 9),
        P("M42 50 H72 M57 34 V68 M44 82 H70 V106 H44 Z M40 144 L74 130 M57 106 V136", 8.5),
        P("M92 48 L80 72 M94 82 L80 108 M96 116 L80 148", 8.5),
        # 湃 (right)
        P("M108 50 L116 58 M106 82 L114 90 M108 146 L118 118", 9),
        P("M126 46 H144 M124 76 H144 M124 106 H144 M135 46 V148", 9),
        P("M152 46 H174 M154 74 H172 M154 102 H172 M152 128 H174 M162 46 V152", 9),
    ],
    # 45. 腾讯新闻: QQ penguin silhouette inside 3 dynamic ring arcs
    "tencent_news_cn": [
        P("M116 30 A68 68 0 0 1 160 106", 12),
        P("M144 144 A68 68 0 0 1 48 144", 12),
        P("M32 106 A68 68 0 0 1 76 30", 12),
        P("M96 54 C112 54 120 68 118 86 L132 108 C134 114 128 118 122 114 C120 128 112 136 96 136 C80 136 72 128 70 114 C64 118 58 114 60 108 L74 86 C72 68 80 54 96 54 Z", 11),
    ],
    # 46. 网易新闻: bold '網易'
    "netease_news_cn": [
        P("M34 46 L24 72 H38 L26 98 H40 M24 124 L40 114", 8.5),
        P("M46 144 V46 H90 V144 M54 64 L64 78 M76 64 L66 78 M52 84 H84 M68 84 V116 M58 102 V120 H80", 8.5),
        R(116, 40, 44, 42, 4, 9.5), P("M116 61 H160", 9.5),
        P("M124 84 L106 108 M118 98 H168 C166 130 160 150 146 150 M136 100 L114 128 M152 100 L128 148", 9.5),
    ],
    # 47. 新华社: larger clean '新华社' above smooth curved globe arc with network dots
    "xinhua_news_cn": [
        # 新
        P("M36 26 V38 M22 42 H50 M28 48 L33 60 M44 48 L39 60 M22 66 H50 M36 66 V104 M27 80 L20 96 M44 80 L50 92 M56 42 L74 34 M56 42 V102 M58 64 H76 M66 64 V104", 8.5),
        # 华
        P("M94 28 L82 54 M90 44 V68 M106 28 V58 Q106 66 116 66 H124 M124 38 L106 50 M82 82 H126 M104 68 V104", 8.5),
        # 社
        P("M136 30 L142 38 M130 50 H148 L130 74 M140 60 V104 M144 64 L150 74 M152 60 H174 M162 36 V96 M148 98 H176", 8.5),
        # Smooth curved globe horizon arc + separated clean network nodes
        P("M26 166 Q96 138 166 166", 9.5),
        P("M52 140 L96 124 L140 140", 8),
        D(52, 140, 6.5), D(96, 124, 7), D(140, 140, 6.5),
    ],
    # 48. 稿定设计: crisp geometric '稿定'
    "gaoding_design": [
        P("M46 42 L26 52 M24 72 H48 M36 50 V148 M36 74 L22 106 M38 82 L48 96", 9),
        P("M72 36 V48 M54 50 H92 M60 62 H86 V78 H60 Z M54 92 V146 M54 92 H92 V146 M66 108 H80 V126 H66 Z", 8.5),
        P("M138 38 V52 M110 68 V54 H166 V68 M116 84 H160 M138 84 V136 M138 110 H160 M120 100 C118 122 112 138 104 148 M118 122 C132 138 148 146 168 148", 9.5),
    ],

    # ==================== BATCH 3: Shopping, Logistics, Transit & Auto (24) ====================
    # 49. 小米有品: geometric '有品'
    "xiaomi_youpin": [
        # 有 (left)
        P("M24 58 H88 M54 38 C48 68 38 92 22 110", 10),
        P("M42 86 H82 V154 M42 86 V154 M42 110 H82 M42 132 H82", 9.5),
        # 品 (right)
        R(118, 46, 36, 36, 3, 9.5),
        R(104, 102, 28, 46, 3, 9.5),
        R(142, 102, 28, 46, 3, 9.5),
    ],
    # 50. 网易严选: circle enclosing stylized '严' emblem
    "netease_yanxuan": [
        C(96, 96, 66, 12),
        P("M56 54 H136 M40 94 H152 M80 34 V94 M112 34 V94", 11),
        P("M64 94 C64 128 54 144 42 154", 11),
    ],
    # 51. 多抓鱼: plump cat-fish mascot with bold unmistakable fish tail and clean spaced face
    "duozhuayu": [
        P("M24 106 C24 72 48 54 80 54 C108 54 128 70 132 94 L168 70 L158 106 L168 140 L130 118 C124 142 104 156 76 156 C44 156 24 136 24 106 Z", 12),
        P("M36 62 L44 30 L68 52 M92 52 L114 30 L122 62", 11),
        D(62, 98, 6.5), D(98, 98, 6.5),
        P("M72 114 Q80 122 88 114", 9),
        P("M32 98 H46 M32 114 H46 M112 98 H124 M112 114 H124", 8),
    ],
    # 52. 孔夫子旧书网: bold '孔网'
    "kongfz_book": [
        # 孔 (left)
        P("M26 52 H58 L42 82 V146 Q42 154 30 150 M22 110 L62 96", 10),
        P("M72 44 V134 Q72 150 86 150 H96 V136", 10),
        # 网 (right)
        P("M110 150 V48 H168 V146 Q168 152 158 148", 10),
        P("M122 68 L138 114 M138 68 L122 114 M144 68 L158 114 M158 68 L144 114", 8.5),
    ],
    # 53. 微店: bold clean geometric '店'
    "weidian_cn": [
        P("M96 24 V44 M38 46 H156 M42 46 V108 C42 134 34 152 24 166", 13),
        P("M102 64 V104 M102 82 H148", 12),
        R(66, 104, 86, 56, 8, 12),
    ],
    # 54. 屈臣氏: bold smooth ribbon 'W'
    "watsons_cn": [
        P("M28 54 L60 138 Q68 154 76 138 L96 86 L116 138 Q124 154 132 138 L164 54", 16),
    ],
    # 55. i茅台: clean readable side-by-side '茅台' above subtle apsara ribbon arc
    "imaotai_cn": [
        # 茅 (left)
        P("M24 52 H90 M42 36 V64 M72 36 V64", 9.5),
        P("M30 78 H84 L58 96 H88 C80 112 68 122 50 128 M58 96 V134 Q58 142 46 138 M54 100 L24 126", 9.5),
        # 台 (right)
        P("M134 42 L106 80 H164 M150 62 L168 86", 10),
        R(108, 98, 54, 40, 5, 10),
        # Graceful ribbon arc underneath
        P("M28 164 Q96 146 164 162", 9.5),
    ],
    # 56. 七鲜: bold '七鲜' above gentle wave
    "sevenfresh_cn": [
        # 七 (left)
        P("M24 92 L78 78 M46 44 V122 Q46 136 62 136 H80 V120", 11),
        # 鲜 (right)
        P("M98 44 L88 64 M98 54 H116 L108 68 M92 68 H120 V112 H92 Z M92 90 H120 M106 68 V112 M88 128 L122 118", 8.5),
        P("M132 42 L140 54 M162 42 L154 54 M130 62 H166 M132 84 H164 M126 108 H170 M148 62 V140", 8.5),
        P("M30 162 Q96 146 162 162", 10),
    ],
    # 57. 永辉生活: crisp circle enclosing bold 'YH'
    "yonghui_cn": [
        C(96, 96, 68, 12),
        P("M54 68 L74 98 L94 68 M74 98 V128", 11),
        P("M108 68 V128 M140 68 V128 M108 98 H140", 11),
    ],
    # 58. 京东快递: adorable JD Puppy Joy with wide floppy ears peeking cleanly over crisp parcel box
    "jd_express_cn": [
        P("M50 96 C46 50 66 22 96 22 C126 22 146 50 142 96", 9.6),
        P("M52 50 C28 46 18 62 24 78 C28 88 42 86 50 78", 9.2),
        P("M140 50 C164 46 174 62 168 78 C164 88 150 86 142 78", 9.2),
        E(75, 58, 6.2, 8.2, 8.6), E(117, 58, 6.2, 8.2, 8.6),
        D(96, 72, 5.2), P("M84 84 Q96 92 108 84", 8.2),
        R(44, 104, 104, 64, 14, 9.6),
        P("M82 104 V124 H110 V104", 8.6),
        P("M68 144 H124", 8.8),
    ],
    # 59. 丰巢: bold hexagon with striped circular beehive '丰' inside
    "hivebox_fc": [
        P(poly(96, 96, 70, 6, rot=0), 12),
        C(96, 96, 38, 10),
        P("M64 82 H128 M60 96 H132 M64 110 H128 M96 58 V96", 10),
    ],
    # 60. 车来了: map pin with 'BUS' inside
    "chelaile_cn": [
        P("M96 168 C96 168 40 120 40 78 A56 56 0 1 1 152 78 C152 120 96 168 96 168 Z", 12),
        # BUS
        P("M58 66 V92 H70 C74 92 76 89 76 85 C76 81 74 79 70 79 H58 M58 66 H68 C72 66 74 68 74 72 C74 76 72 79 68 79", 8.5),
        P("M88 66 V84 C88 90 92 92 96 92 C100 92 104 90 104 84 V66", 8.5),
        P("M132 70 C130 66 120 66 118 72 C116 78 134 80 132 87 C130 93 120 93 116 89", 8.5),
    ],
    # 61. 掌上公交: front bus silhouette with signal waves top-right
    "zhangshang_bus": [
        R(36, 50, 104, 96, 18, 12),
        P("M36 106 H140 M58 146 V164 M118 146 V164", 11),
        D(58, 126, 7), D(118, 126, 7),
        P("M140 38 A20 20 0 0 1 160 58 M146 22 A36 36 0 0 1 174 50", 9.5),
    ],
    # 62. 纷玩岛: cute plump bear head silhouette with oval nose cutout
    "fenwandao_cn": [
        P("M56 56 A22 22 0 1 0 36 86 C26 116 44 156 96 156 C148 156 166 116 156 86 A22 22 0 1 0 136 56 C122 48 70 48 56 56 Z", 13),
        E(96, 106, 20, 14, 11),
    ],
    # 63. 秀动: 4 chunky diagonal arrows pointing inward to center
    "showstart_cn": [
        P("M34 34 L78 78 M50 78 H78 V50", 14),
        P("M158 34 L114 78 M142 78 H114 V50", 14),
        P("M34 158 L78 114 M50 114 H78 V142", 14),
        P("M158 158 L114 114 M142 114 H114 V142", 14),
    ],
    # 64. 链家: clean open geometric house outline with dot at bottom-right
    "lianjia_cn": [
        P("M146 92 V74 L96 34 L46 74 V146 Q46 156 56 156 H146", 15),
        D(146, 124, 10),
    ],
    # 65. 自如: clean bold '自如'
    "ziroom_cn": [
        # 自 (left)
        P("M58 38 L50 56", 11),
        R(32, 56, 54, 96, 8, 11),
        P("M32 88 H86 M32 120 H86", 10),
        # 如 (right)
        P("M114 44 C112 82 106 106 100 120 L126 146 M124 72 C122 108 112 132 98 152 M96 76 H130", 10),
        R(138, 66, 30, 78, 6, 10),
    ],
    # 66. 汽车之家: cute round mascot peeking head with top crest, side ears and big eyes
    "autohome_cn": [
        P("M32 154 C32 96 58 62 96 62 C134 62 160 96 160 154 H32 Z", 12),
        P("M82 64 L96 36 L110 64", 12),
        P("M34 114 C20 114 20 138 34 138 M158 114 C172 114 172 138 158 138", 11),
        C(72, 112, 16, 10), C(120, 112, 16, 10),
        D(74, 112, 6), D(118, 112, 6),
    ],
    # 67. 易车: adorable round Yiche baby shark peeking warmly with big shiny eyes, pectoral fins & cheerful toothy shark grin
    "yiche_cn": [
        P("M30 162 C26 102 48 44 96 44 C144 44 166 102 162 162 H30 Z", 9.8),
        P("M32 126 L16 142 L30 150 M160 126 L176 142 L162 150", 9.2),
        P("M50 162 C48 118 64 82 96 82 C128 82 144 118 142 162", 9.0),
        E(76, 108, 7.5, 9.5, 8.8), E(116, 108, 7.5, 9.5, 8.8),
        P("M74 134 Q96 124 118 134 L96 156 Z", 8.8),
    ],
    # 68. 途虎养车: adorable bold Tuhu tiger mascot with plump striped cheeks, round ears, airy 王 mark & joyful smile
    "tuhu_car_cn": [
        P("M46 64 C32 42 54 24 72 42 Q96 36 120 42 C138 24 160 42 146 64 C162 82 164 114 152 138 C140 158 118 166 96 166 C74 166 52 158 40 138 C28 114 30 82 46 64 Z", 9.6),
        P("M80 54 H112 M84 68 H108 M96 48 V74", 8.2),
        P("M32 114 L48 116 M160 114 L144 116", 8.4),
        E(72, 100, 7, 9.5, 8.8), E(120, 100, 7, 9.5, 8.8),
        P("M87 118 H105 L96 127 Z", 8.2),
        P("M78 136 Q87 146 96 136 Q105 146 114 136", 8.8),
    ],
    # 69. 驾考宝典: sleek front-view car silhouette
    "jiakao_baodian": [
        P("M46 84 L62 46 H130 L146 84", 12),
        R(30, 84, 132, 54, 16, 12),
        P("M46 138 V158 M146 138 V158", 13),
        P("M44 102 L64 106 M148 102 L128 106", 10),
        R(74, 108, 44, 16, 6, 9),
        P("M24 76 L38 82 M168 76 L154 82", 10),
    ],
    # 70. 平安好车主: adorable friendly cartoon pony/horse mascot with prominent wavy mane forelock, perky ears & smiling muzzle
    "pingan_carowner": [
        P("M56 58 L42 22 C58 20 72 32 78 46", 9.4),
        P("M136 58 L150 22 C134 20 120 32 114 46", 9.4),
        P("M72 52 C84 28 112 28 122 52 C110 60 98 62 86 58", 9.2),
        P("M56 58 C42 74 38 98 44 122 C50 152 70 166 96 166 C122 166 142 152 148 122 C154 98 150 74 136 58", 9.6),
        P("M46 120 Q96 106 146 120", 8.8),
        E(74, 86, 7.5, 10, 8.8), E(118, 86, 7.5, 10, 8.8),
        D(82, 128, 3.8), D(110, 128, 3.8),
        P("M74 144 Q96 158 118 144", 9.0),
    ],
    # 71. 蔚来: iconic NIO arch above inverted-V road chevron
    "nio_auto_cn": [
        P("M28 102 A68 68 0 0 1 164 102 H130 A34 34 0 0 0 62 102 Z", 12),
        P("M42 154 L96 110 L150 154 L132 166 L96 136 L60 166 Z", 11),
    ],
    # 72. 理想汽车: iconic Li Auto slanted geometric 'Li' mark
    "lixiang_auto_cn": [
        P("M28 66 H58 L78 112 H152 L166 142 H60 Z", 12),
        P("M102 66 H140 L152 94 H114 Z", 12),
    ],

    # ==================== BATCH 4: Video, Music, Reading, Games, Fitness & Global (24) ====================
    # 73. 芒果TV: rounded mango-TV frame enclosing slanted bold 'M'
    "mango_tv_cn": [
        P("M42 42 C76 30 132 34 152 54 C168 72 166 124 146 144 C126 164 62 162 42 142 C24 124 24 54 42 42 Z", 12),
        P("M60 126 L68 68 L98 112 L130 68 L124 126", 12),
    ],
    # 74. 央视频: exact separated staggered rounded-square mosaic across [22,170]
    "yangshipin_cn": [
        R(86, 30, 20, 20, 7, 9.5),
        R(52, 66, 20, 20, 7, 9.5), R(120, 66, 20, 20, 7, 9.5),
        R(20, 102, 20, 20, 7, 9.5), R(86, 102, 20, 20, 7, 9.5), R(152, 102, 20, 20, 7, 9.5),
        R(52, 138, 20, 20, 7, 9.5), R(120, 138, 20, 20, 7, 9.5),
    ],
    # 75. 汽水音乐: bold chunky eighth note with sleek side-speed slash flares
    "qishui_music": [
        P("M112 122 V28 H152 L140 66 H112", 14),
        C(82, 126, 34, 14),
        P("M26 124 H48 M116 118 H146", 12),
    ],
    # 76. 咪咕音乐: headphones enclosing a round music-note vinyl emblem
    "migu_music_cn": [
        P("M34 114 V94 A62 62 0 0 1 158 94 V114", 12),
        R(24, 98, 22, 42, 10, 11), R(146, 98, 22, 42, 10, 11),
        P("M114 76 V118 A20 20 0 1 1 94 98", 11),
        C(96, 112, 34, 9),
    ],
    # 77. 全民K歌: sleek iconic singing parrot with sweeping feather crest, bright eye, joyful open beak & crisp separated mic
    "wesing_karaoke": [
        P("M146 78 C146 42 118 22 84 24 C72 24 60 28 50 34 L44 20 C32 36 24 64 26 98 C28 138 56 164 94 164 C108 164 118 160 126 154", 9.8),
        C(82, 74, 16, 9.2), D(86, 74, 5.5),
        P("M110 64 C130 66 146 74 160 82 C144 92 126 98 110 96", 9.4),
        P("M112 80 L142 82", 8.2),
        C(136, 128, 12, 9.2), P("M146 138 L166 158", 9.6),
    ],
    # 78. 唱吧: bold stylized '唱吧' with top note bar
    "changba_cn": [
        # 唱 (left)
        R(22, 74, 24, 48, 4, 9.5),
        P("M56 50 H96 V82 H56 Z M56 66 H96", 9),
        P("M52 96 H98 V142 H52 Z M52 119 H98", 9),
        # 吧 (right)
        R(108, 72, 22, 44, 4, 9.5),
        P("M138 66 H168 V100 H138 M153 66 V100 M138 66 V132 Q138 144 152 144 H170 V128", 9.5),
    ],
    # 79. 懒人听书: peaceful smiling face wearing thick headphones
    "lanren_tingshu": [
        P("M42 104 V88 A54 54 0 0 1 150 88 V104", 12),
        R(26, 94, 20, 44, 10, 11), R(146, 94, 20, 44, 10, 11),
        P("M48 112 C48 144 68 164 96 164 C124 164 144 144 144 112", 12),
        P("M68 106 Q76 116 84 106 M108 106 Q116 116 124 106", 10),
        C(96, 134, 8, 9),
    ],
    # 80. 蜻蜓FM: rounded radio wave screen over 3 horizontal speaker bars
    "qingting_fm_cn": [
        R(24, 28, 144, 72, 22, 12),
        P("M24 64 H70 L82 38 L96 90 L110 44 L122 64 H168", 11),
        P("M44 122 H148 M44 144 H148 M62 166 H130", 12),
    ],
    # 81. 猫耳FM: graceful smooth big-headed sitting cat silhouette with plush curved ears & sweeping curled tail
    "missevan_fm": [
        P("M44 76 C40 54 42 32 50 26 C58 22 72 36 82 48 Q96 44 110 48 C120 36 134 22 142 26 C150 32 152 54 148 76 C158 94 148 118 118 122 C122 142 120 162 108 168 H84 C72 162 70 142 74 122 C44 118 34 94 44 76 Z", 9.8),
        P("M74 156 C46 162 28 144 34 124 C38 114 48 116 48 124", 9.4),
    ],
    # 82. 晋江小说阅读: stylized 'jj' bookmark / open book ribbons
    "jjwxc_reader": [
        P("M42 74 H66 V142 C66 156 54 164 38 164", 12),
        D(62, 46, 10),
        P("M88 54 L116 38 V138 L88 154 Z", 11),
        P("M132 48 L158 34 V134 L132 148 Z", 11),
    ],
    # 83. 刺猬猫阅读: adorable fluffy hedgehog-cat with airy rounded mane halo, nestled cat ears, ^ ^ eyes & ω smile
    "ciweimao_novel": [
        P("M28 158 C20 126 24 94 38 74 C34 58 46 44 62 48 C68 30 82 26 96 36 C110 26 124 30 130 48 C146 44 158 58 154 74 C168 94 172 126 164 158 H28 Z", 9.6),
        P("M56 84 L62 60 L82 76 M136 84 L130 60 L110 76", 8.8),
        P("M58 114 Q70 98 82 114 M110 114 Q122 98 134 114", 9.2),
        P("M84 134 Q90 142 96 134 Q102 142 108 134", 8.6),
        P("M42 128 H56 M136 128 H150", 8.2),
    ],
    # 84. 森空岛: sleek floating Skland bunny-spirit with tall sweeping diagonal ears & cleanly joined cloud puff
    "skland_cn": [
        P("M72 80 L34 40 C26 30 40 18 52 32 L88 70", 9.6),
        P("M92 68 L84 26 C84 16 100 16 106 32 L114 72", 9.6),
        P("M72 80 C52 88 46 112 58 132 C72 152 108 156 142 144 C166 136 172 116 158 98 C144 82 126 74 114 72", 9.6),
        C(118, 108, 7.5, 8.2),
        P("M52 118 C34 118 22 132 26 148 C28 160 40 164 56 164 H92 C104 164 110 156 104 148", 9.2),
    ],
    # 85. 爱发电: plump charming smiling ghost mascot with sweeping lightning-swirl crest & stubby side arms
    "afdian_cn": [
        P("M24 38 C58 34 102 36 132 60 C158 80 162 118 142 144 C122 168 78 168 54 146 C34 128 34 100 50 82 C60 72 56 58 24 38 Z", 9.8),
        P("M42 128 C26 132 24 148 38 152 M150 124 C166 126 168 142 154 146", 9.2),
        E(78, 102, 6, 8.5, 8.8), E(114, 102, 6, 8.5, 8.8),
        P("M72 124 Q96 146 120 122", 9.2),
    ],
    # 86. 米画师: adorable tilted marshmallow bunny-spirit with soft ears, plump cheeks & cute waving paw
    "mihuashi_cn": [
        P("M64 74 L48 32 C44 20 62 16 72 32 L88 64 Q102 60 112 64 L122 28 C126 16 144 20 142 36 L132 76", 9.6),
        P("M64 74 C44 92 40 126 48 158 C50 164 56 166 64 166 H138 C148 166 154 162 154 152 C158 122 150 92 132 76", 9.6),
        P("M48 134 L26 112 C18 102 30 90 40 100 L52 114", 9.2),
        E(82, 108, 6.5, 9, 8.8), E(120, 104, 6.5, 9, 8.8),
        P("M94 126 Q102 133 110 126", 8.4),
    ],
    # 87. 掌上穿越火线: bold sweeping angular 'CF' wing emblem
    "cf_helper_cn": [
        P("M24 58 H168 L148 82 H96 L80 108 H138 L124 130 H80 L66 156 L28 96 L46 72", 13),
        P("M60 88 H94", 12),
    ],
    # 88. 掌上无畏契约: bold brush '瓦' inside Valorant diamond frame
    "val_helper_cn": [
        P("M44 46 H148", 13),
        P("M82 46 L52 152 L106 132", 13),
        P("M78 86 H128 L114 140 C112 154 122 160 144 156 L154 134", 13),
        D(92, 110, 7),
    ],
    # 89. Beli: clean serif 'beli' wordmark
    "beli_app": [
        # b
        P("M24 54 V134", 11), C(42, 114, 18, 11),
        # e
        P("M72 114 H104 C104 100 96 96 86 96 C74 96 68 104 68 114 C68 126 76 134 90 134 C96 134 102 132 106 128", 10),
        # l
        P("M124 54 V134 M116 134 H132", 11),
        # i
        P("M154 96 V134 M146 134 H162", 11), D(154, 70, 7),
    ],
    # 90. 开心消消乐: plump adorable yellow chick with curved 3-feather tuft, tiny side wings, bright eyes & smiling beak
    "anipop_cn": [
        P("M96 48 C134 48 160 76 160 114 C160 148 132 166 96 166 C60 166 32 148 32 114 C32 76 58 48 96 48 Z", 9.6),
        P("M96 48 C90 32 78 24 72 28 M96 48 C96 30 98 20 104 20 M96 48 C108 34 120 28 126 34", 9.2),
        P("M34 114 C20 116 18 134 34 138 M158 114 C172 116 174 134 158 138", 9.0),
        P("M56 96 C64 88 76 88 82 96", 8.8), E(69, 106, 8, 10, 8.6),
        P("M110 96 C116 88 128 88 136 96", 8.8), E(123, 106, 8, 10, 8.6),
        P("M84 126 Q96 116 108 126 Q96 142 84 126 Z", 8.8),
    ],
    # 91. 咕咚: smooth speech-drop ring with clean separated leaping C-runner and round head dot
    "codoon_fit": [
        P("M96 26 A68 68 0 1 1 56 150 L36 164 L48 136 A68 68 0 0 1 96 26 Z", 12),
        D(98, 62, 11),
        P("M68 78 C66 116 94 138 134 130", 13),
        P("M106 94 C120 88 130 78 138 66", 12),
    ],
    # 92. 薄荷健康: clean geometric '薄荷'
    "boohee_health": [
        # 薄 (left)
        P("M24 52 H88 M42 40 V64 M70 40 V64", 8.5),
        P("M24 76 L32 82 M22 98 L30 104 M24 146 L34 122", 8.5),
        P("M44 74 H86 M46 88 H84 V116 H46 Z M46 102 H84 M65 68 V116 M40 128 H90 M74 118 V146 Q74 152 64 150 M52 134 L58 142", 8),
        # 荷 (right)
        P("M104 52 H170 M122 40 V64 M152 40 V64", 8.5),
        P("M118 72 L102 108 M112 94 V152", 8.5),
        P("M124 82 H170 M160 82 V146 Q160 152 148 150", 8.5),
        R(128, 102, 22, 26, 3, 8),
    ],
    # 93. Linear: circle with 3 crisp diagonal stripes across lower-left
    "linear_app": [
        C(96, 96, 68, 12),
        P("M48 48 L144 144 M34 74 L118 158 M32 108 L84 160", 12),
    ],
    # 94. Superhuman: bold rounded envelope with deep V-flap
    "superhuman_mail": [
        R(26, 46, 140, 100, 18, 14),
        P("M34 54 L96 108 L158 54", 14),
    ],
    # 95. Kalshi: clean geometric 'Kalshi' wordmark
    "kalshi_app": [
        # K
        P("M20 68 V124 M44 68 L22 96 L46 124", 10),
        # a
        C(66, 110, 13, 9.5), P("M79 97 V124", 9.5),
        # l
        P("M94 68 V124", 10),
        # s
        P("M124 102 C122 97 110 97 108 103 C106 110 126 110 124 118 C122 124 110 124 106 119", 9.5),
        # h
        P("M138 68 V124 M138 106 C138 98 144 96 150 96 C156 96 160 100 160 108 V124", 9.5),
        # i
        P("M174 97 V124", 9.5), D(174, 78, 5.5),
    ],
    # 96. Resy: chunky outlined geometric block 'R'
    "resy_app": [
        P("M44 162 V30 H110 C140 30 156 46 156 72 C156 92 144 106 124 112 L156 162 H118 L92 118 H78 V162 Z", 12),
        P("M78 58 V88 H106 C118 88 124 82 124 73 C124 64 118 58 106 58 Z", 11),
    ],
}


if __name__ == "__main__":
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
