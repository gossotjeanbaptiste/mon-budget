from datetime import date
from datetime import timedelta

from tresora import banques


def suivre_attente(etat, candidats, comptes):
    """Range les opérations en attente à part, hors Excel, et fait le tri à chaque synchro des comptes du plan « comptes ».

    Renvoie (candidats débités à trier, nouvelles en attente, débitées depuis, disparues)."""
    vues_en_attente = {c["cle"] for c in candidats if c.get("attente")}
    passees = [c for c in candidats if not c.get("attente")]
    utilisees, deja_valide, debitees, disparues = set(), set(), 0, 0
    garder = []
    for p in etat["attente_debit"]:
        if p["compte"] not in comptes:
            garder.append(p)
            continue
        b = next((b for b in passees if b["cle"] not in utilisees and banques._debite(p, b)), None)
        if b:  # la banque l'a débitée : la version débitée suit le circuit normal (« à valider »)
            utilisees.add(b["cle"])
            debitees += 1
            continue
        if p["cle"] not in vues_en_attente and not p.get("disparue"):
            p["disparue"] = True  # paiement temporaire levé (caution, pré-autorisation) : proposé à la suppression
            disparues += 1
        garder.append(p)
    # passée en « débitée » à la main (encore à valider, ou déjà dans le plan) : quand la banque la débite vraiment,
    # on ne la propose pas une 2e fois ; oubliée au bout de 15 jours sans débit
    limite = (date.today() - timedelta(days=15)).isoformat()
    etat["attente_validee"] = [a for a in etat["attente_validee"] if a["date"] >= limite]
    for a in etat["a_valider"] + etat["attente_validee"]:
        if a.get("venait_attente"):
            b = next((b for b in passees if b["cle"] not in utilisees and banques._debite(a, b)), None)
            if b:
                utilisees.add(b["cle"])
                deja_valide.add(b["cle"])
                etat["vus"].append(b["cle"])
                a.pop("venait_attente")
    connues = {p["cle"] for p in garder} | set(etat["vus"])
    nouvelles = [c for c in candidats if c.get("attente") and c["cle"] not in connues]
    etat["attente_debit"] = garder + nouvelles
    return [b for b in passees if b["cle"] not in deja_valide], len(nouvelles), debitees, disparues
