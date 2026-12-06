import pandas as pd

enc = 'latin1'
sep = ';'
df_full = pd.read_csv('ref-des-medicaments-cnops-2014(Réf.csv', sep=sep, encoding=enc)
print("Shape full:", df_full.shape)
print("\nColumns:", df_full.columns.tolist())
print("\nInfo:")
print(df_full.info())
print("\nMissing values:")
print(df_full.isnull().sum())
print("\nPRINCEPS_GENERIQUE values:")
print(df_full['PRINCEPS_GENERIQUE'].value_counts(dropna=False))
print("\nFirst 3 rows:")
for r in df_full.head(3).to_dict(orient='records'):
    print(r)
print("\nTarget variable / numerical candidates:")
print(df_full.describe(include='all'))
