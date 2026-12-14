# ==============================================================================
# INVESTMAP — Exécution des Tests Automatisés (Pytest) sous Windows PowerShell
# ==============================================================================

Write-Host ">>> Exécution de la suite de tests unitaires et d'intégration..." -ForegroundColor Yellow

Set-Location -Path "$PSScriptRoot\backend"
python -m pytest -v
