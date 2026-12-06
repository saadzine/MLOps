# ============================================================
# TP3 — Étape 6 : Servir le modèle promu en HTTP
# À exécuter dans un terminal SÉPARÉ (terminal 3)
# ============================================================

$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root

# Active le venv
& ".venv\Scripts\Activate.ps1"

$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"

Write-Host "`n[INFO] Démarrage du serveur d'inférence MLflow sur le port 8000..." -ForegroundColor Cyan
Write-Host "[INFO] Modèle servi : models:/fraude@production" -ForegroundColor Cyan
Write-Host "[INFO] Endpoint : http://127.0.0.1:8000/invocations" -ForegroundColor Cyan
Write-Host "[INFO] Ctrl+C pour arrêter`n" -ForegroundColor Yellow

mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local
