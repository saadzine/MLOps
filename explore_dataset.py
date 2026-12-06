import pandas as pd
import numpy as np

df = pd.read_csv('ref-des-medicaments-cnops-2014(Réf.csv', sep=';', encoding='latin1')

print("=== COLUMNS & UNIQUE VALUES ===")
for col in df.columns:
    print(f"\n--- {col} (dtype: {df[col].dtype}, nulls: {df[col].isnull().sum()}) ---")
    print("Num unique:", df[col].nunique())
    print("Sample values:", df[col].dropna().unique()[:5])

print("\n=== PRINCEPS_GENERIQUE ===")
print(df['PRINCEPS_GENERIQUE'].value_counts(dropna=False))

print("\n=== TAUX_REMBOURSEMENT ===")
print(df['TAUX_REMBOURSEMENT'].value_counts(dropna=False))

print("\n=== DCI1 ===")
print(f"Total DCI1 uniques: {df['DCI1'].nunique()}")
print(df['DCI1'].value_counts().head(10))

print("\n=== PPV, PH, PRIX_BR CLEANING CHECK ===")
for pcol in ['PPV', 'PH', 'PRIX_BR']:
    # check spaces, commas, hyphens
    sample_raw = df[pcol].astype(str).str.strip()
    print(f"{pcol} contains '-': {(sample_raw == '-').sum()}")
