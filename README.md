<p align="center">
  <img src=".github/readme/logo.png" alt="Trésora" width="160" height="160">
</p>

<h1 align="center">Trésora</h1>

<p align="center">
  <b>Suivre son plan financier Excel sans ouvrir Excel.</b>
</p>

<p align="center">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-.bat-0078d4?logo=windows&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12+-3776ab?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white">
  <img alt="100 % local" src="https://img.shields.io/badge/Donn%C3%A9es-100%20%25%20local-3e8e41">
  <img alt="Licence" src="https://img.shields.io/badge/Licence-PolyForm%20Noncommercial-blue">
</p>

---

## À propos

Appli web locale qui lit et modifie un plan financier Excel (`Plan Financier Janvier decembre AAAA.xlsx`) :
soldes par compte et par mois, ajout de dépenses, revenus et virements, correction ou suppression d'une opération.

## Utilisation

- **Prérequis** : Python 3.12 ou plus récent ([python.org](https://www.python.org/downloads/), cocher « Add python.exe to PATH »).
- **Lancer** : double-clic sur `Lancer Trésora.bat`. Il installe ce qui manque, puis le navigateur s'ouvre sur http://127.0.0.1:8765. Fermer la fenêtre noire arrête l'appli.
- **Fichier utilisé** : par défaut le plan de l'année en cours, cherché à côté de l'appli puis dans le dossier parent. Sinon, l'onglet « Fichier » permet d'en ouvrir un autre.
- **Sauvegardes** : avant chaque modification, une copie du fichier va dans `sauvegardes\` (20 dernières gardées).
- **Ferme le fichier dans Excel** avant d'ajouter ou de modifier une opération dans l'appli.
- **Marche sans internet** : la mise en forme Tailwind est déjà générée dans `web/static/app.css`.

## Développement

Voir [AGENTS.md](AGENTS.md). Tests : `python -m pytest` (travaille sur des copies, ne touche pas tes fichiers).

## Licence

[PolyForm Noncommercial 1.0.0](LICENSE.md).
