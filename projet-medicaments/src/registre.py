# ============================================================
# src/registre.py — Phase D : Registre, alias, retour arrière
# ============================================================
import mlflow, yaml, pandas as pd
from mlflow import MlflowClient

with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

TRACKING_URI = P['mlflow']['tracking_uri']
MODEL_NAME   = P['mlflow']['registered_model']

mlflow.set_tracking_uri(TRACKING_URI)
c = MlflowClient()

print("=" * 55)
print(f"  REGISTRE — modèle : {MODEL_NAME}")
print("=" * 55)

# ── 1. Lister les versions disponibles ───────────────────────
versions = c.search_model_versions(f"name='{MODEL_NAME}'")
print(f"\n[1] VERSIONS DISPONIBLES ({len(versions)} au total)")
for v in sorted(versions, key=lambda x: int(x.version)):
    # Récupère le F1 depuis le run associé
    run = mlflow.get_run(v.run_id)
    f1 = run.data.metrics.get('f1', 'N/A')
    print(f"    v{v.version}  run={v.run_id[:8]}  F1={f1}")

if len(versions) < 2:
    print("\n⚠️  Moins de 2 versions disponibles.")
    print("   Lancez le pipeline deux fois (avec deux algorithmes différents)")
    print("   pour avoir staging ET production.")
    exit(0)

# ── 2. Choisir les 2 meilleures versions ─────────────────────
def get_f1(v):
    try:
        return mlflow.get_run(v.run_id).data.metrics.get('f1', 0)
    except:
        return 0

versions_triees = sorted(versions, key=get_f1, reverse=True)
v_prod    = versions_triees[0]   # meilleure → production
v_staging = versions_triees[1]   # 2e         → staging

print(f"\n[2] AFFECTATION DES ALIAS")
c.set_registered_model_alias(MODEL_NAME, 'production', int(v_prod.version))
c.set_registered_model_alias(MODEL_NAME, 'staging',    int(v_staging.version))
c.update_model_version(
    MODEL_NAME, int(v_prod.version),
    description=f"Validée par le métier le 31/10/2026 — F1={get_f1(v_prod):.4f}"
)

for alias in ['production', 'staging']:
    ver = c.get_model_version_by_alias(MODEL_NAME, alias)
    f1  = get_f1(ver)
    print(f"    @{alias:12s} → version {ver.version}  (F1={f1:.4f})")

# ── 3. Prédiction via alias ───────────────────────────────────
print(f"\n[3] PRÉDICTION VIA ALIAS @production")
# Un médicament exemple : generique probable (nb_concurrents élevé)
X_demo = pd.DataFrame([{
    'taux_remboursement_num' : 70.0,
    'dosage_num'             : 500.0,
    'ppv_clean'              : 45.0,
    'ph_clean'               : 30.0,
    'prix_br_clean'          : 40.0,
    'ratio_br_ppv'           : 0.89,
    'diff_ppv_ph'            : 15.0,
    'nb_concurrents'         : 18.0,   # molécule très concurrentielle
    'part_generiques_dci'    : 0.82,
}])
model = mlflow.pyfunc.load_model(f'models:/{MODEL_NAME}@production')
pred  = model.predict(X_demo)
label = "Générique (1)" if pred[0] == 1 else "Princeps (0)"
print(f"    Prédiction : {pred[0]}  → {label}")

# ── 4. Promotion + Retour arrière ─────────────────────────────
print(f"\n[4] PROMOTION : @production passe à v{v_staging.version}")
c.set_registered_model_alias(MODEL_NAME, 'production', int(v_staging.version))
pred2 = mlflow.pyfunc.load_model(f'models:/{MODEL_NAME}@production').predict(X_demo)
print(f"    Servi par v{v_staging.version} : prédiction = {pred2[0]}")

print(f"\n[5] RETOUR ARRIÈRE : @production revient à v{v_prod.version}")
c.set_registered_model_alias(MODEL_NAME, 'production', int(v_prod.version))
pred3 = mlflow.pyfunc.load_model(f'models:/{MODEL_NAME}@production').predict(X_demo)
print(f"    Servi par v{v_prod.version} : prédiction = {pred3[0]}")
print("\n    ✅ Le code client n'a pas changé d'une ligne.")
print("=" * 55)
