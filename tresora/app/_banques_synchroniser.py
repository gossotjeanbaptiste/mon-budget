from datetime import date
from datetime import timedelta

from tresora import banques
from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


def _banques_synchroniser():
    c = Classeur(appli.fichier_actuel())
    an, etat, cle = classeur.annee(c), banques.charger(appli.BANQUES), appli.CLE["pem"]
    appli.lire_correspondance(etat)  # le choix fait dans la liste compte, même sans « Enregistrer la correspondance »
    banques.enregistrer(appli.BANQUES, etat)
    relies = {uid: cpt for uid, cpt in etat["comptes"].items() if cpt["plan"]}
    if not relies:
        raise banques.ErreurBanque("Choisis d'abord, pour chaque compte relié, son compte dans le plan.")
    candidats = []
    for uid, cpt in relies.items():
        # 1re synchro : toute l'année ; si la banque refuse, 89 jours (limite fréquente sans nouvelle validation)
        debut = max(date(an, 1, 1), date.fromisoformat(cpt["depuis"])) if cpt["depuis"] else date(an, 1, 1)
        try:
            trouvees = banques.transactions(etat["app_id"], cle, uid, debut)
        except banques.PeriodeRefusee:
            trouvees = banques.transactions(etat["app_id"], cle, uid, max(debut, date.today() - timedelta(days=89)))
        historique = {h["cle"]: h for h in cpt.get("historique", [])}  # débité, gardé en local pour comparer plan et banque
        for t in trouvees:
            if o := banques.depuis_banque(t, uid, cpt["plan"]):
                candidats.append(o)
                if not o.get("attente"):
                    historique[o["cle"]] = {k: o[k] for k in ("cle", "date", "montant", "libelle")}
        cpt["historique"] = sorted(historique.values(), key=lambda h: h["date"])
        cpt["solde"] = banques.solde(etat["app_id"], cle, uid)
        cpt["depuis"] = (date.today() - timedelta(days=7)).isoformat()  # les opérations passées en retard sont rattrapées
    candidats, attente, debitees, disparues = banques.suivre_attente(etat, candidats, {c["plan"] for c in relies.values()})
    ajoutes, deja, hors = banques.trier(candidats, etat, classeur.operations(c), an)
    banques.enregistrer(appli.BANQUES, etat)
    avertissement = appli._noter_soldes_banque(etat, relies)
    return (f"Synchro faite : {ajoutes} nouvelle{appli._pluriel(ajoutes)} à valider, {deja} déjà dans le plan"
            + (f", {attente} en attente de débit" if attente else "")
            + (f", {debitees} débitée{appli._pluriel(debitees)} depuis" if debitees else "")
            + (f", {disparues} paiement{appli._pluriel(disparues)} temporaire{appli._pluriel(disparues)} levé{appli._pluriel(disparues)}" if disparues else "") + "." + avertissement)
