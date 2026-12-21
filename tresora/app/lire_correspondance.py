from flask import request

from tresora.classeur import COMPTES


def lire_correspondance(etat):
    for uid, cpt in etat["comptes"].items():
        if f"plan_{uid}" in request.form:
            choix = request.form[f"plan_{uid}"]
            cpt["plan"] = choix if choix in COMPTES else ""
