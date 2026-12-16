"""Quick check renderer for glyphs.

Usage: python tools/check.py [--public] <name|path.svg> [...]
Renders custom/<name>.svg (or any glyph svg path) in the final style (iGlass tile, or the
self-drawn public tile with --public) to build/check/<name>.png at 432 px and a contact
sheet build/check/_sheet_<first>.png for viewing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import GRID, SIZE, render_batch  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "check"
OUT.mkdir(parents=True, exist_ok=True)
args = sys.argv[1:]
flavor = "public" if "--public" in args else "personal"
args = [a for a in args if a != "--public"]
items = []
for a in args:
    p = Path(a) if a.lower().endswith(".svg") else ROOT / "custom" / f"{a}.svg"
    items.append((p.stem, p.read_text(encoding="utf-8")))
names = [n for n, _ in items]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for i in range(0, len(items), GRID * GRID):
        chunk = items[i:i + GRID * GRID]
        for (n, _), im in zip(chunk, render_batch(pg, chunk, out_size=SIZE, render_px=SIZE, flavor=flavor)):
            im.save(OUT / f"{n}.png")
    b.close()
cell = 220
cols = min(4, len(names))
rows = (len(names) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell, rows * (cell + 20)), "white")
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open(OUT / f"{n}.png").convert("RGBA").resize((200, 200), Image.LANCZOS)
    x, y = (i % cols) * cell + 10, (i // cols) * (cell + 20) + 5
    sheet.paste(im, (x, y), im)
    d.text((x + 100, y + 205), n, fill="black", anchor="ma")
sp = OUT / f"_sheet_{names[0]}.png"
sheet.save(sp)
print(sp)
