"""Map device launcher activities to catalog drawables.

Usage: python tools/map_icons.py [<scratch>]
Reads <scratch>/launcher*.txt (union of devices, launcher_prev.txt ignored) and build/catalog.json
(or all of Lawnicons when the catalog is absent).
Outputs build/mapping.json: list of {pkg, activity, component, drawable, source, exact}
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import DEFAULT_SCRATCH, comp_pkg, load_catalog  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SCRATCH

launcher = []
for f in sorted(SCRATCH.glob("launcher*.txt")):
    if f.name == "launcher_prev.txt":
        continue
    launcher += f.read_text(encoding="utf-8-sig").splitlines()
comps = []
for line in launcher:
    line = line.strip()
    if "/" not in line:
        continue
    pkg, act = line.split("/", 1)
    if act.startswith("."):
        act = pkg + act
    if (pkg, act) not in comps:
        comps.append((pkg, act))

cat = load_catalog(SCRATCH)
by_comp, by_pkg = {}, {}
for c, d in cat["components"].items():
    p, a = comp_pkg(c)
    if not p or d not in cat["icons"]:
        continue
    by_comp[(p, a)] = d
    by_pkg.setdefault(p, d)

out, missing = [], []
for pkg, act in comps:
    rec = {"pkg": pkg, "activity": act, "component": f"ComponentInfo{{{pkg}/{act}}}"}
    d, exact = by_comp.get((pkg, act)), True
    if not d:
        d, exact = by_pkg.get(pkg), False
    if d:
        rec.update(drawable=d, source=cat["icons"][d].get("source", "catalog"), exact=exact)
    else:
        rec.update(drawable=None, source="missing", exact=False)
        missing.append(pkg)
    out.append(rec)

(ROOT / "build").mkdir(exist_ok=True)
(ROOT / "build" / "mapping.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print("total", len(out), "mapped", len(out) - len(missing), "missing", len(missing))
print("\n".join(missing))
