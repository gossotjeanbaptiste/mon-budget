import html


def texte(rep):
    return html.unescape(rep.get_data(as_text=True))
