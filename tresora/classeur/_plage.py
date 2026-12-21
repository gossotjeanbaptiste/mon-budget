import openpyxl


def _plage(cl, nom, r0, r1):
    """Cellules de la colonne nom dans le tableau, sous l'en-tête (« B2:B30 »)."""
    lettre = openpyxl.utils.get_column_letter(cl.col[nom])
    return f"{lettre}{r0 + 1}:{lettre}{r1}"
