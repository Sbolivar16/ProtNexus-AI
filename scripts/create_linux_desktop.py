"""Install a native Linux .desktop launcher and application icon for ProtNexus AI."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_icons import ASSETS_DIR, build_icon_png  # noqa: E402


def main() -> None:
    png_1024 = build_icon_png(ASSETS_DIR / "icon_1024.png")
    icon_dir = Path.home() / ".local" / "share" / "icons" / "hicolor" / "256x256" / "apps"
    icon_dir.mkdir(parents=True, exist_ok=True)
    icon_dst = icon_dir / "protnexus-ai.png"
    Image.open(png_1024).convert("RGBA").resize((256, 256), Image.Resampling.LANCZOS).save(icon_dst)

    apps_dir = Path.home() / ".local" / "share" / "applications"
    apps_dir.mkdir(parents=True, exist_ok=True)
    desktop_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=ProtNexus AI
Comment=Interactive Protein-Protein Interaction & 3D Studio with AI Tutor
Exec={ROOT}/.venv/bin/python {ROOT}/run_app.py
Path={ROOT}
Icon={icon_dst}
Terminal=false
Categories=Science;Education;Biology;
StartupNotify=true
"""
    desktop_file = apps_dir / "protnexus-ai.desktop"
    desktop_file.write_text(desktop_content, encoding="utf-8")
    desktop_file.chmod(0o755)

    user_desktop = Path.home() / "Desktop"
    if user_desktop.exists():
        shutil.copy2(desktop_file, user_desktop / "ProtNexus AI.desktop")
        (user_desktop / "ProtNexus AI.desktop").chmod(0o755)

    print(f"Installed Linux launcher: {desktop_file}")


if __name__ == "__main__":
    main()
