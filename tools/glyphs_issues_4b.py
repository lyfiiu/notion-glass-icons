"""Custom line-art glyphs for GitHub Issue #4 Batch B community requests (13 icons, 192x192, Notion stroke style).

Run:
  python tools/glyphs_issues_4b.py              # write all 13 custom/<name>.svg
  python tools/glyphs_issues_4b.py name1 name2  # write only named glyphs
"""
import sys
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # 14. 翼支付 (com.chinatelecom.bestpayclient): bold slanted calligraphic '翼' matching BestPay brand emblem
    "bestpay_cn": [
        K(-10,
          # 羽 (twin feathered wings on top)
          P("M34 32 H82 V72 C82 78 76 80 68 76 M44 48 L56 54 M38 66 L58 60", 9.6),
          P("M106 32 H154 V72 C154 78 148 80 140 76 M116 48 L128 54 M110 66 L130 60", 9.6),
          # 田 (middle grid)
          R(52, 86, 88, 36, 5, 9.6),
          P("M96 86 V122 M52 104 H140", 9.0),
          # 共 (wide base bar & splayed feet)
          P("M30 142 H162", 10.2),
          P("M72 150 L44 166 M120 150 L148 166", 10.0)),
    ],

    # 15. AnimTune 设置 (dev.codex.animtune.settings): spring/cubic-bezier animation curve with tangent handles & tuning node
    "animtune_settings": [
        # Smooth cubic-bezier S-curve spanning bottom-left to top-right
        P("M32 146 C96 146 96 46 160 46", 11.5),
        # Start & end anchor nodes
        C(32, 146, 11, 10.0),
        C(160, 46, 11, 10.0),
        # Upper-left & lower-right Bezier control tangent stems + handle dots
        P("M32 135 V66", 9.2),
        D(32, 50, 9.5),
        P("M160 57 V126", 9.2),
        D(160, 142, 9.5),
    ],

    # 16. Aura Player (btm.m.auraplayer): glowing concentric aura halo arcs cradling a clean rounded play triangle
    "aura_player": [
        # Outer open aura ring + inner concentric halo arc
        P("M138 42 A68 68 0 1 0 156 128", 11.0),
        P("M156 76 A68 68 0 0 1 158 104", 10.5),
        # Clean rounded play triangle centered inside
        P("M78 68 A6 6 0 0 1 87 63 L130 91 A6 6 0 0 1 130 101 L87 129 A6 6 0 0 1 78 124 Z", 10.8),
        # Top-right aura sparkle star
        P("M152 24 Q154 38 168 40 Q154 42 152 56 Q150 42 136 40 Q150 38 152 24 Z", 8.8),
    ],

    # 17. BeaconSET (com.minnw.multibeacon): iconic bold Minew 4-petal beacon plume radiating upward from base
    "beaconset": [
        P("M84 164 C66 164 60 138 50 118 C36 96 18 82 22 68 C26 56 44 58 60 76 "
          "C66 84 72 92 76 100 C70 70 66 36 80 28 C94 20 106 42 102 74 L100 96 "
          "C112 66 128 38 142 44 C156 50 146 80 130 104 L120 116 "
          "C138 100 158 88 170 98 C178 106 160 128 134 142 C116 152 102 164 84 164 Z", 10.6),
    ],

    # 18. FaceID企业版 (com.megvii.faceee): heraldic security shield enclosing 4 face-scan frame brackets & crisp checkmark
    "megvii_faceid": [
        # Bold heraldic shield matching real FaceID企业版 icon
        P("M96 24 L158 46 V92 C158 132 132 158 96 170 C60 158 34 132 34 92 V46 Z", 11.0),
        # 4 corner face-recognition brackets framing center
        P("M64 74 V64 A6 6 0 0 1 70 58 H80", 9.6),
        P("M112 58 H122 A6 6 0 0 1 128 64 V74", 9.6),
        P("M64 108 V118 A6 6 0 0 0 70 124 H80", 9.6),
        P("M112 124 H122 A6 6 0 0 0 128 118 V108", 9.6),
        # Crisp verification checkmark inside scan frame
        P("M78 92 L92 106 L116 78", 10.5),
    ],

    # 19. iOS26·免费 (com.panpandada.ios26.free): sleek rounded squircle icon-pack frame enclosing clean bold '26'
    "ios26_free": [
        R(26, 26, 140, 140, 36, 11.0),
        # Clean bold '2'
        P("M52 80 C52 66 64 58 76 58 C88 58 96 66 96 76 C96 88 86 96 52 128 H96", 10.5),
        # Clean bold '6'
        P("M140 62 C126 56 112 68 112 96 C112 118 120 130 132 130 C144 130 150 120 150 108 "
          "C150 94 142 86 130 86 C120 86 114 92 112 100", 10.5),
    ],

    # 20. KeyLinker (com.pulsenet.inputset): diagonal gamepad controller with bold D-pad, 4 action buttons & link hub dot
    "keylinker": [
        GR(-24, 96, 86,
           P("M52 50 H140 A32 32 0 0 1 172 82 A32 32 0 0 1 140 114 H118 "
             "C102 114 96 106 86 106 H52 A32 32 0 0 1 20 74 A32 32 0 0 1 52 50 Z", 10.6),
           P("M54 68 V96 M40 82 H68", 9.6),
           D(136, 70, 5.2), D(136, 96, 5.2), D(122, 83, 5.2), D(150, 83, 5.2)),
        C(96, 154, 13, 10.2),
    ],

    # 21. Liquid Glass (com.pau.liqglass): iconic bold 'TLG' monogram with glass tile accent on T & circular lens on G
    "liquid_glass_pack": [
        # Bold T + crisp glass tile accent above left arm (zero overlap)
        R(20, 48, 22, 22, 7, 8.6),
        P("M42 64 H76 M58 64 V136", 10.6),
        # Bold L
        P("M88 64 V136 H112", 10.6),
        # Circular Liquid Glass G lens bubble with generous inner G spacing
        C(140, 104, 32, 10.4),
        P("M150 90 C144 84 134 84 128 92 C124 100 124 112 130 118 C138 124 152 122 154 110 V104 H140", 9.0),
    ],

    # 22. MarsLinkProxy (com.marslink.proxy): ringed Mars planet with sweeping orbital link ring & satellite node
    "marslink_proxy": [
        # Planet sphere
        C(96, 96, 46, 11.0),
        # Subtle crater ring on planet surface
        C(82, 82, 10, 8.5),
        # Sweeping tilted orbital proxy ring wrapping across planet
        P("M54 114 C22 132 16 146 34 150 C60 156 128 118 164 78 C178 62 172 48 148 54", 10.5),
        # Orbiting link relay dot at upper-right
        D(156, 42, 9.5),
    ],

    # 23. One Widgets (onewidgets.kustom.pack): crisp One UI bento widget dashboard (wide top bar + 2 bottom widget tiles)
    "one_widgets": [
        # Top wide clock/weather widget pill
        R(28, 32, 136, 54, 20, 11.0),
        C(58, 59, 10, 9.0),
        P("M84 52 H138 M84 68 H120", 9.5),
        # Bottom-left square widget tile (with bold '1')
        R(28, 104, 60, 60, 18, 11.0),
        P("M52 124 L60 118 V148", 9.8),
        # Bottom-right square widget tile (clock dial)
        R(104, 104, 60, 60, 18, 11.0),
        P("M134 120 V136 L146 142", 9.8),
    ],

    # 24. Root My Galaxy (dev.busung.s25uroot): exact BuSung-dev 2-leaf sprout emblem rising from sturdy stem
    "root_my_galaxy": [
        # Sturdy rounded sprout stem
        P("M96 100 V158", 13.0),
        # Plump rounded left leaf (matching ic_launcher_foreground.xml silhouette)
        P("M94 102 C64 112 32 90 28 52 C60 44 92 64 94 102 Z", 11.0),
        # Plump rounded right leaf
        P("M98 102 C128 112 160 90 164 52 C132 44 100 64 98 102 Z", 11.0),
    ],

    # 25. Veilo (io.github.aureliomo.glassui): exact AurelioMo/veilo folded translucent glass ribbon 'V' + 4-pt sparkle
    "veilo_glass": [
        # Folded overlapping ribbon V matching AurelioMo/veilo/docs/branding/icon-512.png
        P("M34 52 H66 L104 128 C110 142 100 156 84 156 C76 156 68 152 64 144 L28 66 C24 58 28 52 34 52 Z", 10.6),
        P("M148 52 H116 L76 134 C72 144 78 156 90 156 C100 156 108 150 114 140 L154 66 C158 58 154 52 148 52 Z", 10.6),
        # Crisp signature 4-point star sparkle at upper-right
        P("M154 22 Q156 36 170 38 Q156 40 154 54 Q152 40 138 38 Q152 36 154 22 Z", 8.8),
    ],

    # 26. YuePanel (com.yuexin.panel): sleek control panel card with crescent moon ('月/Yue') & twin horizontal toggle sliders
    "yuepanel": [
        R(28, 30, 136, 132, 26, 11.0),
        # Crescent moon emblem in upper-left ('Yue / 月')
        P("M76 52 A18 18 0 1 0 92 78 A14 14 0 0 1 76 52 Z", 9.4),
        # Crisp status pill in upper-right
        P("M110 66 H140", 10.5),
        # Two clean horizontal toggle sliders below
        P("M52 106 H140", 9.6),
        D(120, 106, 9.5),
        P("M52 134 H140", 9.6),
        D(74, 134, 9.5),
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
