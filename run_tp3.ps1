# ============================================================
# TP3 — Script maître PowerShell
# Lance chaque étape dans l'ordre et affiche les résultats
# ============================================================

$Root = $PSScriptRoot
Set-Location $Root

# Active l'environnement virtuel
Write-Host "`n[ENV] Activation du venv..." -ForegroundColor Cyan
& ".venv\Scripts\Activate.ps1"

# ─── Étape 1 : 3 entraînements ───────────────────────────────
Write-Host "`n========================================" -ForegroundColor Yellow
Write-Host " ÉTAPE 1 — Journaliser une exécution complète" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow

$configs = @('200 8', '300 12', '500 16')
foreach ($cfg in $configs) {
    $parts = $cfg -split ' '
    Write-Host "`n  -> python src\train_complet.py $($parts[0]) $($parts[1])"
    python src\train_complet.py $parts[0] $parts[1]
}

# ─── Étape 2 : Inspecter le modèle ───────────────────────────
Write-Host "`n========================================" -ForegroundColor Yellow
Write-Host " ÉTAPE 2 — Inspecter le modèle packagé" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
python src\inspecter_modele.py

# ─── Étape 3 : Enregistrer les versions ──────────────────────
Write-Host "`n========================================" -ForegroundColor Yellow
Write-Host " ÉTAPE 3 — Enregistrer trois versions dans le registre" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
python src\enregistrer_versions.py

# ─── Étape 4 : Piloter les alias ─────────────────────────────
Write-Host "`n========================================" -ForegroundColor Yellow
Write-Host " ÉTAPE 4 — Piloter le cycle de vie par alias" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
python src\gerer_alias.py

# ─── Étape 5 : Retour arrière ────────────────────────────────
Write-Host "`n========================================" -ForegroundColor Yellow
Write-Host " ÉTAPE 5 — Démontrer le retour arrière" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
python src\retour_arriere.py

Write-Host "`n========================================" -ForegroundColor Green
Write-Host " ÉTAPES 1-5 TERMINÉES" -ForegroundColor Green
Write-Host " Lancez maintenant l'étape 6 (serveur HTTP) dans un terminal séparé :" -ForegroundColor Green
Write-Host '   $env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"' -ForegroundColor White
Write-Host "   mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Green
