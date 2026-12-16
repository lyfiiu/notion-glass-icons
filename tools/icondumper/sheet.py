"""Contact sheet of originals: python sheet.py out.png name1 name2 ... (names = file stems in build/originals)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "build" / "originals"
names = sys.argv[2:] or sorted(f.stem for f in OUT.glob("*.png"))
C, T = 8, 128
rows = (len(names) + C - 1) // C
sheet = Image.new("RGB", (C * T, rows * (T + 14)), (90, 110, 130))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open(OUT / f"{n}.png").convert("RGBA").resize((T - 8, T - 8), Image.LANCZOS)
    x, y = (i % C) * T, (i // C) * (T + 14)
    sheet.paste(im, (x + 4, y + 4), im)
    d.text((x + 2, y + T), n[-22:], fill=(255, 255, 255))
sheet.save(sys.argv[1])
print(sys.argv[1], len(names))
