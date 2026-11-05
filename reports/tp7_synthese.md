# TP 7 — Automatiser les workflows MLOps : synthèse

## Comparaison Prefect / Node-RED / CI

| Critère | Prefect (orchestrateur) | Node-RED (low-code) | Chaîne CI (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | Planification cron, API, interface web, événement | Événement : clic, minuterie, erreur, message entrant | Push/PR sur le dépôt, planification |
| Qui peut la modifier | Développeur (code Python versionné) | Tout utilisateur de l'interface, sans code | Développeur (fichier YAML versionné) |
| En cas d'échec | État Failed visible, retries par tâche, journaux par tâche | Nœud catch, alerte dans le flux, écriture dans un log | Pipeline rouge, notification, artefacts de log |
| Versionnement | Code Python dans Git + déploiements Prefect | Export JSON (`flows.json`) commité à côté du code | YAML dans Git, historique complet |
| Type de tâche adapté | Traitements récurrents complexes (pipeline ML, validation, notification) | Branchement événementiel : bouton, surveillance, alertes | Validation du code à chaque modification (tests, lint, build) |

**Conclusion** : Prefect exécute et surveille des traitements récurrents écrits en Python ; Node-RED branche ces traitements sur des événements (un bouton, une minuterie, une erreur) sans code ; une chaîne CI valide le code à chaque modification. Les trois sont complémentaires.

## Réponses aux questions du compte rendu

1. **Différence de rôle** : un orchestrateur (Prefect) exécute et supervise des workflows récurrents avec états, retries et planification ; un outil d'automatisation low-code (Node-RED) réagit à des événements par des flux visuels sans écrire de code ; une chaîne d'intégration continue valide le code à chaque modification (tests, builds) avant merge/déploiement.

2. **Échec à 6 h un lundi** : l'exécution apparaît en rouge dans l'onglet Runs de Prefect, la tâche fautive (`valider`) est identifiée avec son exception `ValueError: F1 ... < seuil`, et les journaux de chaque tâche sont consultables. Aucun modèle n'est promu. Node-RED pourrait aider en surveillant l'API Prefect (ou les exécutions planifiées) et en envoyant une alerte (email, webhook, message) quand un flow run passe en Failed — exactement comme le flux 2 surveille le modèle en service.

3. **Retries** : la tâche `rejouer_pipeline` a 2 réessais car `dvc repro` peut échouer pour des raisons transitoires (verrou DVC, I/O, réseau) et un réessai est peu coûteux ; la tâche `valider` n'en a pas car un F1 sous le seuil est un échec déterministe de règle métier — réessayer ne changerait rien et retarderait le signal d'alerte.

4. **Risques du bouton Node-RED** : n'importe qui ayant accès à `http://127.0.0.1:1880` peut déclencher un réentraînement complet (coût CPU, écrasement de `models/model.pkl`, bruit dans le registre). Protections possibles : authentification Node-RED (`adminAuth` dans settings.js), restriction réseau (ne pas exposer sur 0.0.0.0), endpoint Prefect protégé par jeton/API key, file d'attente avec quota, et journalisation de qui a cliqué (ajouter un nœud qui logue l'utilisateur avant l'appel).

5. **Incident de la règle « otherwise »** : quand le service modèle est tombé, le nœud http request a émis un message d'erreur (statut 400/ECONNREFUSED) qui ne correspondait ni à `== 1` ni à `== 0` ; avec une règle `otherwise`, ce message d'erreur partait sur la sortie « transaction normale » — une panne classée comme cas nominal. Leçon : dans toute surveillance automatique, tester explicitement le cas de panne (ici via le nœud catch) et ne jamais laisser de clause fourre-tout (`otherwise`) avaler les erreurs ; une alerte qui se tait pendant une panne est pire que pas d'alerte.

6. **Interface graphique vs fichier versionné** : la GUI est rapide et accessible aux non-développeurs, mais le flux ne vit que dans Node-RED tant qu'il n'est pas exporté — perte possible, dérive entre environnements, revue de code impossible. L'export JSON (`flows.json`) règle le versionnement et la reproductibilité, mais pas tout : les identifiants de nœuds changent à chaque réimport, les secrets ne doivent jamais y figurer (utiliser le coffre de credentials), et les chemins absolus (comme `alertes.log`) restent spécifiques à la machine — il faudrait des variables d'environnement ou des chemins relatifs pour la portabilité.

7. **Autres déclencheurs possibles** : un événement métier — par exemple la détection d'une dérive des données (data drift) ou d'une hausse du taux d'erreur en production. On pourrait le détecter via un job de monitoring (evidently, whylogs, ou une requête SQL sur les logs de prédiction) qui appelle l'API Prefect `create_flow_run` quand un seuil est franchi — le même mécanisme que le flux 1, mais déclenché par une métrique plutôt que par un clic.
