# ==============================================================================
# INVESTMAP — Démarrage du Frontend React / Vite sous Windows PowerShell
# ==============================================================================

Write-Host ">>> Lancement du serveur de développement Vite sur http://localhost:5173 ..." -ForegroundColor Green

Set-Location -Path "$PSScriptRoot\frontend"
npm.cmd run dev
