"""v1.2.5 custom glyphs: GitHub Issues #20 & #22/#21 (16 new icons covering 17 components, 192x192 Notion line style).

Run: python tools/glyphs_v125.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # --- Issue #20 (@jose-source711) ---

    # 1. 风页 (com.swiftbrowser.app): sweeping S-curved wind-leaf / page ribbon with diagonal central fold
    "swiftbrowser": [
        # Outer sweeping leaf-wave silhouette
        P(
            "M34 134 C38 82 68 58 104 68 C128 74 146 64 158 50 "
            "C156 106 124 146 82 140 C62 138 46 130 34 134 Z",
            10.5,
        ),
        # Signature S-curved central leaf fold / wind crease
        P("M38 130 C76 96 118 98 156 54", 9.5),
    ],

    # 2. 火龙免费漫剧 (com.tencent.kairos): quirky cute cartoon fire-dragon head facing left w/ snout & wavy mane
    "huolong_manju": [
        # Enlarged cute fire-dragon snout, jaw & slightly angled neck/head for crisp 72px readability
        P(
            "M74 160 L82 114 H44 C32 114 26 106 26 94 C26 82 34 74 48 74 H76 "
            "L82 52 C86 38 98 30 112 32 C126 34 134 46 130 62 L116 160",
            10,
        ),
        # Twin cute stubby crown ears/horns
        P("M92 34 L90 22 M116 34 L122 22", 9),
        # 4 puffy wavy dorsal mane scallops along back of neck
        P(
            "M130 56 C148 54 152 70 136 78 C152 84 150 100 132 106 "
            "C148 112 146 128 128 134 C142 140 138 156 118 156",
            9.5,
        ),
        # Clean vertical nostril dashes on snout + two cute vertical eyes with generous breathing room
        P("M42 88 V100 M58 88 V100", 8),
        P("M96 54 V68 M112 56 V70", 8.5),
    ],

    # 3. 汽水伴侣 (dev.fable.companion): fizzy circular arrow ring + sparkle + bold eighth note & clean soda wave
    "qishui_companion": [
        # Sweeping circular arrow ring (open top-right for arrowhead & sparkle)
        P("M132 46 A60 60 0 1 0 156 96", 10.5),
        P("M114 34 L136 46 L120 64", 9.5),
        # Crisp 4-point sparkle star top-right
        P("M154 42 Q155 56 168 58 Q155 60 154 74 Q153 60 140 58 Q153 56 154 42 Z", 7.2),
        # Clean prominent musical eighth note centered inside ring
        C(82, 118, 15, 9.5),
        P("M97 118 V64 L124 58 V76", 9.5),
        # Clean non-overlapping soda wave arc on left & 2 fizzy bubbles
        P("M46 102 Q62 92 78 98 M114 106 Q128 112 142 102", 7.8),
        D(62, 78, 5),
        D(120, 126, 4.8),
    ],

    # 4. 氢拟物 iOS版 (cn.yiyekuzhou.qingni.full): 3-ring notebook with centered vinyl record & bookmark tab
    "qingni_ios": [
        # Main rounded notebook body
        R(34, 44, 124, 112, 18, 10),
        # 3 top spiral binding rings
        P("M64 28 V54 M96 28 V54 M128 28 V54", 10.5),
        # Centered vinyl record (outer disc + roomier center label + spindle dot)
        C(96, 102, 35, 9.5),
        C(96, 102, 16, 8),
        D(96, 102, 4.2),
        # Cute small notched bookmark ribbon peeking at bottom-right
        P("M124 156 V170 L133 164 L142 170 V156", 8),
    ],

    # 5. CatTV (com.cattv.mobile): adorable smiling kitten hugging a rounded play triangle
    "cattv_mobile": [
        # Cute kitten head & pointed ears lifted higher for clean separation from play button
        P(
            "M56 116 C38 106 34 86 42 66 L44 34 L74 48 "
            "C88 44 104 44 118 48 L148 34 L150 66 C158 86 154 106 136 116",
            10,
        ),
        # Happy closed ^ ^ eyes & tiny nose
        P("M62 76 Q72 66 82 76 M110 76 Q120 66 130 76", 8.5),
        D(96, 88, 4.2),
        # Crisp clean side whiskers (2 per side, well clear of ears & play button)
        P("M24 84 L38 86 M26 98 L40 96 M168 84 L154 86 M166 98 L152 96", 7.8),
        # Bold rounded play triangle hugged cleanly below face
        P(
            "M72 110 C72 102 80 98 88 102 L126 122 C134 126 134 136 126 140 "
            "L88 160 C80 164 72 160 72 152 Z",
            9.5,
        ),
    ],

    # 6. iOS Icon Pack for vivo (com.zhangyu.iosiconpack.vivo): stylized split ring w/ sweeping slash
    "ios_pack_vivo": [
        # Upper-left sweeping ring arc (generous clean gap where slash pierces through)
        P("M116 46 A54 54 0 0 0 46 116", 12),
        # Lower-right sweeping ring arc
        P("M76 146 A54 54 0 0 0 146 76", 12),
        # Bold sweeping diagonal slash piercing through the split ring
        P("M30 162 L162 30", 11.5),
    ],

    # 7. SmartisanOS (com.smartisan.iconpack.two): iconic Smartisan hammer T inside circle
    "smartisan_pack": [
        C(96, 96, 66, 10.5),
        # Iconic Smartisan curved claw-hammer top bar (flat left -> gently curving tapered right tip)
        P("M56 64 H102 C116 64 128 67 138 74", 12),
        # Bold iconic vertical hammer shaft (single crisp heavy stroke, never blurs at 72px)
        P("M96 66 V138", 12.5),
    ],

    # 8. Stellar (roro.stellar.manager — requested in BOTH #20 & #22!): pure polar 2-arm spiral galaxy + stars
    "stellar_manager": [
        # Center black-hole core dot
        D(96, 96, 12),
        # Mathematically non-intersecting 2-arm Archimedean spiral (24px radial turn gap -> razor crisp at 72px)
        P(
            "M104.6 119.5 C102.2 120.3 95.7 124.4 90.6 124.6 C85.6 124.9 79.1 123.8 74.1 121.0 "
            "C69.1 118.2 63.6 113.3 60.5 107.6 C57.4 102.0 55.1 94.2 55.5 87.0 C55.9 79.9 58.3 71.3 62.7 64.8 "
            "C67.1 58.3 74.3 51.7 82.1 48.2 C89.9 44.7 100.2 42.7 109.4 43.8 C118.5 44.9 132.4 53.1 137.0 55.0",
            9.5,
        ),
        P(
            "M87.4 72.5 C89.8 71.7 96.3 67.6 101.4 67.4 C106.4 67.1 112.9 68.2 117.9 71.0 "
            "C122.9 73.8 128.4 78.7 131.5 84.4 C134.6 90.0 136.9 97.8 136.5 105.0 C136.1 112.1 133.7 120.7 129.3 127.2 "
            "C124.9 133.7 117.7 140.3 109.9 143.8 C102.1 147.3 91.8 149.3 82.6 148.2 C73.5 147.1 59.6 138.9 55.0 137.0",
            9.5,
        ),
        # Iconic 4-point sparkle star at upper-right + 2 small star dots at left
        P("M150 56 Q151 66 160 67 Q151 68 150 78 Q149 68 140 67 Q149 66 150 56 Z", 6.8),
        D(36, 102, 4.8),
        D(40, 126, 4.2),
    ],

    # 9. vivo远控PC (com.vivo.remotecontrol): rounded monitor screen w/ clean geometric V + ^ wave + stand bar
    "vivo_remote_pc": [
        # Rounded PC monitor screen
        R(28, 38, 136, 92, 22, 10.5),
        # Sleek detached bottom stand bar
        P("M60 152 H132", 12),
        # Signature clean non-overlapping geometric V + Λ wave inside screen
        P("M52 68 L72 102 L90 68", 11),
        P("M102 102 L120 68 L140 102", 11),
        D(96, 100, 4.5),
    ],

    # --- Issue #22 / #21 (@Kun2086) ---

    # 10. 灯塔加速器 (com.beaconlink.app): bold slanted Messenger-style lightning-ribbon bolt silhouette
    "beaconlink_vpn": [
        P(
            "M28 116 L76 64 C80 60 86 60 92 64 L112 82 L156 62 C164 58 168 66 162 72 "
            "L116 126 C112 130 106 130 100 126 L80 108 L36 126 C28 130 22 122 28 116 Z",
            10,
        ),
    ],

    # 11. 好课在线 (net.haozaixian): bold slightly tilted K + crisp floating triangle in top notch
    "haozaixian_edu": [
        # Bold slightly tilted K stem & arms
        P("M54 44 L44 150", 13.5),
        P("M138 48 L52 104 L142 150", 13.5),
        # Iconic crisp downward triangle nestled above K's top V-notch
        P("M76 30 H112 L94 56 Z", 8.5),
    ],

    # 12. 霓虹深渊2 (com.veewo.neonabyss2): neon X-eyed smiley skull w/ crisp dripping grin & bold '2'
    "neon_abyss2": [
        # Open neon ring (gap at upper-right for the '2')
        P("M112 38 A58 58 0 1 0 154 96", 10),
        # Bold '2' perched cleanly at top-right
        P("M126 36 C132 26 154 26 154 40 C154 50 128 58 126 68 H158", 9),
        # Iconic X X eyes
        P("M64 74 L82 92 M82 74 L64 92", 9),
        P("M106 74 L124 92 M124 74 L106 92", 9),
        # Wide neon grin lifted slightly so the 3 drips stay crisp & clear of bottom rim
        P("M60 104 C74 126 114 126 128 104", 9.5),
        P("M76 118 V136 M94 122 V144 M112 118 V134", 8),
    ],

    # 13. 未成年人模式 (com.zui.engine): clean minimalist white umbrella w/ curved J-handle
    "zui_minor_mode": [
        # Smooth semicircular umbrella canopy
        P("M32 104 A64 64 0 0 1 160 104 Z", 10.5),
        # Subtle inner canopy rib arcs
        P("M96 40 C78 60 72 82 74 104 M96 40 C114 60 120 82 118 104", 8.5),
        # Umbrella tip, shaft & curved J-handle
        P("M96 32 V40 M96 104 V144 C96 158 76 158 76 144", 10.5),
    ],

    # 14. 应用商店 (com.app.market — ZUI App Store): plump shopping bag + arched handle + 2x2 rounded grid
    "zui_app_market": [
        # Tall arched shopping-bag handle
        P("M68 64 V52 C68 32 124 32 124 52 V64", 10.5),
        # Plump rounded shopping bag body
        P(
            "M40 64 H152 C158 64 162 70 162 78 L156 144 C154 154 146 160 136 160 H56 "
            "C46 160 38 154 36 144 L30 78 C30 70 34 64 40 64 Z",
            10.5,
        ),
        # Roomier crisp 2x2 rounded square app grid centered on bag
        R(64, 82, 26, 26, 6, 8),
        R(102, 82, 26, 26, 6, 8),
        R(64, 120, 26, 26, 6, 8),
        R(102, 120, 26, 26, 6, 8),
    ],

    # 15. AfuseKt (com.attempt.afusekt): sleek rounded layered-ribbon play triangle
    "afusekt": [
        # Outer plump rounded play triangle
        P(
            "M46 54 C46 36 66 26 80 34 L150 76 C164 84 164 108 150 116 "
            "L80 158 C66 166 46 156 46 138 Z",
            10.5,
        ),
        # Signature overlapping diagonal translucent ribbon curve sweeping cleanly without crossing inner triangle
        P("M48 112 C62 84 82 62 120 60", 9),
        # Crisp centered inner play triangle
        P("M82 80 L114 96 L82 112 Z", 9),
    ],

    # 16. GRID™ Legends (com.feralinteractive.gridlegends_android): racing driver helmet + bold — GRID — emblem
    "grid_legends": [
        # Sleek open-visor racing helmet on upper half
        P(
            "M50 92 C44 60 64 28 98 28 C130 28 148 54 142 86 L130 94 H58 Z",
            9.5,
        ),
        # Signature wide angled motorsport visor slot
        P("M76 58 H140 L134 76 H80 Z", 8.5),
        # Iconic bold GRID emblem framed by racing speed bars below (larger y=114..150 for 72px crispness)
        P("M20 132 H32 M160 132 H172", 9),
        # G
        P("M64 118 C50 112 40 120 40 132 C40 146 56 152 66 144 V134 H54", 8),
        # R
        P("M78 150 V116 H94 C102 116 102 132 94 132 H78 M92 132 L102 150", 8),
        # I
        P("M114 116 V150", 8),
        # D
        P("M126 116 V150 H138 C152 150 152 116 138 116 Z", 8),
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
