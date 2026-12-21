from tresora.classeur import Classeur
import tresora.app as appli


def choisir_fichier(chemin):
    Classeur(chemin)  # refuse un fichier illisible avant de l'enregistrer comme fichier courant
    appli.ecrire_config(fichier=str(chemin))
