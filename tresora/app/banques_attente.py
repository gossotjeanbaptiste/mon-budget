from flask import request

from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/attente")
def banques_attente():
    """Opérations en attente : « débitée » les passe à valider, « supprimer » les oublie (paiement temporaire)."""
    def faire():
        etat = banques.charger(appli.BANQUES)
        choisies = set(request.form.getlist("attente"))
        lot = [p for p in etat["attente_debit"] if p["cle"] in choisies]
        if not lot:
            raise banques.ErreurBanque("Coche au moins une opération en attente.")
        etat["attente_debit"] = [p for p in etat["attente_debit"] if p["cle"] not in choisies]
        n, s = len(lot), "s" if len(lot) > 1 else ""
        if request.form.get("action") == "debitee":
            ops = c.operations() if (c := appli.ouvrir()) else []
            for p in lot:
                propre = {k: v for k, v in p.items() if k not in ("attente", "disparue")}
                etat["a_valider"].append(propre | {"venait_attente": True, "categorie": banques.deviner_livret(p["libelle"], p["compte"])
                                                   or banques.deviner_categorie(p["libelle"], ops)})
            message = f"{n} opération{s} passée{s} en débitée{s} : à valider ci-dessous."
        else:
            message = f"{n} opération{s} en attente supprimée{s}."
        etat["vus"] += [p["cle"] for p in lot]
        banques.enregistrer(appli.BANQUES, etat)
        return message
    return appli.action_banque(faire)
