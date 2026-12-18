"""Render Notion-style glass icons from 192x192 stroke glyph SVGs (scales to 50k+ icons).

Usage:
  python tools/render.py [<scratch>] [--flavor personal|public|both] [--shape squircle|circle|both] [--workers N] [--force] [name ...]

Inputs (priority: custom override > device mapping > catalog):
  custom/overrides.json          package -> glyph (public)
  custom/overrides_private.json  package -> glyph (personal flavor only; these packages are private)
  custom/extra_components.json   component|package -> glyph (public custom additions)
  custom/queue_*.json            component -> glyph (design-queue additions, same format)
  custom/root_lsp.json           component -> glyph (GitHub FOSS / root / LSPosed additions)
  custom/cn_mass.json            component -> glyph (Chinese & global mainstream additions)
  custom/oem_systems.json        component -> glyph (cross-OEM system additions)
  custom/*.svg                   custom glyphs (win over catalog glyphs of the same name)
  build/mapping.json             device launcher activities (tools/map_icons.py)
  build/catalog.json             {"icons": {drawable: {"svg", "source"}},
                                  "components": {component: drawable},
                                  "calendars": [{"component", "prefix"}]}
                                 (falls back to all of Lawnicons in <scratch>/lawn when absent)
Flavors / tiles:
  personal (squircle)  custom/iconback.png + custom/iconmask.png
  personal (circle)    custom/iconback_circle.png + custom/iconmask_circle.png
  public   (squircle)  custom/glass/glass_back.png + custom/glass/glass_mask.png
  public   (circle)    custom/glass/glass_back_circle.png + custom/glass/glass_mask_circle.png
Outputs:
  build/final_mapping.json             [{component, pkg, activity, drawable, source, icon_source, in_catalog, device, private}]
  build/final_calendars.json           [{"component", "pkg", "activity", "prefix"}]
  build/icons.json                     {drawable: {"svg", "source"}} for every referenced drawable
  build/glyph/<drawable>.webp          glyph layer (lossless, transparent), cache index build/glyph/_index.json
  build/png/<flavor>/<drawable>.webp   192 px squircle WebP icons, cache index _index.json
  build/png/<flavor>_circle/<drawable>.webp  192 px circle WebP icons, cache index _index.json
  build/preview_device.png             (personal squircle) all device icons + 300 random icons
  build/preview_public.png             (public squircle) 300 random public icons
"""
import base64
import hashlib
import io
import json
import os
import random
import re
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CUSTOM = ROOT / "custom"
BUILD = ROOT / "build"
GLYPHS = BUILD / "glyph"
PNG = BUILD / "png"
# work dir with launcher*.txt (device dumps) and lawn/ (Lawnicons checkout); never committed
DEFAULT_SCRATCH = Path(os.environ.get("NI_SCRATCH", ROOT / "work"))

SIZE = 432            # legacy single-icon size (check.py / compose())
RENDER = 512          # glyph raster size before downsampling
# Shipped drawable size: 192 px (Android xxxhdpi launcher standard; visually indistinguishable from
# 256 px while cutting launcher decode RAM by 44% and keeping 25k-30k+ icon APKs under 150 MB).
OUT_SIZE = int(os.environ.get("NI_SIZE", "192"))
# Lossy WebP: RGB quality / alpha quality. Approved via build/size_quality_compare.png:
# personal 192px q75/a60 (~4.1 KB/icon), public 192px q70/a50 (~4.6 KB/icon).
WEBP_Q = int(os.environ.get("NI_WEBP_Q", "75"))
WEBP_AQ = int(os.environ.get("NI_WEBP_AQ", "60"))
INK = "#F6F6F6"
GLYPH_SCALE = 0.64        # glyph occupies ~64% of the squircle tile
CIRCLE_GLYPH_SCALE = 0.90 # inside a circle, scale glyph layer to 90% so corners keep clean rim margin
GRID = 8                  # icons per row/column in one screenshot (64 per shot)
GLYPH_STYLE = f"v8|{INK}|{GLYPH_SCALE}|turb0.032x2|disp3.2|rot1.5|{RENDER}->{OUT_SIZE}"

# Android aapt2 hard limit is 65,535 resources per type (drawable); leave comfortable headroom
# for iconback, iconmask, ic_pack, rim overlays, shape samples, and calendar variants.
MAX_DRAWABLES = 65000

SHAPES = ("squircle", "circle")

FLAVORS = {
    "personal": {
        "back": CUSTOM / "iconback.png",
        "mask": CUSTOM / "iconmask.png",
        "back_circle": CUSTOM / "iconback_circle.png",
        "mask_circle": CUSTOM / "iconmask_circle.png",
        "rim_squircle": CUSTOM / "glass" / "glass_rim_squircle.png",
        "rim_circle": CUSTOM / "glass" / "glass_rim_circle.png",
        "q": WEBP_Q,
        "aq": WEBP_AQ,
    },
    "public": {
        "back": CUSTOM / "glass" / "glass_back.png",
        "mask": CUSTOM / "glass" / "glass_mask.png",
        "back_circle": CUSTOM / "glass" / "glass_back_circle.png",
        "mask_circle": CUSTOM / "glass" / "glass_mask_circle.png",
        "rim_squircle": CUSTOM / "glass" / "glass_rim_squircle.png",
        "rim_circle": CUSTOM / "glass" / "glass_rim_circle.png",
        "q": int(os.environ.get("NI_PUB_Q", "70")),
        "aq": int(os.environ.get("NI_PUB_AQ", "50")),
    },
}

# Custom public component mapping files loaded on top of catalog (in addition to overrides.json)
EXTRA_COMP_FILES = (
    "extra_components.json",
    "root_lsp.json",
    "cn_mass.json",
    "oem_systems.json",
)


def tile_paths(flavor: str, shape: str = "squircle"):
    """Return (back_path, mask_path) for (flavor, shape)."""
    cfg = FLAVORS[flavor]
    if shape == "circle":
        return cfg["back_circle"], cfg["mask_circle"]
    return cfg["back"], cfg["mask"]


def out_dir(flavor: str, shape: str = "squircle") -> Path:
    """Output directory for rendered WebP icons of a (flavor, shape)."""
    return PNG / (flavor if shape == "squircle" else f"{flavor}_{shape}")


_GLASS_BG_B64 = {}


def _load_glass_bg_b64(flavor: str = "personal", shape: str = "squircle") -> str:
    k = (flavor, shape)
    if k not in _GLASS_BG_B64:
        src, _ = tile_paths(flavor, shape)
        if not src.exists():
            src, _ = tile_paths("public", shape)
        im = Image.open(src).convert("RGBA").resize((SIZE, SIZE), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        _GLASS_BG_B64[k] = base64.b64encode(buf.getvalue()).decode("ascii")
    return _GLASS_BG_B64[k]


def glyph_inner(svg_text: str) -> str:
    m = re.search(r"<svg([^>]*)>(.*)</svg>", svg_text, re.S)
    if not m:
        raise ValueError("missing <svg>...</svg> element")
    root_attrs, inner = m.group(1), m.group(2)
    # carry presentation attributes declared on the root <svg> (stroke, stroke-width, ...)
    keep = []
    for k, v in re.findall(r'([\w:-]+)="([^"]*)"', root_attrs):
        if k in ("xmlns", "xmlns:xlink", "width", "height", "viewBox", "version", "id", "style"):
            continue
        keep.append(f'{k}="{v}"')
    inner = f'<g {" ".join(keep)}>{inner}</g>'
    inner = re.sub(r'fill="#(fff|FFF|ffffff|FFFFFF)"', 'fill="none"', inner)
    for k in ("#000000", "#000", "black", "#1C1B1F", "#1c1b1f", "currentColor", "#37352F", "#1D1B18"):
        inner = inner.replace(f'"{k}"', f'"{INK}"')
    inner = re.sub(r'stroke="#(?!F6F6F6)[0-9A-Fa-f]{3,6}"', f'stroke="{INK}"', inner)
    inner = re.sub(r'fill="#(?!F6F6F6)[0-9A-Fa-f]{3,6}"', f'fill="{INK}"', inner)
    return inner


def _filter(fid: str, seed: int) -> str:
    return f'''<filter id="{fid}" x="-10%" y="-10%" width="120%" height="120%" filterUnits="userSpaceOnUse">
  <feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="{seed % 997}" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G"/>
 </filter>'''


def _glyph_group(inner: str, seed: int, fid: str) -> str:
    rnd = random.Random(seed)
    off = (192 - 192 * GLYPH_SCALE) / 2
    rot = rnd.uniform(-1.5, 1.5)
    return f'''<g filter="url(#{fid})">
 <g transform="rotate({rot:.2f} 96 96) translate({off:.2f} {off:.2f}) scale({GLYPH_SCALE})" fill="none">
  {inner}
 </g>
</g>'''


def compose(inner: str, seed: int, flavor: str = "personal", shape: str = "squircle") -> str:
    """Full icon (tile + glyph) as one SVG at SIZE px; kept for preview scripts."""
    bg_b64 = _load_glass_bg_b64(flavor, shape)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 192 192">
<defs>
 {_filter("ink", seed)}
</defs>
<image href="data:image/png;base64,{bg_b64}" x="0" y="0" width="192" height="192"/>
{_glyph_group(inner, seed, "ink")}
</svg>'''


def seed_of(name: str) -> int:
    return sum(map(ord, name))


def _scope_ids(inner: str, p: str) -> str:
    """Prefix ids so several glyphs can share one HTML page."""
    if "id=" not in inner:
        return inner
    inner = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{p}{m.group(1)})', inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', inner)
    return inner


def glyph_cell_svg(svg_text: str, seed: int, i: int, px: int) -> str:
    """Glyph only (transparent background) for cell i of a grid page."""
    inner = _scope_ids(glyph_inner(svg_text), f"c{i}_")
    x, y = (i % GRID) * px, (i // GRID) * px
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 192 192" '
            f'style="position:absolute;left:{x}px;top:{y}px"><defs>{_filter(f"ink{i}", seed)}</defs>'
            f'{_glyph_group(inner, seed, f"ink{i}")}</svg>')


_BG = {}


def glass(size: int, flavor: str = "personal", shape: str = "squircle") -> Image.Image:
    k = (size, flavor, shape)
    if k not in _BG:
        src, _ = tile_paths(flavor, shape)
        if not src.exists() and flavor == "personal":
            src, _ = tile_paths("public", shape)
        _BG[k] = Image.open(src).convert("RGBA").resize((size, size), Image.LANCZOS)
    return _BG[k]


def composite_on_tile(bg: Image.Image, glyph: Image.Image, shape: str = "squircle") -> Image.Image:
    """Composite a transparent glyph layer onto `bg` (scaling slightly for circular tiles)."""
    sz = bg.size[0]
    g = glyph
    if shape == "circle":
        ns = int(round(sz * CIRCLE_GLYPH_SCALE))
        g_s = g.convert("RGBa").resize((ns, ns), Image.LANCZOS).convert("RGBA")
        canvas = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        off = (sz - ns) // 2
        canvas.paste(g_s, (off, off))
        g = canvas
    elif g.size != (sz, sz):
        g = g.convert("RGBa").resize((sz, sz), Image.LANCZOS).convert("RGBA")
    return Image.alpha_composite(bg, g)


def render_glyphs(page, items, out_size=OUT_SIZE, render_px=RENDER):
    """items: [(name, svg_text)] (<= GRID*GRID). Returns transparent glyph layers (RGBA, out_size)."""
    n = len(items)
    rows = (n + GRID - 1) // GRID
    w, h = GRID * render_px, rows * render_px
    page.set_viewport_size({"width": w, "height": h})
    body = "".join(glyph_cell_svg(svg, seed_of(name), i, render_px) for i, (name, svg) in enumerate(items))
    page.set_content(f'<html><body style="margin:0;background:transparent;position:relative">{body}</body></html>')
    shot = Image.open(io.BytesIO(page.screenshot(omit_background=True, clip={"x": 0, "y": 0, "width": w, "height": h})))
    shot = shot.convert("RGBA")
    res = []
    for i in range(n):
        x, y = (i % GRID) * render_px, (i // GRID) * render_px
        g = shot.crop((x, y, x + render_px, y + render_px))
        if render_px != out_size:
            g = g.convert("RGBa").resize((out_size, out_size), Image.LANCZOS).convert("RGBA")
        res.append(g)
    return res


def render_batch(page, items, out_size=OUT_SIZE, render_px=RENDER, flavor="personal", shape="squircle"):
    """Full icons (tile + glyph) for items [(name, svg_text)]."""
    bg = glass(out_size, flavor, shape)
    return [composite_on_tile(bg, g, shape) for g in render_glyphs(page, items, out_size, render_px)]


# ---------------------------------------------------------------- inputs / assembly

def _load_json(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def lawnicons_catalog(scratch: Path):
    lawn = scratch / "lawn" / "lawnicons-develop"
    svgs = {p.stem: p for p in (lawn / "svgs").glob("*.svg")}
    text = (lawn / "app" / "assets" / "appfilter.xml").read_text(encoding="utf-8")
    comps = {}
    for c, d in re.findall(r'component="(ComponentInfo\{[^"}]+\})"[^>]*?drawable="([^"]+)"', text):
        if d in svgs:
            comps.setdefault(c, d)
    cals = []
    seen_cals = set()
    for c, p in re.findall(r'<calendar[^>]*?component="(ComponentInfo\{[^"}]+\})"[^>]*?prefix="([^"]+)"', text):
        if c not in seen_cals:
            seen_cals.add(c)
            cals.append({"component": c, "prefix": p})
    needed = set(comps.values())
    for cal in cals:
        pref = cal["prefix"]
        for day in range(1, 32):
            if f"{pref}{day}" in svgs:
                needed.add(f"{pref}{day}")
    icons = {d: {"svg": str(svgs[d]), "source": "lawnicons"} for d in needed}
    return {"icons": icons, "components": comps, "calendars": cals}


def load_catalog(scratch: Path = DEFAULT_SCRATCH):
    cat = BUILD / "catalog.json"
    if cat.exists():
        return json.loads(cat.read_text(encoding="utf-8"))
    return lawnicons_catalog(scratch)


def comp_pkg(c: str):
    m = re.match(r"ComponentInfo\{([^/]+)/([^}]*)\}", c)
    return (m.group(1), m.group(2)) if m else (None, None)


def _as_dict(data):
    if isinstance(data, list):
        return {e.get("component", ""): e.get("drawable") for e in data}
    return {k: v for k, v in data.items() if not k.startswith("_")}


def _extra_json_paths():
    paths = [CUSTOM / f for f in EXTRA_COMP_FILES] + sorted(CUSTOM.glob("queue_*.json"))
    seen, out = set(), []
    for p in paths:
        if p.exists() and p not in seen:
            seen.add(p)
            out.append(p)
    return out


def private_packages():
    priv = set(_load_json(CUSTOM / "overrides_private.json", {}).keys())
    for f in [CUSTOM / "overrides.json"] + _extra_json_paths():
        for k, v in _as_dict(_load_json(f, {})).items():
            if v == "generic_player":
                priv.add(comp_pkg(k)[0] or k)
    return priv


def calendar_drawables(calendars, available_names):
    """Return all existing day-1..31 drawables referenced by dynamic calendar prefixes."""
    out = set()
    for cal in calendars:
        pref = cal.get("prefix", "")
        if not pref:
            continue
        for day in range(1, 32):
            name = f"{pref}{day}"
            if name in available_names:
                out.add(name)
    return out


def assemble(scratch: Path = DEFAULT_SCRATCH):
    cat = load_catalog(scratch)
    icons = cat["icons"]
    aliases = cat.get("aliases") or {}
    custom_svgs = {p.stem: p for p in CUSTOM.glob("*.svg")}
    overrides = {k: v.replace("-", "_") for k, v in _as_dict(_load_json(CUSTOM / "overrides.json", {})).items()}
    over_priv = {k: v.replace("-", "_") for k, v in _as_dict(_load_json(CUSTOM / "overrides_private.json", {})).items()}
    ex_comp, ex_pkg = {}, {}
    for f in _extra_json_paths():
        for k, v in _as_dict(_load_json(f, {})).items():
            if v:
                (ex_comp if k.startswith("ComponentInfo{") else ex_pkg)[k] = v.replace("-", "_")
    private = private_packages()

    def resolve(name):
        if not name:
            return None
        if name in custom_svgs:
            return {"svg": str(custom_svgs[name]), "source": "custom"}
        if name in icons and Path(icons[name]["svg"]).exists():
            return icons[name]
        return None

    def canonical_name(name):
        if not name:
            return name
        if name in custom_svgs or name in icons:
            return name
        if name in aliases and aliases[name] in icons:
            return aliases[name]
        stripped = re.sub(r"(?:_2)+$", "", name)
        if stripped != name and (stripped in custom_svgs or stripped in icons):
            return stripped
        return name

    recs = {}
    for c, d in cat["components"].items():
        pkg, act = comp_pkg(c)
        if pkg:
            recs[c] = {"component": c, "pkg": pkg, "activity": act, "drawable": d, "source": "catalog",
                       "icon_source": icons.get(d, {}).get("source", "catalog"), "in_catalog": True, "device": False}
    for m in _load_json(BUILD / "mapping.json", []):
        c = m["component"]
        r = recs.get(c)
        if r is None:
            r = recs[c] = {"component": c, "pkg": m["pkg"], "activity": m["activity"], "drawable": None,
                           "source": "missing", "icon_source": "missing", "in_catalog": False}
            d = (m.get("drawable") or "").replace("-", "_")
            if d and resolve(d):
                r.update(drawable=d, source="device", icon_source=resolve(d)["source"])
        r["device"] = True
    for c, g in ex_comp.items():
        pkg, act = comp_pkg(c)
        if not pkg:
            continue
        r = recs.setdefault(c, {"component": c, "pkg": pkg, "activity": act, "in_catalog": False, "device": False})
        r.update(drawable=g, source="custom", icon_source="custom")
    for r in recs.values():
        if r["component"] in ex_comp:
            pass
        elif r["pkg"] in over_priv or r["pkg"] in overrides or r["pkg"] in ex_pkg:
            r.update(drawable=over_priv.get(r["pkg"]) or overrides.get(r["pkg"]) or ex_pkg[r["pkg"]],
                     source="custom", icon_source="custom")
        r["private"] = r["pkg"] in private

    # Assemble dynamic calendar entries (deduped by component, excluding private packages)
    raw_cals = list(cat.get("calendars", []))
    oem_src = BUILD / "extra_sources" / "oem_systems.json"
    if not raw_cals and oem_src.exists():
        raw_cals = _load_json(oem_src, {}).get("calendars", [])
    calendars, seen_cal = [], set()
    for cal in raw_cals:
        c = cal.get("component", "")
        pref = cal.get("prefix", "")
        pkg, act = comp_pkg(c)
        if not pkg or not pref or c in seen_cal or pkg in private:
            continue
        if all(resolve(f"{pref}{day}") is not None for day in range(1, 32)):
            seen_cal.add(c)
            calendars.append({"component": c, "pkg": pkg, "activity": act, "prefix": pref})
    calendars.sort(key=lambda x: x["component"])

    # Only retain drawables actually referenced by components, dynamic calendars, or pack launcher icon.
    used = {}
    for r in recs.values():
        r["drawable"] = canonical_name(r["drawable"])
        info = resolve(r["drawable"])
        if info is None:
            if r["drawable"]:
                print("NO SOURCE", r["component"], r["drawable"])
            r.update(drawable="generic_app", source="fallback", icon_source="custom")
            info = resolve("generic_app")
        else:
            r["icon_source"] = info.get("source", r.get("icon_source", "catalog"))
        used[r["drawable"]] = info
    for cal in calendars:
        for day in range(1, 32):
            dn = f"{cal['prefix']}{day}"
            used[dn] = resolve(dn)
    if resolve("notion_glass"):
        used["notion_glass"] = resolve("notion_glass")
    elif resolve("generic_app"):
        used["generic_app"] = resolve("generic_app")

    if len(used) >= MAX_DRAWABLES:
        raise SystemExit(f"ERROR: {len(used)} unique drawables >= {MAX_DRAWABLES} (Android aapt2 hard limit is 65,535)")

    final = sorted(recs.values(), key=lambda r: r["component"])
    (BUILD / "final_mapping.json").write_text(json.dumps(final, indent=0, ensure_ascii=False), encoding="utf-8")
    (BUILD / "final_calendars.json").write_text(json.dumps(calendars, indent=0, ensure_ascii=False), encoding="utf-8")
    (BUILD / "icons.json").write_text(json.dumps(dict(sorted(used.items())), indent=0, ensure_ascii=False), encoding="utf-8")
    return final, used, calendars


def select(final, flavor):
    """Components shipped in a flavor.

    personal: everything.
    public:   never a private package; device-only entries only when the package is already public
              (catalog or custom overrides), so the user's own app list does not leak.
    """
    if flavor == "personal":
        return list(final)
    cat_pkgs = {r["pkg"] for r in final if r.get("in_catalog")}
    out = []
    for r in final:
        if r["private"]:
            continue
        if r.get("in_catalog") or r["source"] == "custom" or (r["source"] == "device" and r["pkg"] in cat_pkgs):
            out.append(r)
    return out


def flavor_drawables(final, calendars, used_names, flavor):
    """Exact set of drawables to ship for a flavor (no unreferenced drawables)."""
    recs = select(final, flavor)
    names = {r["drawable"] for r in recs}
    names |= calendar_drawables(calendars, used_names)
    if "notion_glass" in used_names:
        names.add("notion_glass")
    elif "generic_app" in used_names:
        names.add("generic_app")
    if len(names) >= MAX_DRAWABLES:
        raise SystemExit(f"ERROR: {flavor} has {len(names)} drawables >= {MAX_DRAWABLES}")
    return names


# ---------------------------------------------------------------- parallel rendering

_PW = None


def _worker_init():
    global _PW
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    b = pw.chromium.launch()
    _PW = (pw, b, b.new_page())


def _fresh_page():
    global _PW
    pw, b, pg = _PW
    try:
        pg.close()
    except Exception:
        pass
    try:
        pg = b.new_page()
    except Exception:
        try:
            b.close()
        except Exception:
            pass
        b = pw.chromium.launch()
        pg = b.new_page()
    _PW = (pw, b, pg)


def _render_safe(items):
    """render_glyphs with retries: whole batch -> chunks of 8 -> singles. Returns {name: img|None}."""
    try:
        return dict(zip([n for n, _ in items], render_glyphs(_PW[2], items)))
    except Exception as e:
        print(f"  batch of {len(items)} failed ({str(e)[:80]}), retrying smaller", flush=True)
        _fresh_page()
    if len(items) == 1:
        return {items[0][0]: None}
    step = 8 if len(items) > 8 else 1
    out = {}
    for i in range(0, len(items), step):
        out.update(_render_safe(items[i:i + step]))
    return out


def _glyph_job(batch):
    """batch: [(name, svg_path, key)] -> writes build/glyph/<name>.webp (lossless)."""
    items = [(n, Path(p).read_text(encoding="utf-8")) for n, p, _ in batch]
    imgs = _render_safe(items)
    done = []
    for n, _, k in batch:
        im = imgs.get(n)
        if im is None:  # unrenderable glyph: use the generic glyph, retried on the next run
            print("  RENDER FAILED", n, flush=True)
            im = render_glyphs(_PW[2], [(n, (CUSTOM / "generic_app.svg").read_text(encoding="utf-8"))])[0]
            k = "failed"
        tmp = GLYPHS / f"{n}.tmp.webp"
        im.save(tmp, "WEBP", lossless=True, quality=100, method=4)
        os.replace(tmp, GLYPHS / f"{n}.webp")
        done.append((n, k))
    return done


def _composite_job(args):
    flavor, shape, batch, q, aq = args
    bg = glass(OUT_SIZE, flavor, shape)
    out = out_dir(flavor, shape)
    for n, _ in batch:
        g = Image.open(GLYPHS / f"{n}.webp").convert("RGBA")
        im = composite_on_tile(bg, g, shape)
        tmp = out / f"{n}.tmp.webp"
        im.save(tmp, "WEBP", quality=q, method=4, alpha_quality=aq)
        os.replace(tmp, out / f"{n}.webp")
    return batch


def glyph_key(name, svg_path):
    return hashlib.sha1((GLYPH_STYLE + "|" + str(seed_of(name)) + "|").encode() + Path(svg_path).read_bytes()).hexdigest()[:20]


def _file_hash(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:12]


def _clean(dirp, keep):
    for f in dirp.iterdir():
        if f.suffix in (".webp", ".png") and (f.stem not in keep or ".tmp" in f.name):
            f.unlink()


def render_all(used, target_sets, workers=8, force=False, only=()):
    """target_sets: {(flavor, shape): set(drawable_names)}."""
    from concurrent.futures import ProcessPoolExecutor
    GLYPHS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    keys = {n: glyph_key(n, info["svg"]) for n, info in used.items()}
    # phase 1: glyph layers (shared across all flavors & shapes)
    gidx_path = GLYPHS / "_index.json"
    gidx = {} if force else _load_json(gidx_path, {})
    todo = [(n, used[n]["svg"], keys[n]) for n in sorted(used)
            if (only and n in only) or (not only and not (gidx.get(n) == keys[n] and (GLYPHS / f"{n}.webp").exists()))]
    _clean(GLYPHS, set(used))
    print(f"glyphs: {len(used)} total, {len(todo)} to render at {OUT_SIZE}px with {workers} workers", flush=True)
    if todo:
        per = GRID * GRID
        batches = [todo[i:i + per] for i in range(0, len(todo), per)]
        done = 0
        with ProcessPoolExecutor(max_workers=min(workers, len(batches)), initializer=_worker_init) as ex:
            for res in ex.map(_glyph_job, batches):
                for n, k in res:
                    gidx[n] = k
                done += len(res)
                if done % (per * 25) < per or done == len(todo):
                    print(f"  glyphs {done}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
                    gidx_path.write_text(json.dumps(gidx), encoding="utf-8")
    gidx = {n: k for n, k in gidx.items() if n in used}
    gidx_path.write_text(json.dumps(gidx, indent=0, sort_keys=True), encoding="utf-8")
    # phase 2: composite per (flavor, shape)
    for (flavor, shape), names in target_sets.items():
        out = out_dir(flavor, shape)
        out.mkdir(parents=True, exist_ok=True)
        q, aq = FLAVORS[flavor]["q"], FLAVORS[flavor]["aq"]
        back_p, _ = tile_paths(flavor, shape)
        sc_tag = f"cs{CIRCLE_GLYPH_SCALE}" if shape == "circle" else "sq"
        fkey = f"{_file_hash(back_p)}|{sc_tag}|q{q}a{aq}m4|{OUT_SIZE}"
        idx_path = out / "_index.json"
        idx = {} if force else _load_json(idx_path, {})
        todo = [(n, gidx.get(n, "x") + "|" + fkey) for n in sorted(names)
                if (only and n in only) or (not only and not (idx.get(n) == gidx.get(n, "x") + "|" + fkey and (out / f"{n}.webp").exists()))]
        _clean(out, set(names))
        tag = f"{flavor}/{shape}"
        print(f"{tag}: {len(names)} icons, {len(todo)} to composite ({OUT_SIZE}px q{q}/a{aq})", flush=True)
        if todo:
            per = 200
            jobs = [(flavor, shape, todo[i:i + per], q, aq) for i in range(0, len(todo), per)]
            done = 0
            with ProcessPoolExecutor(max_workers=min(max(workers, 12), len(jobs))) as ex:
                for res in ex.map(_composite_job, jobs):
                    idx.update(dict(res))
                    done += len(res)
                    if done % 4000 < per or done == len(todo):
                        print(f"  {tag} {done}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
        idx = {n: k for n, k in idx.items() if n in names}
        idx_path.write_text(json.dumps(idx, indent=0, sort_keys=True), encoding="utf-8")
        tot = sum((out / f"{n}.webp").stat().st_size for n in names)
        print(f"{tag}: {tot / 1e6:.1f} MB, avg {tot / max(1, len(names)) / 1024:.2f} KB", flush=True)
    print(f"render done in {time.time() - t0:.0f}s")


# ---------------------------------------------------------------- preview

def make_preview(sections, flavor, path, cols=16, shape="squircle"):
    from PIL import ImageDraw, ImageFont
    cell = 132
    src_dir = out_dir(flavor, shape)
    try:
        font = ImageFont.truetype("arial.ttf", 10)
        hfont = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font = hfont = ImageFont.load_default()
    height = sum(40 + ((len(s) + cols - 1) // cols) * cell for _, s in sections)
    img = Image.new("RGB", (cols * cell, height), "#1E2026")
    d = ImageDraw.Draw(img)
    y0 = 0
    for title, names in sections:
        d.text((12, y0 + 8), title, fill="#FFFFFF", font=hfont)
        y0 += 40
        for i, n in enumerate(names):
            f = src_dir / f"{n}.webp"
            if not f.exists():
                continue
            ic = Image.open(f).convert("RGBA").resize((96, 96), Image.LANCZOS)
            x, y = (i % cols) * cell + 18, y0 + (i // cols) * cell + 8
            img.paste(ic, (x, y), ic)
            d.text((x + 48, y + 106), n[:22], fill="#E6E6E6", font=font, anchor="ma")
        y0 += ((len(names) + cols - 1) // cols) * cell
    img.save(path)
    print("preview", path, img.size)


def previews(final, target_sets):
    if ("personal", "squircle") in target_sets:
        dev = sorted({r["drawable"] for r in final if r.get("device")})
        rest = sorted(target_sets[("personal", "squircle")] - set(dev))
        rnd = sorted(random.Random(8).sample(rest, min(300, len(rest))))
        make_preview([(f"Device icons ({len(dev)})", dev),
                      (f"Random {len(rnd)} of {len(target_sets[('personal', 'squircle')])} icons", rnd)],
                     "personal", BUILD / "preview_device.png")
    if ("public", "squircle") in target_sets:
        pub = sorted(target_sets[("public", "squircle")])
        rnd = sorted(random.Random(8).sample(pub, min(300, len(pub))))
        make_preview([(f"Random {len(rnd)} of {len(pub)} icons", rnd)], "public", BUILD / "preview_public.png", cols=20)
    if ("public", "circle") in target_sets:
        pub_c = sorted(target_sets[("public", "circle")])
        rnd = sorted(random.Random(8).sample(pub_c, min(300, len(pub_c))))
        make_preview([(f"Random {len(rnd)} of {len(pub_c)} circle icons", rnd)],
                     "public", BUILD / "preview_public_circle.png", cols=20, shape="circle")


def main():
    args = sys.argv[1:]
    scratch = DEFAULT_SCRATCH
    flavor_arg, shape_arg, workers, force, only = "auto", "squircle", 8, False, set()
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--workers":
            workers = int(args[i + 1]); i += 1
        elif a == "--flavor":
            flavor_arg = args[i + 1]; i += 1
        elif a == "--shape":
            shape_arg = args[i + 1]; i += 1
        elif a == "--force":
            force = True
        elif Path(a).is_dir():
            scratch = Path(a)
        else:
            only.add(a)
        i += 1

    if shape_arg == "both":
        target_shapes = list(SHAPES)
    elif shape_arg in SHAPES:
        target_shapes = [shape_arg]
    else:
        raise SystemExit(f"unknown shape: {shape_arg} (expected squircle|circle|both)")

    if flavor_arg == "auto":
        target_flavors = [f for f in ("personal", "public") if tile_paths(f, target_shapes[0])[0].exists()]
        if not target_flavors:
            raise SystemExit("no glass background tiles found; run python tools/make_glass.py custom/glass 432")
    elif flavor_arg == "both":
        target_flavors = ["personal", "public"]
    else:
        if flavor_arg not in FLAVORS:
            raise SystemExit(f"unknown flavor: {flavor_arg}")
        target_flavors = [flavor_arg]

    for f in target_flavors:
        for sh in target_shapes:
            bp, _ = tile_paths(f, sh)
            if not bp.exists():
                raise SystemExit(f"missing background tile for {f}/{sh}: {bp}")

    final, used, calendars = assemble(scratch)
    used_names = set(used)
    flavor_map = {f: flavor_drawables(final, calendars, used_names, f) for f in target_flavors}
    target_sets = {(f, sh): flavor_map[f] for f in target_flavors for sh in target_shapes}
    needed_glyphs = {n: used[n] for n in set().union(*target_sets.values())}
    summary = ", ".join(f"{f}/{sh} {len(select(final, f))}c/{len(names)}d" for (f, sh), names in target_sets.items())
    print(f"assembled: {len(final)} components, {len(used)} drawables, {len(calendars)} calendars, "
          f"{sum(r['device'] for r in final)} device, {sum(r['private'] for r in final)} private; "
          f"targets: {summary}", flush=True)
    render_all(needed_glyphs, target_sets, workers, force, only)
    previews(final, target_sets)


if __name__ == "__main__":
    main()
