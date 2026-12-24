from pathlib import Path
import openpyxl
import re

from tresora import classeur


class Classeur:
    """Le plan ouvert : classeur (wb), valeurs en cache, feuille et tableau des opérations.
    Tout ce qu'on en fait passe par les fonctions du paquet : classeur.operations(c), classeur.ajouter(c, op)…"""

    def __init__(self, chemin):
        if not chemin:
            raise classeur.ErreurClasseur("Choisis d'abord ton plan Excel sur la page Fichier.")
        self.chemin = Path(chemin)
        if not self.chemin.is_file():
            raise classeur.ErreurClasseur(f"Le fichier « {self.chemin} » est introuvable.")
        try:
            self.wb = openpyxl.load_workbook(self.chemin)
            self.cache = openpyxl.load_workbook(self.chemin, data_only=True)
        except Exception as e:  # fichier abîmé ou pas un xlsx
            raise classeur.ErreurClasseur("Ce fichier n'est pas un classeur Excel lisible.") from e
        if classeur.FEUILLE not in self.wb.sheetnames or classeur.TABLE not in self.wb[classeur.FEUILLE].tables:
            raise classeur.ErreurClasseur("Ce fichier n'a pas de tableau d'opérations : ouvre ton plan financier 2026 ou 2027.")
        self.ws = self.wb[classeur.FEUILLE]
        self.table = self.ws.tables[classeur.TABLE]
        if not self.table.ref.startswith("A"):
            raise classeur.ErreurClasseur("Le tableau des opérations doit commencer en colonne A.")
        if self.table.totalsRowCount:
            raise classeur.ErreurClasseur("Enlève la « Ligne Total » du tableau des opérations dans Excel : Trésora la prendrait pour une opération.")
        self.entetes = [c.name for c in self.table.tableColumns]
        self.col = {nom: i + 1 for i, nom in enumerate(self.entetes)}
        self.plan = next((n for n in self.wb.sheetnames if re.fullmatch(r"Plan \d{4}", n)), None)
        self.col_prevu = "Prévu ?" if "Prévu ?" in self.col else "Dans le plan ?"
        self.debites = classeur._debites(self)  # à l'ouverture : enregistrer() en déduit de combien les soldes ont bougé
