"""
Étape 6 & 7 — Client HTTP Python pour le modèle servi
Envoi d'une requête valide + requête invalide
"""
import requests, json, sys

URL = "http://127.0.0.1:8000/invocations"
HEADERS = {"Content-Type": "application/json"}

# ─── Étape 6 : Requête valide ────────────────────────────────
print("=" * 50)
print("ÉTAPE 6 — Requête valide")
print("=" * 50)

payload_valide = {
    "dataframe_records": [
        {"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}
    ]
}

try:
    r = requests.post(URL, headers=HEADERS, json=payload_valide, timeout=10)
    print(f"Status  : {r.status_code}")
    print(f"Réponse : {r.text}")
except requests.exceptions.ConnectionError:
    print("[ERREUR] Impossible de se connecter au serveur MLflow.")
    print("         Lancez d'abord : mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local")
    sys.exit(1)

# ─── Étape 7 : Requête invalide (colonne manquante) ──────────
print()
print("=" * 50)
print("ÉTAPE 7 — Requête invalide (colonne 'nuit' manquante)")
print("=" * 50)

payload_invalide = {
    "dataframe_records": [
        {"montant": 8500.0, "anciennete": 3, "freq_24h": 9}
        # 'nuit' est absent intentionnellement
    ]
}

r2 = requests.post(URL, headers=HEADERS, json=payload_invalide, timeout=10)
print(f"Status  : {r2.status_code}")
print(f"Réponse : {r2.text[:500]}")  # tronqué pour lisibilité
