# Journal des versions

Toutes les évolutions notables de Trésora. Une section par version publiée (tag `vX.Y.Z`), la plus récente en haut.
Les changements pas encore publiés vont dans « Non publié ».

## Non publié

## 1.3.2 — 2026-12-24

### Corrigé
- Synchro : un achat identique à un autre (même montant, à 3 jours près) est toujours proposé, même s'il arrive à une synchro suivante ou le même jour sans référence de la banque.
- Synchro : passer d'un plan à celui d'une autre année ne fait plus sauter d'opérations en janvier.
- Relier une banque à nouveau : les opérations déjà validées ou ignorées ne sont plus reproposées.
- Envoyer un fichier : il est vérifié avant de remplacer la copie du même nom, qui est d'abord sauvegardée.
- Supprimer un virement enlève toujours les deux bonnes lignes, même avec un aller-retour le même jour.
- Sauvegardes : un plan ne supprime plus celles d'un autre au nom proche.
- Un montant tapé en calcul dans Excel (`=15+20`) est compté. Une formule que Trésora ne sait pas calculer est signalée, au lieu de valoir 0.
- La liste des catégories dans Excel suit leur nombre (elle s'arrêtait à 20). Un tableau avec une « Ligne Total » est refusé avec une explication.
- Montants : une espace spéciale copiée d'un site (« 1 234,50 ») est acceptée.

### Sécurité
- Réglages abîmés (`config.json`) : Trésora s'arrête avec un message, au lieu de laisser choisir un nouveau mot de passe. Ils sont maintenant écrits d'un coup.
- La clé bancaire est oubliée après 15 minutes sans activité, même si aucune page n'est rouverte.

## 1.3.1 — 2026-12-24

### Corrigé
- Page de connexion : plus de barre de défilement quand tout tient à l'écran.

## 1.3.0 — 2026-12-24

### Ajouté
- Synthèse : les trois soldes de « Contrôle avec la banque » se mettent à jour tout seuls. Chaque opération ajoutée, modifiée ou supprimée fait bouger le solde de son compte, et chaque synchro y note le solde donné par la banque pour les comptes reliés.

## 1.2.2 — 2026-12-24

### Corrigé
- « Mes comptes » et « Répartition » (plan 2026) : soldes et courbes restent justes après de nouvelles opérations, même si les soldes de Synthèse n'ont pas été recopiés. Trésora retient les soldes du 1er janvier dans `config.json`.

## 1.2.1 — 2026-12-24

### Modifié
- Plus de plan par défaut : Trésora n'ouvre que le fichier choisi sur la page Fichier. S'il est introuvable, il le dit au lieu d'en prendre un autre.

## 1.2.0 — 2026-12-24

### Modifié
- Page Banques : la banque à relier se choisit dans un menu déroulant, au lieu de taper son nom. Un bouton « Actualiser la liste » redemande les banques disponibles à Enable Banking.

## 1.1.1 — 2026-12-21

### Sécurité
- Verrouillage automatique après 15 minutes sans activité : mot de passe redemandé et clé bancaire oubliée.

## 1.1.0 — 2026-12-21

### Ajouté
- Installeur Windows `Tresora-X.Y.Z.msi` (PyInstaller + WiX), fabriqué et joint à la version GitHub à chaque tag. Version installée : données dans `%APPDATA%\Tresora`.
- Tests : 167 au lieu de 22, sur un plan factice (`tests/aides/plan_essai.py`), donc aussi sur GitHub, sans les vrais plans. Tout le code est couvert.

### Sécurité
- Audit complet dans `docs/securite.md`.
- Un libellé de banque ou de relevé commençant par `=` n'est plus jamais écrit comme formule Excel.
- Seuls `127.0.0.1` et `localhost` sont servis (protection contre le DNS rebinding).
- Une seule écriture à la fois ; essais de mot de passe un par un.
- En-têtes anti-cadre, sans cache et sans referer ; cookie `SameSite=Lax` ; adresse de la banque en https seulement.

### Modifié
- Code rangé comme Fily : une fonction par fichier, ré-exportée dans le `__init__.py` de chaque paquet, sans fonction imbriquée. Les méthodes de `Classeur` deviennent `classeur.nom(cl, ...)`. Tests : un test par fichier.

## 1.0.0 — 2026-12-21

### Ajouté
- Organisation du projet : `AGENTS.md`, `CLAUDE.md`, `PRODUCT.md`, ce journal, licence PolyForm Noncommercial et `README.md` (remplace `LISEZMOI.md`).
- Tests lancés sur GitHub à chaque envoi (ceux qui ont besoin des vrais plans Excel y sont sautés).
- Logo (un coffre ouvert au fond d'un trou de sable) dans la barre latérale et comme icône d'onglet.
- Page Banques : relier ses comptes via Enable Banking (mode gratuit pour ses propres comptes) et synchroniser au clic, ou importer un relevé CSV ou OFX. Les nouvelles opérations sont proposées à valider (catégorie devinée, case « pour un proche ») avant d'être écrites dans le plan, avec sauvegarde. Celles déjà dans le plan (même compte, même montant, à 3 jours près) sont écartées.
- Virements avec un livret non relié (« VIR LIVRET JEUNE … » sur le compte courant) reconnus et écrits comme « Virement entre mes comptes » : le solde du livret suit. Choix possible à la main pour les autres.
- Opérations en attente de débit récupérées à part, hors Excel : « Passer en débitée » ou « Supprimer » (paiement temporaire). Une opération débitée par la banque quitte seule l'attente ; une qui n'est plus renvoyée est signalée.
- La synchro garde en local l'historique des opérations débitées de chaque compte, pour comparer le plan à la banque.
- Page de connexion : mot de passe choisi au premier lancement, demandé à chaque lancement, avec un écran d'ouverture qui révèle le logo. Boutons « Verrouiller » et « Quitter Trésora » dans la barre latérale.
- Clé privée Enable Banking gardée chiffrée par un mot de passe, déverrouillée une fois par lancement.

### Modifié
- L'appli s'appelle désormais Trésora ; le lanceur devient `Lancer Trésora.bat`.
- Dépôt rangé : le code dans `tresora/`, l'interface dans `web/`, les tests dans `tests/`. L'appli se lance par `python -m tresora`.
- « Maman » n'est plus écrit en dur : le nom de la personne pour qui l'argent est mis à part se règle dans la page Fichier (« un proche » par défaut).

### Corrigé
- Modifier une opération pour vider une remarque ou une catégorie la vidait en mémoire, mais pas dans l'Excel : l'ancienne valeur restait.
- L'appli se lance sur un autre PC : plus aucun chemin vers `E:\`. Le plan de l'année en cours est cherché à côté de l'appli puis dans le dossier parent ; sinon la page Fichier s'ouvre. Un fichier choisi sur un autre PC et absent ici est ignoré.
- `Lancer Trésora.bat` installe les librairies manquantes et prévient clairement si Python n'est pas installé.
