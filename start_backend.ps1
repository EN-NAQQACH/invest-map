# ==============================================================================
# INVESTMAP — Démarrage du Backend FastAPI sous Windows PowerShell
# ==============================================================================

Write-Host ">>> Initialisation du Backend InvestMap sur http://127.0.0.1:8000 ..." -ForegroundColor Cyan

Set-Location -Path "$PSScriptRoot\backend"
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { $python = 'python' }
& $python -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
