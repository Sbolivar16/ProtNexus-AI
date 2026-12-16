$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== Installing ProtNexus AI (Windows) ===" -ForegroundColor Cyan
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv venv .venv
    uv pip install --python .venv\Scripts\python.exe -r requirements.txt
} else {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}

Write-Host "Creating Desktop and Start Menu shortcuts..." -ForegroundColor Cyan
.\.venv\Scripts\python.exe scripts\create_windows_shortcut.py

Write-Host "Done! Open 'ProtNexus AI' from your Desktop or Start Menu." -ForegroundColor Green
