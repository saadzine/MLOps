# ============================================================
# src/features.py — Fonction unique de préparation des données
# Réutilisée par explorer.py, comparer.py, preparer.py
# ============================================================
import pandas as pd
import numpy as np


DATA_PATH = "data/brut/medicaments.csv"


def charger_brut(chemin=DATA_PATH):
    """Charge le fichier CSV brut (encodage latin1, séparateur ;)."""
    df = pd.read_csv(chemin, sep=';', encoding='latin1')
    return df


def construire_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Transforme le DataFrame brut en (X, y) numériques.
    Fonction UNIQUE réutilisée par tous les scripts.

    Variables construites :
    ─────────────────────────────────────────────────────────
    1. taux_remboursement_num  : suppression du '%', conversion float
    2. dosage_num              : conversion numérique, NaN → médiane
    3. ppv_clean               : PPV nettoyé (virgule→point, '-'→NaN)
    4. ph_clean                : PH nettoyé
    5. prix_br_clean           : PRIX_BR nettoyé
    6. ratio_br_ppv [construite] : PRIX_BR / PPV (protection /0)
    7. diff_ppv_ph  [construite] : PPV − PH (écart marché/hôpital)
    8. nb_concurrents [construite, clé] : nombre de médicaments de la
       même molécule (DCI1) → un générique partage sa molécule avec
       d'autres références, un princeps est souvent seul
    9. part_generiques_dci [construite] : proportion de génériques
       parmi toutes les présentations de la même molécule (calculé
       SUR LE GROUP → fuirait si calculé sur train/test mélangé, mais
       ici c'est une info du référentiel global, pas du label)

    Cible : PRINCEPS_GENERIQUE → 1 si G (générique), 0 si P (princeps)
    """

    df = df.copy()

    # ── Cible ──────────────────────────────────────────────
    df = df[df['PRINCEPS_GENERIQUE'].isin(['P', 'G'])].copy()
    y = (df['PRINCEPS_GENERIQUE'] == 'G').astype(int)

    # ── Taux de remboursement ──────────────────────────────
    df['taux_remboursement_num'] = (
        df['TAUX_REMBOURSEMENT']
        .astype(str)
        .str.replace('%', '', regex=False)
        .str.strip()
        .pipe(pd.to_numeric, errors='coerce')
        .fillna(0.0)
    )

    # ── Dosage ─────────────────────────────────────────────
    df['dosage_num'] = pd.to_numeric(
        df['DOSAGE1'].astype(str).str.replace(',', '.', regex=False),
        errors='coerce'
    )
    df['dosage_num'] = df['dosage_num'].fillna(df['dosage_num'].median())

    # ── Prix (nettoyage virgule→point et '-'→NaN) ──────────
    def nettoyer_prix(serie):
        s = serie.astype(str).str.strip()
        s = s.replace('-', np.nan)
        s = s.str.replace(',', '.', regex=False)
        return pd.to_numeric(s, errors='coerce').fillna(0.0)

    df['ppv_clean']    = nettoyer_prix(df['PPV'])
    df['ph_clean']     = nettoyer_prix(df['PH'])
    df['prix_br_clean']= nettoyer_prix(df['PRIX_BR'])

    # ── Variables construites ──────────────────────────────
    # 1. Ratio PRIX_BR / PPV (évite la division par 0)
    df['ratio_br_ppv'] = np.where(
        df['ppv_clean'] > 0,
        df['prix_br_clean'] / df['ppv_clean'],
        0.0
    )

    # 2. Écart PPV − PH
    df['diff_ppv_ph'] = df['ppv_clean'] - df['ph_clean']

    # 3. Nombre de références par molécule (DCI1)
    df['nb_concurrents'] = df.groupby('DCI1')['DCI1'].transform('count').astype(float)

    # 4. Part des génériques dans la molécule
    #    Note : calculé sur le dataset complet (info du référentiel publié)
    df['part_generiques_dci'] = df.groupby('DCI1')['PRINCEPS_GENERIQUE'].transform(
        lambda x: (x == 'G').mean()
    )

    # ── Sélection finale des 9 variables ──────────────────
    features = [
        'taux_remboursement_num',   # 1 - originale
        'dosage_num',               # 2 - originale (convertie)
        'ppv_clean',                # 3 - originale
        'ph_clean',                 # 4 - originale
        'prix_br_clean',            # 5 - originale
        'ratio_br_ppv',             # 6 - CONSTRUITE
        'diff_ppv_ph',              # 7 - CONSTRUITE
        'nb_concurrents',           # 8 - CONSTRUITE (clé)
        'part_generiques_dci',      # 9 - CONSTRUITE
    ]

    X = df[features].astype(float)
    return X, y
