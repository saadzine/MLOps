# ============================================================
# src/evaluer.py — Pipeline étape 3 : Évaluer le modèle
# Lit models/model.pkl + test.csv → écrit reports/metrics.json
# et reports/confusion.png
# ============================================================
import pandas as pd
import pickle, json, yaml, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (f1_score, precision_score, recall_score,
                             ConfusionMatrixDisplay)

with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

def evaluer():
    print("[EVALUER] Chargement du modèle et des données de test...")

    with open('models/model.pkl', 'rb') as fh:
        clf = pickle.load(fh)

    df  = pd.read_csv(P['data']['test'])
    X   = df.drop(columns='cible')
    y   = df['cible']

    pred = clf.predict(X)

    f1  = round(f1_score(y, pred, pos_label=1), 4)
    pre = round(precision_score(y, pred, pos_label=1), 4)
    rec = round(recall_score(y, pred, pos_label=1), 4)

    metrics = {'f1': f1, 'precision': pre, 'recall': rec}

    os.makedirs('reports', exist_ok=True)
    with open('reports/metrics.json', 'w') as fh:
        json.dump(metrics, fh, indent=2)

    # Matrice de confusion
    fig, ax = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay.from_predictions(
        y, pred,
        display_labels=['Princeps (0)', 'Générique (1)'],
        ax=ax, colorbar=False
    )
    ax.set_title(f'Matrice de confusion — F1={f1}')
    plt.tight_layout()
    plt.savefig('reports/confusion.png', dpi=110, bbox_inches='tight')
    plt.close()

    print(f"[EVALUER] ✅ F1={f1}  Précision={pre}  Rappel={rec}")
    print(f"[EVALUER] ✅ Métriques → reports/metrics.json")
    print(f"[EVALUER] ✅ Confusion → reports/confusion.png")
    return metrics

if __name__ == '__main__':
    evaluer()
