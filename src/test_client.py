import json, requests

url = "http://127.0.0.1:8000/invocations"
headers = {"Content-Type": "application/json"}

# 1. Requete valide
payload_valide = {
    "dataframe_records": [
        {"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}
    ]
}

print("=== REQUETE VALIDE ===")
res_valide = requests.post(url, headers=headers, json=payload_valide)
print(f"Status: {res_valide.status_code}")
print(f"Response: {res_valide.text}")

# 2. Requete invalide (colonne manquante 'nuit' et colonne inconnue 'inconnue')
payload_invalide = {
    "dataframe_records": [
        {"montant": 8500.0, "anciennete": 3, "freq_24h": 9}
    ]
}

print("\n=== REQUETE INVALIDE (colonne manquante) ===")
res_invalide = requests.post(url, headers=headers, json=payload_invalide)
print(f"Status: {res_invalide.status_code}")
print(f"Response: {res_invalide.text}")
