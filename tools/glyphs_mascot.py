"""Character / mascot glyphs (192x192, Lawnicons stroke style) -> custom/<name>.svg.

Each glyph keeps the key elements of the app's original icon (mascot, pose, hair, features)
redrawn as simple line art. Imported by gen_custom.py (these entries win over its own).
"""
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, CAT_HEAD  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # ---------------- anime girls ----------------
    # chibi girl, blue bob with spiky bangs, big round eyes, ":3" mouth
    "anich": [
        P("M36 160 C22 120 24 80 38 56 C52 34 72 22 96 22 C120 22 140 34 154 56 C168 80 170 120 156 160"),
        P("M38 88 C56 84 64 70 68 52 C72 70 82 82 98 86 C102 76 106 64 108 50 C114 70 130 84 154 88"),
        P("M56 128 C64 152 80 164 96 164 C112 164 128 152 136 128"),
        E(70, 116, 12, 15, 10), E(122, 116, 12, 15, 10),
        P("M84 144 Q90 151 96 144 Q102 151 108 144", 10),
    ],
    # red-haired girl winking, side-swept bangs, hair clips, tongue out
    "laqoo": [
        P("M34 150 C26 108 34 62 66 40 C98 20 140 30 156 62 C166 86 166 120 158 150"),
        P("M156 80 C132 74 108 60 96 36 C90 62 70 80 38 92"),
        P("M48 70 L72 54 M56 84 L80 68", 10),
        P("M58 112 Q72 100 86 112", 10),
        C(120, 110, 13, 10), D(124, 106, 4),
        P("M54 130 C64 150 80 160 98 160 C118 160 134 148 142 128"),
        P("M84 138 Q96 146 110 136", 10), P("M94 143 Q96 156 106 150 L106 141", 10),
    ],
    # pink manga girl with two hair buns, half-closed tired eyes
    "picacg_girl": [
        C(46, 50, 18), C(146, 50, 18),
        P("M40 150 C30 100 50 54 96 54 C142 54 162 100 152 150"),
        P("M44 96 C60 94 72 84 78 70 C86 84 104 92 122 90 C130 88 138 82 142 74"),
        P("M60 124 C66 146 80 158 96 158 C112 158 126 146 132 124"),
        P("M58 110 H86 M106 110 H134", 10),
        P("M64 110 A8 9 0 0 0 80 110 M112 110 A8 9 0 0 0 128 110", 10),
        P("M90 140 H102", 10),
    ],
    # chibi catgirl: cat ears, santa hat (brim + floppy tip with pompom), long hair, "o" mouth
    "ppcat": [
        P("M44 86 L30 34 L64 56"),
        R(46, 60, 102, 20, 10, 10),
        P("M58 60 C60 36 84 22 110 24 C130 26 142 34 148 42"), C(158, 46, 10, 10),
        P("M44 86 C30 118 28 148 34 170 M148 86 C162 118 164 148 158 170"),
        P("M60 126 C68 148 82 158 96 158 C110 158 124 148 132 126"),
        E(74, 112, 10, 13, 10), E(118, 112, 10, 13, 10),
        C(96, 142, 5, 8),
    ],
    # hime cut: blunt straight bangs, straight long hair framing the face, sleepy eyes, peace sign
    "shidai_lib": [
        P("M46 104 V80 C46 46 68 26 96 26 C124 26 146 46 146 80 V172"),
        P("M46 76 H146"),
        P("M64 76 V118 C64 144 78 158 96 158 C114 158 128 144 128 118 V76"),
        P("M70 102 Q80 94 90 102 M102 102 Q112 94 122 102", 10), D(80, 111, 7), D(112, 111, 7),
        P("M88 134 Q96 140 104 134", 10),
        C(34, 158, 11, 10), P("M28 148 L18 120 M40 148 L44 122", 10),
    ],
    # monochrome girl: cat ears, blunt bangs, long straight black hair, half-closed eyes, hands at the chin
    "xiyu": [
        P("M38 172 V64 L44 28 L70 48 C86 42 106 42 122 48 L148 28 L154 64 V172"),
        P("M38 78 H154"),
        P("M60 78 V100 C60 128 76 146 96 146 C116 146 132 128 132 100 V78"),
        P("M66 102 Q77 96 88 102 M104 102 Q115 96 126 102", 10), D(77, 110, 6), D(115, 110, 6),
        P("M90 130 H102", 10),
        P("M74 172 A11 11 0 0 1 96 172 A11 11 0 0 1 118 172", 10),
    ],
    # ---------------- mascots ----------------
    # egg: round white egg, big yolk with small open mouth, eyes above the yolk, stick arms + feet
    "dandan_lib": [
        P("M96 22 C130 22 156 64 156 104 C156 142 130 164 96 164 C62 164 36 142 36 104 C36 64 62 22 96 22 Z"),
        P("M52 108 C50 84 72 74 96 76 C122 76 144 84 142 110 C140 132 120 144 96 144 C72 144 54 132 52 108 Z", 10),
        P("M72 56 Q79 50 86 56 M106 56 Q113 50 120 56", 10),
        P("M68 100 Q72 92 82 90", 10),
        P("M84 120 Q96 134 108 120", 10),
        P("M34 106 L18 118 M158 106 L174 118", 10),
        P("M80 162 V174 M112 162 V174", 10),
    ],
    # white duck pilot: aviator cap with goggles, big eyes with pupils, wide open beak
    "huifeiya": [
        P("M42 150 C28 116 30 60 60 38 C82 22 110 22 132 38 C162 60 164 116 150 150"),
        P("M36 84 C62 74 130 74 156 84", 10),
        C(68, 56, 17, 10), C(124, 56, 17, 10), P("M85 56 H107", 10),
        E(76, 104, 10, 12, 10), E(116, 104, 10, 12, 10), D(80, 107, 5), D(112, 107, 5),
        P("M54 138 C68 128 124 128 138 138 C136 154 118 168 96 172 C74 168 56 154 54 138 Z"),
        P("M66 148 Q96 158 126 148", 10),
    ],
    # winking smiley face (open "C" outline) with cap, small suitcase, little legs
    "haha_travel_esim": [
        P("M123 61 A44 44 0 1 0 135 84"),
        P("M66 80 L78 88 L66 96", 10), C(108, 86, 6, 10),
        P("M66 104 Q90 126 114 104"),
        '<g transform="rotate(20 140 44)">' + P("M122 48 A18 18 0 0 1 158 48 Z M158 48 H172", 10) + "</g>",
        P("M80 136 L76 164 H64 M106 136 L110 164 H122", 10),
        P("M54 116 L42 128", 10), R(22, 138, 36, 28, 6, 10), P("M32 138 V130 H48 V138", 10),
    ],
    # fluffy yellow furball: tall fuzzy blob with two tufts, tiny eyes and blush
    "starryblu": [
        P("M46 168 L40 152 L46 136 L36 120 L44 104 L36 88 L46 74 L40 54 L56 50 L60 32 L76 44 "
          "L90 36 L102 46 L116 34 L132 44 L136 28 L150 42 L148 58 L158 72 L150 88 L158 104 "
          "L150 120 L158 136 L150 152 L156 168"),
        D(80, 92, 7), D(112, 92, 7),
        P("M64 108 H72 M120 108 H128", 10),
        P("M90 108 Q96 114 102 108", 10),
    ],
    # round robot head with antenna, one round eye and one "<" eye
    "hookvip": [
        C(104, 112, 56),
        P("M70 66 L48 36"), C(42, 28, 9, 10),
        C(86, 116, 13, 10),
        P("M140 98 L120 112 L140 126 M120 112 H146", 10),
    ],
    # big "9" with a black rabbit-like creature (long ears, round eyes, open mouth)
    "gogh": [
        C(56, 76, 28), P("M84 76 V118 C84 146 66 160 38 158"),
        P("M110 70 L104 28 L124 58 L140 24 L144 64 C164 76 170 100 168 124 V168 H112 C104 138 102 102 110 70 Z"),
        C(126, 96, 7, 8), C(150, 96, 7, 8),
        P("M124 120 Q138 140 154 120 Z", 10),
    ],
    # hummingbird in flight: long beak pointing left, raised feathered wing, forked tail
    "httpcanary": [
        P("M20 82 L62 86"),
        P("M62 86 C70 74 88 74 96 86 C108 104 118 116 122 132 L124 168 L110 144 L100 166 L102 128 "
          "C86 120 70 108 62 86 Z"),
        D(76, 84, 5),
        P("M94 84 C104 58 128 38 170 28 L158 44 L168 48 L152 62 L160 68 C144 86 126 96 106 100"),
    ],
    # shield containing a mallard duck above a diagonal band
    "duckusb": [
        P("M96 22 L160 44 V92 C160 132 132 160 96 172 C60 160 32 132 32 92 V44 Z"),
        P("M32 90 L142 138 M36 122 L112 158"),
        C(72, 54, 13, 10), P("M59 52 L44 58 L59 64", 10),
        P("M82 66 C106 58 134 70 136 92 L86 96 C78 86 78 74 82 66 Z", 10),
    ],
    # Arc'teryx archaeopteryx fossil: long tail, thrown-back head, ribbed body, wing, legs
    "arcteryx": [
        C(100, 44, 11, 10), P("M92 36 L78 22", 10),
        P("M104 55 C112 70 92 80 96 96"),
        P("M96 96 C70 92 44 78 20 62"),
        P("M36 72 L34 58 M54 84 L52 70 M72 92 L72 78", 10),
        P("M96 96 C110 108 132 108 146 98"),
        P("M114 106 L112 122 M130 106 L130 120", 10),
        P("M146 98 L162 72 M162 72 L176 82 M162 72 L170 54", 10),
        P("M100 104 L76 124 L60 118 M130 110 L134 136 L120 160 M134 136 L152 152", 10),
    ],
    # Rick Astley rickroll: bust with big quiff, open singing mouth + tilted "sent" tag
    "bili_antifraud": [
        '<g transform="translate(31 7) scale(0.82)">'
        + P("M80 76 C60 58 60 22 96 12 C118 6 140 14 152 28 C166 42 168 62 160 82", 15)
        + P("M80 76 C82 108 88 130 112 136 C134 140 152 126 158 98 L160 82", 15)
        + P("M84 72 C100 60 120 56 142 62", 12)
        + P("M108 88 H118 M138 88 H148", 12)
        + E(124, 116, 7, 9, 12)
        + P("M100 136 L94 200 M150 126 C162 146 168 172 170 200", 12) + "</g>",
        '<g transform="rotate(-10 50 142)">' + R(10, 122, 80, 40, 14, 10)
        + P("M26 134 H74 M26 150 H58", 8) + "</g>",
    ],
    # Tmall cat: wide black head with corner ears, two big oval eyes with pupils, nose
    "tmall": [
        P("M20 82 L32 44 L66 66 H126 L160 44 L172 82 V138 A20 20 0 0 1 152 158 H40 A20 20 0 0 1 20 138 Z"),
        E(62, 112, 17, 24, 10), E(130, 112, 17, 24, 10),
        P("M62 104 V120 M130 104 V120", 10),
        P("M90 130 H102 L96 138 Z", 8),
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
