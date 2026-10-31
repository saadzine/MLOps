# TP 4 — Compte rendu : Versionner données et expérimentations avec DVC

**Binôme :** Binôme 07  
**Module :** Déploiement d'Applications Intelligentes · MLOps  
**Date :** 31 octobre 2026  
**Dépôt :** `tp2` (branche `master`) · tags `v1`, `v2`, `v3`

---

## Installation

DVC 3.67.1, dépôt initialisé, remote local par défaut :

```
C:\dvcstore
```

Résultat : `Initialized DVC repository` (commit `e2d19e4`) puis `Setting 'local' as a default remote`.

---

## Étape 1 — Git ne convient pas aux gros fichiers

| Mesure | Valeur |
|---|---|
| `data/gros.csv` (400 copies du CSV) | **32,8 Mo** |
| Taille de `.git` après `git commit` | **29,9 Mo** |
| Taille de `.git` après `git reset --hard HEAD~1` et suppression du CSV | **29,9 Mo** (inchangée) |

Le fichier a disparu du répertoire de travail mais reste dans l'historique Git.

---

## Étape 2 — Versionner le jeu de données (v1)

Pointeur `data/transactions.csv.dvc` (102 octets) :

```yaml
outs:
- md5: cf9f6f86c141e7df32c61715c493483f
  size: 85902
  hash: md5
  path: transactions.csv
```

`dvc push` : **1 file pushed**. Tag **v1**. Première ligne : `493.42,4,3,0,0`.

---

## Étape 3 — Deuxième collecte (v2)

Montants × 1,3. `dvc status` a vu `modified: data/transactions.csv`.

```yaml
outs:
- md5: 21e203794a21e494f757ce4d886c6265
  size: 86374
  hash: md5
  path: transactions.csv
```

`dvc push` : **1 file pushed**. Tag **v2**. Première ligne : `641.45,4,3,0,0`.

---

## Étape 4 — Retour arrière code + données

```
git checkout v1 ; dvc checkout  →  493.42,4,3,0,0
git checkout master ; dvc checkout  →  641.45,4,3,0,0
```

`641.45 = 493.42 × 1.3` : le couple Git (pointeur) + DVC (contenu) est cohérent.

---

## Étape 5 — Pipeline `dvc.yaml`

Trois étapes : `preparer` → `entrainer` → `evaluer`. Métrique `reports/metrics.json` avec `cache: false`.

Premier `dvc repro` :

```
Running stage 'preparer':
Running stage 'entrainer':
Running stage 'evaluer':
evaluation : {'f1': 0.8636, 'precision': 0.8769, 'recall': 0.8507}
Generating lock file 'dvc.lock'
```

`dvc dag` : `transactions.csv.dvc` → `preparer` → `entrainer` et `evaluer` (les deux dépendent de `data/prepare`).

---

## Étape 6 — Cache et déclenchement ciblé

Deuxième `dvc repro` (rien n'a changé) :

```
Stage 'preparer' didn't change, skipping
Stage 'entrainer' didn't change, skipping
Stage 'evaluer' didn't change, skipping
Data and pipelines are up to date.
```

Après `max_depth: 12` → `6` :

```
Stage 'preparer' didn't change, skipping
Running stage 'entrainer':
Running stage 'evaluer':
```

```
Path                  f1      precision    recall
reports\metrics.json  0.8306  0.9035       0.7687
```

---

## Étape 7 — Expérimentations (`dvc exp`)

Aucun commit Git créé pour les essais. Baseline `master` : `n_estimators=300`, `max_depth=12`.

| Expérience | n_estimators | max_depth | f1 | precision | recall |
|---|---:|---:|---:|---:|---:|
| **master** (HEAD) | 300 | 12 | **0.8636** | 0.8769 | 0.8507 |
| `treen-eyas` | 300 | 8 | 0.8594 | 0.9016 | 0.8209 |
| `front-yack` | 300 | 16 | 0.8626 | 0.8828 | 0.8433 |
| `hated-thaw` | 600 | 20 | 0.8593 | 0.8760 | 0.8433 |

`dvc metrics diff HEAD` (workspace = dernière exp) :

| Métrique | HEAD | workspace | écart |
|---|---:|---:|---:|
| f1 | 0.8636 | 0.8593 | −0.0043 |
| precision | 0.8769 | 0.876 | −0.0009 |
| recall | 0.8507 | 0.8433 | −0.0074 |

Le meilleur F1 reste la baseline (`max_depth=12`). L'historique Git n'a pas été pollué.

---

## Étape 8 — Clone collègue + `dvc pull`

Tag **v3** sur `766ff93` (`feat: pipeline DVC en trois etapes`).

**Avant `dvc pull`** (dans `%TEMP%\collegue_tp4\data`) : `.gitignore`, `transactions.csv.dvc`, `transactions_corrompu.csv` — **pas** le CSV de données.

**Après `dvc pull`** : `5 files fetched and 4 files added` puis `data/transactions.csv` (86 374 octets).

| Poste | Taille | MD5 |
|---|---:|---|
| Original | 86 374 | `21E203794A21E494F757CE4D886C6265` |
| Collègue après `dvc pull` | 86 374 | `21E203794A21E494F757CE4D886C6265` |

Empreinte identique au pointeur DVC v2 (`md5: 21e203794a21e494f757ce4d886c6265`).

---

## Questions

### 1. Pourquoi la taille du dépôt `.git` ne redescend-elle pas après suppression du gros fichier ?

Git est un journal **append-only**. `git reset --hard` et `rm` enlèvent le fichier du **working tree** et déplacent `HEAD`, mais le blob reste dans `.git/objects` (et éventuellement dans le packfile). Tant qu'on n'exécute pas un `git gc` agressif (et que le commit est encore atteignable via le reflog), chaque clone télécharge ce blob **pour toujours**.

### 2. Que contient le fichier `.dvc`, et où se trouvent réellement les données ?

Le `.dvc` est un **pointeur YAML** : hash MD5, taille, nom du fichier. Les octets du CSV sont dans le **cache DVC** (`.dvc/cache`) et, après `dvc push`, dans le remote `C:\dvcstore`. Git ne versionne que les ~100 octets du pointeur.

### 3. Un collègue lance `git checkout v1` mais oublie `dvc checkout`. Que risque-t-il concrètement ?

Git restaure le **pointeur** v1, pas le CSV. Le working tree garde souvent encore les données v2 (montants × 1,3). Il entraînera alors un modèle sur la **mauvaise version** des données tout en croyant être sur v1 : code et données **désynchronisés**, résultats non reproductibles.

### 4. Vous modifiez uniquement `max_depth`. Pourquoi l'étape de préparation n'est-elle pas rejouée ?

DVC compare les empreintes des **deps** et **params** de chaque stage. `preparer` ne dépend que de `src/preparer.py`, `data/transactions.csv` et `preparation.test_size`. `entrainement.max_depth` n'en fait pas partie, donc le cache de `preparer` est valide. Seuls `entrainer` puis `evaluer` sont relancés.

### 5. DVC et MLflow se recouvrent-ils ? Pourquoi les deux ?

Ils se **complètent**, ils ne se remplacent pas.

| | DVC | MLflow |
|---|---|---|
| Rôle | Versionner **données**, pipelines, reproductibilité des étapes | Journaliser **runs**, métriques, artefacts, registre de modèles |
| Unité | Stage (`dvc.yaml`) + cache par hash | Run / expérience / Model Registry |
| Ce qu'on compare | `dvc exp show` (params + métriques sans commit) | UI Tracking (courbes, artefacts, alias `champion`) |

On utilise les deux : DVC garantit *avec quelles données et quel graphe* le modèle a été produit ; MLflow garantit *quel run* est en production et comment le servir.

---

## Livrables

- `dvc.yaml`, `params.yaml`, `dvc.lock`, `data/transactions.csv.dvc`
- Sorties des deux `dvc repro` (exécution puis cache) : sections 5 et 6
- Tableau `dvc exp show` : section 7
- Preuve clone + `dvc pull` + MD5 identiques : section 8
- Réponses aux 5 questions : ci-dessus
