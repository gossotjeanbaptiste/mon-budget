import threading

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


def test_deux_ajouts_en_parallele_tous_gardes(plan):
    def ajoute(i):
        cl = appli.app.test_client()
        cl.get("/connexion")
        with cl.session_transaction() as s:
            jeton = s["csrf"]
        cl.post("/operations", data={"csrf": jeton, "date": "2026-03-01", "libelle": f"Achat {i}", "montant": "1",
                                     "compte": "Compte courant", "sens": "depense"})
    fils = [threading.Thread(target=ajoute, args=(i,)) for i in range(6)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    libelles = [o["libelle"] for o in classeur.operations(Classeur(plan))]
    assert sorted(x for x in libelles if x.startswith("Achat")) == [f"Achat {i}" for i in range(6)]
