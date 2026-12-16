"""Preview sheet for coverage work: render glyph SVGs with the real icon style.

Usage:
  python tools/coverage_preview.py <out.png> <label>=<dir_or_glob>[,names] ...
Each argument after the output path becomes one row group; names (comma separated stems)
select files from a directory, otherwise all files matching the glob are used (max 48).
Rendering uses tools/render.py compose()/glyph_inner() so the result matches the APK.
"""
import glob
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import compose, glyph_inner, SIZE  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

CELL, ICON, COLS = 150, 120, 12


def groups(args):
    out = []
    for a in args:
        label, spec = a.split("=", 1)
        if "," in spec or Path(spec).is_dir():
            d, *names = spec.split(",")
            files = [Path(d) / f"{n}.svg" for n in names] if names else sorted(Path(d).glob("*.svg"))[:48]
        else:
            files = [Path(p) for p in sorted(glob.glob(spec))[:48]]
        out.append((label, [f for f in files if f.exists()]))
    return out


def main():
    dst = Path(sys.argv[1])
    gs = groups(sys.argv[2:])
    try:
        font = ImageFont.truetype("arial.ttf", 11)
        hfont = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font = hfont = ImageFont.load_default()
    rows = sum(1 + (len(f) + COLS - 1) // COLS for _, f in gs)
    sheet = Image.new("RGB", (COLS * CELL, rows * CELL), "#202228")
    d = ImageDraw.Draw(sheet)
    y = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": SIZE, "height": SIZE})
        for label, files in gs:
            d.text((10, y + CELL // 2), label, fill="white", font=hfont)
            y += CELL
            for i, f in enumerate(files):
                svg = compose(glyph_inner(f.read_text(encoding="utf-8")), sum(map(ord, f.stem)))
                pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
                import io
                im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA").resize((ICON, ICON), Image.LANCZOS)
                x = (i % COLS) * CELL + (CELL - ICON) // 2
                yy = y + (i // COLS) * CELL + 4
                sheet.paste(im, (x, yy), im)
                d.text((x + ICON // 2, yy + ICON + 4), f.stem[:20], fill="#ddd", font=font, anchor="ma")
            y += ((len(files) + COLS - 1) // COLS) * CELL
        b.close()
    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst)
    print(dst, sheet.size)


if __name__ == "__main__":
    main()
