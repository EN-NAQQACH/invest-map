# ==============================================================================
# INVESTMAP — Réinitialisation des Données de Démonstration Jury
# ==============================================================================

Write-Host ">>> Réinitialisation des données de démo (SmartDrop, Reels, Comptes)..." -ForegroundColor Cyan

Set-Location -Path "$PSScriptRoot\backend"
python -m app.services.seed_data
