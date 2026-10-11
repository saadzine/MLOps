import pandas as pd, numpy as np

df = pd.read_csv('data/transactions.csv')
df.loc[df.sample(40, random_state=1).index, 'montant'] = -df['montant']
df.loc[df.sample(25, random_state=2).index, 'anciennete'] = np.nan
df.loc[df.sample(10, random_state=3).index, 'nuit'] = 3
df.to_csv('data/transactions_corrompu.csv', index=False)
print("data/transactions_corrompu.csv genere avec succes")
