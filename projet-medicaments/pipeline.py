# ============================================================
# pipeline.py — Orchestrateur principal (Phase C)
# Run parent + 3 runs enfants imbriqués
# Règle de validation : F1 >= params.yaml[validation][f1_min]
# ============================================================
import mlflow, mlflow.sklearn, yaml, sys, os, json, pickle
import pandas as pd

# ── Imports des étapes ────────────────────────────────────────
sys.path.insert(0, 'src')
from preparer import preparer
from entrainer import entrainer
from evaluer   import evaluer

# ── Chargement config ─────────────────────────────────────────
with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

TRACKING_URI  = P['mlflow']['tracking_uri']
EXPERIMENT    = P['mlflow']['experiment_pipeline']
MODEL_NAME    = P['mlflow']['registered_model']
F1_MIN        = P['validation']['f1_min']
ALGO          = P['model']['algorithm']

os.environ['MLFLOW_TRACKING_URI'] = TRACKING_URI
mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment(EXPERIMENT)

print(f"\n{'='*60}")
print(f"  PIPELINE MÉDICAMENTS — algorithme : {ALGO}")
print(f"  Seuil F1 requis : {F1_MIN}")
print(f"{'='*60}\n")

# ── Run parent ────────────────────────────────────────────────
with mlflow.start_run(run_name=f'pipeline-{ALGO}') as run_parent:

    mlflow.log_params({
        'algorithme'    : ALGO,
        'test_size'     : P['split']['test_size'],
        'random_state'  : P['split']['random_state'],
        'f1_seuil'      : F1_MIN,
    })
    mlflow.set_tags({
        'jeu_de_donnees' : 'CNOPS Médicaments 2014',
        'source'         : 'data.gov.ma',
    })

    # ── Étape 1 : Préparer ───────────────────────────────────
    with mlflow.start_run(run_name='1-preparer', nested=True):
        n_train, n_test = preparer()
        mlflow.log_params({'n_train': n_train, 'n_test': n_test})

    # ── Étape 2 : Entraîner ──────────────────────────────────
    with mlflow.start_run(run_name='2-entrainer', nested=True):
        algo_key, duree, features = entrainer()
        mlflow.log_params({'algorithme': algo_key, 'duree_s': duree,
                           'n_features': len(features)})

    # ── Étape 3 : Évaluer ────────────────────────────────────
    with mlflow.start_run(run_name='3-evaluer', nested=True):
        metrics = evaluer()
        mlflow.log_metrics(metrics)
        mlflow.log_artifact('reports/confusion.png')
        mlflow.log_artifact('reports/metrics.json')

    # ── Journalisation sur le run parent ─────────────────────
    mlflow.log_metrics(metrics)
    mlflow.log_artifact('reports/confusion.png')

    f1_obtenu = metrics['f1']
    print(f"\nF1 obtenu = {f1_obtenu} | Seuil = {F1_MIN}")

    # ── Règle de validation ───────────────────────────────────
    if f1_obtenu >= F1_MIN:
        print(f"✅ F1 ≥ {F1_MIN} → Modèle ACCEPTÉ — enregistrement dans le registre")
        mlflow.set_tag('validation', 'ACCEPTE')

        # Charger et journaliser le modèle avec signature
        with open('models/model.pkl', 'rb') as fh:
            clf = pickle.load(fh)

        df_test = pd.read_csv(P['data']['test'])
        X_test  = df_test.drop(columns='cible')

        mlflow.sklearn.log_model(
            clf,
            name='model',
            input_example=X_test.iloc[:5],
            skops_trusted_types=[
                'sklearn.tree._tree.Tree',
                'sklearn.ensemble._gb_losses.MultinomialDeviance',
                'sklearn.ensemble._gb_losses.ExponentialLoss',
                'sklearn.ensemble._gb_losses.BinomialDeviance',
            ]
        )

        # Enregistrement dans le registre
        model_uri = f"runs:/{run_parent.info.run_id}/model"
        mv = mlflow.register_model(model_uri, MODEL_NAME)
        print(f"✅ Modèle enregistré → {MODEL_NAME} version {mv.version}")

    else:
        print(f"❌ F1 = {f1_obtenu} < {F1_MIN} → Modèle REFUSÉ")
        mlflow.set_tag('validation', f'REFUSE - F1={f1_obtenu} < seuil={F1_MIN}')
        mlflow.set_tag('statut', 'ECHEC')
        print("Le run est marqué comme refusé. Rien n'entre au registre.")
        sys.exit(1)   # ← code de sortie ≠ 0 = refus

print(f"\n{'='*60}")
print("  PIPELINE TERMINÉ AVEC SUCCÈS")
print(f"{'='*60}\n")
