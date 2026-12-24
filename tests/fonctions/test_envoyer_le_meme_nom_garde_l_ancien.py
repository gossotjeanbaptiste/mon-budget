import io

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import op


def test_envoyer_le_meme_nom_garde_l_ancien(plan, client):
    envoyer = lambda contenu: client.post("/fichier", data={"csrf": client.jeton, "envoi": (io.BytesIO(contenu), "Budget.xlsx")})  # noqa: E731
    origine = plan.read_bytes()
    envoyer(origine)
    copie = appli.fichier_actuel()
    c = Classeur(copie)
    classeur.ajouter(c, op(libelle="Ajouté dans Trésora"))
    classeur.enregistrer(c, appli.SAUVEGARDES)
    modifie = copie.read_bytes()

    envoyer(b"pas un classeur")
    assert copie.read_bytes() == modifie  # un fichier abîmé ne remplace rien
    envoyer(origine)
    assert copie.read_bytes() == origine
    assert classeur.sauvegardes(appli.SAUVEGARDES, "Budget")[-1].read_bytes() == modifie
    assert [f.name for f in appli.FICHIERS.iterdir()] == ["Budget.xlsx"]  # pas de fichier temporaire oublié
