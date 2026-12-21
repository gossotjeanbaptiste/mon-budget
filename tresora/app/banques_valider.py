from datetime import date
from flask import request

from tresora import banques
from tresora.classeur import COMPTES
from tresora.classeur import Classeur
import tresora.app as appli


@appli.app.post("/banques/valider")
def banques_valider():
    def faire():
        etat = banques.charger(appli.BANQUES)
        choisies = set(request.form.getlist("choix"))
        lot = [a for a in etat["a_valider"] if a["cle"] in choisies]
        if not lot:
            raise banques.ErreurBanque("Coche au moins une opération.")
        if request.form.get("action") == "ajouter":
            c = Classeur(appli.fichier_actuel())
            cats = set(c.categories())
            for a in lot:
                d = date.fromisoformat(a["date"])
                cat = request.form.get(f"categorie_{a['cle']}", "")
                if d.year != c.annee() or a["compte"] not in COMPTES:
                    raise banques.ErreurBanque(f"« {a['libelle']} » ne va pas dans ce plan (année ou compte différent).")
                autre = cat.removeprefix("virement:")
                if cat.startswith("virement:") and autre in COMPTES and autre != a["compte"]:
                    # virement avec un compte non relié (livret) : 2 lignes, et le solde du livret suit
                    de, vers = (autre, a["compte"]) if a["montant"] > 0 else (a["compte"], autre)
                    c.ajouter_virement({"date": d, "de": de, "vers": vers, "montant": abs(a["montant"]), "remarque": a["libelle"]})
                    continue
                c.ajouter({"date": d, "compte": a["compte"], "libelle": a["libelle"], "categorie": cat if cat in cats else "",
                           "montant": a["montant"], "remarque": "", "maman": request.form.get(f"proche_{a['cle']}") == "on"})
            c.enregistrer(appli.SAUVEGARDES)  # Excel d'abord : si l'écriture échoue, les opérations restent à valider
            message = f"{len(lot)} opération{'s' if len(lot) > 1 else ''} ajoutée{'s' if len(lot) > 1 else ''} au plan."
        else:
            message = f"{len(lot)} opération{'s' if len(lot) > 1 else ''} ignorée{'s' if len(lot) > 1 else ''}."
        etat["a_valider"] = [a for a in etat["a_valider"] if a["cle"] not in choisies]
        etat["vus"] += [a["cle"] for a in lot]
        etat["attente_validee"] += [a for a in lot if a.get("venait_attente")]  # sa version débitée sera reconnue
        banques.enregistrer(appli.BANQUES, etat)
        return message
    return appli.action_banque(faire)
