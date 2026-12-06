# ============================================================
# src/client_http.py — Phase D : Test du serveur HTTP
# Requête valide + requête invalide (signature enforcement)
# ============================================================
import requests, sys

URL     = "http://127.0.0.1:8000/invocations"
HEADERS = {"Content-Type": "application/json"}

# ── Requête valide : 2 médicaments (1 générique, 1 princeps) ─
print("=" * 55)
print("ÉTAPE 6 — Requête valide (2 médicaments)")
print("=" * 55)

payload_valide = {
    "dataframe_records": [
        # Médicament 1 : générique probable (nb_concurrents élevé)
        {
            "taux_remboursement_num": 70.0,
            "dosage_num"            : 500.0,
            "ppv_clean"             : 45.0,
            "ph_clean"              : 30.0,
            "prix_br_clean"         : 40.0,
            "ratio_br_ppv"          : 0.89,
            "diff_ppv_ph"           : 15.0,
            "nb_concurrents"        : 18.0,
            "part_generiques_dci"   : 0.82,
        },
        # Médicament 2 : princeps probable (seul sur sa molécule)
        {
            "taux_remboursement_num": 70.0,
            "dosage_num"            : 100.0,
            "ppv_clean"             : 350.0,
            "ph_clean"              : 280.0,
            "prix_br_clean"         : 310.0,
            "ratio_br_ppv"          : 0.886,
            "diff_ppv_ph"           : 70.0,
            "nb_concurrents"        : 1.0,
            "part_generiques_dci"   : 0.0,
        },
    ]
}

try:
    r = requests.post(URL, headers=HEADERS, json=payload_valide, timeout=10)
    print(f"Status  : {r.status_code}")
    print(f"Réponse : {r.text}")
except requests.exceptions.ConnectionError:
    print("[ERREUR] Serveur non disponible.")
    print("Lancez d'abord : mlflow models serve -m 'models:/medicament-generique@production' -p 8000 --env-manager local")
    sys.exit(1)

# ── Requête invalide : colonne manquante ─────────────────────
print()
print("=" * 55)
print("ÉTAPE 7 — Requête invalide (colonne manquante)")
print("=" * 55)

payload_invalide = {
    "dataframe_records": [
        # 'nb_concurrents' et 'part_generiques_dci' manquants
        {
            "taux_remboursement_num": 70.0,
            "dosage_num"            : 500.0,
            "ppv_clean"             : 45.0,
        }
    ]
}

r2 = requests.post(URL, headers=HEADERS, json=payload_invalide, timeout=10)
print(f"Status  : {r2.status_code}")
print(f"Réponse : {r2.text[:600]}")
