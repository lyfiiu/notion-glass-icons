import json, subprocess, sys, os, re
from pathlib import Path

ADB = os.environ.get("ADB", "adb")
AAPT = str(Path(__file__).resolve().parent.parent / ".sdk" / "bt" / "android-15" / "aapt2.exe")
ROOT = Path(__file__).resolve().parent.parent
APK_DIR = ROOT / "build" / "apks"
APK_DIR.mkdir(parents=True, exist_ok=True)
MAXMB = float(sys.argv[1]) if len(sys.argv) > 1 else 60

mapping = json.loads((ROOT / "build" / "mapping.json").read_text(encoding="utf-8"))
pkgs = sorted({m["pkg"] for m in mapping}) if "--all" in sys.argv else sorted({m["pkg"] for m in mapping if m["source"] == "missing"})

def sh(*a):
    return subprocess.run([ADB, *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout

labels = {}
lf = ROOT / "build" / "labels.json"
if lf.exists():
    labels = json.loads(lf.read_text(encoding="utf-8"))
for p in pkgs:
    if p in labels:
        continue
    path = sh("shell", "pm", "path", "--user", "0", p).splitlines()
    base = next((l[8:].strip() for l in path if l.strip().endswith("base.apk")), None)
    if not base:
        continue
    size = sh("shell", "stat", "-c", "%s", base).strip()
    mb = int(size) / 1e6 if size.isdigit() else 999
    if mb > MAXMB:
        print(f"skip {p} {mb:.0f}MB")
        continue
    dst = APK_DIR / f"{p}.apk"
    subprocess.run([ADB, "pull", base, str(dst)], capture_output=True)
    out = subprocess.run([AAPT, "dump", "badging", str(dst)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    zh = re.search(r"application-label-zh-CN:'([^']*)'", out) or re.search(r"application-label-zh:'([^']*)'", out)
    en = re.search(r"application-label:'([^']*)'", out)
    labels[p] = {"zh": zh.group(1) if zh else None, "en": en.group(1) if en else None}
    print(p, labels[p])
lf.write_text(json.dumps(labels, indent=1, ensure_ascii=False), encoding="utf-8")
