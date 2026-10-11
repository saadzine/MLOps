import sys, pandas as pd

fichier = sys.argv[1] if len(sys.argv) > 1 else 'data/transactions.csv'
df = pd.read_csv(fichier)
erreurs = []

# 1. Colonnes attendues presentes
colonnes_attendues = {'montant', 'anciennete', 'freq_24h', 'nuit', 'fraude'}
manquantes = colonnes_attendues - set(df.columns)
if manquantes:
    erreurs.append(f"colonnes manquantes : {list(manquantes)}")

# 2. Aucune valeur manquante
nb_na = int(df.isna().sum().sum())
if nb_na > 0:
    erreurs.append(f"valeurs manquantes : {nb_na}")

# 3. Montants <= 0
if 'montant' in df.columns and (df['montant'] <= 0).any():
    erreurs.append(f"montants <= 0 : {int((df['montant'] <= 0).sum())} lignes")

# 4. Nuit dans {0, 1}
if 'nuit' in df.columns and not df['nuit'].dropna().isin([0, 1]).all():
    erreurs.append("nuit doit valoir 0 ou 1")

# 5. freq_24h >= 1
if 'freq_24h' in df.columns and (df['freq_24h'] < 1).any():
    erreurs.append(f"freq_24h < 1 : {int((df['freq_24h'] < 1).sum())} lignes")

# 6. Taux de fraude entre 1 % et 50 %
if 'fraude' in df.columns:
    taux = df['fraude'].mean()
    if not (0.01 <= taux <= 0.50):
        erreurs.append(f"taux de fraude anormal : {taux:.1%}")

if erreurs:
    print('VALIDATION ECHOUEE')
    for e in erreurs:
        print(' -', e)
    sys.exit(1)

print(f'validation OK : {len(df)} lignes, taux de fraude {df.fraude.mean():.1%}')
