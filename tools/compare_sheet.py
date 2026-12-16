"""Side-by-side audit sheets: ORIGINAL app icon | OUR glyph (final style).

Usage:
  python tools/compare_sheet.py                 # audit set: all overrides (minus generic_player) + non-exact mappings
  python tools/compare_sheet.py pkg_or_glyph ... # only these packages (or glyph names -> every package using it)
  python tools/compare_sheet.py pkg=glyph ...    # explicit pairs; reference image from build/originals or build/queue_refs/<pkg>.png
  python tools/compare_sheet.py --extra          # pairs from custom/extra_components.json (no originals; ours only)
Options: --tag NAME  (sheet file prefix), --per N (pairs per sheet, default 30)
Outputs build/compare/<tag>_<k>.png and prints their paths.
Originals are read from build/originals/<pkg>.png (or <pkg>__*.png).
"""
import json
import os
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from render import compose, glyph_inner  # keep exactly the pack style
except Exception:  # pragma: no cover
    compose = glyph_inner = None

S = Path(os.environ.get("NI_SCRATCH", ROOT / "work"))
LAWN = S / "lawn" / "lawnicons-develop" / "svgs"
ARC = ROOT / "build" / "arcticons192"
CUSTOM = ROOT / "custom"
ORIG = ROOT / "build" / "originals"
OUT = ROOT / "build" / "compare"
OUT.mkdir(parents=True, exist_ok=True)
CACHE = OUT / "_ours"
CACHE.mkdir(exist_ok=True)


def glyph_src(g):
    for p in (CUSTOM / f"{g}.svg", LAWN / f"{g}.svg", ARC / f"{g}.svg"):
        if p.exists():
            return p
    ic = _catalog()["icons"].get(g)
    if ic and Path(ic["svg"]).exists():
        return Path(ic["svg"])
    return None


_CAT = {}


def _catalog():
    if not _CAT:
        p = ROOT / "build" / "catalog.json"
        _CAT.update(json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"icons": {}, "components": {}})
        bypkg = {}
        for comp, d in _CAT.get("components", {}).items():
            m = re.match(r"ComponentInfo\{([^/]+)/", comp)
            if m:
                bypkg.setdefault(m.group(1), d)
        _CAT["bypkg"] = bypkg
    return _CAT


def original(pkg):
    qrefs = ROOT / "build" / "queue_refs"
    for d in (ORIG, qrefs):
        p = d / f"{pkg}.png"
        if p.exists():
            return p
    if qrefs.exists():
        for sub in sorted(qrefs.iterdir()):
            if sub.is_dir():
                p = sub / f"{pkg}.png"
                if p.exists():
                    return p
    c = sorted(ORIG.glob(f"{pkg}__*.png"))
    return c[0] if c else None


def load_json(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def audit_pairs(args):
    ov = load_json(CUSTOM / "overrides.json", {})
    ov.update(load_json(CUSTOM / "overrides_private.json", {}))
    mapping = load_json(ROOT / "build" / "mapping.json", [])
    labels = load_json(ROOT / "build" / "labels.json", {})
    pairs = {}
    for pkg, g in ov.items():
        if g != "generic_player":
            pairs[pkg] = g
    for m in mapping:
        if m["pkg"] in ov:
            continue
        if not m.get("exact") and m.get("drawable"):
            pairs[m["pkg"]] = m["drawable"].replace("-", "_")
        elif not m.get("drawable"):
            pairs[m["pkg"]] = "generic_app"
    # every original without any entry (new apps) -> show as missing
    if ORIG.exists():
        mp = {m["pkg"]: m.get("drawable") for m in mapping}
        for f in ORIG.glob("*.png"):
            pkg = f.stem.split("__")[0]
            if pkg not in pairs and pkg not in mp and ov.get(pkg) != "generic_player":
                pairs[pkg] = "generic_app"
    if args:
        sel = {}
        for a in args:
            if "=" in a:  # explicit pkg=glyph pair (e.g. design-queue apps not on any device)
                p_, g_ = a.split("=", 1)
                sel[p_] = g_
                continue
            if a in pairs:
                sel[a] = pairs[a]
            hit = {p: g for p, g in pairs.items() if g == a}
            sel.update(hit)
            if a not in pairs and not hit:
                mp_all = {m["pkg"]: m.get("drawable") for m in mapping}
                g = ov.get(a) or mp_all.get(a) or _catalog()["bypkg"].get(a) or a
                sel[a] = g.replace("-", "_") if glyph_src(g.replace("-", "_")) else g
        pairs = sel
    out = []
    for pkg, g in sorted(pairs.items(), key=lambda kv: (kv[1], kv[0])):
        lab = labels.get(pkg) or {}
        out.append((pkg, g, lab.get("zh") or lab.get("en") or ""))
    return out


def render_ours(glyphs):
    todo = [g for g in glyphs if glyph_src(g)]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 432, "height": 432})
        for g in todo:
            svg = compose(glyph_inner(glyph_src(g).read_text(encoding="utf-8")), sum(map(ord, g)))
            pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
            tmp = CACHE / f"{g}.{os.getpid()}.png"
            pg.screenshot(path=str(tmp), omit_background=True,
                          clip={"x": 0, "y": 0, "width": 432, "height": 432})
            os.replace(tmp, CACHE / f"{g}.png")
        b.close()


def font(sz):
    for f in ("msyh.ttc", "simhei.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def sheets(pairs, tag, per):
    render_ours(sorted({g for _, g, _ in pairs}))
    F, F2 = font(13), font(11)
    cw, ch, ic, cols = 300, 190, 128, 4
    paths = []
    for k in range(0, len(pairs), per):
        chunk = pairs[k:k + per]
        rows = (len(chunk) + cols - 1) // cols
        img = Image.new("RGB", (cols * cw, rows * ch), "#2A2D33")
        d = ImageDraw.Draw(img)
        for i, (pkg, g, lab) in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * ch
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline="#444")
            o = original(pkg)
            if o:
                im = Image.open(o).convert("RGBA").resize((ic, ic), Image.LANCZOS)
                img.paste(im, (x + 12, y + 8), im)
            else:
                d.text((x + 12 + ic // 2, y + 8 + ic // 2), "no original", fill="#F66", font=F, anchor="mm")
            ours = CACHE / f"{g}.png"
            if ours.exists() and glyph_src(g):
                im = Image.open(ours).convert("RGBA").resize((ic, ic), Image.LANCZOS)
                img.paste(im, (x + 24 + ic, y + 8), im)
            else:
                d.text((x + 24 + ic + ic // 2, y + 8 + ic // 2), "NO GLYPH", fill="#F66", font=F, anchor="mm")
            d.text((x + 8, y + 142), f"{lab[:16]}  [{g}]"[:40], fill="#FFF", font=F)
            d.text((x + 8, y + 162), pkg[:46], fill="#AAA", font=F2)
        p = OUT / f"{tag}_{k // per + 1}.png"
        img.save(p)
        paths.append(p)
    return paths


def main():
    argv = sys.argv[1:]
    tag, per = "audit", 30
    if "--tag" in argv:
        i = argv.index("--tag"); tag = argv[i + 1]; del argv[i:i + 2]
    if "--per" in argv:
        i = argv.index("--per"); per = int(argv[i + 1]); del argv[i:i + 2]
    if "--extra" in argv:
        argv.remove("--extra")
        ex = load_json(CUSTOM / "extra_components.json", {})
        pairs = []
        for comp, g in sorted(ex.items(), key=lambda kv: kv[1]):
            m = re.match(r"ComponentInfo\{([^/]+)/", comp)
            pairs.append((m.group(1) if m else comp, g, ""))
        seen, uniq = set(), []
        for p in pairs:
            if p[1] not in seen:
                seen.add(p[1]); uniq.append(p)
        pairs = uniq
    else:
        pairs = audit_pairs(argv)
    for p in sheets(pairs, tag, per):
        print(p)
    print("pairs:", len(pairs))


if __name__ == "__main__":
    main()
