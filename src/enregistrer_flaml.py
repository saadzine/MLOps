import joblib
import pandas as pd
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('tp7-fraude-flaml')

modele = joblib.load('models/model.pkl')
te = pd.read_csv('data/prepare/test.csv')
Xte = te.drop(columns='fraude').head(5)

with mlflow.start_run(run_name='fraude-flaml-v1') as run:
    info = mlflow.sklearn.log_model(
        modele, artifact_path='model',
        input_example=Xte,
        registered_model_name='fraude-flaml',
        skops_trusted_types=['sklearn.tree._tree.Tree'])
    client = MlflowClient()
    client.set_registered_model_alias('fraude-flaml', 'production', info.registered_model_version)
    print('fraude-flaml version', info.registered_model_version, '- alias production OK')
