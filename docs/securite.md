# Audit de sécurité de Trésora (21/12/2026)

Trésora tourne sur ton PC, sur `127.0.0.1:8765`. Elle lit et écrit ton plan Excel et lit tes comptes via Enable Banking.
Ce service ne donne accès qu'en **lecture** (AIS) : Trésora ne peut ni payer ni faire de virement.
Ce qu'elle doit protéger : tes soldes et tes opérations, ton plan Excel, et la clé privée Enable Banking (qui permet de lire tes comptes).

Les tests de sécurité sont dans `tests/securite/`, un par fichier. Chaque point corrigé ci-dessous a son test.

## Corrigé

| Gravité | Problème | Correction |
|---|---|---|
| Haute | **Injection de formule dans Excel.** Un libellé venu de la banque ou d'un relevé (par exemple le motif d'un virement qu'on t'envoie) commençant par `=` était écrit comme une formule : `=HYPERLINK(...)` ou `=cmd\|...` se serait lancé à l'ouverture du plan dans Excel. | Toute valeur texte commençant par `=` est écrite comme du texte (`classeur._ecrire_cellule`). La recopie des formules du tableau se fait selon le vrai type de la cellule. |
| Haute | **DNS rebinding.** Une page web piégée pouvait faire pointer son propre nom vers `127.0.0.1` et parler à Trésora depuis ton navigateur. Au premier lancement, elle pouvait même choisir le mot de passe. | Seuls les hôtes `127.0.0.1` et `localhost` sont servis (`TRUSTED_HOSTS`). Tout autre nom reçoit une erreur 400. |
| Moyenne | **Écritures en même temps.** Deux requêtes simultanées (deux onglets, double clic) pouvaient lire le plan ou `etat.json` en même temps, et la dernière écriture effaçait l'autre. | Une seule requête qui modifie à la fois (`VERROU_ECRITURE`), libérée même en cas d'erreur. |
| Moyenne | **Essais de mot de passe en parallèle.** Le délai d'une seconde après un mauvais mot de passe ne valait que pour une requête : plusieurs requêtes en parallèle contournaient la limite. | Les essais passent un par un (`VERROU_CONNEXION`) : au plus un mauvais mot de passe par seconde. |
| Moyenne | **Affichage dans le cadre d'un autre site (clickjacking).** | `X-Frame-Options: DENY` et `frame-ancestors 'none'`. |
| Moyenne | **Session sans fin d'inactivité.** Trésora ouvert dans un onglet montrait tout à qui s'asseyait au PC, avec la clé bancaire déverrouillée. | Après 15 minutes sans activité, Trésora se verrouille : mot de passe redemandé, clé bancaire oubliée (même si personne ne touche au PC), et une écriture envoyée trop tard n'a pas lieu (`verrouiller_inactif`). |
| Moyenne | **Réglages abîmés.** `config.json` coupé en pleine écriture était pris pour un premier lancement : n'importe qui pouvait choisir un nouveau mot de passe. | Écriture dans un fichier temporaire puis remplacement d'un coup ; un fichier illisible arrête Trésora avec un message. |
| Basse | Les pages (soldes, opérations) et le plan téléchargé pouvaient rester dans le cache du navigateur. | `Cache-Control: no-store` sur les pages et les téléchargements. |
| Basse | L'adresse de retour de la banque (avec son code d'accès) pouvait partir dans l'en-tête `Referer`. | `Referrer-Policy: no-referrer`. |
| Basse | Le cookie de session n'avait pas d'attribut `SameSite`. | `SameSite=Lax` (en plus du jeton CSRF déjà présent). |
| Basse | Le jeton CSRF était comparé avec `!=`. | `secrets.compare_digest`. |
| Basse | L'adresse de connexion renvoyée par Enable Banking était suivie sans vérification. | Seule une adresse `https://` est suivie. |

## Déjà bien fait (vérifié par les tests)

- Mot de passe gardé en empreinte lente (`scrypt`), jamais en clair. Session neuve à chaque connexion. Toute page demande la connexion, même avec un cookie d'une ancienne session (clé de session tirée au hasard à chaque lancement).
- Jeton CSRF sur tous les formulaires : toutes les routes POST le refusent s'il manque.
- Clé privée Enable Banking chiffrée sur le disque (PKCS#8, mot de passe d'au moins 8 caractères). Déchiffrée seulement en mémoire, et oubliée au verrouillage et à l'arrêt.
- Retour de la banque vérifié par un `state` aléatoire, à usage unique.
- Les textes venus de la banque ou des relevés sont échappés dans les pages : pas d'injection HTML.
- Formules du plan évaluées sans `eval` (arbre syntaxique, opérations `+ - * /` seulement).
- Fichiers envoyés : nom nettoyé (`secure_filename`), extension vérifiée, taille limitée (10 Mo, 5 Mo pour un relevé). Plan envoyé écrit d'abord dans un fichier temporaire et vérifié ; l'ancienne copie du même nom est sauvegardée avant d'être remplacée.
- Écoute sur `127.0.0.1` seulement : rien n'est accessible depuis le réseau. Mode debug coupé.
- Aucun CDN ni script externe. Internet seulement vers `api.enablebanking.com`, en HTTPS (certificat vérifié), sur ton clic.

## Restant, à décider

- **`banques/etat.json` est en clair sur le disque.** Il contient les comptes reliés, les soldes, l'historique et les opérations à valider. C'est comme ton plan Excel : seul ton compte Windows le protège. Le chiffrer obligerait à taper un mot de passe à chaque lancement.
- **Dépendances non figées** (`flask>=3`, etc.) et actions GitHub référencées par leur tag (`@v7`), pas par leur empreinte. Une version piégée d'une bibliothèque ou d'une action entrerait dans l'installeur. Proposition : figer les versions (`requirements.txt` avec `==` et des empreintes) et les actions par SHA.
- **Installeur non signé** : Windows affiche « éditeur inconnu ». Rien ne prouve qu'un .msi vient bien de toi. Le fichier `.sha256` publié avec chaque version permet de vérifier l'installeur téléchargé.
