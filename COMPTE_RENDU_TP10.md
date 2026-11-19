# TP 10 — Construire, déployer et sécuriser l'API REST du modèle

## Réalisations

- **Partie A** : `flask_app.py` et `fastapi_app.py` écrits et lancés ; comparaison sur entrée invalide.
- **Partie B** : API FastAPI en six étapes (`api/main.py`), tests pytest (5/5), mesures de charge.
- **Partie C** : brouillon vulnérable vs version sécurisée, 8 attaques menées, conteneurs Docker.

Fil rouge respecté : `probabilite = 0.8899` pour Mme Benali partout (API locale, tests, conteneurs).

**Écart assumé** : le dossier de Mme Benali utilise `montant=2340` (et non 1800) dans `appel.py`,
`tests/`, `attaques/` — comme au TP 8, c'est la seule valeur qui reproduit 0,8899 sur ce modèle.

**Note environnement** : les mesures de charge utilisent `127.0.0.1` car `localhost` ajoute
~2 s par requête sur cette machine (essai IPv6 puis repli IPv4). Les rapports comptent.

## Résultats clés

| Étape | Résultat |
|---|---|
| Flask vs FastAPI, `montant=abc` | Flask : 500 HTML ; FastAPI : 422 JSON avec `loc: body, montant` |
| Routes | 200 /health, 200 /v1/model-info, 200 /v1/predict (0,8899), 422 (montant=-5, pays=MA), 405 (GET /v1/predict), 404 (/predict) |
| Tests | 5 passed |
| Charge | 47,3 ms vs 119,4 ms (chargé une fois vs rechargé) ; 17 vs 33 req/s (1 vs 2 workers) |
| HTTPS | espion lit tout en HTTP ; en HTTPS seulement des octets chiffrés |
| Clé d'API | `admin` trouvé en 11 essais ; échec sur la version sécurisée |
| Secrets | `ENV API_KEY` visible dans `docker history` + `printenv` ; rien dans l'image sécurisée |
| Validation | brouillon : 200/500 ; sécurisée : 422 × 6 |
| Débit | 100×200 vs 60×200 + 40×429 |
| Erreurs | 5 991 car. de trace vs 151 car. (422) ; après `debug=False` : « Internal Server Error » |
| Privilèges | root écrit dans models/ ; `app` : Permission denied |
| Journal | `cle=admin donnees={...}` vs `id, version, proba, duree_ms` |

## Questions du compte rendu

1. **FastAPI aide le développeur client** : le 422 est une erreur *du client* (données invalides),
   pas une panne serveur. Le JSON `detail` indique le champ fautif (`loc: body, montant`) et la
   règle violée, là où le 500 de Flask est opaque et suggère à tort un bug serveur.

2. **404** = la route n'existe pas (`/predict` a été remplacée par `/v1/predict`) ;
   **405** = la route existe mais pas pour cette méthode (GET au lieu de POST) ;
   **422** = la route et la méthode sont bonnes, mais le corps ne respecte pas le schéma.

3. Médianes : **47,3 ms** (chargé une fois) vs **119,4 ms** (rechargé), rapport ≈ **2,5**.
   Les tests de l'étape 5 passent quand même car ils vérifient l'*exactitude* (statut, probabilité,
   contrat), pas la *performance* : `main_lent.py` renvoie les mêmes bonnes réponses, juste plus
   lentement. Un **test de charge/non-fonctionnel** (seuil de latence, ex. médiane < 100 ms)
   ou un test vérifiant que `joblib.load` n'est appelé qu'au démarrage (mock/spy) l'aurait détecté.

4. Débits : **17 req/s** (1 worker) vs **33 req/s** (2 workers). Non : avec 2 workers, chaque
   processus a son propre compteur `appels` en mémoire — la limite effective est ~120 req/min
   (60 par worker), pas 60. En production il faut un compteur partagé (Redis) ou une limite
   côté passerelle.

5. Non : en HTTP, une clé de 43 caractères aléatoires serait tout aussi lisible par l'espion —
   le chiffrement protège le *transport*, pas la *longueur* de la clé. Il faut toujours combiner
   **HTTPS + clé forte** (et idéalement des certificats reconnus, pas un CA local).

6. Les 401 sont levés par `verifier_cle` *avant* `limiter_debit` : les essais de clé ne sont pas
   comptés. Protection possible : compter les échecs d'authentification par IP (et non par clé)
   et bloquer temporairement l'adresse après N échecs (ex. 10 → 429/403 pendant 5 min), ou
   ajouter un délai progressif (backoff) et un verrouillage de compte.

7. `.env` est dans `.gitignore` pour ne pas versionner le secret, et dans `.dockerignore`
   pour qu'il ne soit pas copié dans l'image (le `COPY .` ou un contexte de build ne doit
   jamais embarquer de secret). En production, la clé vit dans un **coffre à secrets**
   (Vault, AWS Secrets Manager, variable d'environnement injectée par l'orchestrateur),
   jamais dans le code, l'image ou Git.

8. `nuit = 7` est une valeur *hors domaine* : le modèle extrapole et renvoie quand même une
   probabilité (0,8899) présentée comme fiable — une décision automatisée pourrait être prise
   sur une entrée absurde. Un 500 au moins signale une anomalie ; une fausse confiance est pire.
   D'où la validation stricte (types, bornes, `extra="forbid"`).

9. **Assurées par le code de l'API** : clé d'API (vérification, comparaison à temps constant),
   validation des entrées (schéma Pydantic), limite de débit, journal sans données sensibles.
   **Assurées par le déploiement** : HTTPS (uvicorn `--ssl-*` ou passerelle Nginx), conteneur
   sans privilèges (`USER app`), secrets hors de l'image (`--env-file` / coffre à secrets),
   erreurs discrètes (`debug=False`), et la montée en charge (`--workers`).

## Livrables

- `tp10-api/` commité (sans `.env`, `certs/`, `.venv`)
- `bilan-tp10.md` complété
- Captures : réponses Flask/FastAPI (étape 2), espion HTTP/HTTPS (étape 9), dictionnaire (étape 10),
  `whoami`/`touch` dans les conteneurs (étape 15) — sorties ci-dessus et dans les journaux
