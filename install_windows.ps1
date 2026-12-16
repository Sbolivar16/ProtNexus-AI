$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== Installing InteractoTutor AI (Windows) ===" -ForegroundColor Cyan
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv venv .venv
    uv pip install --python .venv\Scripts\python.exe -r requirements.txt
} else {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}
Write-Host "Done! Launch with: .\.venv\Scripts\python.exe run_app.py" -ForegroundColor Green
