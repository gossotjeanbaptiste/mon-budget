def _candidat(cle, d, libelle, montant, compte, source):
    return {"cle": cle, "date": d.isoformat(), "libelle": " ".join(libelle.split())[:120] or "Sans libellé",
            "montant": round(montant, 2), "compte": compte, "source": source}
