from flask import session

from tresora import banques
import tresora.app as appli


def finir_liaison(args):
    def faire():
        if args.get("error"):
            raise banques.ErreurBanque(f"La banque n'a pas donné l'accès : {args.get('error_description') or args['error']}.")
        attendu = session.get("banque_etat")
        if not attendu or args.get("state") != attendu or not args.get("code"):
            raise banques.ErreurBanque("Adresse de retour inattendue : colle l'adresse complète, ou relance « Relier ».")
        session.pop("banque_etat")
        etat = banques.charger(appli.BANQUES)
        nouveaux = banques.ouvrir_session(etat["app_id"], appli.CLE["pem"], args["code"])
        for uid, cpt in nouveaux.items():  # même compte relié à nouveau : on garde son compte du plan
            ancien = next((k for k, v in etat["comptes"].items() if (v["banque"], v["nom"], v["fin"]) == (cpt["banque"], cpt["nom"], cpt["fin"])), None)
            if ancien:
                cpt |= {"plan": etat["comptes"].pop(ancien)["plan"]}
            etat["comptes"][uid] = cpt
        banques.enregistrer(appli.BANQUES, etat)
        return f"{len(nouveaux)} compte{'s' if len(nouveaux) > 1 else ''} relié{'s' if len(nouveaux) > 1 else ''}. Choisis leur compte dans le plan, puis synchronise."
    return appli.action_banque(faire)
