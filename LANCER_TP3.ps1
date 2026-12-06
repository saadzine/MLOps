# ============================================================
# GUIDE DE LANCEMENT COMPLET DU TP3
# ============================================================
# Ouvrez 3 terminaux PowerShell séparés et suivez l'ordre.
#
# ─── TERMINAL 1 (serveur MLflow) ───────────────────────────
Set-Location C:\Users\Administrateur\Desktop\S2AD\EMSI\S9\MLOPS\MLFLOW
.venv\Scripts\Activate.ps1
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts --host 127.0.0.1 --port 5000
# Laissez ce terminal ouvert !

# ─── TERMINAL 2 (étapes 1 à 5) ─────────────────────────────
# Ouvrez un NOUVEAU terminal PowerShell, puis :
Set-Location C:\Users\Administrateur\Desktop\S2AD\EMSI\S9\MLOPS\MLFLOW
.venv\Scripts\Activate.ps1

# ÉTAPE 1 — 3 entraînements
python src\train_complet.py 200 8
python src\train_complet.py 300 12
python src\train_complet.py 500 16

# ÉTAPE 2 — Inspecter le modèle packagé
$m = Get-ChildItem mlartifacts -Recurse -Filter MLmodel | Select-Object -First 1
Get-ChildItem $m.DirectoryName
Get-Content $m.FullName -TotalCount 30

# (Optionnel) Version Python de l'inspection
python src\inspecter_modele.py

# ÉTAPE 3 — Enregistrer 3 versions dans le registre
python src\enregistrer_versions.py

# ÉTAPE 4 — Piloter les alias (staging / production)
python src\gerer_alias.py

# ÉTAPE 5 — Démontrer le retour arrière
python src\retour_arriere.py

# ─── TERMINAL 3 (serveur HTTP du modèle) ────────────────────
# Ouvrez un TROISIÈME terminal PowerShell, puis :
Set-Location C:\Users\Administrateur\Desktop\S2AD\EMSI\S9\MLOPS\MLFLOW
.venv\Scripts\Activate.ps1
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local
# Laissez ce terminal ouvert !

# ─── RETOUR DANS TERMINAL 2 (étapes 6 et 7) ────────────────
# ÉTAPE 6 — Requête valide
$corps = @{ dataframe_records = @(
        @{ montant = 8500; anciennete = 3; freq_24h = 9; nuit = 1 }
    ) 
} | ConvertTo-Json -Depth 5
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/invocations `
    -ContentType 'application/json' -Body $corps

# ÉTAPE 7 — Requête invalide (signature error)
$corps_invalide = @{ dataframe_records = @(
        @{ montant = 8500; anciennete = 3; freq_24h = 9 }
    ) 
} | ConvertTo-Json -Depth 5
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/invocations `
    -ContentType 'application/json' -Body $corps_invalide

# ─── Optionnel : client Python pour étapes 6+7 ──────────────
python src\client_http.py
