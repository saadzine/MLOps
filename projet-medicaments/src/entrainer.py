# ============================================================
# src/entrainer.py — Pipeline étape 2 : Entraîner le modèle
# Lit train.csv → écrit models/model.pkl
# ============================================================
import pandas as pd
import pickle, yaml, os, sys, time
from sklearn.preprocessing  import StandardScaler
from sklearn.pipeline       import make_pipeline
from sklearn.linear_model   import LogisticRegression
from sklearn.tree           import DecisionTreeClassifier
from sklearn.ensemble       import GradientBoostingClassifier
from sklearn.svm            import SVC
from sklearn.neural_network import MLPClassifier

with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

ALGO_MAP = {
    'logistic'           : (LogisticRegression(max_iter=1000, random_state=P['split']['random_state']), True),
    'decision_tree'      : (DecisionTreeClassifier(max_depth=8, random_state=P['split']['random_state']), False),
    'gradient_boosting'  : (GradientBoostingClassifier(
                                n_estimators  = P['model']['hyperparams'].get('n_estimators', 200),
                                max_depth     = P['model']['hyperparams'].get('max_depth', 4),
                                learning_rate = P['model']['hyperparams'].get('learning_rate', 0.1),
                                random_state  = P['split']['random_state']
                            ), False),
    'svm'                : (SVC(kernel='rbf', probability=True, random_state=P['split']['random_state']), True),
    'mlp'                : (MLPClassifier(hidden_layer_sizes=(64,32), max_iter=300, random_state=P['split']['random_state']), True),
}

def entrainer(algorithme=None):
    algo_key = algorithme or P['model']['algorithm']
    print(f"[ENTRAINER] Algorithme sélectionné : {algo_key}")

    estimateur, scaling = ALGO_MAP[algo_key]

    df = pd.read_csv(P['data']['train'])
    X  = df.drop(columns='cible')
    y  = df['cible']

    print(f"[ENTRAINER] Entraînement sur {len(X)} lignes, {X.shape[1]} features...")
    t0 = time.time()

    if scaling:
        clf = make_pipeline(StandardScaler(), estimateur)
    else:
        clf = estimateur

    clf.fit(X, y)
    duree = round(time.time() - t0, 3)

    os.makedirs('models', exist_ok=True)
    with open('models/model.pkl', 'wb') as fh:
        pickle.dump(clf, fh)

    print(f"[ENTRAINER] ✅ Modèle sauvegardé → models/model.pkl ({duree}s)")
    return algo_key, duree, X.columns.tolist()

if __name__ == '__main__':
    entrainer()
