# AGENTS.md

Consignes pour tout agent de code qui travaille sur Trésora.

## Le projet

Trésora est une appli web locale pour Windows : un serveur Flask sur `127.0.0.1:8765` qui lit et modifie
le plan financier Excel de l'année (`Plan Financier Janvier decembre AAAA.xlsx`). Voir `README.md` pour
l'usage et `PRODUCT.md` pour l'intention produit.

## Commandes

```powershell
python -m pip install -r requirements.txt pytest
python -m tresora          # lance l'appli (ou double-clic sur « Lancer Trésora.bat »)
python -m pytest           # toute la suite
python -m pytest -k appli  # un sous-ensemble
```

## Arborescence

- `tresora/` : le code Python.
  - `app/` : app Flask, routes et graphiques SVG (constantes et objet `app` dans `__init__.py`).
  - `classeur/` : lecture et écriture du classeur Excel (openpyxl), sauvegardes, validation des saisies.
  - `banques/` : Enable Banking, relevés CSV et OFX, tri des opérations à valider.
  - `__main__.py` : point d'entrée (`python -m tresora`), ouvre le navigateur.
- `web/` : l'interface.
  - `templates/` : pages Jinja (`base.html` et une page par onglet ; `_formulaire.html`, `_tableau.html` partagés).
  - `static/` : `app.css` (Tailwind déjà généré, versionné), `anim.js` et `logo.png` (logo sans texte, aussi icône d'onglet).
  - `tailwind/` : `style.css` et `tailwind.config.js`, sources de `static/app.css`.
- `tests/` : pytest, sans réseau, un test par fichier, rangés par thème (`appli/`, `banques/`, `fonctions/`, `securite/`). Les aides sont dans `tests/aides/` (une par fichier, dont `plan_essai.py` qui fabrique un plan factice pour que les tests tournent partout) et les fixtures dans `conftest.py`, où chaque test reçoit ses propres dossiers. Quelques tests utilisent aussi des copies des vrais plans quand ils sont là. `securite/` : un test par point de `docs/securite.md`.
- `licences/polices/` : licence OFL de la police Space Grotesk (`web/static/SpaceGrotesk.ttf`), utilisée pour le nom sur le logo et l'écran d'ouverture.
- `.github/` : `workflows/tests.yml` (tests à chaque envoi) et `readme/logo.png` (logo avec le nom).
- `Lancer Trésora.bat` : installe les dépendances manquantes puis lance l'appli.
- Non versionnés : les `.xlsx`, `sauvegardes/`, `fichiers/` (fichiers chargés depuis la page Fichier), `banques/` (identifiant Enable Banking, clé privée chiffrée, comptes reliés, opérations à valider) et `config.json`.
- Connexion : mot de passe gardé en empreinte (`werkzeug.security`) dans `config.json` ; toute page passe par `/connexion`. Les tests entrent sans mot de passe (`tests/conftest.py`), sauf ceux marqués `sans_connexion_auto`. `web/static/intro.css` est écrite à la main (hors Tailwind).
- Internet : seule la page Banques en utilise, vers `api.enablebanking.com`, et seulement sur un clic. La clé déchiffrée ne vit qu'en mémoire.

## Règles de code

- Ne jamais versionner ni modifier les fichiers Excel du propriétaire : ce sont ses vraies finances. Les tests
  travaillent sur des copies.
- Avant chaque écriture, une sauvegarde va dans `sauvegardes/` (20 dernières gardées). Ne jamais casser ce
  mécanisme ni la protection contre les écritures concurrentes (empreinte vérifiée avant modification).
- Aucun chemin absolu dans le code : tout part du dossier de l'appli (`ICI` dans `tresora/app/__init__.py`).
- Tout reste local : aucun appel réseau, aucun CDN. `web/static/app.css` est déjà généré ; ne le régénérer que si
  des classes Tailwind sont ajoutées dans `web/templates/` (depuis la racine du dépôt :
  `npx tailwindcss@3.4.17 -c web/tailwind/tailwind.config.js -i web/tailwind/style.css -o web/static/app.css --minify`).
- Une fonction par fichier, sans fonction imbriquée ni lambda nommée, ré-exportée dans le `__init__.py` du paquet. On l'appelle par l'attribut du
  paquet (`banques.charger(...)`, `appli.lire_config()`) pour que les tests puissent la remplacer. `Classeur` ne garde que son `__init__` (le plan ouvert) : tout passe par
  `classeur.nom(cl, ...)`. Les tests aussi : un test par fichier. Les aides privées
  commencent par `_`.
- Textes de l'interface et messages d'erreur en français, sans tiret long (—) ni point médian (·).
- Toute logique nouvelle et non triviale s'accompagne d'un test dans `tests/`.

## Flux de travail Git et GitHub

- Deux branches longues : `main` (ce qui est publié, les tags partent d'ici) et `dev` (intégration).
  Jamais de commit direct sur l'une ou l'autre.
- Chaque changement suit le même chemin, que l'agent fait lui-même avec `gh` :
  1. une issue qui décrit le besoin (`gh issue create`, étiquette `enhancement`, `bug` ou `documentation`) ;
  2. une branche partie de `dev`, nommée `feat/…`, `fix/…`, `docs/…` ou `chore/…` ;
  3. des commits en français qui citent l'issue (`Refs #N`) ;
  4. une PR vers `dev`, avec un résumé, la façon de tester et `Refs #N`.
- PR empilées : quand un changement dépend d'un autre pas encore fusionné, sa branche part de la précédente
  et sa PR vise la branche du dessous.
- Fusion dans `dev` en commit de fusion (pas de squash), quand le propriétaire le demande.
  Les branches restent en place après la fusion : ne jamais les supprimer.
- Quand `dev` est prêt : une PR `dev` vers `main` qui liste les `Closes #N`, fusionnée elle aussi sur demande.

## Versions et journal

- Chaque changement notable s'ajoute à la section « Non publié » de `CHANGELOG.md`, dans le même commit.
- À la publication d'une version : renommer « Non publié » en `[X.Y.Z] - AAAA-MM-JJ`, ouvrir une nouvelle
  section « Non publié » vide, commiter (PR vers `dev`, puis `dev` vers `main`), puis pousser le tag `vX.Y.Z`
  depuis `main`.
- Ne jamais pousser un tag de version sans demande explicite du propriétaire du projet.
