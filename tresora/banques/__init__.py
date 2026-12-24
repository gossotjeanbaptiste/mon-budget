"""Comptes bancaires : synchro Enable Banking et import de relevés CSV ou OFX, transformés en opérations à valider.

Seule partie de Trésora qui va sur internet, et seulement quand l'utilisateur clique (lier, synchroniser).
L'état (identifiant d'application, comptes reliés, opérations à valider) reste dans un dossier local non versionné.
"""
from datetime import timedelta

API = "https://api.enablebanking.com"
ACCES_MAX = timedelta(days=180)  # durée d'accès demandée, réduite si la banque en permet moins


# ---------- état local ----------


# ---------- API Enable Banking ----------


# ---------- vers des opérations candidates ----------


# ---------- tri : déjà dans le plan, catégorie devinée ----------
_BRUIT = {"carte", "cb", "prlv", "prelevement", "vir", "virement", "sepa", "paiement", "achat", "retrait", "dab", "inst",
          "recu", "emis", "de", "du", "le", "la", "les", "par", "pour", "x", "fac", "facture", "europe", "france", "sas", "sa"}

# une fonction par fichier ; ré-exportées ici : appeler et remplacer (tests) par banques.nom
from .ErreurBanque import ErreurBanque  # noqa: E402,F401
from .PeriodeRefusee import PeriodeRefusee  # noqa: E402,F401
from .charger import charger  # noqa: E402,F401
from .enregistrer import enregistrer  # noqa: E402,F401
from .cle_enregistree import cle_enregistree  # noqa: E402,F401
from ._charger_cle import _charger_cle  # noqa: E402,F401
from .chiffrer_cle import chiffrer_cle  # noqa: E402,F401
from .ouvrir_cle import ouvrir_cle  # noqa: E402,F401
from .jeton import jeton  # noqa: E402,F401
from .appel import appel  # noqa: E402,F401
from .liste_banques import liste_banques  # noqa: E402,F401
from .demarrer import demarrer  # noqa: E402,F401
from .ouvrir_session import ouvrir_session  # noqa: E402,F401
from .transactions import transactions  # noqa: E402,F401
from .solde import solde  # noqa: E402,F401
from ._cle import _cle  # noqa: E402,F401
from ._candidat import _candidat  # noqa: E402,F401
from .depuis_banque import depuis_banque  # noqa: E402,F401
from ._debite import _debite  # noqa: E402,F401
from .suivre_attente import suivre_attente  # noqa: E402,F401
from ._normal import _normal  # noqa: E402,F401
from ._date import _date  # noqa: E402,F401
from ._montant import _montant  # noqa: E402,F401
from ._texte import _texte  # noqa: E402,F401
from ._colonne import _colonne  # noqa: E402,F401
from .lire_csv import lire_csv  # noqa: E402,F401
from ._champ_ofx import _champ_ofx  # noqa: E402,F401
from .lire_ofx import lire_ofx  # noqa: E402,F401
from .lire_releve import lire_releve  # noqa: E402,F401
from ._mot_cle import _mot_cle  # noqa: E402,F401
from .deviner_categorie import deviner_categorie  # noqa: E402,F401
from .deviner_livret import deviner_livret  # noqa: E402,F401
from ._normal_espaces import _normal_espaces  # noqa: E402,F401
from ._pareilles import _pareilles  # noqa: E402,F401
from ._cle_unique import _cle_unique  # noqa: E402,F401
from .trier import trier  # noqa: E402,F401
