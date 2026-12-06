# ============================================================
# src/comparer.py — Phase B : Comparaison d'algorithmes
# 5 algorithmes, 4 familles, dans medicaments-exploration
# ============================================================
import time, os, sys
import mlflow
import yaml
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, precision_score, recall_score
# ── Familles d'algorithmes (RandomForest & LightGBM INTERDITS) ──
from sklearn.linear_model   import LogisticRegression          # linéaire
from sklearn.tree           import DecisionTreeClassifier      # arbre seul
from sklearn.ensemble       import GradientBoostingClassifier  # boosting
from sklearn.svm            import SVC                         # SVM
from sklearn.neural_network import MLPClassifier               # réseau de neurones

sys.path.insert(0, os.path.dirname(__file__))
from features import charger_brut, construire_features

# ── Chargement params ─────────────────────────────────────────
with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

TRACKING_URI = P['mlflow']['tracking_uri']
EXPERIMENT   = P['mlflow']['experiment_exploration']
TEST_SIZE    = P['split']['test_size']
SEED         = P['split']['random_state']

# ── Algorithmes à comparer ────────────────────────────────────
# (nom lisible, estimateur, besoin de scaling ?)
ALGOS = [
    ("Logistic_Regression",    LogisticRegression(max_iter=1000, random_state=SEED), True),
    ("Decision_Tree",          DecisionTreeClassifier(max_depth=8, random_state=SEED), False),
    ("Gradient_Boosting",      GradientBoostingClassifier(n_estimators=200, max_depth=4, learning_rate=0.1, random_state=SEED), False),
    ("SVM_RBF",                SVC(kernel='rbf', C=1.0, probability=True, random_state=SEED), True),
    ("MLP_Neural_Network",     MLPClassifier(hidden_layer_sizes=(64,32), max_iter=300, random_state=SEED), True),
]

def comparer():
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT)

    # Chargement et feature engineering
    df_brut = charger_brut()
    X, y = construire_features(df_brut)
    n_features = X.shape[1]

    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=SEED, stratify=y
    )

    print(f"Train : {len(Xtr)} lignes | Test : {len(Xte)} lignes")
    print(f"Variables : {n_features} | Cible : G=1 ({y.sum()}) P=0 ({(y==0).sum()})\n")

    results = []
    for nom, estimateur, scaling in ALGOS:
        print(f"  → Entraînement : {nom} ...", end=' ', flush=True)
        t0 = time.time()

        # Pipeline avec ou sans scaling
        if scaling:
            clf = make_pipeline(StandardScaler(), estimateur)
        else:
            clf = estimateur

        clf.fit(Xtr, ytr)
        pred = clf.predict(Xte)
        duree = round(time.time() - t0, 3)

        f1  = round(f1_score(yte, pred, pos_label=1), 4)
        pre = round(precision_score(yte, pred, pos_label=1), 4)
        rec = round(recall_score(yte, pred, pos_label=1), 4)
        print(f"F1={f1}  Précision={pre}  Rappel={rec}  ({duree}s)")
        results.append((nom, f1, pre, rec, duree))

        # ── Run MLflow ──────────────────────────────────────
        with mlflow.start_run(run_name=nom):
            mlflow.log_params({
                'algorithme'  : nom,
                'n_features'  : n_features,
                'test_size'   : TEST_SIZE,
                'scaling'     : scaling,
            })
            mlflow.log_metrics({
                'f1'        : f1,
                'precision' : pre,
                'recall'    : rec,
                'duree_s'   : duree,
            })
            mlflow.set_tags({
                'jeu_de_donnees' : 'CNOPS Médicaments 2014',
                'source'         : 'data.gov.ma',
            })

    # ── Tableau récapitulatif ─────────────────────────────────
    print("\n" + "=" * 65)
    print(f"{'Algorithme':<30} {'F1':>6} {'Prec':>6} {'Rec':>6} {'Durée':>7}")
    print("-" * 65)
    for nom, f1, pre, rec, dur in sorted(results, key=lambda r: -r[1]):
        print(f"{nom:<30} {f1:>6.4f} {pre:>6.4f} {rec:>6.4f} {dur:>6.2f}s")
    print("=" * 65)

    meilleur = max(results, key=lambda r: r[1])
    print(f"\n✅ Meilleur algorithme : {meilleur[0]} (F1 = {meilleur[1]})")

if __name__ == '__main__':
    comparer()
