"""Procedurally draw an original dark liquid-glass tile (no third-party pixels).

Usage: python make_glass.py <out_dir> [size]
Writes glass_back.png (RGBA tile) and glass_mask.png (white outside the tile, transparent inside).
Shape: superellipse (n=3.4) squircle. Body: black at ~35 % alpha with a faint top-left sheen.
Rim: ~1.3 % of size, light grey, brighter at the top, fading to the body.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(sys.argv[1])
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 432
SS = 4  # supersampling
N = 3.4


def squircle(size, inset):
    W = size * SS
    r = W / 2 - inset * SS
    c = W / 2
    pts = []
    for i in range(720):
        t = 2 * math.pi * i / 720
        ct, st = math.cos(t), math.sin(t)
        x = c + r * math.copysign(abs(ct) ** (2 / N), ct)
        y = c + r * math.copysign(abs(st) ** (2 / N), st)
        pts.append((x, y))
    m = Image.new("L", (W, W), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    W = SIZE * SS
    rim = max(2.0, SIZE * 0.013)
    outer = squircle(SIZE, 0.5)
    inner = squircle(SIZE, 0.5 + rim).filter(ImageFilter.GaussianBlur(rim * SS * 0.5))

    # body: black, alpha 89/255 like a dark smoked glass
    body_a = Image.new("L", (W, W), 89)
    # vertical light gradient for the rim: brighter at top
    grad = Image.linear_gradient("L").resize((W, W)).transpose(Image.FLIP_TOP_BOTTOM)
    rim_l = grad.point(lambda v: int(120 + 60 * v / 255))
    ring = ImageChops.subtract(outer, inner)

    rgb_l = Image.composite(rim_l, Image.new("L", (W, W), 0), ring)
    alpha = ImageChops.lighter(ImageChops.multiply(outer, body_a),
                               ImageChops.multiply(ring, Image.new("L", (W, W), 150)))

    # faint diagonal sheen inside the top-left third
    sheen = Image.new("L", (W, W), 0)
    ImageDraw.Draw(sheen).ellipse((-W * 0.35, -W * 0.55, W * 0.75, W * 0.35), fill=8)
    sheen = sheen.filter(ImageFilter.GaussianBlur(W * 0.08))
    sheen = ImageChops.multiply(sheen, inner)
    rgb_l = ImageChops.add(rgb_l, sheen.point(lambda v: v * 5))
    alpha = ImageChops.add(alpha, sheen)

    tile = Image.merge("RGBA", (rgb_l, rgb_l, rgb_l, alpha)).resize((SIZE, SIZE), Image.LANCZOS)
    tile.save(OUT / "glass_back.png", optimize=True)

    mask_a = ImageChops.invert(outer).resize((SIZE, SIZE), Image.LANCZOS)
    white = Image.new("L", (SIZE, SIZE), 255)
    Image.merge("RGBA", (white, white, white, mask_a)).save(OUT / "glass_mask.png", optimize=True)
    print("wrote", OUT / "glass_back.png", OUT / "glass_mask.png")


if __name__ == "__main__":
    main()

