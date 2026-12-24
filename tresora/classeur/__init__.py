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
CASES_SOLDES = {"Livret jeune": "E18", "Compte courant": "E19", "Livret A": "E20"}  # Synthèse, « Contrôle avec la banque »
MOIS = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août",
        "Septembre", "Octobre", "Novembre", "Décembre"]


# ---------- petites valeurs ----------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg, ast.UAdd: operator.pos}

# une fonction par fichier ; ré-exportées ici : appeler et remplacer (tests) par classeur.nom
from .ErreurClasseur import ErreurClasseur  # noqa: E402,F401
from ._evaluer import _evaluer  # noqa: E402,F401
from ._arith import _arith  # noqa: E402,F401
from .nombre import nombre  # noqa: E402,F401
from .oui import oui  # noqa: E402,F401
from .Classeur import Classeur  # noqa: E402,F401
from .valeur import valeur  # noqa: E402,F401
from ._lignes_table import _lignes_table  # noqa: E402,F401
from .bornes import bornes  # noqa: E402,F401
from .operations import operations  # noqa: E402,F401
from .categories import categories  # noqa: E402,F401
from .annee import annee  # noqa: E402,F401
from ._prevus import _prevus  # noqa: E402,F401
from ._en_attente import _en_attente  # noqa: E402,F401
from ._debites import _debites  # noqa: E402,F401
from .noter_soldes import noter_soldes  # noqa: E402,F401
from ._suivre_soldes import _suivre_soldes  # noqa: E402,F401
from ._point import _point  # noqa: E402,F401
from ._lie import _lie  # noqa: E402,F401
from .departs_synthese import departs_synthese  # noqa: E402,F401
from .resume import resume  # noqa: E402,F401
from .prevu_calcule import prevu_calcule  # noqa: E402,F401
from ._ecrire_cellule import _ecrire_cellule  # noqa: E402,F401
from ._ecrire import _ecrire  # noqa: E402,F401
from ._ligne_vide import _ligne_vide  # noqa: E402,F401
from .ajouter import ajouter  # noqa: E402,F401
from .ajouter_virement import ajouter_virement  # noqa: E402,F401
from .partenaire import partenaire  # noqa: E402,F401
from .modifier import modifier  # noqa: E402,F401
from .supprimer import supprimer  # noqa: E402,F401
from ._verifier_ligne import _verifier_ligne  # noqa: E402,F401
from ._redimensionner import _redimensionner  # noqa: E402,F401
from ._plage import _plage  # noqa: E402,F401
from ._validations import _validations  # noqa: E402,F401
from .sauvegardes import sauvegardes  # noqa: E402,F401
from .sauvegarder import sauvegarder  # noqa: E402,F401
from .remplacer import remplacer  # noqa: E402,F401
from .enregistrer import enregistrer  # noqa: E402,F401
from ._lire_date_montant import _lire_date_montant  # noqa: E402,F401
from .lire_virement import lire_virement  # noqa: E402,F401
from .lire_operation import lire_operation  # noqa: E402,F401
