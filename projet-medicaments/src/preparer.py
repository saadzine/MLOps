# ============================================================
# src/preparer.py — Pipeline étape 1 : Préparer les données
# Lit le CSV brut → écrit data/prepare/train.csv + test.csv
# ============================================================
import pandas as pd
import yaml, os, sys
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.dirname(__file__))
from features import charger_brut, construire_features

with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

def preparer():
    print("[PREPARER] Chargement des données brutes...")
    df_brut = charger_brut(P['data']['brut'])

    print("[PREPARER] Construction des features...")
    X, y = construire_features(df_brut)

    df_full = X.copy()
    df_full['cible'] = y.values

    Xtr, Xte, ytr, yte = train_test_split(
        X, y,
        test_size    = P['split']['test_size'],
        random_state = P['split']['random_state'],
        stratify     = y
    )

    os.makedirs('data/prepare', exist_ok=True)

    train = Xtr.copy(); train['cible'] = ytr.values
    test  = Xte.copy(); test['cible']  = yte.values

    train.to_csv(P['data']['train'], index=False)
    test.to_csv(P['data']['test'],  index=False)

    print(f"[PREPARER] ✅ Train : {len(train)} lignes → {P['data']['train']}")
    print(f"[PREPARER] ✅ Test  : {len(test)}  lignes → {P['data']['test']}")
    return len(train), len(test)

if __name__ == '__main__':
    preparer()
