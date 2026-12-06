# ============================================================
# src/explorer.py — Phase A : Exploration du dataset
# ============================================================
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from features import charger_brut

def explorer():
    print("=" * 60)
    print("EXPLORATION DU RÉFÉRENTIEL MÉDICAMENTS CNOPS")
    print("=" * 60)

    df = charger_brut()

    # 1. Dimensions
    print(f"\n[1] DIMENSIONS")
    print(f"    Lignes   : {df.shape[0]}")
    print(f"    Colonnes : {df.shape[1]}")
    print(f"    Colonnes : {list(df.columns)}")

    # 2. Valeurs manquantes
    print(f"\n[2] VALEURS MANQUANTES PAR COLONNE")
    nulls = df.isnull().sum()
    for col, n in nulls.items():
        if n > 0:
            print(f"    {col:30s} : {n}")
    if nulls.sum() == 0:
        print("    Aucune valeur manquante détectée.")

    # 3. Cible
    print(f"\n[3] RÉPARTITION DE LA CIBLE (PRINCEPS_GENERIQUE)")
    vc = df['PRINCEPS_GENERIQUE'].value_counts(dropna=False)
    for val, cnt in vc.items():
        label = "Princeps" if val == 'P' else "Générique" if val == 'G' else str(val)
        print(f"    {val} ({label:10s}) : {cnt}")

    # 4. Taux de remboursement
    print(f"\n[4] TAUX DE REMBOURSEMENT")
    tr = df['TAUX_REMBOURSEMENT'].value_counts(dropna=False)
    for val, cnt in tr.items():
        print(f"    {str(val):10s} : {cnt}")

    # 5. Prix public
    print(f"\n[5] PRIX PUBLIC DE VENTE (PPV)")
    ppv = pd.to_numeric(
        df['PPV'].astype(str).str.replace(',', '.', regex=False).str.strip(),
        errors='coerce'
    )
    print(f"    Médiane  : {ppv.median():.2f} DH")
    print(f"    Moyenne  : {ppv.mean():.2f} DH")
    print(f"    Maximum  : {ppv.max():.2f} DH")
    print(f"    Minimum  : {ppv.min():.2f} DH")
    print(f"    Valeurs = 0 : {(ppv == 0).sum()}")

    # 6. Molécules (DCI)
    print(f"\n[6] MOLÉCULES (DCI1)")
    print(f"    Nombre de DCI différentes : {df['DCI1'].nunique()}")
    print(f"    Top 5 DCI :")
    for dci, cnt in df['DCI1'].value_counts().head(5).items():
        print(f"      {str(dci):40s} → {cnt} présentations")

    # 7. Types de données
    print(f"\n[7] TYPES DE DONNÉES")
    for col in df.columns:
        print(f"    {col:30s} : {df[col].dtype}")

    print("\n" + "=" * 60)
    print("EXPLORATION TERMINÉE")
    print("=" * 60)

if __name__ == '__main__':
    explorer()
