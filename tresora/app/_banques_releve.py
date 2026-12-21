from flask import request

from tresora import banques
from tresora import classeur
from tresora.classeur import COMPTES
from tresora.classeur import Classeur
import tresora.app as appli


def _banques_releve():
    envoi, compte = request.files.get("releve"), request.form.get("compte")
    if not envoi or not envoi.filename:
        raise banques.ErreurBanque("Choisis le fichier du relevé.")
    if compte not in COMPTES:
        raise banques.ErreurBanque("Choisis le compte du plan concerné par ce relevé.")
    c = Classeur(appli.fichier_actuel())
    etat = banques.charger(appli.BANQUES)
    ajoutes, deja, hors = banques.trier(banques.lire_releve(envoi.filename, envoi.read(), compte), etat, classeur.operations(c), classeur.annee(c))
    banques.enregistrer(appli.BANQUES, etat)
    return (f"Relevé lu : {ajoutes} nouvelle{'s' if ajoutes > 1 else ''} à valider, {deja} déjà dans le plan"
            + (f", {hors} hors de {classeur.annee(c)} ignorée{'s' if hors > 1 else ''}." if hors else "."))
