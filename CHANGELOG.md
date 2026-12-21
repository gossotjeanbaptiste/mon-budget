# Journal des versions

Toutes les évolutions notables de Trésora. Une section par version publiée (tag `vX.Y.Z`), la plus récente en haut.
Les changements pas encore publiés vont dans « Non publié ».

## Non publié

### Ajouté
- Organisation du projet : `AGENTS.md`, `CLAUDE.md`, `PRODUCT.md`, ce journal, licence PolyForm Noncommercial et `README.md` (remplace `LISEZMOI.md`).
- Tests lancés sur GitHub à chaque envoi (ceux qui ont besoin des vrais plans Excel y sont sautés).
- Logo (un coffre ouvert au fond d'un trou de sable) dans la barre latérale et comme icône d'onglet.

### Modifié
- L'appli s'appelle désormais Trésora ; le lanceur devient `Lancer Trésora.bat`.
- Dépôt rangé : le code dans `tresora/`, l'interface dans `web/`, les tests dans `tests/`. L'appli se lance par `python -m tresora`.

### Corrigé
- L'appli se lance sur un autre PC : plus aucun chemin vers `E:\`. Le plan de l'année en cours est cherché à côté de l'appli puis dans le dossier parent ; sinon la page Fichier s'ouvre. Un fichier choisi sur un autre PC et absent ici est ignoré.
- `Lancer Trésora.bat` installe les librairies manquantes et prévient clairement si Python n'est pas installé.
