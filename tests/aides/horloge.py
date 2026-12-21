import tresora.app as appli


def horloge(monkeypatch, depart=1_000_000.0):
    """Remplace appli.maintenant par une heure qu'on avance à la main : h[0] += 60."""
    h = [depart]
    monkeypatch.setattr(appli, "maintenant", lambda: h[0])
    return h
