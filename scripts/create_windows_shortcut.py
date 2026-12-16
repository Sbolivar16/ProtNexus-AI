"""Install a native Windows Desktop & Start Menu shortcut (.lnk) with custom .ico for ProtNexus AI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_icons import ASSETS_DIR, build_ico, build_icon_png  # noqa: E402


def main() -> None:
    png_path = build_icon_png(ASSETS_DIR / "icon_1024.png")
    ico_path = build_ico(png_path, ASSETS_DIR / "ProtNexusAI.ico")

    # Create silent VBScript launcher so Windows users don't see a console popup
    vbs_path = ROOT / "launch_protnexus.vbs"
    py_exe = ROOT / ".venv" / "Scripts" / "pythonw.exe"
    if not py_exe.exists():
        py_exe = ROOT / ".venv" / "Scripts" / "python.exe"
    vbs_content = (
        'Set WshShell = CreateObject("WScript.Shell")\n'
        f'WshShell.CurrentDirectory = "{ROOT}"\n'
        f'WshShell.Run """{py_exe}"" ""{ROOT / "run_app.py"}""", 0, False\n'
    )
    vbs_path.write_text(vbs_content, encoding="utf-8")

    ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Desktop = [Environment]::GetFolderPath("Desktop")
$StartMenu = Join-Path ([Environment]::GetFolderPath("Programs")) "ProtNexus AI.lnk"
foreach ($TargetLnk in @((Join-Path $Desktop "ProtNexus AI.lnk"), $StartMenu)) {{
    $Shortcut = $WshShell.CreateShortcut($TargetLnk)
    $Shortcut.TargetPath = "wscript.exe"
    $Shortcut.Arguments = '"{vbs_path}"'
    $Shortcut.WorkingDirectory = "{ROOT}"
    $Shortcut.IconLocation = "{ico_path}"
    $Shortcut.Description = "ProtNexus AI - Protein Interaction & 3D Studio"
    $Shortcut.Save()
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script], check=True)
    print("Created Windows Desktop and Start Menu shortcuts for ProtNexus AI.")


if __name__ == "__main__":
    main()
