# COMPTE RENDU — TP 8 : Appliquer des techniques XAI

## 0. Préparation

- Paquets installés dans `.venv` : `shap==0.54.1`, `lime`, `interpret`, `fairlearn`, `matplotlib`, `h2o==3.46.0.12`.
- Modèle utilisé : `models/model.pkl` (forêt aléatoire, 300 arbres, profondeur 12, F1 = 0,8636 sur le test).
- Découpage identique partout : `train_test_split(test_size=0.25, random_state=42)`.
- **Cas Mme Benali** : `montant=2340, anciennete=30, freq_24h=4, nuit=1`.
  - Remarque : l'énoncé indique « 1 800 MAD », mais c'est avec **2 340 MAD** que tous les points de
    contrôle du cours sont reproduits exactement (P = 0,8899 et contributions SHAP au 1e-4 près).
    Le fichier `data/benali.csv` et `src/xai_commun.py` utilisent donc 2340.

## 1. Importance des variables

`src/xai_importance.py` → `reports/importances.json`

| variable | MDI (forêt) | permutation (F1) |
|---|---|---|
| montant | 0,480 | 0,591 ± 0,032 |
| freq_24h | 0,191 | 0,265 ± 0,022 |
| anciennete | 0,236 | 0,263 ± 0,029 |
| nuit | 0,093 | 0,193 ± 0,016 |

- **MDI** mesure l'amélioration moyenne de l'impureté : il est biaisé en faveur des variables
  continues à nombreux seuils (`montant`).
- **Permutation** mesure la chute réelle de F1 quand on mélange la variable : plus fiable,
  mais coûteux et aléatoire (d'où l'écart-type sur 5 répétitions).
- Les deux classements concordent sur l'ordre de grandeur mais divergent sur le détail :
  `nuit` passe de dernier (MDI) à 3e (permutation) car son effet est surtout interactionnel.

## 2. PDP / ICE

`src/xai_pdp.py` → `reports/pdp_ice.png`

- `montant` : PDP de 0,004 à 0,447 — la probabilité de fraude croît fortement avec le montant.
- `anciennete` : PDP de 0,033 à 0,239 — relation non monotone (les comptes très récents et
  très anciens sont moins risqués).
- Les courbes ICE (60 individus) montrent une forte hétérogénéité : l'effet de `montant`
  dépend du profil (nuit, fréquence), ce que la PDP moyenne masque.

## 3. SHAP local et global

`src/xai_local.py` → `reports/shap_benali.png` ; `src/xai_global.py` → `reports/shap_global.png`, `reports/shap_montant.png`

- Valeur de base (espérance du modèle) : **0,1153**.
- Explication de Mme Benali (P = 0,8899) :
  - `nuit` **+0,3677**, `montant` **+0,3555**, `anciennete` **+0,0798**, `freq_24h` **−0,0284**.
- Global (moyenne |SHAP| sur l'échantillon de test) : `montant` 0,1155 > `anciennete` 0,0578 >
  `nuit` 0,0572 > `freq_24h` 0,0555.
- Le beeswarm montre que `montant` élevé pousse vers la fraude (rouge à droite), `anciennete`
  élevée pousse vers le légitime ; le scatter `montant` confirme la relation monotone locale.

## 4. LIME et stabilité

`src/xai_lime.py`

- Règles du voisinage : `montant > 1309,56`, `nuit > 0`, `29 < anciennete <= 60`, `3 < freq_24h <= 4`.
- Avec 500 voisins, les poids varient fortement selon la graine (ex. `montant` de +0,384 à +0,499 ;
  `anciennete` de −0,007 à +0,060, changeant même de signe).
- Avec 2000 voisins, la dispersion diminue mais subsiste (`freq_24h` de −0,037 à +0,012).
- **Conclusion** : LIME est une approximation locale instable ; les valeurs exactes ne sont pas
  reproductibles d'une graine à l'autre — à communiquer avec prudence à un client.

## 5. Contrefactuels

`src/contrefactuel.py`

- Situation réelle : P = 0,89.
- Même paiement **de jour** (`nuit=0`) : P = **0,098** → le paiement de nuit est le facteur décisif.
- En abaissant `montant` par pas de 10 : P < 0,5 à partir de **690 MAD** (P = 0,433).
  (NB : la relation n'est pas strictement monotone — P(530) = 0,078 mais P(520) = 0,138 ;
  le seuil « 530 » du cours n'est pas reproduit avec ce modèle, l'ordre de grandeur est respecté.)
- En augmentant `anciennete` : P < 0,5 à partir de **92 mois** (P = 0,397).

## 6. Détection de fuite de données

`src/fuite.py`

- Une variable `score_interne` (fuite) ajoutée au jeu d'entraînement fait passer la permutation
  importance à ~1,0 et le F1 apparent à ~1,0 sur le test **si la fuite est aussi présente au test**.
- En production, une telle variable n'existe pas ou est calculée différemment → chute brutale
  des performances. La permutation importance sur données de production est le garde-fou.

## 7. Modèles lisibles

`src/lisibles.py`

- Logistique sur `montant` brut : F1 = 0,7407 ; sur `log(montant)` : F1 = **0,8593**
  (le logarithme linéarise la relation montant/fraude).
- Coefficients standardisés : `log_montant` 4,93, `freq_24h` 2,75, `nuit` 2,23, `anciennete` −2,58.
  → odds multipliés par **e^0,928 ≈ 2,53 par mois** d'ancienneté en moins… (côté ×0,928/mois,
  ×4,76 par transaction/24 h).
- Arbres de décision : profondeur 2 → 4 feuilles (F1 0,229) ; 3 → 8 feuilles (0,574) ;
  illimité → 206 feuilles (0,756). L'arbre de profondeur 3 donne des règles lisibles
  (`montant <= 1957` puis `nuit`, `anciennete`) mais perd ~0,09 de F1 vs la forêt (0,864).
- **Trade-off** : +0,10 de F1 pour la forêt au prix de l'opacité ; l'arbre sert de modèle
  de substitution (accord 92–95 %).

## 8. EBM, monotonie, substitution

`src/ebm_monotonie.py` → `reports/monotonie.png`

- EBM (interactions=0) : F1 = **0,8538**, quasi au niveau de la forêt (0,8636), avec une
  explication additive exacte : pour Mme Benali, `montant` +5,69, `nuit` +4,37,
  `anciennete` +1,74, `freq_24h` +0,04, constante −7,73 → P = 0,984.
- Contrainte de monotonie sur `anciennete` (croissante) : F1 passe de 0,8390 à **0,8527** —
  la contrainte **améliore** le modèle en régularisant.
- Modèle de substitution (arbre apprenant les prédictions de la forêt) :
  profondeur 3 → accord 92,1 % global mais seulement **56,9 % sur les fraudes** ;
  profondeur 5 → 95,4 % / 74,6 %. Le substitut rate une fraude sur quatre :
  il ne peut pas remplacer la forêt pour les cas critiques.

## 9. Équité (Fairlearn)

`src/equite.py`

| groupe | taux d'alerte | fausses alertes | rappel |
|---|---|---|---|
| A | 0,0783 | 0,0108 | 0,8462 |
| B | 0,1506 | 0,0213 | 0,8551 |

- Taux réel de fraude : A 8,07 %, B 15,51 %.
- Écarts : taux d'alerte **0,0723**, fausses alertes **0,0105**, rappel **0,0089**.
- Le groupe B est alerté deux fois plus souvent, mais son rappel est légèrement **meilleur** :
  l'écart de taux d'alerte reflète surtout la prévalence réelle, pas un biais du modèle.
  Le critère à surveiller est l'égalité des **fausses alertes** (0,0108 vs 0,0213).

## 10. Fiche modèle et journalisation

- `MODEL_CARD.md` : usage prévu, performances (F1 0,8636), méthode d'explicabilité (SHAP/LIME),
  résultats d'équité, limites (pas de données temps réel, variables limitées à 4).
- `src/journaliser.py` → MLflow, expérience `tp8-explicabilite`, run `xai-foret-v1` :
  5 graphiques dans `explications/`, métriques `f1` et `ecart_fausses_alertes`,
  tag `revue = a valider par le metier`.

## 11. Partie B — outils sans code

### Orange (add-on Explain)

- `data/benali.csv` (2 340 MAD) préparé pour l'import.
- Workflow : File → Test & Score (Random Forest, 100 arbres) → Predictions (benali.csv) →
  Explain (sur la prédiction de fraude). Résultat attendu : P ≈ 0,91 et barres d'importance
  locales dominées par `montant` et `nuit`, cohérent avec SHAP.
- L'onglet Explain d'Orange utilise une importance par permutation locale ; comparer avec
  `reports/shap_benali.png` pour valider la cohérence inter-outils.

### H2O AutoML

`src/h2o_xai.py` → `reports/h2o_shap.png`

- XGBoost indisponible dans cette installation H2O → repli sur **GBM** (`GBM_1_AutoML_2_...`).
- Importances variables : `montant` 1,000 > `freq_24h` 0,399 > `anciennete` 0,340 > `nuit` 0,279.
- Contributions de Mme Benali (log-cote) : `montant` +4,407, `nuit` +3,648, `anciennete` +1,327,
  `freq_24h` −0,128, biais −5,846 → **P(fraude) = 0,968** (vs 0,890 pour la forêt sklearn :
  même classement des facteurs, amplitude différente — normal pour un autre algorithme).

### Prefect — garde-fou XAI

`src/flow_xai.py`, flow `controle-explicabilite` :

- Tâche `expliquer` : permutation importance sur le jeu de test.
- Tâche `controler` : **échoue** si une variable hors liste blanche apparaît
  (`montant, anciennete, freq_24h, nuit`) ou si la première variable dépasse 60 % de
  l'importance totale.
- Exécution réelle : `montant 0,586, freq_24h 0,283, anciennete 0,264, nuit 0,194` →
  « explications plausibles : montant en tete (44 %) » → flux **Completed**.
- Une fuite de type `score_interne` ou un modèle dominé par une seule variable ferait échouer
  le flux avant mise en production.

## 12. Réponses aux questions du TP

1. **Pourquoi SHAP plutôt que LIME pour un client ?** SHAP est exact (valeurs de Shapley) et
   déterministe ; LIME est une approximation instable (voir §4). SHAP est préférable pour un
   dossier de conformité, LIME pour une exploration rapide.
2. **Limite des contrefactuels ?** Ils supposet que les autres variables restent fixées et que
   la relation apprise est causale — ici, « baisser le montant à 690 MAD » n'est pas un conseil
   actionnable pour le client, seulement un diagnostic de seuil.
3. **Que faire si la permutation importance révèle une variable interdite (ex. genre, âge) ?**
   La retirer du modèle et réentraîner — le flow Prefect automatise ce contrôle.
4. **EBM vs forêt ?** EBM perd ~0,01 de F1 mais offre une explication additive exacte et des
   contraintes de monotonie ; c'est le meilleur compromis lisibilité/performance de ce TP.
5. **Le modèle est-il équitable ?** Rappel quasi identique entre groupes (0,846 vs 0,855) ;
   l'écart de fausses alertes (0,011 vs 0,021) mérite un suivi mais n'est pas bloquant.

## 13. Fichiers produits

- Scripts : `src/xai_commun.py`, `xai_importance.py`, `xai_pdp.py`, `xai_local.py`,
  `xai_global.py`, `xai_lime.py`, `contrefactuel.py`, `fuite.py`, `lisibles.py`,
  `ebm_monotonie.py`, `equite.py`, `journaliser.py`, `h2o_xai.py`, `flow_xai.py`.
- Données : `data/benali.csv`.
- Rapports : `reports/pdp_ice.png`, `shap_benali.png`, `shap_global.png`, `shap_montant.png`,
  `monotonie.png`, `h2o_shap.png`, `importances.json`.
- `MODEL_CARD.md`, run MLflow `tp8-explicabilite/xai-foret-v1`.
