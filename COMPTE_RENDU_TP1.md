# Compte Rendu — TP 2 : Mettre en œuvre un pipeline MLOps simple

**Binôme :** Binôme 07  
**Module :** Déploiement d'Applications Intelligentes · MLOps  
**Date :** 11 Octobre 2026  

---

## 1. Schéma d'Architecture du Pipeline

Le pipeline sépare nettement la configuration (`params.yaml`), la validation des données brutes, la préparation, l'entraînement et l'évaluation avec garde-fou.

```mermaid
graph TD
    P[params.yaml] -->|Hyperparamètres & Seuils| PIPELINE[pipeline.py]
    D[data/transactions.csv] --> V[Étape 0 : valider.py]
    V -->|Données conformes| PREP[Étape 1 : preparer.py]
    PREP --> TR[data/prepare/train.csv]
    PREP --> TE[data/prepare/test.csv]
    TR --> ENT[Étape 2 : entrainer.py]
    ENT --> MOD[models/model.pkl]
    MOD --> EVAL[Étape 3 : evaluer.py]
    TE --> EVAL
    EVAL --> REP[reports/metrics.json & confusion.png]
    REP --> VAL{F1 >= seuil ?}
    VAL -->|Oui: F1 >= 0.82| REG[MLflow Model Registry : fraude-tp2]
    VAL -->|Non: F1 < 0.82| REF[Tag statut=refuse & Arrêt Pipeline]
```

---

## 2. Réponses aux Questions du Compte Rendu

### Question 1 : Pourquoi l'étape d'entraînement ne doit-elle jamais refaire elle-même le découpage train / test ?
Si l'étape d'entraînement refaisait elle-même le découpage, il y aurait un risque majeur de fuite de données (*data leakage*) ou de découpages incohérents entre l'entraînement et l'évaluation. En figeant les fichiers intermédiaires `train.csv` et `test.csv` lors de l'étape de préparation :
1. On garantit que l'évaluation porte **rigoureusement et de façon déterministe sur les mêmes données**, assurant la comparabilité stricte entre différentes versions de modèles.
2. On respecte le principe de **responsabilité unique** : l'entraînement ne s'occupe que de consommer un jeu d'entraînement préparé sans se préoccuper de l'échantillonnage.

### Question 2 : Quel intérêt y a-t-il à structurer les exécutions en parent et enfants plutôt qu'en une seule ?
1. **Traçabilité granulaire et modularité** : Chaque étape (`valider`, `preparer`, `entrainer`, `evaluer`) dispose de sa propre exécution enfant avec ses paramètres, temps d'exécution et artefacts dédiés. Si une étape échoue, on sait immédiatement laquelle et pourquoi.
2. **Vision globale et gouvernance** : L'exécution parente agrège le résultat global du pipeline (métriques finales, décision d'enregistrement ou de rejet, tags globaux), permettant un suivi clair dans l'UI MLflow sans noyer les détails dans une exécution monolithique.
3. **Réutilisabilité / Caching** : Dans des orchestrateurs avancés, ce découpage permet de ne réexécuter que les étapes modifiées.

### Question 3 : Le seuil de validation est fixé à 0,82. Comment le choisiriez-vous dans un vrai projet ?
Dans un projet réel de production :
1. **Par rapport à un baseline métier ou modèle en production** : Le seuil doit être au moins égal ou supérieur à la performance du modèle actuellement en production (pour éviter toute régression).
2. **Par rapport aux coûts métier (analyse coût-bénéfice)** : Comme exploré dans le Défi 2, un seuil de score ou de F1 dépend des coûts financiers asymétriques des faux positifs (coût d'investigation d'une fausse alerte) et des faux négatifs (perte financière directe d'une fraude non détectée).
3. **Sur validation croisée / jeu de validation temporel (out-of-time)** : Pour s'assurer que le seuil n'est pas sur-optimisé sur un seul jeu de test mais robuste aux dérives de données (*data drift*).

### Question 4 : Que se passe-t-il si deux étudiants lancent le pipeline avec des params.yaml différents sans le versionner ?
1. **Perte de reproductibilité** : Les résultats ne pourront pas être réconciliés ou reproduits car le code source seul n'explique pas la divergence des métriques.
2. **Conflit d'état local** : Si le fichier `params.yaml` n'est pas versionné dans Git, l'un des étudiants écrase les réglages de l'autre sans historique traçable.
3. **Compensation via MLflow** : Heureusement, grâce à `mlflow.log_params({**P['preparation'], **P['entrainement']})`, chaque run MLflow conserve l'empreinte exacte des hyperparamètres utilisés au moment de l'exécution, même si Git ne l'avait pas sauvegardé. D'où l'importance de coupler le versionnement Git et le tracking MLflow.

### Question 5 : Quelle étape du pipeline serait la plus coûteuse sur un vrai jeu de données, et que cela implique-t-il ?
Sur des données réelles (des millions à des milliards de transactions bancaires) :
- **L'étape la plus coûteuse** est l'étape de **préparation / feature engineering** (jointures, agrégations glissantes sur 24h/30 jours, encodage) et l'**entraînement** des modèles lourds.
- **Implications architecturales** :
  1. Utilisation de systèmes distribués (Spark, Databricks, SQL / dbt) pour la préparation.
  2. Mise en place de **caching d'artefacts** : si les données n'ont pas changé et les paramètres de préparation sont identiques, on saute la préparation pour ne pas recalculer inutilement.
  3. Orchestration par des DAGs intelligents (DVC, Airflow, Kubeflow) qui ne relancent que les nœuds invalidés.

### Question 6 : Avec stratify=df['fraude'], le F1 passe de 0,8636 à 0,7849. Le modèle est-il devenu moins bon ? Que mesure-t-on réellement ?
- **Non, le modèle n'est pas devenu intrinsèquement moins bon.**
- **Explication** : Sans stratification, le hasard du découpage aléatoire (`random_state=42`) a produit une distribution spécifique (des transactions plus simples à prédire dans le jeu de test ou une proportion différente). En imposant la stratification (`stratify=df['fraude']`), on force la distribution exacte des classes dans le test set.
- **Ce que l'on mesure réellement** : Une métrique sur un échantillon donné mesure conjointement la qualité intrinsèque du modèle ET la difficulté / représentativité du jeu de test. Comparer deux scores F1 n'a de sens scientifique **que si l'échantillon de test est rigoureusement identique**.

---

## 3. Résultats des Étapes et Défis

### Étape 5 : Exécution du Pipeline et Validation
```
validation OK : 5000 lignes, taux de fraude 11.4%
preparation : 3750 lignes train / 1250 lignes test
entrainement : modele ecrit dans models/model.pkl
evaluation : {'f1': 0.8636, 'precision': 0.8769, 'recall': 0.8507}
Successfully registered model 'fraude-tp2'.
Created version '1' of model 'fraude-tp2'.
modele accepte (F1 0.8636 >= 0.82) et enregistre
```

### Étape 6 : Test du Garde-Fou (max_depth: 2)
```
evaluation : {'f1': 0.2013, 'precision': 1.0, 'recall': 0.1119}
modele refuse : F1 0.2013 < seuil 0.82
code de sortie : 1
Tag appliqué dans MLflow : statut = refuse
```

---

### Défi 1 — Le meilleur modèle sous contraintes
- **Modèle de base (300 arbres, profondeur 12)** :
  - Taille : 8.15 Mo
  - Latence : 56.0 ms (médiane sur 1250 lignes)
  - F1 : 0.8636
  - Contraintes : Taille > 2 Mo -> **NON respectées**.
- **Modèle optimisé (60 arbres, profondeur 14)** :
  - Taille : 1.65 Mo (inférieur à la limite de 2.0 Mo)
  - Latence : 9.2 ms (plus de 3x plus rapide que la base)
  - F1 : 0.8615 (supérieur au seuil de 0.82)
  - Contraintes : **OK / Respectées**.
- **Analyse** : Réduire le nombre d'arbres de 300 à 60 divise la taille et le temps d'inférence par plus de 4 tout en maintenant un F1 quasi identique (0.8615 vs 0.8636).

### Défi 2 — Le seuil qui coûte le moins cher
- **Résultats obtenus (`src/seuil_cout.py`)** :
  - Seuil par défaut 0.50 : Coût = **20 800 MAD** (20 FN à 1 000 MAD + 16 FP à 50 MAD).
  - Meilleur seuil trouvé : **0.06**
  - Coût au seuil 0.06 : **7 500 MAD** (2 FN à 1 000 MAD + 110 FP à 50 MAD).
  - Économie financière réalisée : **13 300 MAD** (réduction de 64% du coût global).
- **Analyse d'impact métier** :  
  L'économie provient de la quasi-élimination des fraudes non détectées (passant de 20 à 2, soit 18 000 MAD de pertes évitées). Le prix opérationnel de cette économie est un accroissement du travail de l'équipe de sécurité financière, qui doit traiter **110 alertes au lieu de 16 (+94 investigations manuelles)**.

### Défi 3 — Validation des données (`src/valider.py`)
- **Résultat sur données saines** :
  ```
  validation OK : 5000 lignes, taux de fraude 11.4%
  ```
- **Résultat sur données corrompues (`data/transactions_corrompu.csv`)** :
  ```
  VALIDATION ECHOUEE
   - valeurs manquantes : 25
   - montants <= 0 : 40 lignes
   - nuit doit valoir 0 ou 1
  Exit code: 1
  ```
- **Analyse** : L'étape 0 intercepte les anomalies dès l'ingestion, évitant d'entraîner un modèle sur des données corrompues ou de polluer l'historique MLflow.

### Défi 4 — Reproductibilité croisée
- **Facteurs garantissant la reproductibilité** :
  1. Fixation des graines aléatoires (`random_state=42`) pour le découpage train/test et l'algorithme Random Forest.
  2. Fichier `requirements.txt` figeant les bibliothèques (`scikit-learn`, `mlflow`, `pandas`, `pyyaml`, `joblib`, `skops`).
  3. Fichier `MLproject` avec `--env-manager local` permettant une exécution reproductible en une seule commande : `mlflow run . --experiment-name tp2-pipeline`.
