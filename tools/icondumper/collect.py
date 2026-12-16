"""Copy dumped original icons into build/originals and fill build/labels.json.

usage: python collect.py <pull_dir> <scratch_dir> [--tablet]
  default : phone list (launcher.txt), wipes build/originals first
  --tablet: tablet list (launcher_tablet.txt), merges; never overwrites existing PNGs / index entries
pull_dir has index.tsv + icons/<pkg>__<activity>.png (from the icondumper app).
"""
import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PULL = Path(sys.argv[1])
SCRATCH = Path(sys.argv[2])
OUT = ROOT / "build" / "originals"


def comps(f):
    res = []
    if not f.exists():
        return res
    for line in f.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if "/" not in line or "=" in line or " " in line:
            continue
        pkg, act = line.split("/", 1)
        if act.startswith("."):
            act = pkg + act
        if (pkg, act) not in res:
            res.append((pkg, act))
    return res


def main():
    rows = {}
    with open(PULL / "index.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            rows[(r["pkg"], r["activity"])] = r
    tablet = "--tablet" in sys.argv
    phone = comps(SCRATCH / ("launcher_tablet.txt" if tablet else "launcher.txt"))
    OUT.mkdir(parents=True, exist_ok=True)
    if not tablet:
        for f in OUT.glob("*.png"):
            f.unlink()
    new_files = []
    by_pkg = {}
    for p, a in phone:
        by_pkg.setdefault(p, []).append(a)
    missing, n = [], 0
    for p, acts in by_pkg.items():
        for k, a in enumerate(acts):
            src = PULL / "icons" / f"{p}__{a}.png"
            if not src.exists():
                missing.append(f"{p}/{a}")
                continue
            dsts = ([OUT / f"{p}.png"] if k == 0 else []) + ([OUT / f"{p}__{a}.png"] if len(acts) > 1 else [])
            for dst in dsts:
                if tablet and dst.exists():
                    continue
                shutil.copy(src, dst); n += 1; new_files.append(dst.stem)
    meta = {f"{p}/{a}": {k: rows[(p, a)][k] for k in ("label", "label_zh", "label_en", "icon_res", "drawable", "method")}
            for p, acts in by_pkg.items() for a in acts if (p, a) in rows}
    if tablet and (OUT / "index.json").exists():
        old = json.loads((OUT / "index.json").read_text(encoding="utf-8"))
        for k, v in meta.items():
            old.setdefault(k, dict(v, device="tablet"))
        meta = old
    (OUT / "index.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    # labels.json: add packages that are not there yet
    lf = ROOT / "build" / "labels.json"
    labels = json.loads(lf.read_text(encoding="utf-8")) if lf.exists() else {}
    added = []
    for p, acts in by_pkg.items():
        if p in labels:
            continue
        r = rows.get((p, acts[0]))
        if r:
            labels[p] = {"zh": r["label_zh"] or r["label"] or None, "en": r["label_en"] or r["label"] or None}
            added.append(p)
    lf.write_text(json.dumps(labels, indent=1, ensure_ascii=False), encoding="utf-8")
    multi = sum(1 for a in by_pkg.values() if len(a) > 1)
    methods = {}
    for m in meta.values():
        methods[m["method"]] = methods.get(m["method"], 0) + 1
    print(f"packages={len(by_pkg)} activities={len(phone)} multi_activity_pkgs={multi} files={n} methods={methods}")
    print("missing:", missing)
    print("labels added:", added)
    print("new files:", new_files)


if __name__ == "__main__":
    main()
