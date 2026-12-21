import re

from tresora import banques


def deviner_livret(libelle, compte):
    """« VIR LIVRET JEUNE … » sur le compte courant : virement avec ce livret (son solde suit sans être relié)."""
    texte = " ".join(re.split(r"[^\w]+", banques._normal_espaces(libelle)))
    for nom, motif in (("Livret jeune", r"\blivret jeune\b|\bliv jeune\b"), ("Livret A", r"\blivret a\b|\bliv a\b")):
        if nom != compte and re.search(motif, texte):
            return "virement:" + nom
    return ""
