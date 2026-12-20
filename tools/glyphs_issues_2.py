"""Custom line-art glyphs for GitHub Issue #2 community requests (18 icons, 192x192, Notion stroke style).

Run:
  python tools/glyphs_issues_2.py              # write all 18 custom/<name>.svg
  python tools/glyphs_issues_2.py name1 name2  # write only named glyphs
"""
import sys
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # 1. 奥维互动地图 (com.ovital.ovitalMap): globe wireframe + upper-right map pin + outer orbit ring
    "ovital_map": [
        C(82, 112, 42, 10.5),
        E(82, 112, 17, 42, 9.0),
        P("M40 112 H124 M48 90 H116", 8.8),
        P("M136 96 C136 96 112 72 112 54 A24 24 0 1 1 160 54 C160 72 136 96 136 96 Z", 10.5),
        C(136, 54, 7.5, 8.8),
        P("M156 122 A68 68 0 1 1 102 28", 11.0),
    ],

    # 2. 布丁扫描 (com.wibo.bigbang.ocr): plump caramel-drip pudding cup + scan laser bar + emerging doc sheet
    "buding_ocr": [
        P("M48 76 H144 L158 142 C160 156 148 166 130 166 H62 C44 166 32 156 34 142 Z", 10.4),
        P("M42 108 C56 124 72 124 84 110 C96 96 108 118 122 122 C136 126 146 116 152 106", 9.4),
        P("M26 64 H166", 10.0),
        P("M64 64 V28 A6 6 0 0 1 70 22 H112 L128 38 V64", 9.6),
        P("M80 44 H110", 8.6),
    ],

    # 3. 德施曼智能 (com.dsm.secondlock): regal crowned lion profile facing left with sweeping parallel mane bands
    "dessmann_lock": [
        P("M76 44 L70 28 L86 36 L96 22 L106 36 L122 28 L116 44 Z", 8.6),
        P("M106 58 C84 58 64 66 52 80 L38 92 L52 104 L44 114 C56 124 72 124 84 118", 9.8),
        P("M62 84 L80 88", 9.0),
        P("M106 58 C134 58 156 80 156 112 C156 140 140 158 118 164", 10.2),
        P("M110 74 L54 164 M130 92 L86 164 M148 116 L118 164", 9.8),
    ],

    # 4. 电建通 (cn.powerchina.pact): chat bubble enclosing PowerChina's bold interlocking S-split ribbon diamonds
    "powerchina_pact": [
        P("M96 26 C138 26 166 54 166 92 C166 106 162 118 154 128 L164 162 L130 150 "
          "C120 156 108 158 96 158 C54 158 26 130 26 92 C26 54 54 26 96 26 Z", 11.0),
        P("M92 48 L50 88 Q46 92 50 96 L76 122 C80 106 94 98 100 84 C104 72 100 58 92 48 Z", 9.4),
        P("M100 136 L142 96 Q146 92 142 88 L116 62 C112 78 98 86 92 100 C88 112 92 126 100 136 Z", 9.4),
    ],

    # 5. 丁香妈妈 (com.dxy.gaia): graceful single continuous twin-looped cursive ribbon mark
    "dxy_mama": [
        P("M26 110 C46 128 74 124 90 98 C104 74 102 40 82 32 C62 24 48 48 56 76 "
          "C64 104 92 126 116 154 C120 158 124 156 126 146 C132 114 148 92 152 72 "
          "C156 52 142 40 130 50 C118 60 120 88 136 106 C148 118 160 120 168 116", 13.5),
    ],

    # 6. 慧生活Life (com.smart.cloud.live): bold spacious calligraphic '慧' matching pack Chinese emblem weight
    "huishenghuo_life": [
        P("M36 42 H82 M34 66 H84 M59 26 V78", 10.5),
        P("M110 42 H156 M108 66 H158 M133 26 V78", 10.5),
        P("M44 92 H148 V124 M48 108 H148 M42 124 H148", 10.2),
        P("M36 144 L28 164", 10.5),
        P("M64 142 C66 158 78 164 108 164 H126 C134 164 136 158 134 148", 10.5),
        D(96, 144, 5.5),
        P("M152 142 L164 158", 10.5),
    ],

    # 7. 数字尾巴 (com.funinput.digit): bold circle enclosing right whale-tail leaf, left flipper & clean upper-left signal arcs
    "dgtle_digit": [
        C(96, 96, 68, 12.0),
        P("M88 162 C88 124 106 86 136 66 C140 104 120 136 88 140", 11.0),
        P("M88 140 C70 136 58 126 52 112", 11.0),
        P("M46 86 A44 44 0 0 1 96 52", 9.6),
        P("M60 98 A26 26 0 0 1 90 74", 9.6),
    ],

    # 8. 完美世界电竞 (com.pwrd.steam.esports): sharp wide-top inverted V-shield with unified swept wings & nested armor V-chevron
    "pwrd_esports": [
        P("M22 50 Q96 34 170 50 L96 164 Z", 11.2),
        P("M46 68 H146 L126 94 L96 82 L66 94 Z", 9.5),
        P("M64 114 L96 144 L128 114", 9.5),
    ],

    # 9. 完美校园 (com.newcapec.mobile.ncp): clean stylized '完美' above curved open campus book silhouette
    "wanxiao_campus": [
        # 完 (top-left)
        P("M58 26 V36 M32 46 V38 H84 V46", 9.2),
        P("M40 56 H76 M32 70 H84 M50 70 C48 82 40 90 30 96 M64 70 V88 Q64 94 74 94 H84", 9.0),
        # 美 (top-right)
        P("M118 26 L124 34 M148 26 L142 34 M108 40 H158 M112 54 H154 M104 68 H162 M133 40 V68", 9.0),
        P("M133 68 C130 82 118 90 104 96 M135 72 C144 84 154 90 164 96", 9.0),
        # Curved open campus book below
        P("M28 114 Q62 104 96 116 Q130 104 164 114 V162 Q130 152 96 164 Q62 152 28 162 Z", 10.5),
        P("M96 116 V164", 9.5),
    ],

    # 10. 一码贵州 (com.onebuygz): jaunty tilted shopping cart formed by a bold QR-spiral basket + twin wheels
    "onebuy_gz": [
        GR(-14, 96, 92,
           P("M22 44 H44 L54 126 H144 L154 48 H74 V104 H122 V74 H96", 11.0)),
        C(78, 152, 11, 10.5),
        C(128, 144, 11, 10.5),
    ],

    # 11. 一淘 (com.taobao.etao): adorable wide peeking bunny-doll rebate mascot with tilted soft ears, shiny eyes & paws
    "etao_cn": [
        P("M34 146 C26 112 36 74 62 60 C46 42 58 26 78 44 Q96 38 114 44 C134 26 146 42 130 60 "
          "C156 74 166 112 158 146", 9.6),
        E(72, 96, 9.5, 11.5, 8.8),
        E(120, 96, 9.5, 11.5, 8.8),
        D(96, 112, 4.8),
        P("M80 124 Q96 138 112 124", 8.8),
        P("M24 148 H168", 9.8),
        P("M42 148 C42 132 66 132 66 148 M126 148 C126 132 150 132 150 148", 9.2),
    ],

    # 12. 一应黔行 (com.gz.subway): Guiyang Metro geometric stylized '黔' (window grid + track ticks + stacked twin diamonds)
    "qianxing_subway": [
        R(36, 36, 48, 62, 6, 10.2),
        P("M60 36 V98 M36 67 H84", 9.5),
        P("M34 120 H86", 10.5),
        P("M40 140 V156 M60 140 V156 M80 140 V156", 10.5),
        P("M132 34 L162 66 L132 96 L102 66 Z", 10.5),
        P("M132 96 L162 128 L132 158 L102 128 Z", 10.5),
    ],

    # 13. 优e家 (com.ikecin.uehome): smart home house with chimney, Wi-Fi arcs & bold italic lowercase 'e'
    "uehome_cn": [
        P("M24 92 L96 36 L124 58 V42 H142 V72 L164 90", 11.0),
        P("M44 78 V152 A14 14 0 0 0 58 166 H134 A14 14 0 0 0 148 152 V78", 11.0),
        P("M142 36 A22 22 0 0 1 164 58 M146 20 A38 38 0 0 1 178 52", 9.5),
        K(-12, P("M74 118 H120 C120 98 110 92 96 92 C80 92 72 104 72 118 "
                 "C72 134 82 144 100 144 C110 144 116 140 122 134", 10.5)),
    ],

    # 14. CAD快速看图 (com.glodon.drawingexplorer): bold 'CAD' with center 'A' inside magnifying glass & sweeping handle
    "glodon_cad": [
        P("M54 74 C48 66 42 64 36 64 C24 64 20 78 20 96 C20 114 24 128 36 128 C42 128 48 126 54 118", 10.5),
        C(98, 92, 34, 10.0),
        P("M74 118 L48 150", 12.0),
        P("M82 110 L98 72 L114 110 M87 99 H109", 9.2),
        P("M144 64 V128 H156 C168 128 174 114 174 96 C174 78 168 64 156 64 Z", 10.5),
    ],

    # 15. Max+ (com.dotamax.app): iconic sharp flared winged geometric 'M'
    "dotamax_plus": [
        P("M34 38 H66 L96 100 L126 38 H158 L142 52 L162 152 L134 136 L124 88 "
          "L96 158 L68 88 L58 136 L30 152 L50 52 Z", 10.5),
    ],

    # 16. SoundBar (com.yamaha.ac.SBRemote): wide horizontal Yamaha soundbar + acoustic arcs above + remote controls below
    "yamaha_soundbar": [
        R(20, 74, 152, 42, 12, 11.0),
        P("M78 100 H114", 9.5),
        D(44, 95, 6), D(148, 95, 6),
        P("M68 54 A40 40 0 0 1 124 54 M50 36 A64 64 0 0 1 142 36", 10.0),
        P("M44 146 H64", 10.0),
        C(96, 146, 10, 9.5),
        P("M128 146 H148 M138 136 V156", 10.0),
    ],

    # 17. WorkBuddy (com.tencent.workbuddy.app): sleek tilted rounded cat-eared AI buddy head with twin bold pill eyes
    "tencent_workbuddy": [
        GR(-24, 96, 104,
           P("M44 82 C36 52 44 30 56 32 C68 34 76 52 84 62 Q96 58 108 62 "
             "C116 52 124 34 136 32 C148 30 156 52 148 82 "
             "C164 100 164 136 146 154 C126 170 66 170 46 154 C28 136 28 100 44 82 Z", 10.2),
           P("M76 102 V124 M116 102 V124", 15.0)),
    ],

    # 18. ZAKER (com.myzaker.ZAKER_Phone): iconic bold outlined geometric ribbon 'Z'
    "zaker_news": [
        P("M36 40 H156 V66 L80 126 H156 V152 H36 V126 L112 66 H36 Z", 11.5),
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
