"""Build the throw-away icon dumper APK (com.liyifu.icondumper, debuggable) -> %TEMP%\\icondumper_apk\\icondumper.apk"""
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BT = ROOT / ".sdk" / "bt" / "android-15"
W = Path(tempfile.gettempdir()) / "icondumper_apk"  # aapt2 cannot handle non-ASCII paths


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(r.returncode)
    return r.stdout


def main():
    if W.exists():
        shutil.rmtree(W)
    (W / "res" / "values").mkdir(parents=True)
    shutil.copy(ROOT / ".sdk" / "android.jar", W / "android.jar")
    (W / "res" / "values" / "strings.xml").write_text('<resources><string name="app_name">IconDumper</string></resources>')
    (W / "AndroidManifest.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.liyifu.icondumper"
    android:versionCode="1" android:versionName="1">
  <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES" />
  <queries><intent><action android:name="android.intent.action.MAIN" /></intent></queries>
  <application android:label="@string/app_name" android:debuggable="true" android:allowBackup="false">
    <activity android:name=".MainActivity" android:exported="true" />
  </application>
</manifest>
''')
    flat = W / "flat.zip"
    run([BT / "aapt2.exe", "compile", "--dir", W / "res", "-o", flat])
    unsigned = W / "unsigned.apk"
    run([BT / "aapt2.exe", "link", "-o", unsigned, "-I", W / "android.jar", "--manifest", W / "AndroidManifest.xml",
         flat, "--min-sdk-version", "26", "--target-sdk-version", "35"])
    src = W / "MainActivity.java"
    shutil.copy(HERE / "MainActivity.java", src)
    cls = W / "classes"
    cls.mkdir()
    run(["javac", "-source", "1.8", "-target", "1.8", "-nowarn", "-encoding", "UTF-8", "-classpath", W / "android.jar", "-d", cls, src])
    dex = W / "dex"
    dex.mkdir()
    run(["cmd", "/c", BT / "d8.bat", "--debug", "--min-api", "26", "--lib", W / "android.jar", "--output", dex,
         *cls.rglob("*.class")])
    with zipfile.ZipFile(unsigned, "a", zipfile.ZIP_DEFLATED) as z:
        z.write(dex / "classes.dex", "classes.dex")
    aligned = W / "aligned.apk"
    run([BT / "zipalign.exe", "-f", "-p", "4", unsigned, aligned])
    out = W / "icondumper.apk"
    # throw-away debug key (standard Android debug-keystore conventions); never the release keystore
    ks = W / "debug.keystore"
    run(["keytool", "-genkeypair", "-keystore", ks, "-storepass", "android", "-keypass", "android", "-alias", "debug",
         "-keyalg", "RSA", "-keysize", "2048", "-validity", "30", "-dname", "CN=Android Debug, O=Android, C=US"])
    run(["cmd", "/c", BT / "apksigner.bat", "sign", "--ks", ks, "--ks-pass", "pass:android",
         "--ks-key-alias", "debug", "--out", out, aligned])
    print("OK", out, out.stat().st_size)


if __name__ == "__main__":
    main()
