"""Lecture, calculs et modification du plan financier Excel (fichiers 2026 et 2027)."""
import ast
import operator
import warnings

warnings.filterwarnings("ignore", module="openpyxl")

TABLE = "TabOperations"
# Virement d'un de mes comptes à un autre : 2 lignes (sortie + entrée), « À exclure ? » = Oui,
# pour qu'il ne compte ni comme dépense ni comme rentrée, dans Excel comme dans l'appli.
VIREMENT = "Virement entre mes comptes"
FEUILLE = "Opérations"
MINIMUMS = 30.0  # 20 € livret jeune + 10 € Livret A
COMPTES = ["Compte courant", "Livret jeune", "Livret A"]
MOIS = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août",
        "Septembre", "Octobre", "Novembre", "Décembre"]


# ---------- petites valeurs ----------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg, ast.UAdd: operator.pos}

# une fonction par fichier ; ré-exportées ici : appeler et remplacer (tests) par classeur.nom
from .ErreurClasseur import ErreurClasseur  # noqa: E402,F401
from ._arith import _arith  # noqa: E402,F401
from .nombre import nombre  # noqa: E402,F401
from .oui import oui  # noqa: E402,F401
from .Classeur import Classeur  # noqa: E402,F401
from .lire_virement import lire_virement  # noqa: E402,F401
from .lire_operation import lire_operation  # noqa: E402,F401
