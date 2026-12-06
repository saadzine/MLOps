"""
Étape 2 — Inspecter le modèle packagé
Affiche le contenu du dossier model et les 30 premières lignes du fichier MLmodel
"""
import os, pathlib

base = pathlib.Path('mlartifacts')
mlmodel_files = list(base.rglob('MLmodel'))

if not mlmodel_files:
    print("[ERREUR] Aucun fichier MLmodel trouvé dans mlartifacts/")
    print("Vérifiez que les runs ont bien été exécutés.")
else:
    # Prend le premier trouvé
    mlmodel_path = mlmodel_files[0]
    model_dir = mlmodel_path.parent
    print(f"\n=== Dossier du modèle : {model_dir} ===")
    print("\nContenu :")
    for f in sorted(model_dir.iterdir()):
        size = f.stat().st_size if f.is_file() else 0
        ftype = "DIR" if f.is_dir() else f"FILE ({size} octets)"
        print(f"  {f.name:30s}  [{ftype}]")

    print(f"\n=== Premières lignes de {mlmodel_path.name} ===")
    with open(mlmodel_path, encoding='utf-8') as fh:
        for i, line in enumerate(fh):
            if i >= 30:
                break
            print(line, end='')
