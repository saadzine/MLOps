# Compte Rendu — TP 3 : Enregistrer modèles et artefacts dans MLflow

**Binôme :** Binôme 07  
**Module :** Déploiement d'Applications Intelligentes · MLOps  
**Date :** 11 Octobre 2026  

---

## 1. Objectifs Réalisés

1. **Initialisation et traçabilité DVC/Git** : Initialisation de DVC avec remote local `C:\dvcstore` et commit Git de configuration.
2. **Journalisation complète (`src/train_complet.py`)** :
   - Hyperparamètres (`n_estimators`, `max_depth`)
   - Métriques ($F_1$, précision, rappel, ROC-AUC)
   - Tags de gouvernance (`auteur`, `commit`, `jeu_de_donnees`)
   - Artefacts visuels et d'explicabilité (`confusion.png`, `importances.json`)
   - Packaging du modèle avec signature explicite et environnement d'exécution.
3. **Inspection du modèle packagé** : Analyse des flavors, dépendances et schémas d'entrée dans `MLmodel`.
4. **Gestion du Model Registry (`src/enregistrer_versions.py`)** : Enregistrement des 3 meilleures exécutions sous le modèle `fraude` (versions 1, 2 et 3).
5. **Gestion du cycle de vie par alias (`src/gerer_alias.py`)** : Attribution des alias `production` (v1) et `staging` (v2).
6. **Démonstration du retour arrière immédiat (`src/retour_arriere.py`)** : Promotion de la v2 en production puis retour arrière vers la v1 sans changer le code client ni redéployer.
7. **Service HTTP & Validation de la signature (`src/test_client.py`)** :
   - Service du modèle promu sur `http://127.0.0.1:8000/invocations`.
   - Requête valide acceptée avec prédiction conforme (`predictions: [1]`).
   - Requête invalide interceptée avec code HTTP 400 et message d'erreur explicite grâce à la signature.

---

## 2. Réponses aux Questions du Compte Rendu

### Question 1 : Citez trois éléments contenus dans le dossier model en plus du fichier sérialisé, et leur utilité.
1. **`MLmodel`** : Fichier de métadonnées décrivant les flavors (`python_function`, `sklearn`), les chemins des artefacts, et la signature complète (noms et types des colonnes attendues en entrée et prédites en sortie).
2. **`requirements.txt` (et `python_env.yaml` / `conda.yaml`)** : Spécification exacte des bibliothèques et versions de l'environnement Python nécessaires pour réexécuter le modèle de manière 100% reproductible sur n'importe quelle machine.
3. **`input_example.json`** : Échantillon concret des données d'entrée utilisé lors de l'enregistrement, servant de documentation vivante et de test de validation automatique du format.

### Question 2 : Quelle est la différence entre une version et un alias ? Pourquoi le service d'inférence utilise-t-il un alias ?
- **Version** : C'est un numéro immuable et incrémental (`1`, `2`, `3`) attaché à un artefact figé dans le temps. Une version ne peut pas être modifiée.
- **Alias** : C'est une étiquette mobile et sémantique (comme `production`, `staging`, `champion`) pointant vers une version spécifique à un instant donné.
- **Pourquoi utiliser un alias pour l'inférence** : Le client ou l'API interroge `models:/fraude@production`. Déployer une nouvelle version ou effectuer un retour arrière (*rollback*) en cas d'incident consiste simplement à déplacer l'étiquette `production` vers une autre version dans MLflow, sans aucune recompilation, reconstruction d'image ou modification de code côté client.

### Question 3 : Vous devez expliquer une décision prise il y a six mois. Quelles informations journalisées mobilisez-vous ?
1. **Les hyperparamètres** : Les réglages exacts qui ont configuré l'algorithme (`n_estimators: 500`, `max_depth: 16`).
2. **Les métriques de performance** : Les scores de validation complets ($F_1$, précision, rappel, ROC-AUC) démontrant la pertinence du choix.
3. **L'importance des variables (`reports/importances.json`)** : La contribution relative de chaque variable (`montant`, `anciennete`, `freq_24h`, `nuit`) pour justifier la logique métier du modèle.
4. **La matrice de confusion (`reports/confusion.png`)** : La proportion exacte de faux positifs et faux négatifs acceptés lors de la validation.
5. **Les tags d'audit** : Le nom de l'auteur, le hash du commit Git (code source exact) et la version des données d'entraînement.

### Question 4 : Pourquoi journaliser le commit Git et la version du jeu de données comme tags de l'exécution ?
En MLOps, la reproductibilité repose sur le triptyque :
$$\text{Modèle} = \text{Code (Git)} + \text{Données (DVC)} + \text{Hyperparamètres (MLflow)}$$
Si le code ou les données évoluent sans traçabilité, il devient impossible de reproduire le même modèle. Les tags relient l'exécution MLflow au commit Git exact dans l'historique et au jeu de données utilisé.

### Question 5 : Quel est l'intérêt de la signature du modèle pour l'équipe qui développera l'API au TP 10 ?
- La signature établit un **contrat d'interface formel** (type contrat OpenAPI/Swagger) entre les Data Scientists et les développeurs d'API.
- Elle permet un filtrage de sécurité dès l'entrée HTTP : si une requête client omet un champ requis ou transmet un mauvais type de données, MLflow rejette immédiatement la requête avec un code HTTP 400 documenté (`Model is missing inputs ['nuit']`), empêchant tout crash silencieux ou comportement indéfini en aval.

---

## 3. Traces et Résultats d'Exécution

### Étape 1 — Entraînement et Journalisation
```powershell
python src/train_complet.py 200 8   # F1 = 0.8549
python src/train_complet.py 300 12  # F1 = 0.8636
python src/train_complet.py 500 16  # F1 = 0.8669
```

### Étape 2 — Contenu du Modèle Packagé
```powershell
Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
-a----        11/10/2026     20:42            256 conda.yaml
-a----        11/10/2026     20:42            734 MLmodel
-a----        11/10/2026     20:42       13067507 model.skops
-a----        11/10/2026     20:42            121 python_env.yaml
-a----        11/10/2026     20:42            116 requirements.txt
```

### Étape 3 — Enregistrement des Versions
```
version 1 - F1 0.8669
version 2 - F1 0.8636
version 3 - F1 0.8549
```

### Étape 4 — Affectation des Alias
```
staging -> version 2
production -> version 1
```

### Étape 5 — Démonstration du Retour Arrière
```
servi : [1]  # Modèle v2 promu en production
servi : [1]  # Retour arrière immédiat vers v1 (sans changer le code client)
```

### Étape 6 & 7 — Serveur HTTP et Vérification de la Signature
```
=== REQUETE VALIDE ===
Status: 200
Response: {"predictions": [1]}

=== REQUETE INVALIDE (colonne manquante 'nuit') ===
Status: 400
Response: {"error_code": "INVALID_PARAMETER_VALUE", "message": "Failed to predict data ... Error: Model is missing inputs ['nuit'].", "sqlstate": "KAM01", "error_class": "SCHEMA_ENFORCEMENT_FAILED"}
```
