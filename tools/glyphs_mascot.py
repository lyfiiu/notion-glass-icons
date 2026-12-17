"""Character / mascot glyphs (192x192, uniform bold stroke-12 Notion line style) -> custom/<name>.svg.

Each glyph keeps the iconic key elements of the app's original icon simplified into
bold uniform stroke-12 Lawnicons-style line art (no fine-line tracing).
Imported by gen_custom.py (these entries win over its own).
"""
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, CAT_HEAD  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # ---------------- anime girls (bold minimal chibi silhouettes, uniform sw=12) ----------------
    # blue bob with sweeping bangs, dot eyes, smile
    "anich": [
        P("M34 158 C24 106 36 28 96 28 C156 28 168 106 158 158", 12),
        P("M40 86 Q74 78 96 56 Q118 78 152 86", 12),
        P("M52 130 C64 156 80 166 96 166 C112 166 128 156 140 130", 12),
        D(74, 114, 9), D(118, 114, 9),
        P("M84 140 Q96 150 108 140", 12),
    ],
    # red-haired winking girl with diagonal side bangs & hair clip
    "laqoo": [
        P("M34 154 C26 104 38 30 96 28 C154 26 168 102 158 154", 12),
        P("M40 94 Q98 78 148 56", 12),
        P("M52 60 L78 46", 12),
        P("M52 130 C64 156 80 166 96 166 C112 166 128 156 140 130", 12),
        P("M60 114 Q74 102 86 114", 12),
        D(120, 114, 9),
        P("M82 138 Q98 150 112 136", 12),
    ],
    # pink manga girl with two big hair buns & relaxed horizontal eyes
    "picacg_girl": [
        C(44, 48, 20, 12), C(148, 48, 20, 12),
        P("M42 152 C32 98 50 56 96 56 C142 56 160 98 150 152", 12),
        P("M54 132 C66 154 80 164 96 164 C112 164 126 154 138 132", 12),
        P("M62 110 H86 M106 110 H130", 12),
        P("M86 138 H106", 12),
    ],
    # chibi catgirl with peeking cat ear & Santa hat with pompom
    "ppcat": [
        P("M44 82 L30 34 L66 56", 12),
        P("M44 82 H148", 12),
        P("M54 78 C62 34 104 20 144 40", 12),
        C(156, 52, 12, 12),
        P("M48 82 C44 138 66 166 96 166 C126 166 148 138 144 82", 12),
        D(74, 118, 9), D(118, 118, 9),
        P("M84 142 Q96 152 108 142", 12),
    ],
    # straight hime-cut blunt bangs & long straight hair
    "shidai_lib": [
        P("M36 166 V78 C36 40 62 24 96 24 C130 24 156 40 156 78 V166", 12),
        P("M36 78 H156", 12),
        P("M60 78 V116 C60 146 76 160 96 160 C116 160 132 146 132 116 V78", 12),
        D(80, 114, 8), D(112, 114, 8),
        P("M88 138 H104", 12),
    ],
    # monochrome cat-ear girl, straight bangs & peaceful closed eyes
    "xiyu": [
        P("M36 166 V64 L44 26 L74 48 H118 L148 26 L156 64 V166", 12),
        P("M36 80 H156", 12),
        P("M60 80 V110 C60 142 76 156 96 156 C116 156 132 142 132 110 V80", 12),
        P("M70 112 Q79 122 88 112 M104 112 Q113 122 122 112", 12),
        P("M89 138 H103", 12),
    ],
    # ---------------- mascots (bold uniform sw=12) ----------------
    # egg mascot: clean bold egg + big sunny yolk + dot eyes + happy smile
    "dandan_lib": [
        P("M96 24 C132 24 158 66 158 108 C158 148 132 168 96 168 C60 168 34 148 34 108 C34 66 60 24 96 24 Z", 12),
        C(96, 118, 34, 12),
        D(78, 66, 8), D(114, 66, 8),
        P("M82 122 Q96 136 110 122", 12),
    ],
    # duck pilot: bold aviator cap silhouette + big round goggles + dot eyes + chunky duck bill
    "huifeiya": [
        P("M42 142 C30 108 34 54 66 34 C84 24 108 24 126 34 C158 54 162 108 150 142", 12),
        C(68, 60, 20, 12), C(124, 60, 20, 12), P("M88 60 H104", 12),
        D(72, 106, 8), D(120, 106, 8),
        P("M56 134 Q96 122 136 134 C132 156 116 168 96 170 C76 168 60 156 56 134 Z", 12),
    ],
    # winking open "C" smiley + bold tilted cap
    "haha_travel_esim": [
        P("M130 66 A56 56 0 1 0 144 96", 12),
        P("M64 94 L80 104 L64 114", 12), D(112, 104, 9),
        P("M66 126 Q92 148 118 126", 12),
        '<g transform="rotate(22 136 48)">' + P("M110 56 A26 26 0 0 1 162 56 Z M156 56 H174", 12) + "</g>",
    ],
    # fluffy furball: smooth 8-lobe puffy cloud silhouette + dot eyes + small smile
    "starryblu": [
        P("M56 162 C36 162 28 144 38 128 C26 114 28 90 44 82 C36 62 50 40 72 44 "
          "C82 26 110 26 120 44 C142 40 156 62 148 82 C164 90 166 114 154 128 "
          "C164 144 156 162 136 162 C122 170 108 168 96 164 C84 168 70 170 56 162 Z", 12),
        D(78, 98, 8), D(114, 98, 8),
        P("M86 118 Q96 126 106 118", 12),
    ],
    # round robot head with antenna, round eye & "<" wink
    "hookvip": [
        C(104, 114, 54, 12),
        P("M70 70 L48 38", 12), C(40, 28, 10, 12),
        C(84, 116, 12, 12),
        P("M138 102 L118 116 L138 130", 12),
    ],
    # Kuroda (可罗达 / クロダ42): clean pear silhouette + asymmetrical perky Kuroda ears + dot eyes + cheeky grin
    "gogh": [
        P("M74 64 Q96 58 118 64 "
          "C128 40 144 24 154 30 C162 36 148 60 134 78 "
          "C152 96 158 124 150 148 C144 164 124 170 96 170 "
          "C68 170 48 164 42 148 C34 124 40 96 58 78 "
          "C42 56 22 30 32 22 C44 14 62 38 74 64 Z", 12),
        D(74, 108, 10), D(120, 108, 10),
        P("M80 132 H112 C110 150 82 150 80 132 Z", 12),
    ],
    # hummingbird in flight: bold long beak, smooth body/tail, sweeping wing
    "httpcanary": [
        P("M22 82 L64 86", 12),
        P("M64 86 C74 70 96 72 104 90 C114 112 120 132 122 166 L98 132 C82 122 68 108 64 86 Z", 12),
        D(80, 86, 6),
        P("M94 82 C108 54 134 34 170 26 C158 58 140 84 112 100", 12),
    ],
    # shield + clean bold swimming duck profile facing left
    "duckusb": [
        P("M96 22 L162 46 V94 C162 134 134 162 96 172 C58 162 30 134 30 94 V46 Z", 12),
        C(80, 74, 15, 12),
        P("M65 74 L48 80 L65 86", 12),
        P("M88 86 C108 82 132 90 134 112 C122 128 74 130 66 108 C64 98 68 90 74 86", 12),
    ],
    # Arc'teryx archaeopteryx fossil: bold sweeping skeleton bird (left beak, S-neck, raised right wing, arched tail)
    "arcteryx": [
        P("M52 38 L24 44 L48 58 C66 64 74 86 92 104 C114 122 140 132 164 134", 12),
        P("M86 94 C108 66 134 42 166 34 M124 58 L158 68 M142 46 L166 52", 12),
        P("M88 106 L54 136 L44 162 M110 116 L104 164", 12),
    ],
    # Rick Astley quiff silhouette + bold tilted "sent" pill tag
    "bili_antifraud": [
        P("M84 84 C68 62 74 26 112 24 C146 22 164 46 158 76 C154 102 138 118 118 118 C100 118 88 106 84 84 Z", 12),
        P("M88 64 Q120 48 156 62", 12),
        P("M104 118 L96 164 M144 112 L158 164", 12),
        '<g transform="rotate(-12 58 140)">' + R(16, 120, 84, 40, 14, 12) + P("M36 140 H80", 12) + "</g>",
    ],
    # Tmall cat: wide bold cat head + two bold oval eyes + dot nose
    "tmall": [
        P("M22 82 L34 42 L68 64 H124 L158 42 L170 82 V136 A22 22 0 0 1 148 158 H44 A22 22 0 0 1 22 136 Z", 12),
        E(64, 112, 16, 20, 12), E(128, 112, 16, 20, 12),
        D(96, 134, 7),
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
