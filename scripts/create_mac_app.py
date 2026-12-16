"""Generate custom macOS .icns icon and install '/Applications/ProtNexus AI.app'."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_icons import ASSETS_DIR, build_ico, build_icon_png  # noqa: E402

APP_PATH = Path("/Applications/ProtNexus AI.app")


def build_icns(src_png: Path, out_icns: Path) -> None:
    iconset = out_icns.parent / "ProtNexusAI.iconset"
    if iconset.exists():
        shutil.rmtree(iconset)
    iconset.mkdir(parents=True)

    specs = [
        (16, "icon_16x16.png"),
        (32, "icon_16x16@2x.png"),
        (32, "icon_32x32.png"),
        (64, "icon_32x32@2x.png"),
        (128, "icon_128x128.png"),
        (256, "icon_128x128@2x.png"),
        (256, "icon_256x256.png"),
        (512, "icon_256x256@2x.png"),
        (512, "icon_512x512.png"),
        (1024, "icon_512x512@2x.png"),
    ]
    src_img = Image.open(src_png).convert("RGBA")
    for sz, name in specs:
        src_img.resize((sz, sz), Image.Resampling.LANCZOS).save(iconset / name, format="PNG")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out_icns)], check=True)
    shutil.rmtree(iconset)


def create_mac_app(icns_path: Path) -> None:
    if APP_PATH.exists():
        shutil.rmtree(APP_PATH)

    macos_dir = APP_PATH / "Contents" / "MacOS"
    res_dir = APP_PATH / "Contents" / "Resources"
    macos_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(icns_path, res_dir / "ProtNexusAI.icns")

    info_plist = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleDevelopmentRegion</key>
  <string>es</string>
  <key>CFBundleDisplayName</key>
  <string>ProtNexus AI</string>
  <key>CFBundleExecutable</key>
  <string>ProtNexusAI</string>
  <key>CFBundleIconFile</key>
  <string>ProtNexusAI</string>
  <key>CFBundleIdentifier</key>
  <string>com.santiago.protnexus.ai</string>
  <key>CFBundleInfoDictionaryVersion</key>
  <string>6.0</string>
  <key>CFBundleName</key>
  <string>ProtNexus AI</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>CFBundleShortVersionString</key>
  <string>1.0.0</string>
  <key>CFBundleVersion</key>
  <string>1</string>
  <key>LSMinimumSystemVersion</key>
  <string>12.0</string>
  <key>NSHighResolutionCapable</key>
  <true/>
</dict>
</plist>
"""
    (APP_PATH / "Contents" / "Info.plist").write_text(info_plist, encoding="utf-8")

    launcher = f"""#!/usr/bin/env bash
set -euo pipefail

APP_DIR="{ROOT}"
PORT="8045"
URL="http://127.0.0.1:${{PORT}}"
LOG_DIR="${{HOME}}/Library/Logs"
LOG_FILE="${{LOG_DIR}}/ProtNexusAI.log"
mkdir -p "$LOG_DIR"

UVICORN_BIN="${{APP_DIR}}/.venv/bin/uvicorn"
if [ ! -x "$UVICORN_BIN" ]; then
  /usr/bin/osascript -e 'display alert "ProtNexus AI" message "No se encontró el entorno Python en ProtNexus-AI/.venv/bin/uvicorn. Ejecuta ./install_mac.sh primero." as critical'
  exit 1
fi

if /usr/bin/curl -fsS --max-time 1 "${{URL}}/api/health" 2>/dev/null | grep -q "ProtNexus AI"; then
  open "$URL"
  exit 0
fi

/usr/bin/osascript -e 'display notification "Iniciando ProtNexus AI..." with title "ProtNexus AI"' >/dev/null 2>&1 || true

cd "$APP_DIR"
nohup "$UVICORN_BIN" app.main:app --host 127.0.0.1 --port "$PORT" >"$LOG_FILE" 2>&1 &

for _ in $(seq 1 40); do
  if /usr/bin/curl -fsS --max-time 1 "${{URL}}/api/health" 2>/dev/null | grep -q "ProtNexus AI"; then
    open "$URL"
    exit 0
  fi
  sleep 0.35
done

/usr/bin/osascript -e "display alert \\"ProtNexus AI\\" message \\"No pudo iniciar en el puerto ${{PORT}}. Revisa el log: ${{LOG_FILE}}\\" as critical"
exit 1
"""
    launcher_path = macos_dir / "ProtNexusAI"
    launcher_path.write_text(launcher, encoding="utf-8")
    launcher_path.chmod(0o755)
    subprocess.run(["touch", str(APP_PATH)], check=False)


def main() -> None:
    png_path = build_icon_png(ASSETS_DIR / "icon_1024.png")
    build_ico(png_path, ASSETS_DIR / "ProtNexusAI.ico")
    icns_path = ASSETS_DIR / "ProtNexusAI.icns"
    build_icns(png_path, icns_path)
    create_mac_app(icns_path)
    print(f"Installed macOS app bundle at: {APP_PATH}")


if __name__ == "__main__":
    main()
