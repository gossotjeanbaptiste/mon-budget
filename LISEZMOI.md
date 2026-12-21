# Mon budget

Appli web locale qui lit et modifie ton plan financier Excel (2026 ou 2027).

- **Lancer** : double-clic sur `Lancer Mon budget.bat` (le navigateur s'ouvre sur http://127.0.0.1:8765). Fermer la fenêtre noire arrête l'appli.
- **Fichier utilisé** : par défaut `E:\Plan Financier Janvier decembre 2027.xlsx`, modifiable dans l'onglet « Fichier ».
- **Sauvegardes** : avant chaque modification, une copie du fichier va dans `sauvegardes\` (20 dernières gardées).
- **Ferme le fichier dans Excel** avant d'ajouter ou de modifier une opération dans l'appli.
- **Tests** : `python -m pytest` (travaille sur des copies, ne touche pas tes fichiers).
- **Marche sans internet** : la mise en forme Tailwind est déjà générée dans `static/app.css`.
- Si tu ajoutes des classes Tailwind dans `templates/`, régénère la feuille (avec internet, une fois) :
  `npx tailwindcss@3.4.17 -c tailwind.config.js -i style.css -o static/app.css --minify`
