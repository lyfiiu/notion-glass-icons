"""Procedurally draw original dark liquid-glass icon tiles (zero third-party pixels).

Usage:
  python tools/make_glass.py <out_dir> [size] [--personal-circle <custom_dir>] [--crystal-roundrect]

Writes into <out_dir> (default size 432 px):
  glass_back.png            Squircle dark liquid-glass tile (RGBA)
  glass_mask.png            Squircle iconmask (white outside, transparent inside)
  glass_back_circle.png     True 360° circular dark liquid-glass tile (RGBA)
  glass_mask_circle.png     Circular iconmask (white outside, transparent inside)
  glass_rim_squircle.png    Transparent-center specular rim overlay (for in-app shape preview)
  glass_rim_circle.png      Transparent-center circular specular rim overlay (for in-app shape preview)

Optional `--personal-circle <custom_dir>` also writes `<custom_dir>/iconback_circle.png` and
`<custom_dir>/iconmask_circle.png` matched to the personal dark smoked-glass palette & bevel.
Optional `--crystal-roundrect` also writes `<out_dir>/glass_back_crystal_roundrect30.png`,
`<out_dir>/glass_back_crystal_light_roundrect30.png`,
`<out_dir>/glass_back_crystal_auto_roundrect30.png`, `<out_dir>/glass_mask_roundrect30.png`,
and `<out_dir>/glass_rim_crystal_roundrect30.png` (opt-in clear/adaptive thin liquid-glass tiles
with continuous r=30% corners).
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


def _build_crystal_tile(size: int, shape: str = "roundrect30", ss: int = 2, variant: str = "dark"):
    """Build clear/adaptive thin liquid-glass tile using SDF normals.

    variant:
      - "dark"      : clear thin glass (white glyphs on dark wallpapers)
      - "light"     : cool-slate edged frosted crystal (dark glyphs on bright wallpapers)
      - "universal" : light smoked-slate glass (alpha=0.28, white glyphs for dark & light)
    """
    import numpy as np

    W = size * ss
    c = (W - 1) / 2.0
    y, x = np.mgrid[0:W, 0:W].astype(np.float32)
    xx = (x - c) / ss
    yy = (y - c) / ss
    half = size / 2.0 - 0.8

    if shape == "roundrect30":
        r = half * 2.0 * 0.30
        qx = np.abs(xx) - (half - r)
        qy = np.abs(yy) - (half - r)
        sdf = np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(np.maximum(qx, qy), 0.0) - r
    elif shape == "squircle":
        ax = np.maximum(np.abs(xx) / half, 1e-6)
        ay = np.maximum(np.abs(yy) / half, 1e-6)
        p = ax ** SQUIRCLE_N + ay ** SQUIRCLE_N
        f = p ** (1.0 / SQUIRCLE_N) - 1.0
        gx = (p ** (1.0 / SQUIRCLE_N - 1.0)) * (ax ** (SQUIRCLE_N - 1.0)) / half
        gy = (p ** (1.0 / SQUIRCLE_N - 1.0)) * (ay ** (SQUIRCLE_N - 1.0)) / half
        sdf = f / np.maximum(np.hypot(gx, gy), 1e-6)
    else:
        sdf = np.hypot(xx, yy) - half

    gy, gx = np.gradient(sdf)
    gn = np.maximum(np.hypot(gx, gy), 1e-6)
    nx, ny = gx / gn, gy / gn

    outer = np.clip(0.5 - sdf / 0.7, 0.0, 1.0)
    depth = np.maximum(-sdf, 0.0)
    ndl = nx * (-0.68) + ny * (-0.73)
    tl_arc = np.clip((ndl + 0.15) / 1.15, 0.0, 1.0) ** 1.35
    br_arc = np.clip((-ndl + 0.15) / 1.15, 0.0, 1.0) ** 1.65

    def over(dst_rgb, dst_a, src_rgb, src_a):
        out_a = src_a + dst_a * (1.0 - src_a)
        safe = np.maximum(out_a, 1e-6)
        out_rgb = (src_rgb * src_a[..., None] + dst_rgb * (dst_a * (1.0 - src_a))[..., None]) / safe[..., None]
        return out_rgb, out_a

    rim_w = max(1.4, size * 0.022)
    bevel_w = max(4.5, size * 0.095)
    rgb = np.zeros((W, W, 3), dtype=np.float32)
    a = np.zeros((W, W), dtype=np.float32)

    tl_grad = np.clip(0.5 - (xx + yy) / (size * 1.45), 0.0, 1.0)
    dark_band = np.exp(-((depth - rim_w * 0.85) / (rim_w * 0.75)) ** 2) * outer
    bevel = np.exp(-(depth / bevel_w) ** 1.7) * outer
    edge = np.exp(-(depth / (rim_w * 0.72)) ** 2) * outer
    sheen_d = np.hypot((xx + size * 0.24) / (size * 0.56), (yy + size * 0.34) / (size * 0.42))
    sheen = np.clip(1.0 - sheen_d, 0.0, 1.0) ** 2.2 * outer * (1.0 - np.clip(depth / (size * 0.38), 0.0, 1.0) * 0.25)

    if variant == "light":
        # B1-Light: bright translucent crystal with crisp cool-slate hairline for white/pastel walls
        body_rgb = np.stack([0.95 + 0.04 * tl_grad, 0.97 + 0.02 * tl_grad, np.ones_like(tl_grad)], axis=-1)
        rgb, a = over(rgb, a, body_rgb, 0.24 * outer)
        outer_slate = np.exp(-((depth - rim_w * 0.55) / (rim_w * 0.75)) ** 2) * outer
        rgb, a = over(rgb, a, np.full_like(rgb, [0.13, 0.18, 0.27]), outer_slate * (0.24 + 0.20 * br_arc))
        rgb, a = over(rgb, a, np.full_like(rgb, [0.88, 0.93, 0.99]), bevel * (0.12 * tl_arc + 0.05 * br_arc))
        spec_rgb = np.stack([0.98 + 0.02 * tl_arc, 0.99 + 0.01 * tl_arc, np.ones_like(tl_arc)], axis=-1)
        spec_a = np.clip(np.exp(-((depth - rim_w * 1.15) / (rim_w * 0.65)) ** 2) * outer * (0.58 * tl_arc + 0.22 * br_arc + 0.05), 0.0, 0.68)
        rgb, a = over(rgb, a, spec_rgb, spec_a)
        rgb, a = over(rgb, a, np.ones_like(rgb), sheen * 0.10)
    elif variant == "universal":
        # B1-Auto: light cool smoked-slate body (alpha=0.28 vs original 0.35 black) for dark & light walls
        body_rgb = np.full_like(rgb, [0.09, 0.12, 0.18])
        rgb, a = over(rgb, a, body_rgb, 0.28 * outer)
        outer_slate = np.exp(-((depth - rim_w * 0.55) / (rim_w * 0.78)) ** 2) * outer
        rgb, a = over(rgb, a, np.full_like(rgb, [0.08, 0.11, 0.18]), outer_slate * (0.26 + 0.22 * br_arc))
        rgb, a = over(rgb, a, np.full_like(rgb, [0.90, 0.95, 1.0]), bevel * (0.11 * tl_arc + 0.05 * br_arc))
        spec_rgb = np.stack([0.96 + 0.04 * tl_arc, 0.98 + 0.02 * tl_arc, np.ones_like(tl_arc)], axis=-1)
        spec_a = np.clip(edge * (0.72 * (tl_arc ** 1.2) + 0.30 * (br_arc ** 1.3) + 0.07), 0.0, 0.80)
        rgb, a = over(rgb, a, spec_rgb, spec_a)
        rgb, a = over(rgb, a, np.ones_like(rgb), sheen * 0.08)
    else:
        # B1-Dark (default): barely-there cool-white optical veil (keeps dark wallpaper vivid)
        body_rgb = np.stack([0.90 + 0.08 * tl_grad, 0.94 + 0.05 * tl_grad, np.ones_like(tl_grad)], axis=-1)
        rgb, a = over(rgb, a, body_rgb, 0.075 * outer)
        rgb, a = over(rgb, a, np.full_like(rgb, [0.06, 0.09, 0.14]), dark_band * 0.16 * (0.55 + 0.45 * br_arc))
        rgb, a = over(rgb, a, np.full_like(rgb, [0.92, 0.96, 1.0]), bevel * (0.11 * tl_arc + 0.05 * br_arc))
        spec_rgb = np.stack([0.96 + 0.04 * tl_arc, 0.98 + 0.02 * tl_arc, np.ones_like(tl_arc)], axis=-1)
        spec_a = np.clip(edge * (0.78 * (tl_arc ** 1.2) + 0.34 * (br_arc ** 1.3) + 0.08), 0.0, 0.88)
        rgb, a = over(rgb, a, spec_rgb, spec_a)
        rgb, a = over(rgb, a, np.ones_like(rgb), sheen * 0.09)

    a = np.clip(a * outer, 0.0, 1.0)
    tile = Image.fromarray((np.dstack([np.clip(rgb, 0.0, 1.0), a]) * 255.0 + 0.5).astype(np.uint8), mode="RGBA").resize((size, size), Image.LANCZOS)

    # Mask: white outside, transparent inside
    mask_a = np.clip((1.0 - outer) * 255.0 + 0.5, 0.0, 255.0).astype(np.uint8)
    mask = Image.merge("RGBA", (Image.new("L", (size, size), 255),) * 3 + (Image.fromarray(mask_a).resize((size, size), Image.LANCZOS),))

    # Rim-only overlay (omits interior body veil)
    r_rgb, r_a = np.zeros((W, W, 3), dtype=np.float32), np.zeros((W, W), dtype=np.float32)
    r_rgb, r_a = over(r_rgb, r_a, np.full_like(r_rgb, [0.08, 0.11, 0.18]), dark_band * 0.18 * (0.55 + 0.45 * br_arc))
    r_rgb, r_a = over(r_rgb, r_a, np.full_like(r_rgb, [0.92, 0.96, 1.0]), bevel * (0.11 * tl_arc + 0.05 * br_arc))
    r_rgb, r_a = over(r_rgb, r_a, spec_rgb, spec_a)
    r_a = np.clip(r_a * outer, 0.0, 1.0)
    rim = Image.fromarray((np.dstack([np.clip(r_rgb, 0.0, 1.0), r_a]) * 255.0 + 0.5).astype(np.uint8), mode="RGBA").resize((size, size), Image.LANCZOS)
    return tile, mask, rim


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    out = Path(args[0])
    size = 432
    personal_dir = None
    crystal_rr = False
    i = 1
    while i < len(args):
        if args[i] == "--personal-circle":
            personal_dir = Path(args[i + 1])
            i += 2
        elif args[i] == "--crystal-roundrect":
            crystal_rr = True
            i += 1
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

    if crystal_rr:
        for var, fname in [
            ("dark", "glass_back_crystal_roundrect30.png"),
            ("light", "glass_back_crystal_light_roundrect30.png"),
            ("universal", "glass_back_crystal_auto_roundrect30.png"),
        ]:
            cr_tile, cr_mask, cr_rim = _build_crystal_tile(size, "roundrect30", variant=var)
            cr_tile.save(out / fname, optimize=True)
            if var == "dark":
                cr_mask.save(out / "glass_mask_roundrect30.png", optimize=True)
                cr_rim.save(out / "glass_rim_crystal_roundrect30.png", optimize=True)
            print("wrote", out / fname)


if __name__ == "__main__":
    main()
