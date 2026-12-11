"""Install pinned upstream SDK plugins without overwriting modified files."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import urllib.request
import zipfile

PROJECT = None
CACHE = None
UNLOAD_PATCHES = {"addons/admob/internal/version/plugin_version.gd", "addons/admob/internal/exporters/base_export_plugin.gd"}
PACKAGES = [
    ("admob.zip", "https://github.com/poingstudios/godot-admob-plugin/releases/download/v5.1.0/poing-godot-admob-v5.1.0.zip", "8c53ff52719edf6a81cc7d32a9cdaad2d9e11693c85faca25008a1c19355726f"),
    ("android-template-v4.7.2.zip", "https://github.com/poingstudios/godot-admob-plugin/releases/download/v5.1.0/android-template-v4.7.2.zip", "f7fdf644d50c0e231d8f02ae044057e489d0bcafcf50e908a4858477e7ee05ee"),
    ("ios-template-v4.7.2.zip", "https://github.com/poingstudios/godot-admob-plugin/releases/download/v5.1.0/ios-template-v4.7.2.zip", "6e7f1c807761f9c0ad45d335ac4c74acd4bba7a31f9e1c7cd16a5220010cce71"),
    ("gamecenter.zip", "https://github.com/keremvatandas/godot-ios-gamecenter/releases/download/v1.0.1/gamecenter-addon.zip", "b27db4e3192d6fa07ec33b6af8d109d6ee4dab5a0b4b0895d23dd5f26e50b92f"),
]


def write(relative, data):
    original = data
    if str(relative).replace("\\","/") in UNLOAD_PATCHES:
        text = data.decode("utf-8")
        index = text.find("\nextends ")
        if index < 0: index = text.find("\nconst ")
        data = (text[:index]+"\n@static_unload"+text[index:]).encode("utf-8")
    path = (PROJECT / relative).resolve()
    if not path.is_relative_to(PROJECT.resolve()):
        raise ValueError("Unsafe archive path")
    if path.exists():
        current = path.read_bytes()
        if current == data: return
        if current != original: raise RuntimeError(f"Refusing to overwrite modified SDK file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def main():
    global PROJECT, CACHE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--cache', required=True, type=Path)
    args = parser.parse_args()
    PROJECT = args.project.resolve()
    CACHE = args.cache.resolve()
    if not (PROJECT / 'project.godot').is_file():
        parser.error('--project must contain project.godot')
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, url, digest in PACKAGES:
        archive = CACHE / name
        if not archive.is_file(): archive.write_bytes(urllib.request.urlopen(url, timeout=60).read())
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"SDK checksum mismatch: {name}")
        with zipfile.ZipFile(archive) as package:
            for entry in package.infolist():
                if entry.is_dir(): continue
                relative = entry.filename
                if name == "admob.zip":
                    prefix = "poing-godot-admob/"
                    if not relative.startswith(prefix+"addons/admob/"): continue
                    relative = relative[len(prefix):]
                elif name.startswith("android-template"):
                    relative = "addons/admob/android/bin/"+relative
                elif name.startswith("ios-template"):
                    relative = "addons/admob/ios/bin/"+relative
                elif name == "gamecenter.zip" and platform.system() != "Darwin":
                    if "/bin/" in relative: continue
                    if relative.endswith(".gdextension"): relative += ".disabled"
                write(relative, package.read(entry))
    # Upstream installer writes this marker after successful native extraction.
    for target in ("android", "ios"):
        path = PROJECT / f"addons/admob/{target}/bin/package.gd"
        if not path.exists(): write(path.relative_to(PROJECT), b'const VERSION := "v5.1.0"\n')
    lock = {"admob":{"source":"https://github.com/poingstudios/godot-admob-plugin","version":"v5.1.0","native_template":"4.7.2"},
            "gamecenter":{"source":"https://github.com/keremvatandas/godot-ios-gamecenter","version":"v1.0.1"},
            "archives":[{"url":url,"sha256":digest} for _,url,digest in PACKAGES],
            "local_patches":[{"file":path,"change":"Add @static_unload to release editor SDK helper scripts on shutdown"} for path in sorted(UNLOAD_PATCHES)]}
    (PROJECT / "services").mkdir(exist_ok=True)
    (PROJECT / "services/dependencies.lock.json").write_text(json.dumps(lock,indent=2)+"\n",encoding="utf-8")
    print("Pinned AdMob plugin + Android/iOS native bridges installed")
    print("GameCenterKit: active on macOS" if platform.system() == "Darwin" else "GameCenterKit: export plugin installed; native extension deferred until install_sdks.py runs on macOS")


if __name__ == "__main__": main()
