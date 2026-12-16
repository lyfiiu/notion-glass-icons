"""Shared drawing primitives for custom glyphs (192x192, stroke 12, round caps)."""


def P(d, w=12):
    return f'<path stroke="#000" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'


def C(cx, cy, r, w=12):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#000" stroke-width="{w}"/>'


def E(cx, cy, rx, ry, w=12):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" stroke="#000" stroke-width="{w}"/>'


def D(cx, cy, r=8):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#000"/>'


def R(x, y, w, h, rx, sw=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" stroke="#000" stroke-width="{sw}" stroke-linejoin="round"/>'


def G(rot, *els):
    return f'<g transform="rotate({rot} 96 96)">' + "".join(els) + "</g>"


CAT_HEAD = ("M40 70 L44 30 L78 50 C90 46 102 46 114 50 L148 30 L152 70 C160 82 164 94 164 106 "
            "C164 140 134 164 96 164 C58 164 28 140 28 106 C28 94 32 82 40 70 Z")
BUBBLE = ("M96 28 C136 28 164 56 164 92 C164 128 136 156 96 156 C84 156 72 154 62 148 L32 160 "
          "L42 130 C34 118 28 106 28 92 C28 56 56 28 96 28 Z")
BOOK_OPEN = ("M96 60 C76 46 50 44 28 48 V148 C50 144 76 146 96 160 C116 146 142 144 164 148 V48 "
             "C142 44 116 46 96 60 Z", "M96 60 V160")
BOOK_LOW = ("M96 112 C78 100 52 98 28 102 V156 C52 152 78 154 96 166 C114 154 140 152 164 156 V102 "
            "C140 98 114 100 96 112 Z", "M96 112 V166")
PETAL = "M96 78 C80 64 80 42 96 28 C112 42 112 64 96 78 Z"



def T(dx, dy, *els):
    """Translate a group."""
    return f'<g transform="translate({dx} {dy})">' + "".join(els) + "</g>"


def K(deg, *els):
    """Italic skew (skewX) about the vertical centre y=96."""
    return f'<g transform="translate(0 96) skewX({deg}) translate(0 -96)">' + "".join(els) + "</g>"


def GR(rot, cx, cy, *els):
    """Rotate a group about (cx, cy)."""
    return f'<g transform="rotate({rot} {cx} {cy})">' + "".join(els) + "</g>"
