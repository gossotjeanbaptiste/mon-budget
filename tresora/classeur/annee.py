from datetime import date

from tresora import classeur


def annee(cl):
    if cl.plan:
        return int(cl.plan[5:])
    dates = [o["date"].year for o in classeur.operations(cl) if o["date"]]
    return max(set(dates), key=dates.count) if dates else date.today().year
