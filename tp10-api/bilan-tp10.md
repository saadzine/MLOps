# TP 10 - Bilan

## Mesures (etapes 6 et 7)
| Mesure | req/s | mediane | p95 |
|---------------------------------|-------|---------|-----|
| Modele charge une seule fois (200 req, 1 client) | 21 | 47.3 ms | 60.7 ms |
| Modele recharge a chaque appel (200 req, 1 client) | 8 | 119.4 ms | 145.7 ms |
| 1 processus, 20 clients (400 req) | 17 | 1058.3 ms | 1995.3 ms |
| 2 processus, 20 clients (400 req) | 33 | 473.3 ms | 1956.9 ms |

Remarque : les tests de charge ont ete faits sur 127.0.0.1 (et non localhost) :
la resolution de localhost ajoute ~2 s par requete sur cette machine (essai IPv6
puis repli IPv4). Les valeurs du cours sont indicatives ; les rapports comptent.

## Securite (etapes 9 a 16)
| Pratique | Attaque | Brouillon | Version securisee |
|----------------------|--------------------|-----------|-------------------|
| 1 HTTPS | espion | cle et donnees en clair | octets chiffres seulement |
| 2 Cle d'API | dictionnaire | 'admin' trouve en 11 essais | echec : 14/14 en 401 |
| 3 Secrets | docker history | ENV API_KEY visible, printenv OK | aucune cle dans l'image |
| 4 Validation | entrees piegees | 200 ou 500 (Traceback) | 422 pour les 6 pieges |
| 5 Limite de debit | 100 requetes | 100 x HTTP 200 | 60 x 200 + 40 x 429 |
| 6 Erreurs discretes | montant = abc | 500, 5991 caracteres (chemins, libs) | 422, 151 caracteres |
| 7 Sans privileges | touch dans models/ | root : fichier cree | app : Permission denied |
| 8 Journal | lecture des logs | cle=admin + donnees client | id, version, proba, duree |
