from tresora import classeur
import tresora.app as appli


def departs(c):
    """Soldes au 1er janvier d'un plan 2026, retenus dans config.json dès que Synthèse est d'accord avec les opérations.
    Ensuite les courbes par compte restent justes même si Synthèse n'est plus à jour. None pour un plan qui les donne (2027)."""
    if c.plan:
        return None
    total, an = classeur.valeur(c, "Synthèse", "E2"), str(classeur.annee(c))
    retenus = appli.lire_config().get("departs", {})
    connu = retenus.get(an)
    if connu and set(connu) == set(classeur.COMPTES) and abs(sum(connu.values()) - total) < 0.01:
        return connu
    trouve = classeur.departs_synthese(c)
    if abs(sum(trouve.values()) - total) < 0.01:
        appli.ecrire_config(departs=retenus | {an: trouve})
    return trouve
