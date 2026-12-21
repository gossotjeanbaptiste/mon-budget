from flask import abort

from tresora import classeur


def trouver(c, ligne):
    op = next((o for o in classeur.operations(c) if o["ligne"] == ligne), None)
    if not op:
        abort(404, "Cette opération n'existe plus.")
    return op
