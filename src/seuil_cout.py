import joblib, numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix

COUT_FN, COUT_FP = 1000, 50 # fraude manquee / fausse alerte, en MAD
te = pd.read_csv('data/prepare/test.csv')
m = joblib.load('models/model.pkl')
proba = m.predict_proba(te.drop(columns='fraude'))[:, 1] # probabilite de fraude

def cout(seuil):
    tn, fp, fn, tp = confusion_matrix(te['fraude'], (proba >= seuil).astype(int)).ravel()
    return COUT_FN * fn + COUT_FP * fp, fn, fp

cout_050, fn_050, fp_050 = cout(0.50)
print(f'seuil 0.50 : ({cout_050}, {fn_050}, {fp_050}) # {cout_050} MAD : {fn_050} fraudes manquees, {fp_050} fausses alertes')

# Parcourir les seuils de 0.05 a 0.95 par pas de 0.01
resultats = []
for seuil in np.arange(0.05, 0.96, 0.01):
    c, fn, fp = cout(seuil)
    resultats.append((c, round(float(seuil), 2), fn, fp))

meilleur_cout, meilleur_seuil, meilleur_fn, meilleur_fp = min(resultats, key=lambda x: x[0])
economie = cout_050 - meilleur_cout

print(f'meilleur seuil : {meilleur_seuil:.2f} : ({meilleur_cout}, {meilleur_fn}, {meilleur_fp}) # {meilleur_cout} MAD : {meilleur_fn} fraudes manquees, {meilleur_fp} fausses alertes')
print(f'economie realisee : {economie} MAD')
print(f"Impact pour l'equipe chargee des alertes : le volume de fausses alertes a verifier passe de {fp_050} a {meilleur_fp} (+{meilleur_fp - fp_050} verifications manuelles supplementaires pour eviter {fn_050 - meilleur_fn} fraudes manquees).")
