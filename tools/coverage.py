"""Coverage builder: Lawnicons + Arcticons -> build/catalog.json.

Subcommands
  python tools/coverage.py convert [--stroke W] [--limit N] [names...]
      Arcticons icons/white/*.svg (48x48, CSS-styled thin white strokes) ->
      build/arcticons192/<name>.svg in our glyph format: 192x192, explicit
      black strokes (#000), round caps/joins, fill none (filled dots -> #000).
      Standard Arcticons outer frames (full-size circle / rounded square) are
      removed when the rest of the drawing sits clearly inside them, and the
      remaining content is refitted to the Lawnicons glyph box (22..170).
      Stroke width is set in final 192-space units (default 10) independent of
      the refit scale.
  python tools/coverage.py catalog [--max-drawables N] [--no-extra]
      Merge Lawnicons (all svgs + appfilter items/calendars), Arcticons (fallback),
      and any build/extra_sources/*.json (other open packs, extra_mappings, dynamic
      calendars) into build/catalog.json, deduplicating identical SVGs and keeping
      unique drawables safely under Android's 65,535 resource limit.

Sources are read from env COVERAGE_SCRATCH / NI_SCRATCH (default: ./work).
"""
import hashlib
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(os.environ.get("COVERAGE_SCRATCH") or os.environ.get("NI_SCRATCH") or (ROOT / "work"))
LAWN = SCRATCH / "lawn" / "lawnicons-develop"
ARC = SCRATCH / "arc" / "Arcticons-main"
OUT192 = ROOT / "build" / "arcticons192"
EXTRA_SOURCES = ROOT / "build" / "extra_sources"
CATALOG = ROOT / "build" / "catalog.json"
STROKES_JSON = ROOT / "third_party" / "arcticons_strokes.json"  # per-glyph stroke from `tune`
MAX_CATALOG_DRAWABLES = 62000  # headroom under Android aapt2's 65,535 drawable hard limit for custom/system icons
EXTRA_ORDER = ("oem_systems.json", "root_lsp.json", "packs.json")

STROKE = 11.0         # visual stroke width in 192-space (Lawnicons uses 12; 11 matches Lawnicons bold weight)
BOX = (22.0, 170.0)   # Lawnicons geometry box
MAX_UPSCALE = 1.45    # limit when refitting content after frame removal

SVGNS = "http://www.w3.org/2000/svg"
SHAPES = {"path", "line", "polyline", "polygon", "circle", "ellipse", "rect"}
GEOM = {"d", "points", "x", "y", "width", "height", "rx", "ry", "cx", "cy", "r",
        "x1", "y1", "x2", "y2", "transform", "fill-rule", "clip-rule"}
INHERIT = {"fill", "stroke", "stroke-width", "fill-rule", "stroke-dasharray",
           "fill-opacity", "stroke-opacity", "stroke-linecap", "stroke-linejoin", "visibility", "display"}


# ---------------------------------------------------------------- conversion

def _local(tag):
    return tag.split("}", 1)[-1] if isinstance(tag, str) else ""


def _parse_css(root):
    rules = {}
    for st in root.iter():
        if _local(st.tag) != "style" or not st.text:
            continue
        css = re.sub(r"/\*.*?\*/", "", st.text, flags=re.S)
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", css):
            props = _decl(body)
            for s in sel.split(","):
                s = s.strip()
                if s.startswith("."):
                    rules.setdefault(s[1:], {}).update(props)
                elif s:
                    rules.setdefault("tag:" + s, {}).update(props)
    return rules


def _decl(body):
    out = {}
    for p in body.split(";"):
        if ":" in p:
            k, v = p.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def _num(v, default=None):
    if v is None:
        return default
    m = re.match(r"\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)", str(v), re.I)
    return float(m.group(1)) if m else default


_NAMED = {"white": (255, 255, 255), "black": (0, 0, 0)}


def _light(color):
    """True when a colour would be visible as a white line on the dark Arcticons background."""
    if color is None:
        return False
    c = color.strip().lower()
    if c in ("none", "transparent", ""):
        return False
    if c in _NAMED:
        r, g, b = _NAMED[c]
    elif c.startswith("#"):
        h = c[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h[:3])
        try:
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        except ValueError:
            return True
    elif c.startswith("rgb"):
        nums = [float(x) for x in re.findall(r"[\d.]+", c)[:3]]
        r, g, b = (nums + [255, 255, 255])[:3]
    elif c.startswith("url("):
        return False
    else:
        return True
    return (0.299 * r + 0.587 * g + 0.114 * b) > 110


def _resolve(el, rules, inherited, out, sw_scale):
    """Walk the tree, return list of serialized shape/group strings with explicit attributes."""
    tag = _local(el.tag)
    if tag in ("defs", "style", "title", "desc", "metadata", "clipPath", "mask", "symbol", "pattern") or not tag:
        return
    props = dict(inherited)
    props.pop("opacity", None)
    props.update(rules.get("tag:" + tag, {}))
    for cls in (el.get("class") or "").split():
        props.update(rules.get(cls, {}))
    for k in INHERIT | {"opacity"}:
        if el.get(k) is not None:
            props[k] = el.get(k)
    if el.get("style"):
        props.update(_decl(el.get("style")))
    if props.get("display") == "none" or props.get("visibility") == "hidden" or _num(props.get("opacity"), 1) < 0.05:
        return
    if tag in ("svg", "g", "a"):
        kids = []
        for ch in el:
            _resolve(ch, rules, {k: v for k, v in props.items() if k in INHERIT}, kids, sw_scale)
        if not kids:
            return
        tr = el.get("transform") if tag != "svg" else None
        if tr:
            out.append({"group": tr, "kids": kids})
        else:
            out.extend(kids)
        return
    if tag not in SHAPES:
        return
    sw = _num(props.get("stroke-width"), 1.0)
    stroke = _light(props.get("stroke")) and sw > 0 and _num(props.get("stroke-opacity"), 1) > 0.05
    fill = _light(props.get("fill")) and _num(props.get("fill-opacity"), 1) > 0.05
    if not stroke and not fill:
        return
    attrs = {k: el.get(k) for k in GEOM if el.get(k) is not None}
    if "fill-rule" in props:
        attrs["fill-rule"] = props["fill-rule"]
    attrs["fill"] = "#000" if fill else "none"
    if stroke:
        attrs["stroke"] = "#000"
        attrs["sw_rel"] = sw  # relative to Arcticons' default 1px
        da = props.get("stroke-dasharray")
        if da and da != "none":
            attrs["stroke-dasharray"] = da
    else:
        attrs["stroke"] = "none"
    out.append({"tag": tag, "attrs": attrs})


def _ser(items, sw_px_local):
    parts = []
    for it in items:
        if "group" in it:
            parts.append(f'<g transform="{it["group"]}">{_ser(it["kids"], sw_px_local)}</g>')
            continue
        a = dict(it["attrs"])
        rel = a.pop("sw_rel", None)
        if rel is not None:
            # thin Arcticons details (<1px) stay a bit thinner, thick ones a bit thicker
            a["stroke-width"] = f"{sw_px_local * (rel ** 0.5):.3f}"
        s = " ".join(f'{k}="{v}"' for k, v in a.items())
        parts.append(f"<{it['tag']} {s}/>")
    return "".join(parts)


def _bbox(items, vb):
    """Geometry bbox of serialized items (in viewBox units) using svgelements."""
    import svgelements as se
    body = _ser(items, 1.0)
    txt = f'<svg xmlns="{SVGNS}" width="{vb[2]}" height="{vb[3]}" viewBox="{" ".join(map(str, vb))}">{body}</svg>'
    try:
        s = se.SVG.parse(_io(txt), reify=True)
        return s.bbox(with_stroke=False)
    except Exception:
        return None


def _io(txt):
    import io
    return io.StringIO(txt)


def _is_frame(item, vb):
    if "group" in item:
        return False
    tag, a = item["tag"], item["attrs"]
    if a.get("fill") != "none":
        return False
    bb = _bbox([item], vb)
    if not bb:
        return False
    x0, y0, x1, y1 = bb
    w, h = vb[2], vb[3]
    big = (x1 - x0) > 0.72 * w and (y1 - y0) > 0.72 * h
    centered = abs((x0 + x1) / 2 - (vb[0] + w / 2)) < 0.06 * w and abs((y0 + y1) / 2 - (vb[1] + h / 2)) < 0.06 * h
    if not (big and centered):
        return False
    if tag in ("circle", "ellipse", "rect"):
        return True
    if tag == "path":
        d = a.get("d", "")
        return d.strip()[-1:].lower() == "z" and len(re.findall(r"[mM]", d)) == 1
    if tag == "polygon":
        return True
    return False


def convert_text(txt, stroke=STROKE):
    root = etree.fromstring(txt.encode("utf-8"), parser=etree.XMLParser(recover=True, remove_comments=True, huge_tree=True))
    vbs = root.get("viewBox") or root.get("viewbox")
    if vbs:
        vb = [float(x) for x in re.split(r"[\s,]+", vbs.strip())[:4]]
    else:
        vb = [0.0, 0.0, _num(root.get("width"), 48.0), _num(root.get("height"), 48.0)]
    rules = _parse_css(root)
    items = []
    _resolve(root, rules, {"fill": "black"} if False else {}, items, 1.0)
    if not items:
        return None, {}
    info = {"frame": False}
    # frame removal
    frames = [i for i, it in enumerate(items) if _is_frame(it, vb)]
    scale = 192.0 / max(vb[2], vb[3])
    tx = -vb[0] * scale + (192 - vb[2] * scale) / 2
    ty = -vb[1] * scale + (192 - vb[3] * scale) / 2
    if frames:
        rest = [it for i, it in enumerate(items) if i not in frames]
        fb = _bbox([items[frames[0]]], vb)
        cb = _bbox(rest, vb) if rest else None
        if rest and fb and cb:
            m = 0.04 * vb[2]
            inside = cb[0] > fb[0] + m and cb[1] > fb[1] + m and cb[2] < fb[2] - m and cb[3] < fb[3] - m
            fw, fh = fb[2] - fb[0], fb[3] - fb[1]
            cw0, ch0 = cb[2] - cb[0], cb[3] - cb[1]
            # keep the frame when the inner drawing is a sparse mark (a bar, a smile, two dots):
            # without its frame such a glyph would be unrecognisable
            substantial = min(cw0 / fw, ch0 / fh) >= 0.3 and max(cw0 / fw, ch0 / fh) >= 0.5
            if inside and substantial:
                items = rest
                info["frame"] = True
                cw, ch = cb[2] - cb[0], cb[3] - cb[1]
                target = BOX[1] - BOX[0]
                base = 192.0 / 48.0 * (vb[2] / max(vb[2], vb[3])) if False else scale
                s = min(target / max(cw, ch, 1e-6), base * MAX_UPSCALE)
                scale = s
                tx = 96 - (cb[0] + cw / 2) * s
                ty = 96 - (cb[1] + ch / 2) * s
    sw_local = stroke / scale
    body = _ser(items, sw_local)
    svg = (f'<svg xmlns="{SVGNS}" width="192" height="192" viewBox="0 0 192 192" fill="none">'
           f'<g transform="translate({tx:.3f} {ty:.3f}) scale({scale:.5f})" stroke-linecap="round" stroke-linejoin="round">'
           f'{body}</g></svg>')
    return svg, info


def _convert_one(args):
    src, dst, stroke = args
    try:
        txt = Path(src).read_text(encoding="utf-8", errors="replace")
        svg, info = convert_text(txt, stroke)
        if svg is None:
            return src, "empty"
        Path(dst).write_text(svg, encoding="utf-8")
        return src, "frame" if info.get("frame") else "ok"
    except Exception as e:  # noqa: BLE001
        return src, f"error {type(e).__name__}: {e}"


def cmd_convert(argv):
    stroke, limit, names, out = STROKE, None, [], OUT192
    i = 0
    while i < len(argv):
        if argv[i] == "--stroke":
            stroke = float(argv[i + 1]); i += 1
        elif argv[i] == "--limit":
            limit = int(argv[i + 1]); i += 1
        elif argv[i] == "--out":
            out = Path(argv[i + 1]); i += 1
        else:
            names.append(argv[i])
        i += 1
    out.mkdir(parents=True, exist_ok=True)
    src = ARC / "icons" / "white"
    files = [src / f"{n}.svg" for n in names] if names else sorted(src.glob("*.svg"))
    if limit:
        files = files[:limit]
    tuned = {}
    if stroke == STROKE and STROKES_JSON.exists():
        tuned = json.loads(STROKES_JSON.read_text(encoding="utf-8"))
    jobs = [(str(f), str(out / f.name), tuned.get(f.stem, stroke)) for f in files]
    stats = {}
    errors = []
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        for s, r in ex.map(_convert_one, jobs, chunksize=64):
            k = r.split()[0]
            stats[k] = stats.get(k, 0) + 1
            if k in ("error", "empty"):
                errors.append(f"{Path(s).name}: {r}")
    print("convert", stats, "->", out)
    if errors:
        (out / "_errors.txt").write_text("\n".join(errors), encoding="utf-8")


# ---------------------------------------------------------------- adaptive stroke

TUNE_STEPS = (11.0, 9.0, 7.5)
TUNE_PX = 128
TUNE_GRID = 10


def _stroke_length(svg_text):
    """Total length (192 space) of stroked geometry."""
    import io
    import svgelements as se
    s = se.SVG.parse(io.StringIO(svg_text), reify=True)
    total = 0.0
    for e in s.elements():
        if isinstance(e, se.Shape) and e.stroke is not None and e.stroke.value is not None and (e.stroke_width or 0) > 0:
            try:
                total += se.Path(e).length(error=1e-2)
            except Exception:  # noqa: BLE001
                pass
    return total


DIL = 1.6        # strokes closer than (DIL-1)*w merge after the wobble filter + downscale
HAIR = 0.3       # near-zero stroke: measures filled area only


def _tune_prep(src):
    txt = Path(src).read_text(encoding="utf-8", errors="replace")
    vers = {}
    for w in TUNE_STEPS + (HAIR,):
        svg, _ = convert_text(txt, w * DIL if w != HAIR else HAIR)
        if svg is None:
            return Path(src).stem, None, None
        vers[w] = svg
    try:
        L = _stroke_length(vers[TUNE_STEPS[0]])
    except Exception:  # noqa: BLE001
        L = 0.0
    return Path(src).stem, L, vers


def _scale_sw(svg, f=None, fixed=None):
    def rep(m):
        v = float(m.group(1))
        return f'stroke-width="{fixed if fixed is not None else v * f:.3f}"'
    return re.sub(r'stroke-width="([\d.]+)"', rep, svg)


def cmd_tune(argv):
    """Pick a per-glyph stroke so dense Arcticons do not clump.

    Clumping = strokes running into each other (or nearly: the ink filter wobbles lines and the
    launcher shows the icon at ~100 px).  For each candidate stroke w the glyph is rasterised with
    strokes dilated to DIL*w; separation ratio r(w) = (ink - filled area) / (length * DIL*w).
    Strokes that touch at the dilated width lower r.  The threshold is the 10th percentile of r for
    Lawnicons at their native widths (also dilated), i.e. Arcticons may be as tight as the tighter
    Lawnicons but no tighter.  The largest step passing the threshold wins, else the thinnest step.
    """
    import io
    from PIL import Image
    from playwright.sync_api import sync_playwright
    import numpy as np

    min_len = float(argv[0]) if argv else 500.0
    files = sorted((ARC / "icons" / "white").glob("*.svg"))
    lawn = sorted((LAWN / "svgs").glob("*.svg"))[::20]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        prepped = [p for p in ex.map(_tune_prep, map(str, files), chunksize=64) if p[1] and p[1] >= min_len]
        lawn_len = list(ex.map(_lawn_len, map(str, lawn), chunksize=32))
    print(f"tune: {len(prepped)} glyphs with stroke length >= {min_len}")

    def render(svgs):
        res = []
        per = TUNE_GRID * TUNE_GRID
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": TUNE_GRID * TUNE_PX, "height": TUNE_GRID * TUNE_PX})
            for k in range(0, len(svgs), per):
                chunk = svgs[k:k + per]
                body = "".join(
                    re.sub(r"<svg ", f'<svg style="position:absolute;left:{(i % TUNE_GRID) * TUNE_PX}px;'
                                     f'top:{(i // TUNE_GRID) * TUNE_PX}px" ',
                           s.replace('width="192" height="192"', f'width="{TUNE_PX}" height="{TUNE_PX}"'), count=1)
                    for i, s in enumerate(chunk))
                pg.set_content(f'<html><body style="margin:0;background:#fff;position:relative">{body}</body></html>')
                im = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert("L"), dtype=np.float32)
                for i in range(len(chunk)):
                    x, y = (i % TUNE_GRID) * TUNE_PX, (i // TUNE_GRID) * TUNE_PX
                    cell = im[y:y + TUNE_PX, x:x + TUNE_PX]
                    res.append(float((255.0 - cell).sum() / 255.0))
            b.close()
        return res

    sc = (TUNE_PX / 192.0) ** 2
    lawn_d, lawn_h = [], []
    for f in map(str, lawn):
        t = Path(f).read_text(encoding="utf-8")
        if "viewBox" not in t:
            t = t.replace("<svg ", '<svg viewBox="0 0 192 192" ', 1)
        lawn_d.append(_scale_sw(t, f=DIL))
        lawn_h.append(_scale_sw(t, fixed=HAIR))
    la, lh = render(lawn_d), render(lawn_h)
    lr = sorted((a - h) / (L * 12.0 * DIL * sc) for a, h, L in zip(la, lh, lawn_len) if L > 0)
    thr = lr[len(lr) // 10]
    print(f"lawnicons separation ratio p10={thr:.3f} p50={lr[len(lr) // 2]:.3f}")
    flat, idx = [], []
    for n, L, vers in prepped:
        for w, s in vers.items():
            flat.append(s); idx.append((n, L, w))
    areas = render(flat)
    raw = {}
    for (n, L, w), a in zip(idx, areas):
        raw.setdefault(n, {"L": L})[w] = a
    ratio, strokes, dist = {}, {}, {}
    for n, d in raw.items():
        L = d["L"]
        rs = {w: (d[w] - d[HAIR]) / (L * w * DIL * sc) for w in TUNE_STEPS}
        ratio[n] = rs
        pick = None
        for w in TUNE_STEPS:
            if rs[w] >= thr:
                pick = w
                break
        if pick is None:
            # nothing passes: thin only when thinning actually separates the strokes
            # (coincident/overlapping geometry gives a low ratio at every width)
            best = max(TUNE_STEPS, key=lambda w: rs[w])
            pick = best if rs[best] - rs[TUNE_STEPS[0]] >= 0.03 else TUNE_STEPS[0]
        if pick != STROKE:
            strokes[n] = pick
        dist[pick] = dist.get(pick, 0) + 1
    STROKES_JSON.parent.mkdir(parents=True, exist_ok=True)
    STROKES_JSON.write_text(json.dumps(dict(sorted(strokes.items())), indent=0), encoding="utf-8")
    (ROOT / "build" / "arcticons_tune.json").write_text(json.dumps({"threshold": thr, "ratio": ratio}), encoding="utf-8")
    print("tune: stroke distribution", dist, "->", STROKES_JSON)


def _lawn_len(p):
    try:
        return _stroke_length(Path(p).read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return 0.0


# ---------------------------------------------------------------- catalog

COMP_RE = re.compile(r"^ComponentInfo\{([^/{}\s]+)/([^/{}\s]+)\}$")
RES_RE = re.compile(r"^[a-z][a-z0-9_]*$")
RESERVED_NAMES = {"iconback", "iconmask", "iconupon", "ic_pack", "generic_app"}


def _items(appfilter):
    tree = etree.parse(str(appfilter), etree.XMLParser(recover=True, remove_comments=True))
    for e in tree.getroot().iter("item"):
        c, d = (e.get("component") or "").strip(), (e.get("drawable") or "").strip()
        if c and d:
            yield c, d, e.get("name")


def _calendars(appfilter):
    tree = etree.parse(str(appfilter), etree.XMLParser(recover=True, remove_comments=True))
    for e in tree.getroot().iter("calendar"):
        c, p = (e.get("component") or "").strip(), (e.get("prefix") or "").strip()
        if c and p:
            yield c, p, e.get("name")


def _norm_comp(c):
    if not isinstance(c, str):
        return None
    c = c.strip()
    if c.startswith("ComponentInfo{{"):
        c = "ComponentInfo{" + c[len("ComponentInfo{{"):]
    m = COMP_RE.match(c)
    if not m:
        return None
    pkg, act = m.group(1), m.group(2)
    if act.startswith("."):
        act = pkg + act
    return f"ComponentInfo{{{pkg}/{act}}}"


def _comp_pkg(c):
    m = COMP_RE.match(c)
    return m.group(1) if m else None


def _res_name(n):
    n = re.sub(r"[^a-z0-9_]", "_", str(n).lower())
    n = re.sub(r"_+", "_", n).strip("_") or "icon"
    if not n[0].isalpha():
        n = "a_" + n
    return n


JAVA_KW = {"abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const", "continue",
           "default", "do", "double", "else", "enum", "extends", "final", "finally", "float", "for", "goto", "if",
           "implements", "import", "instanceof", "int", "interface", "long", "native", "new", "package", "private",
           "protected", "public", "return", "short", "static", "strictfp", "super", "switch", "synchronized", "this",
           "throw", "throws", "transient", "try", "void", "volatile", "while", "true", "false", "null"}


def _private_packages():
    custom = ROOT / "custom"
    priv = set()
    pf = custom / "overrides_private.json"
    if pf.exists():
        priv |= set(json.loads(pf.read_text(encoding="utf-8")).keys())
    for fname in ("overrides.json", "extra_components.json"):
        f = custom / fname
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(data, list):
            data = {e.get("component", ""): e.get("drawable") for e in data}
        for k, v in data.items():
            if v == "generic_player":
                priv.add(_comp_pkg(k) or k)
    return priv


def _custom_state():
    """Return (custom_svg_stems, custom_json_referenced_drawables) excluding private overrides."""
    custom = ROOT / "custom"
    svgs = {p.stem for p in custom.glob("*.svg")} if custom.exists() else set()
    refs = set()
    if custom.exists():
        for f in sorted(custom.glob("*.json")):
            if f.name == "overrides_private.json":
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(data, list):
                vals = [e.get("drawable") for e in data if isinstance(e, dict)]
            elif isinstance(data, dict):
                vals = [v for k, v in data.items() if not str(k).startswith("_") and isinstance(v, str)]
            else:
                vals = []
            for v in vals:
                if v:
                    refs.add(v.replace("-", "_"))
    return svgs, refs


def _extra_source_files():
    if not EXTRA_SOURCES.exists():
        return []
    files = {p.name: p for p in EXTRA_SOURCES.glob("*.json")}
    ordered = [files.pop(name) for name in EXTRA_ORDER if name in files]
    ordered += [files[name] for name in sorted(files)]
    return ordered


def _iter_cal_entries(raw):
    if isinstance(raw, list):
        for e in raw:
            if isinstance(e, dict) and e.get("component") and e.get("prefix"):
                yield e["component"], e["prefix"], e.get("name")
    elif isinstance(raw, dict):
        for c, val in raw.items():
            if str(c).startswith("_"):
                continue
            if isinstance(val, str):
                yield c, val, None
            elif isinstance(val, dict) and val.get("prefix"):
                yield c, val["prefix"], val.get("name")


def _norm_svg_hash(item):
    d, svg_path = item
    raw = Path(svg_path).read_text(encoding="utf-8", errors="replace")
    s = re.sub(r"<\?xml[^>]*\?>", "", raw)
    s = re.sub(r'\s+id="[^"]*"', "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return d, hashlib.sha256(s.encode("utf-8")).hexdigest()


def _valid_svg_file(p):
    try:
        path = Path(p)
        if not path.is_file() or path.stat().st_size == 0:
            return False
        head = path.read_text(encoding="utf-8", errors="replace")[:512]
        return "<svg" in head.lower()
    except OSError:
        return False


def cmd_catalog(argv):
    max_drawables = MAX_CATALOG_DRAWABLES
    use_extra = True
    i = 0
    while i < len(argv):
        if argv[i] == "--max-drawables":
            max_drawables = int(argv[i + 1]); i += 2
        elif argv[i] == "--no-extra":
            use_extra = False; i += 1
        else:
            i += 1

    private_pkgs = _private_packages()
    custom_svgs, custom_refs = _custom_state()

    icons, comps, names = {}, {}, {}
    rank = {}  # drawable -> priority rank (0=lawnicons, 1=arcticons, 2+=extra packs)
    used_names = set(RESERVED_NAMES)

    def take(name, avoid=()):
        base = _res_name(name)
        if base in JAVA_KW or base in RESERVED_NAMES:
            base += "_icon"
        n, k = base, 2
        while n in used_names or n in avoid:
            n, k = f"{base}_{k}", k + 1
        used_names.add(n)
        return n

    # --- 1. Lawnicons (rank 0, highest priority)
    lawn_svgs = {p.stem: p for p in (LAWN / "svgs").glob("*.svg")}
    lawn_map = {}      # stem -> canonical drawable name (pre-assigned for stable naming)
    lawn_by_canon = {} # canonical drawable name -> stem
    for stem in sorted(lawn_svgs):
        d = take(stem)
        lawn_map[stem] = d
        lawn_by_canon[d] = stem

    def use_lawn(stem):
        d = lawn_map[stem]
        if d not in icons:
            icons[d] = {"svg": str(lawn_svgs[stem]), "source": "lawnicons"}
            rank[d] = 0
        return d

    # Track per-package Lawnicons drawables so single-drawable Lawnicons packages never get
    # hijacked by secondary Arcticons / extra-pack activities (e.g. ReactivateActivity, IconChangeAliasId*).
    lawn_pkg_drawables = {}  # pkg -> set of canonical Lawnicons drawables
    n_lawn_items = 0
    for c, d, name in _items(LAWN / "app" / "assets" / "appfilter.xml"):
        c = _norm_comp(c)
        if not c or _comp_pkg(c) in private_pkgs or d not in lawn_map or c in comps:
            continue
        nd = use_lawn(d)
        comps[c] = nd
        lawn_pkg_drawables.setdefault(_comp_pkg(c), set()).add(nd)
        n_lawn_items += 1
        if name:
            names.setdefault(nd, name)

    # Single-drawable Lawnicons packages get strict package-level Lawnicons priority.
    # Multi-drawable Lawnicons packages (e.g. Settings/Contacts/Google/Shortcuts) stay component-exact,
    # EXCEPT well-known single-brand apps where Lawnicons only has extra mod/alt aliases.
    MULTI_PKG_CANONICAL = {
        "org.telegram.messenger": "telegram",
        "org.telegram.messenger.web": "telegram",
        "com.google.android.youtube": "youtube",
        "com.spotify.music": "spotify",
        "com.ss.android.ugc.aweme": "tiktok",
        "com.zhiliaoapp.musically": "tiktok",
        "com.miHoYo.Yuanshen": "genshin_impact",
        "tv.danmaku.bili": "bilibili",
        "com.openai.chatgpt": "chatgpt",
        "com.snapchat.android": "snapchat",
        "com.facebook.lite": "facebook_lite",
        "com.roblox.client": "roblox",
        "org.mozilla.firefox": "firefox",
        "ch.protonmail.android": "proton_mail",
        "ch.protonvpn.android": "proton_vpn",
    }
    lawn_canon_pkg = {}  # pkg -> canonical Lawnicons drawable
    for pkg, ds in lawn_pkg_drawables.items():
        if len(ds) == 1:
            lawn_canon_pkg[pkg] = next(iter(ds))
        elif pkg in MULTI_PKG_CANONICAL and MULTI_PKG_CANONICAL[pkg] in ds:
            lawn_canon_pkg[pkg] = MULTI_PKG_CANONICAL[pkg]

    # --- 2. Arcticons (rank 1: assets/appfilter.xml + newicons/appfilter.xml)
    arc_svgs = {p.stem: p for p in OUT192.glob("*.svg")}
    arc_map = {}  # stem -> canonical drawable name

    def use_arc(stem):
        if stem not in arc_map:
            nd = take(stem)
            arc_map[stem] = nd
            icons[nd] = {"svg": str(arc_svgs[stem]), "source": "arcticons"}
            rank[nd] = 1
        return arc_map[stem]

    # Map replaced Arcticons drawable names (e.g. `iqiyi_2`, `xianyu`, `winlator_2`) to their
    # winning Lawnicons canonical drawable so extra_mappings & custom JSON references never break!
    replaced_arc_to_lawn = {}  # old arc drawable name / stem -> canonical Lawnicons drawable
    n_arc_comp = 0
    n_lawn_pkg_enforced = 0
    arc_files = [ARC / "app" / "src" / "main" / "assets" / "appfilter.xml", ARC / "newicons" / "appfilter.xml"]
    for af in arc_files:
        if not af.exists():
            continue
        for c, d, name in _items(af):
            c = _norm_comp(c)
            if not c or _comp_pkg(c) in private_pkgs or c in comps or d not in arc_svgs:
                continue
            pkg = _comp_pkg(c)
            if pkg in lawn_canon_pkg:
                # Package already has a canonical Lawnicons glyph: keep the component mapped to Lawnicons
                canon = lawn_canon_pkg[pkg]
                comps[c] = canon
                replaced_arc_to_lawn.setdefault(d, canon)
                base_d = _res_name(d)
                replaced_arc_to_lawn.setdefault(base_d, canon)
                replaced_arc_to_lawn.setdefault(f"{base_d}_2", canon)
                n_lawn_pkg_enforced += 1
                continue
            nd = use_arc(d)
            comps[c] = nd
            n_arc_comp += 1
            if name:
                names.setdefault(nd, name)

    # --- 3. Load build/extra_sources/*.json
    extra_blobs = []
    if use_extra:
        for p in _extra_source_files():
            try:
                blob = json.loads(p.read_text(encoding="utf-8"))
                extra_blobs.append((p.name, blob))
            except Exception as e:  # noqa: BLE001
                print(f"WARN: skipping unreadable extra source {p}: {e}")

    def resolve_base(target):
        if not isinstance(target, str) or not target:
            return None
        t = target.strip().replace("-", "_")
        if t in icons:
            return t
        if t in lawn_map:
            return use_lawn(t)
        if t in lawn_by_canon:
            return use_lawn(lawn_by_canon[t])
        if t in replaced_arc_to_lawn:
            return replaced_arc_to_lawn[t]
        # Fallback: strip Arcticons collision suffixes (_2, _2_2) if the base Lawnicons drawable exists
        t_strip = re.sub(r"(?:_2)+$", "", t)
        if t_strip != t:
            if t_strip in icons:
                return t_strip
            if t_strip in lawn_map:
                return use_lawn(t_strip)
            if t_strip in lawn_by_canon:
                return use_lawn(lawn_by_canon[t_strip])
        if t in arc_map:
            return arc_map[t]
        if t in arc_svgs:
            return use_arc(t)
        return None

    # 3a. extra_mappings targeting existing Lawnicons/Arcticons drawables (wins over new packs)
    deferred_mappings = []
    n_extra_map_base = 0
    for fname, blob in extra_blobs:
        em = blob.get("extra_mappings") or blob.get("mappings") or {}
        if isinstance(em, list):
            em = {e.get("component", ""): e.get("drawable") for e in em if isinstance(e, dict)}
        for c, target in em.items():
            c = _norm_comp(c)
            if not c or _comp_pkg(c) in private_pkgs or c in comps:
                continue
            pkg = _comp_pkg(c)
            if pkg in lawn_canon_pkg:
                comps[c] = lawn_canon_pkg[pkg]
                n_lawn_pkg_enforced += 1
                n_extra_map_base += 1
                continue
            hit = resolve_base(target)
            if hit:
                comps[c] = hit
                n_extra_map_base += 1
            else:
                deferred_mappings.append((fname, c, target))

    # 3b. New icons + components from open-source packs in build/extra_sources/*.json (rank 2+)
    extra_icon_map = {}  # original drawable name -> canonical drawable name (first-seen)
    n_extra_pack_comp = 0
    n_extra_bad_svg = 0
    for idx, (fname, blob) in enumerate(extra_blobs, start=2):
        src_icons = blob.get("icons") or {}
        src_comps = blob.get("components") or {}
        src_names = blob.get("names") or {}
        local_map = {}
        for c, d in src_comps.items():
            c = _norm_comp(c)
            if not c or _comp_pkg(c) in private_pkgs or c in comps or not isinstance(d, str):
                continue
            pkg = _comp_pkg(c)
            if pkg in lawn_canon_pkg:
                comps[c] = lawn_canon_pkg[pkg]
                n_lawn_pkg_enforced += 1
                n_extra_pack_comp += 1
                continue
            if d in src_icons:
                if d not in local_map:
                    info = src_icons[d]
                    svg_raw = info.get("svg") if isinstance(info, dict) else None
                    svg_p = (Path(svg_raw) if Path(svg_raw).is_absolute() else ROOT / svg_raw) if svg_raw else None
                    src_tag = (info.get("source") if isinstance(info, dict) else None) or Path(fname).stem
                    if not svg_p or not _valid_svg_file(svg_p):
                        n_extra_bad_svg += 1
                        local_map[d] = None
                        continue
                    nd = take(d, avoid=custom_svgs)
                    local_map[d] = nd
                    extra_icon_map.setdefault(d, nd)
                    icons[nd] = {"svg": str(svg_p.resolve()), "source": src_tag}
                    rank[nd] = idx
                    lbl = (info.get("name") if isinstance(info, dict) else None) or src_names.get(d)
                    if lbl:
                        names.setdefault(nd, lbl)
                nd = local_map[d]
                if nd:
                    comps[c] = nd
                    n_extra_pack_comp += 1
            else:
                hit = resolve_base(d) or extra_icon_map.get(d)
                if hit:
                    comps[c] = hit
                    n_extra_pack_comp += 1

    # 3c. Deferred extra_mappings targeting newly added pack drawables
    n_extra_map_new, n_extra_map_unresolved = 0, 0
    for fname, c, target in deferred_mappings:
        if c in comps:
            continue
        t = target.strip().replace("-", "_") if isinstance(target, str) else ""
        hit = icons.get(t) and t or extra_icon_map.get(target) or extra_icon_map.get(t)
        if hit and hit in icons:
            comps[c] = hit
            n_extra_map_new += 1
        else:
            n_extra_map_unresolved += 1

    # --- 4. Dynamic calendars (Lawnicons > extra_sources > Arcticons)
    # Always guarantee themed_icon_calendar_1..31 exist (from Lawnicons)
    cal_drawables = set()
    for day in range(1, 32):
        stem = f"themed_icon_calendar_{day}"
        if stem in lawn_map:
            cal_drawables.add(use_lawn(stem))

    def _prefix_complete(pref):
        return all(f"{pref}{day}" in icons for day in range(1, 32))

    cal_map = {}  # component -> prefix
    cal_sources = [list(_calendars(LAWN / "app" / "assets" / "appfilter.xml"))]
    for _fname, blob in extra_blobs:
        if "calendars" in blob:
            cal_sources.append(list(_iter_cal_entries(blob["calendars"])))
    if (ARC / "app" / "src" / "main" / "assets" / "appfilter.xml").exists():
        cal_sources.append(list(_calendars(ARC / "app" / "src" / "main" / "assets" / "appfilter.xml")))

    for entries in cal_sources:
        for c, pref, name in entries:
            c = _norm_comp(c)
            if not c or _comp_pkg(c) in private_pkgs or c in cal_map:
                continue
            if not _prefix_complete(pref):
                pref = "themed_icon_calendar_"
            cal_map[c] = pref
            for day in range(1, 32):
                cal_drawables.add(f"{pref}{day}")
            # Ensure launchers that ignore <calendar> (Theme Park, ColorOS, etc.) still get a static <item>
            if c not in comps and f"{pref}31" in icons:
                comps[c] = f"{pref}31"

    # If custom/calendar_static.svg exists, switch static <item> fallbacks that currently show a
    # frozen day number (themed_icon_calendar_*, calendar_31, calendar_30, calendar_google_31, etc.)
    # on dynamic-calendar components to the dateless `calendar_static` glyph so Theme Park never
    # displays a frozen wrong date (while keeping all 282 <calendar prefix="themed_icon_calendar_">
    # tags and themed_icon_calendar_1..31 drawables intact for Nova/Lawnchair/Niagara/Smart Launcher).
    cal_static_svg = ROOT / "custom" / "calendar_static.svg"
    if cal_static_svg.is_file():
        if "calendar_static" not in icons:
            used_names.add("calendar_static")
            icons["calendar_static"] = {"svg": str(cal_static_svg.resolve()), "source": "custom"}
            rank["calendar_static"] = 0
        frozen_cal_re = re.compile(r"^(?:themed_icon_calendar_\d+|calendar_(?:google_|tuta_)?(?:28|30|31))$")
        n_cal_static = 0
        for c in cal_map:
            cur = comps.get(c, "")
            # Leave KashCal's explicit per-day launcher aliases (MainActivityDay1..31) alone
            if "MainActivityDay" in c:
                continue
            if not cur or frozen_cal_re.match(cur):
                comps[c] = "calendar_static"
                n_cal_static += 1
        # Also catch any sibling activities of dynamic-calendar packages mapped to a frozen day icon
        cal_pkgs = {_comp_pkg(c) for c in cal_map}
        for c, cur in list(comps.items()):
            if "MainActivityDay" in c:
                continue
            if _comp_pkg(c) in cal_pkgs and frozen_cal_re.match(cur):
                comps[c] = "calendar_static"
                n_cal_static += 1
        print(f"  calendar_static applied to {n_cal_static} static calendar items (kept {len(cal_map)} dynamic <calendar> tags)")

    # --- 5. Deduplicate identical normalized SVGs (never drop protected custom/calendar drawables)
    protected = set(cal_drawables) | (custom_svgs & set(icons)) | (custom_refs & set(icons))
    with ThreadPoolExecutor(max_workers=32) as ex:
        hashed = list(ex.map(_norm_svg_hash, [(d, info["svg"]) for d, info in icons.items()]))
    by_hash = {}
    for d, h in hashed:
        by_hash.setdefault(h, []).append(d)
    remap = {}
    for h, group in by_hash.items():
        if len(group) < 2:
            continue
        group.sort(key=lambda d: (rank.get(d, 99), 0 if d in protected else 1, len(d), d))
        keeper = group[0]
        for dup in group[1:]:
            if dup in protected:
                continue
            remap[dup] = keeper
    if remap:
        for c, d in list(comps.items()):
            if d in remap:
                comps[c] = remap[d]
        for dup in remap:
            icons.pop(dup, None)
            names.pop(dup, None)

    # --- 6. Prune unused drawables (zero unused drawables in catalog)
    active = set(comps.values()) | cal_drawables | (custom_refs & set(icons))
    unused = [d for d in icons if d not in active]
    for d in unused:
        icons.pop(d, None)
        names.pop(d, None)

    # --- 7. Enforce Android 65k drawable ceiling (evict lowest-priority, fewest-component icons first)
    evicted_icons, evicted_comps = 0, 0
    if len(icons) > max_drawables:
        comp_counts = {}
        for d in comps.values():
            comp_counts[d] = comp_counts.get(d, 0) + 1
        hard_keep = protected | {d for d, r in rank.items() if r == 0}
        evictable = [d for d in icons if d not in hard_keep]
        evictable.sort(key=lambda d: (-rank.get(d, 99), comp_counts.get(d, 0), d))
        drop_set = set(evictable[:max(0, len(icons) - max_drawables)])
        if drop_set:
            evicted_icons = len(drop_set)
            for d in drop_set:
                icons.pop(d, None)
                names.pop(d, None)
            before_c = len(comps)
            comps = {c: d for c, d in comps.items() if d not in drop_set}
            evicted_comps = before_c - len(comps)

    # --- 8. Licenses
    licenses = {
        "lawnicons": {"project": "Lawnicons", "url": "https://github.com/LawnchairLauncher/lawnicons",
                      "license": "Apache-2.0", "artwork_used": True, "mappings_only": False,
                      "files": "svgs/*.svg, app/assets/appfilter.xml"},
        "arcticons": {"project": "Arcticons", "url": "https://github.com/Arcticons-Team/Arcticons",
                      "license": "CC BY-SA 4.0 (icons); GPL-3.0 (app source)",
                      "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
                      "artwork_used": True, "mappings_only": False,
                      "note": "Arcticons glyphs are modified (stroke width, scale, frame removal, recoloured) "
                              "and rendered on a glass tile; derivative icons must stay CC BY-SA 4.0 with attribution.",
                      "files": "icons/white/*.svg -> build/arcticons192/*.svg, app/src/main/assets/appfilter.xml, newicons/appfilter.xml"},
    }
    for _fname, blob in extra_blobs:
        for k, v in (blob.get("licenses") or {}).items():
            licenses[k] = v

    # --- 9. Self-validation assertions
    assert len(icons) <= max_drawables, f"drawable cap exceeded: {len(icons)} > {max_drawables}"
    for d, info in icons.items():
        assert RES_RE.match(d) and d not in JAVA_KW and d not in RESERVED_NAMES, f"bad drawable name: {d}"
        assert Path(info["svg"]).is_file(), f"missing svg for {d}: {info['svg']}"
    for c, d in comps.items():
        assert COMP_RE.match(c), f"bad component: {c}"
        assert _comp_pkg(c) not in private_pkgs, f"private package leaked: {c}"
        assert d in icons, f"dangling drawable {d} for {c}"
    for c, pref in cal_map.items():
        assert COMP_RE.match(c) and _comp_pkg(c) not in private_pkgs, f"bad calendar: {c}"
        for day in range(1, 32):
            assert f"{pref}{day}" in icons, f"missing calendar drawable {pref}{day}"

    calendars = [{"component": c, "prefix": p} for c, p in sorted(cal_map.items())]
    aliases = {k: v for k, v in sorted(replaced_arc_to_lawn.items()) if k not in icons and v in icons}
    cat = {"icons": dict(sorted(icons.items())), "components": dict(sorted(comps.items())),
           "calendars": calendars, "aliases": aliases, "names": dict(sorted(names.items())), "licenses": licenses}
    CATALOG.write_text(json.dumps(cat, indent=0, ensure_ascii=False), encoding="utf-8")

    by_src_icons, by_src_comps = {}, {}
    for d, info in icons.items():
        s = info["source"]
        by_src_icons[s] = by_src_icons.get(s, 0) + 1
    for d in comps.values():
        s = icons[d]["source"]
        by_src_comps[s] = by_src_comps.get(s, 0) + 1
    pkgs = {_comp_pkg(c) for c in comps}
    print(f"catalog: {len(icons)} icons (cap {max_drawables}), {len(comps)} components, "
          f"{len(pkgs)} packages, {len(calendars)} dynamic calendars")
    print("  by source icons:", dict(sorted(by_src_icons.items())))
    print("  by source comps:", dict(sorted(by_src_comps.items())))
    print(f"  lawn_pkg_enforced={n_lawn_pkg_enforced} deduped={len(remap)} pruned_unused={len(unused)} extra_map={n_extra_map_base}+{n_extra_map_new} "
          f"unresolved_map={n_extra_map_unresolved} bad_svg={n_extra_bad_svg} evicted={evicted_icons}/{evicted_comps}")


def _lookup_tables():
    """package -> [activities] from every appfilter we have (Lawnicons, Arcticons, extra lookup-only filters)."""
    acts = {}
    files = [LAWN / "app" / "assets" / "appfilter.xml", ARC / "app" / "src" / "main" / "assets" / "appfilter.xml",
             ARC / "newicons" / "appfilter.xml"]
    files += sorted((ROOT / "third_party" / "appfilters").glob("*.xml"))
    for f in files:
        if not f.exists():
            continue
        for c, _d, _n in _items(f):
            c = _norm_comp(c)
            if not c:
                continue
            pkg, act = COMP_RE.match(c).groups()
            lst = acts.setdefault(pkg, [])
            if act not in lst:
                lst.append(act)
    return acts


def _device_components():
    comps = []
    for f in sorted(SCRATCH.glob("launcher*.txt")):
        if f.name == "launcher_prev.txt":
            continue
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if "/" in line and " " not in line:
                pkg, act = line.split("/", 1)
                if act.startswith("."):
                    act = pkg + act
                c = f"ComponentInfo{{{pkg}/{act}}}"
                if c not in comps:
                    comps.append(c)
    return comps


LOOKUPS = {
    # lookup-only appfilters (package/activity facts for the design-queue report; never copied into the catalog)
    "delta.xml": "https://raw.githubusercontent.com/Delta-Icons/android/master/app/src/main/assets/appfilter.xml",
    "arcticons_requests.json": "https://arcticons.com/assets/requests.json",
    "arcticons_combined.json": "https://arcticons.com/assets/combined_appfilter.json",
}


def cmd_fetch(argv):
    """Re-download the lookup-only appfilters into third_party/appfilters/ (gitignored)."""
    import urllib.request
    from xml.sax.saxutils import quoteattr
    d = ROOT / "third_party" / "appfilters"
    d.mkdir(parents=True, exist_ok=True)
    for name, url in LOOKUPS.items():
        data = urllib.request.urlopen(url, timeout=120).read()
        if name.endswith(".xml"):
            (d / name).write_bytes(data)
            print("fetched", name, len(data))
            continue
        j = json.loads(data.decode("utf-8"))
        if "entries" in j:
            comps = [(e.get("componentInfo") or "", e.get("appName") or "") for e in j["entries"]]
        else:
            comps = [(c, "") for c in j.get("components", [])]
        lines = ['<?xml version="1.0" encoding="utf-8"?>', f"<!-- Lookup only, from {url}. No icons. -->", "<resources>"]
        for c, n in comps:
            if c.count("/") == 1 and not c.startswith(":"):
                lines.append(f'  <item component={quoteattr("ComponentInfo{" + c + "}")} drawable="lookup" name={quoteattr(n)} />')
        lines.append("</resources>")
        out = d / name.replace(".json", ".xml")
        out.write_text("\n".join(lines), encoding="utf-8")
        print("fetched", out.name, len(lines) - 4)


def _main_drawable(pkg, hits):
    """Drawable of the component whose activity shares the longest prefix with the package."""
    def score(c):
        act = COMP_RE.match(c).group(2)
        return len(os.path.commonprefix([act, pkg]))
    best = max(score(c) for c, _ in hits)
    pool = [d for c, d in hits if score(c) == best]
    return max(sorted(set(pool)), key=pool.count)


def cmd_report(argv):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from coverage_apps import load
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    comps = cat["components"]
    by_pkg = {}
    for c, d in comps.items():
        by_pkg.setdefault(COMP_RE.match(c).group(1), []).append((c, d))
    custom = ROOT / "custom"
    overrides = json.loads((custom / "overrides.json").read_text(encoding="utf-8")) if (custom / "overrides.json").exists() else {}
    designed = set(overrides)
    for cf in sorted(custom.glob("*.json")):
        if cf.name in ("overrides.json", "overrides_private.json"):
            continue
        data = json.loads(cf.read_text(encoding="utf-8"))
        if isinstance(data, list):
            data = {e.get("component", ""): e.get("drawable") for e in data if isinstance(e, dict)}
        for k in data:
            if str(k).startswith("_"):
                continue
            designed.add(_comp_pkg(k) or k)
    priv_file = custom / "overrides_private.json"
    private = set(json.loads(priv_file.read_text(encoding="utf-8"))) if priv_file.exists() else set()
    private |= {k for k, v in overrides.items() if v == "generic_player"}
    designed |= private
    acts = _lookup_tables()
    mf = ROOT / "third_party" / "activities_manual.json"
    manual = {k: v for k, v in json.loads(mf.read_text(encoding="utf-8")).items()
              if not k.startswith("_")} if mf.exists() else {}

    # --- device coverage
    dev = _device_components()
    dev_exact = sum(1 for c in dev if c in comps)
    dev_pkg = sum(1 for c in dev if c not in comps and COMP_RE.match(c).group(1) in by_pkg)
    dev_custom = sum(1 for c in dev if COMP_RE.match(c).group(1) in designed)

    apps = load()
    rows, queue = [], []
    seen = set()
    for a in apps:
        pkg = a["package"]
        if pkg in seen:
            continue
        seen.add(pkg)
        hits = by_pkg.get(pkg, [])
        if hits:
            src = {cat["icons"][d]["source"] for _, d in hits}
            status = "covered (" + "+".join(sorted(src)) + ")"
        elif pkg in designed:
            status = "custom glyph"
        else:
            status = "MISSING"
        act, note = (acts.get(pkg) or [None])[0], ""
        if not act and pkg in manual:
            act, note = manual[pkg]["activity"], manual[pkg].get("note", "inferred")
        a = dict(a, note=note)
        rows.append((a, status, _main_drawable(pkg, hits) if hits else "", act))
        if status == "MISSING":
            queue.append((a, act))

    L = []
    L.append("# Coverage report\n")
    L.append("Generated by `python tools/coverage.py report` from build/catalog.json.\n")
    L.append("## Catalog totals\n")
    L.append("| Source | Icons | Components |\n|---|---|---|")
    by_src_i, by_src_c = {}, {}
    for d, info in cat["icons"].items():
        by_src_i[info["source"]] = by_src_i.get(info["source"], 0) + 1
    for d in comps.values():
        s = cat["icons"][d]["source"]
        by_src_c[s] = by_src_c.get(s, 0) + 1
    for src in sorted(by_src_i, key=lambda s: (0 if s == "lawnicons" else 1 if s == "arcticons" else 2, s)):
        lic = (cat.get("licenses", {}).get(src) or {}).get("license", "")
        label = f"{src} ({lic})" if lic else src
        L.append(f"| {label} | {by_src_i[src]} | {by_src_c.get(src, 0)} |")
    L.append(f"| Total | {len(cat['icons'])} | {len(comps)} |\n")
    L.append(f"Packages covered: {len(by_pkg)}. Dynamic calendars: {len(cat.get('calendars', []))}.\n")
    if STROKES_JSON.exists():
        st = json.loads(STROKES_JSON.read_text(encoding="utf-8"))
        n90 = sum(1 for v in st.values() if v == 9.0)
        n75 = sum(1 for v in st.values() if v == 7.5)
        L.append(f"Arcticons conversion: 48x48 white strokes -> 192 glyphs, stroke 11 (Lawnicons use 12) for most; "
                 f"adaptive stroke from `coverage.py tune` for dense glyphs: {n90} at 9, {n75} at 7.5 "
                 f"(third_party/arcticons_strokes.json). Standard outer frames are removed when the inner drawing "
                 f"is substantial. Samples: build/coverage_sample.png, build/coverage_tune_before_after.png.\n")
    if dev:
        L.append("## Local device launcher dump (optional)\n")
        L.append(f"{len(dev)} launcher components: {dev_exact} exact catalog match, {dev_pkg} matched by package only, "
                 f"{dev_custom} with a custom glyph/override (some overlap with catalog hits), "
                 f"{sum(1 for c in dev if c not in comps and COMP_RE.match(c).group(1) not in by_pkg and COMP_RE.match(c).group(1) not in designed)} "
                 f"without any glyph.\n")
    L.append("## Popular app coverage candidates by category\n")
    L.append("| Category | App | Package | Status | Drawable |\n|---|---|---|---|---|")
    for a, status, d, _act in rows:
        L.append(f"| {a['category']} | {a['name']} | `{a['package']}` | {status} | {d} |")
    covered = sum(1 for _, s, _, _ in rows if s != "MISSING")
    L.append(f"\n{covered}/{len(rows)} candidate apps already covered.\n")
    L.append("## Design queue (uncovered candidates)\n")
    L.append("Activities come from other open icon packs' appfilters (Lawnicons, Arcticons, Delta) or "
             "third_party/activities_manual.json; `?` means only the package is known, so the queue entry should be "
             "mapped by package (launchers that match on package) until the activity is confirmed with an icon request.\n")
    L.append("| # | Category | App | Package | Launcher activity | Original icon key elements |\n|---|---|---|---|---|---|")
    for i, (a, act) in enumerate(queue, 1):
        acts_s = f"`{act}`" + (f" (unverified: {a['note']})" if a.get("note") else "") if act else "?"
        L.append(f"| {i} | {a['category']} | {a['name']} | `{a['package']}` | {acts_s} | {a['elements']} |")
    L.append(f"\nDesign queue size: {len(queue)}.\n")
    (ROOT / "build" / "coverage_report.md").write_text("\n".join(L), encoding="utf-8")
    qj = [{"name": a["name"], "package": a["package"], "activity": act, "activity_verified": bool(act) and not a.get("note"),
           "component": f"ComponentInfo{{{a['package']}/{act}}}" if act else None,
           "category": a["category"], "elements": a["elements"]} for a, act in queue]
    (ROOT / "build" / "design_queue.json").write_text(json.dumps(qj, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"report: {covered}/{len(rows)} candidates covered, queue {len(queue)} "
          f"({sum(1 for _, x in queue if x)} with activity); device {dev_exact}+{dev_pkg}/{len(dev)}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "convert":
        cmd_convert(sys.argv[2:])
    elif cmd == "catalog":
        cmd_catalog(sys.argv[2:])
    elif cmd == "report":
        cmd_report(sys.argv[2:])
    elif cmd == "fetch":
        cmd_fetch(sys.argv[2:])
    elif cmd == "tune":
        cmd_tune(sys.argv[2:])
    else:
        print(__doc__)

