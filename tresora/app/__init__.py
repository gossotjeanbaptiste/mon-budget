"""Appli web locale « Trésora » : lit et modifie ton plan financier Excel."""
import os
import secrets
import sys
import threading
from pathlib import Path
from flask import Flask

ICI = Path(__file__).resolve().parents[2]  # dossier de l'appli : config, sauvegardes et plans Excel y restent
# version installée (.msi) : le dossier d'installation est remplacé à chaque mise à jour, les données vont dans %APPDATA%
DONNEES = Path(os.environ.get("APPDATA", Path.home())) / "Tresora" if getattr(sys, "frozen", False) else ICI
DONNEES.mkdir(parents=True, exist_ok=True)
CONFIG = DONNEES / "config.json"
SAUVEGARDES = DONNEES / "sauvegardes"
FICHIERS = DONNEES / "fichiers"
BANQUES = DONNEES / "banques"  # identifiant Enable Banking, clé privée chiffrée, comptes reliés : jamais dans le dépôt
CLE = {"pem": ""}  # clé Enable Banking déchiffrée : en mémoire seulement, oubliée à l'arrêt de l'appli
PORT = 8765


app = Flask(__name__, template_folder=ICI / "web" / "templates", static_folder=ICI / "web" / "static")
app.secret_key = secrets.token_hex(32)  # nouveau à chaque lancement : rien à garder secret sur le disque
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
# Une page web piégée qui fait pointer son nom vers 127.0.0.1 (DNS rebinding) n'est pas servie : seuls ces noms le sont.
app.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"  # le cookie de session ne part pas avec un formulaire venu d'un autre site
INACTIVITE = 15 * 60  # secondes sans activité avant de redemander le mot de passe
VERROU_CONNEXION = threading.Lock()
VERROU_ECRITURE = threading.Lock()  # une requête qui modifie à la fois : pas deux écritures Excel ou etat.json mêlées


VERROU_CONFIG = threading.RLock()  # config.json : ni lu pendant son remplacement, ni deux écritures mêlées
MINUTERIE = {"oubli": None}  # oublie la clé bancaire après INACTIVITE, même si plus aucune page n'est demandée
PERIODES = {"1m": ("1 mois", 30), "3m": ("3 mois", 91), "6m": ("6 mois", 182), "an": ("Année", None)}


# ---------- Banques : Enable Banking et relevés ----------

# une fonction par fichier ; ré-exportées ici : appeler et remplacer (tests) par appli.nom
from .lire_config import lire_config  # noqa: E402,F401
from .ecrire_config import ecrire_config  # noqa: E402,F401
from .fichier_actuel import fichier_actuel  # noqa: E402,F401
from .choisir_fichier import choisir_fichier  # noqa: E402,F401
from .nom_proche import nom_proche  # noqa: E402,F401
from .ouvrir import ouvrir  # noqa: E402,F401
from .jeton_csrf import jeton_csrf  # noqa: E402,F401
from .connecte import connecte  # noqa: E402,F401
from .maintenant import maintenant  # noqa: E402,F401
from ._programmer_oubli import _programmer_oubli  # noqa: E402,F401
from .verrouiller_inactif import verrouiller_inactif  # noqa: E402,F401
from .exiger_connexion import exiger_connexion  # noqa: E402,F401
from .verrouiller_ecriture import verrouiller_ecriture  # noqa: E402,F401
from .liberer_ecriture import liberer_ecriture  # noqa: E402,F401
from .erreur_classeur import erreur_classeur  # noqa: E402,F401
from .entetes_securite import entetes_securite  # noqa: E402,F401
from .connexion import connexion  # noqa: E402,F401
from .quitter import quitter  # noqa: E402,F401
from .deconnexion import deconnexion  # noqa: E402,F401
from .commun import commun  # noqa: E402,F401
from .eur import eur  # noqa: E402,F401
from .echelle import echelle  # noqa: E402,F401
from .barre import barre  # noqa: E402,F401
from .graduations import graduations  # noqa: E402,F401
from .court import court  # noqa: E402,F401
from .graphique import graphique  # noqa: E402,F401
from .fin_courbe import fin_courbe  # noqa: E402,F401
from .fins_de_mois import fins_de_mois  # noqa: E402,F401
from ._abscisse import _abscisse  # noqa: E402,F401
from ._ordonnee import _ordonnee  # noqa: E402,F401
from ._trace import _trace  # noqa: E402,F401
from .courbe import courbe  # noqa: E402,F401
from .repartition import repartition  # noqa: E402,F401
from .variations import variations  # noqa: E402,F401
from .departs import departs  # noqa: E402,F401
from .accueil import accueil  # noqa: E402,F401
from .contexte_formulaire import contexte_formulaire  # noqa: E402,F401
from .operations import operations  # noqa: E402,F401
from .ajouter import ajouter  # noqa: E402,F401
from .ajouter_virement import ajouter_virement  # noqa: E402,F401
from .trouver import trouver  # noqa: E402,F401
from .modifier import modifier  # noqa: E402,F401
from .empreinte import empreinte  # noqa: E402,F401
from .recevoir_plan import recevoir_plan  # noqa: E402,F401
from .fichier import fichier  # noqa: E402,F401
from .telecharger import telecharger  # noqa: E402,F401
from .regler_proche import regler_proche  # noqa: E402,F401
from .retour_banque import retour_banque  # noqa: E402,F401
from .page_banques import page_banques  # noqa: E402,F401
from .action_banque import action_banque  # noqa: E402,F401
from ._banques_reglages import _banques_reglages  # noqa: E402,F401
from .banques_reglages import banques_reglages  # noqa: E402,F401
from ._banques_deverrouiller import _banques_deverrouiller  # noqa: E402,F401
from .banques_deverrouiller import banques_deverrouiller  # noqa: E402,F401
from ._banques_liste import _banques_liste  # noqa: E402,F401
from .banques_liste import banques_liste  # noqa: E402,F401
from .banques_relier import banques_relier  # noqa: E402,F401
from .banques_coller import banques_coller  # noqa: E402,F401
from ._finir_liaison import _finir_liaison  # noqa: E402,F401
from .lire_correspondance import lire_correspondance  # noqa: E402,F401
from ._banques_comptes import _banques_comptes  # noqa: E402,F401
from .banques_comptes import banques_comptes  # noqa: E402,F401
from ._banques_oublier import _banques_oublier  # noqa: E402,F401
from .banques_oublier import banques_oublier  # noqa: E402,F401
from ._pluriel import _pluriel  # noqa: E402,F401
from ._noter_soldes_banque import _noter_soldes_banque  # noqa: E402,F401
from ._banques_synchroniser import _banques_synchroniser  # noqa: E402,F401
from .banques_synchroniser import banques_synchroniser  # noqa: E402,F401
from ._banques_attente import _banques_attente  # noqa: E402,F401
from .banques_attente import banques_attente  # noqa: E402,F401
from ._banques_releve import _banques_releve  # noqa: E402,F401
from .banques_releve import banques_releve  # noqa: E402,F401
from ._banques_valider import _banques_valider  # noqa: E402,F401
from .banques_valider import banques_valider  # noqa: E402,F401
