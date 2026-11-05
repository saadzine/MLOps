# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
data/transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Le modele est entraine sur des donnees synthetiques (transactions.csv genere) : a re-entrainer sur des donnees reelles avant tout usage.
- L'explication SHAP depend du fond d'apprentissage (base value 0,115) : les contributions ne sont comparables qu'a l'interieur du meme modele.
- LIME est instable sur les variables secondaires (anciennete, freq_24h changent de signe selon la graine) : ne communiquer que les causes stables.
- L'equite n'a ete mesuree que sur un groupe fictif A/B : pas de donnee sensible reelle disponible.
- Le contrefactuel « payer de jour » n'est pas toujours actionnable par la cliente.
## Revue
Auteurs : Binome 07 - revue prevue dans 6 mois.
