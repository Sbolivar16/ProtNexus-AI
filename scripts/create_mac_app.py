"""Generate custom macOS .icns icon and install '/Applications/InteractoTutor AI.app'."""

from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT / "assets"
APP_PATH = Path("/Applications/InteractoTutor AI.app")


def _draw_glow_circle(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color: tuple, ring_color: tuple) -> None:
    # Outer soft halo
    for dr, alpha in [(22, 35), (12, 70)]:
        draw.ellipse(
            [cx - r - dr, cy - r - dr, cx + r + dr, cy + r + dr],
            fill=(color[0], color[1], color[2], alpha),
        )
    draw.ellipse(
        [cx - r, cy - r, cx + r, cy + r],
        fill=(color[0], color[1], color[2], 255),
        outline=ring_color,
        width=7,
    )


def _draw_sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, color: tuple) -> None:
    pts = []
    for i in range(8):
        ang = math.radians(i * 45)
        rad = size if i % 2 == 0 else size * 0.34
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


def build_icon_png(out_png: Path) -> None:
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded macOS squircle background with deep navy-to-indigo gradient
    pad = 44
    radius = 215
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg_draw = ImageDraw.Draw(bg)
    for y in range(pad, size - pad):
        t = (y - pad) / (size - 2 * pad)
        r = int(11 + t * 22)
        g = int(18 + t * 28)
        b = int(42 + t * 64)
        bg_draw.line([(pad, y), (size - pad, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=255)
    img.paste(bg, (0, 0), mask)

    # Outer luminous border
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        outline=(56, 189, 248, 125),
        width=8,
    )

    cx, cy = size // 2, size // 2 - 58

    # Subtle orbital background rings
    for r_ring, alpha in [(310, 42), (225, 72)]:
        draw.ellipse(
            [cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring],
            outline=(129, 140, 248, alpha),
            width=4,
        )

    # Satellite protein nodes arranged as two interacting functional modules
    satellites = [
        (cx - 215, cy - 130, 46, (56, 189, 248)),   # Cyan
        (cx + 215, cy - 125, 44, (167, 139, 250)),  # Violet
        (cx - 230, cy + 105, 40, (52, 211, 153)),   # Emerald
        (cx + 225, cy + 110, 46, (244, 114, 182)),  # Pink
        (cx - 10, cy - 230, 38, (251, 191, 36)),    # Amber
        (cx + 15, cy + 200, 36, (56, 189, 248)),    # Cyan lower
    ]

    # Inter-satellite edges (communities)
    pair_edges = [
        (0, 4, (56, 189, 248, 130)),
        (1, 4, (167, 139, 250, 130)),
        (0, 2, (52, 211, 153, 130)),
        (1, 3, (244, 114, 182, 130)),
        (2, 5, (52, 211, 153, 120)),
        (3, 5, (167, 139, 250, 120)),
    ]
    for i, j, col in pair_edges:
        x1, y1 = satellites[i][0], satellites[i][1]
        x2, y2 = satellites[j][0], satellites[j][1]
        draw.line([(x1, y1), (x2, y2)], fill=col, width=10)

    # Spokes from central Hub+Bottleneck to all satellite proteins
    for sx, sy, _, col in satellites:
        draw.line([(cx, cy), (sx, sy)], fill=(226, 232, 240, 195), width=13)

    # Draw satellite protein nodes
    for sx, sy, sr, col in satellites:
        _draw_glow_circle(draw, sx, sy, sr, col, (248, 250, 252, 240))

    # Central master Hub + Bottleneck protein with AI sparkle
    _draw_glow_circle(draw, cx, cy, 86, (14, 165, 233), (244, 63, 94, 255))
    draw.ellipse([cx - 96, cy - 96, cx + 96, cy + 96], outline=(251, 113, 133, 215), width=7)
    _draw_sparkle(draw, cx, cy, 46, (255, 255, 255, 250))

    # Small AI accent sparkle top-right
    _draw_sparkle(draw, cx + 125, cy - 195, 24, (250, 204, 21, 245))

    # Crisp bottom title
    try:
        font_main = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 72)
        font_sub = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 34)
    except Exception:
        font_main = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    label = "InteractoTutor"
    bbox = draw.textbbox((0, 0), label, font=font_main)
    tw = bbox[2] - bbox[0]
    draw.text(((size - tw) / 2, size - 210), label, font=font_main, fill=(248, 250, 252, 255))

    sub = "AI · PIP / PPI"
    sbbox = draw.textbbox((0, 0), sub, font=font_sub)
    stw = sbbox[2] - sbbox[0]
    draw.text(((size - stw) / 2, size - 122), sub, font=font_sub, fill=(125, 211, 252, 235))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def build_icns(src_png: Path, out_icns: Path) -> None:
    iconset = out_icns.parent / "InteractoTutorAI.iconset"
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
        resized = src_img.resize((sz, sz), Image.Resampling.LANCZOS)
        resized.save(iconset / name, format="PNG")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out_icns)], check=True)
    shutil.rmtree(iconset)


def create_mac_app(icns_path: Path) -> None:
    if APP_PATH.exists():
        shutil.rmtree(APP_PATH)

    macos_dir = APP_PATH / "Contents" / "MacOS"
    res_dir = APP_PATH / "Contents" / "Resources"
    macos_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(icns_path, res_dir / "InteractoTutorAI.icns")

    info_plist = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleDevelopmentRegion</key>
  <string>es</string>
  <key>CFBundleDisplayName</key>
  <string>InteractoTutor AI</string>
  <key>CFBundleExecutable</key>
  <string>InteractoTutorAI</string>
  <key>CFBundleIconFile</key>
  <string>InteractoTutorAI</string>
  <key>CFBundleIdentifier</key>
  <string>com.santiago.interactotutor.ai</string>
  <key>CFBundleInfoDictionaryVersion</key>
  <string>6.0</string>
  <key>CFBundleName</key>
  <string>InteractoTutor AI</string>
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
PORT="8042"
URL="http://127.0.0.1:${{PORT}}"
LOG_DIR="${{HOME}}/Library/Logs"
LOG_FILE="${{LOG_DIR}}/InteractoTutorAI.log"
mkdir -p "$LOG_DIR"

UVICORN_BIN="${{APP_DIR}}/.venv/bin/uvicorn"
if [ ! -x "$UVICORN_BIN" ]; then
  /usr/bin/osascript -e 'display alert "InteractoTutor AI" message "No se encontró el entorno Python en InteractoTutor-AI/.venv/bin/uvicorn. Ejecuta ./install_mac.sh primero." as critical'
  exit 1
fi

if /usr/bin/curl -fsS --max-time 1 "${{URL}}/api/health" >/dev/null 2>&1; then
  open "$URL"
  exit 0
fi

/usr/bin/osascript -e 'display notification "Iniciando InteractoTutor AI (PIP/PPI + Tutor IA)..." with title "InteractoTutor AI"' >/dev/null 2>&1 || true

cd "$APP_DIR"
nohup "$UVICORN_BIN" app.main:app --host 127.0.0.1 --port "$PORT" >"$LOG_FILE" 2>&1 &

for _ in $(seq 1 40); do
  if /usr/bin/curl -fsS --max-time 1 "${{URL}}/api/health" >/dev/null 2>&1; then
    open "$URL"
    exit 0
  fi
  sleep 0.35
done

/usr/bin/osascript -e "display alert \\"InteractoTutor AI\\" message \\"No pudo iniciar en el puerto ${{PORT}}. Revisa el log: ${{LOG_FILE}}\\" as critical"
exit 1
"""
    launcher_path = macos_dir / "InteractoTutorAI"
    launcher_path.write_text(launcher, encoding="utf-8")
    launcher_path.chmod(0o755)
    subprocess.run(["touch", str(APP_PATH)], check=False)


def main() -> None:
    png_path = ASSETS_DIR / "icon_1024.png"
    icns_path = ASSETS_DIR / "InteractoTutorAI.icns"
    build_icon_png(png_path)
    build_icns(png_path, icns_path)
    create_mac_app(icns_path)
    print(f"Installed macOS app bundle at: {APP_PATH}")


if __name__ == "__main__":
    main()
