"""Procedurally draw original dark liquid-glass icon tiles (zero third-party pixels).

Usage:
  python tools/make_glass.py <out_dir> [size] [--personal-circle <custom_dir>]

Writes into <out_dir> (default size 432 px):
  glass_back.png            Squircle dark liquid-glass tile (RGBA)
  glass_mask.png            Squircle iconmask (white outside, transparent inside)
  glass_back_circle.png     True 360° circular dark liquid-glass tile (RGBA)
  glass_mask_circle.png     Circular iconmask (white outside, transparent inside)
  glass_rim_squircle.png    Transparent-center specular rim overlay (for in-app shape preview)
  glass_rim_circle.png      Transparent-center circular specular rim overlay (for in-app shape preview)

Optional `--personal-circle <custom_dir>` also writes `<custom_dir>/iconback_circle.png` and
`<custom_dir>/iconmask_circle.png` matched to the personal dark smoked-glass palette & bevel.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SS = 4  # supersampling factor
SQUIRCLE_N = 3.4


def squircle_mask(size: int, inset: float) -> Image.Image:
    W = size * SS
    r = W / 2 - inset * SS
    c = W / 2
    pts = []
    for i in range(720):
        t = 2 * math.pi * i / 720
        ct, st = math.cos(t), math.sin(t)
        x = c + r * math.copysign(abs(ct) ** (2 / SQUIRCLE_N), ct)
        y = c + r * math.copysign(abs(st) ** (2 / SQUIRCLE_N), st)
        pts.append((x, y))
    m = Image.new("L", (W, W), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def circle_mask(size: int, inset: float) -> Image.Image:
    W = size * SS
    ins = inset * SS
    m = Image.new("L", (W, W), 0)
    ImageDraw.Draw(m).ellipse((ins, ins, W - ins, W - ins), fill=255)
    return m


def _build_tile(size: int, shape: str, style: str = "public"):
    """Build (tile_rgba, mask_rgba, rim_overlay_rgba) at `size` px.

    shape: "squircle" | "circle"
    style: "public" (original subtle sheen + top-bright rim) | "personal" (tighter matte-rim bevel
           matching personal dark smoked glass)
    """
    W = size * SS
    mask_fn = squircle_mask if shape == "squircle" else circle_mask

    if style == "personal":
        rim = max(2.2, size * 0.022)
        outer = mask_fn(size, 0.5)
        inner = mask_fn(size, 0.5 + rim).filter(ImageFilter.GaussianBlur(rim * SS * 0.55))
        body_a = Image.new("L", (W, W), 89)
        # Diagonal light gradient (top-left bright -> bottom-right slightly softer)
        g_v = Image.linear_gradient("L").resize((W, W)).transpose(Image.FLIP_TOP_BOTTOM)
        g_h = Image.linear_gradient("L").resize((W, W)).transpose(Image.ROTATE_90)
        grad = ImageChops.blend(g_v, g_h, 0.35)
        rim_l = grad.point(lambda v: int(112 + 44 * v / 255))
        ring = ImageChops.subtract(outer, inner)

        rgb_l = Image.composite(rim_l, Image.new("L", (W, W), 0), ring)
        # Alpha smoothly transitions from 89 (body) up to ~146 on the brightest rim edge
        rim_a = ImageChops.multiply(ring, grad.point(lambda v: int(128 + 24 * v / 255)))
        alpha = ImageChops.lighter(ImageChops.multiply(outer, body_a), rim_a)

        # Rim-only overlay (transparent center) for in-app live preview
        rim_ov_rgb = Image.composite(rim_l, Image.new("L", (W, W), 0), ring)
        rim_ov_a = ImageChops.multiply(ring, grad.point(lambda v: int(115 + 35 * v / 255)))
    else:
        rim = max(2.0, size * 0.013)
        outer = mask_fn(size, 0.5)
        inner = mask_fn(size, 0.5 + rim).filter(ImageFilter.GaussianBlur(rim * SS * 0.5))

        # Body: black, alpha 89/255 like dark smoked glass
        body_a = Image.new("L", (W, W), 89)
        # Vertical light gradient for the rim: brighter at top
        grad = Image.linear_gradient("L").resize((W, W)).transpose(Image.FLIP_TOP_BOTTOM)
        rim_l = grad.point(lambda v: int(120 + 60 * v / 255))
        ring = ImageChops.subtract(outer, inner)

        rgb_l = Image.composite(rim_l, Image.new("L", (W, W), 0), ring)
        alpha = ImageChops.lighter(
            ImageChops.multiply(outer, body_a),
            ImageChops.multiply(ring, Image.new("L", (W, W), 150)),
        )

        # Faint diagonal sheen inside the top-left third
        sheen = Image.new("L", (W, W), 0)
        ImageDraw.Draw(sheen).ellipse((-W * 0.35, -W * 0.55, W * 0.75, W * 0.35), fill=8)
        sheen = sheen.filter(ImageFilter.GaussianBlur(W * 0.08))
        sheen = ImageChops.multiply(sheen, inner)
        rgb_l = ImageChops.add(rgb_l, sheen.point(lambda v: v * 5))
        alpha = ImageChops.add(alpha, sheen)

        # Rim-only overlay (transparent dark interior, specular rim + faint sheen only)
        rim_ov_rgb = ImageChops.add(
            Image.composite(rim_l, Image.new("L", (W, W), 0), ring),
            sheen.point(lambda v: v * 5),
        )
        rim_ov_a = ImageChops.add(
            ImageChops.multiply(ring, Image.new("L", (W, W), 150)),
            sheen,
        )

    tile = Image.merge("RGBA", (rgb_l, rgb_l, rgb_l, alpha)).resize((size, size), Image.LANCZOS)
    mask_a = ImageChops.invert(outer).resize((size, size), Image.LANCZOS)
    white = Image.new("L", (size, size), 255)
    mask = Image.merge("RGBA", (white, white, white, mask_a))
    rim_ov = Image.merge("RGBA", (rim_ov_rgb, rim_ov_rgb, rim_ov_rgb, rim_ov_a)).resize((size, size), Image.LANCZOS)
    return tile, mask, rim_ov


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    out = Path(args[0])
    size = 432
    personal_dir = None
    i = 1
    while i < len(args):
        if args[i] == "--personal-circle":
            personal_dir = Path(args[i + 1])
            i += 2
        else:
            size = int(args[i])
            i += 1

    out.mkdir(parents=True, exist_ok=True)

    sq_tile, sq_mask, sq_rim = _build_tile(size, "squircle", "public")
    sq_tile.save(out / "glass_back.png", optimize=True)
    sq_mask.save(out / "glass_mask.png", optimize=True)
    sq_rim.save(out / "glass_rim_squircle.png", optimize=True)

    ci_tile, ci_mask, ci_rim = _build_tile(size, "circle", "public")
    ci_tile.save(out / "glass_back_circle.png", optimize=True)
    ci_mask.save(out / "glass_mask_circle.png", optimize=True)
    ci_rim.save(out / "glass_rim_circle.png", optimize=True)
    print(
        "wrote",
        out / "glass_back.png",
        out / "glass_mask.png",
        out / "glass_back_circle.png",
        out / "glass_mask_circle.png",
        out / "glass_rim_squircle.png",
        out / "glass_rim_circle.png",
    )

    if personal_dir is not None:
        personal_dir.mkdir(parents=True, exist_ok=True)
        p_tile, p_mask, _ = _build_tile(size, "circle", "personal")
        p_tile.save(personal_dir / "iconback_circle.png", optimize=True)
        p_mask.save(personal_dir / "iconmask_circle.png", optimize=True)
        print("wrote", personal_dir / "iconback_circle.png", personal_dir / "iconmask_circle.png")


if __name__ == "__main__":
    main()
