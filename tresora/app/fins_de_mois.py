from datetime import date

from tresora.classeur import MOIS
import tresora.app as appli


def fins_de_mois(evolution, annee):
    """Soldes à chaque fin de mois écoulé, et ce que « À moi » a gagné ou perdu sur le mois."""
    fin, fins, avant = appli.fin_courbe(evolution, annee), [], evolution[0][1]
    for i, nom in enumerate(MOIS):
        if date(annee, i + 1, 1) > fin:
            break
        borne = date(annee + 1, 1, 1) if i == 11 else date(annee, i + 2, 1)
        p = [p for p in evolution if p[0] < borne][-1]
        fins.append({"nom": nom, "court": appli.court(nom), "p": p, "moi": p[1], "variation": round(p[1] - avant, 2)})
        avant = p[1]
    return fins
