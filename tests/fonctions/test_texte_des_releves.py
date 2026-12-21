from tresora import banques


def test_texte_des_releves():
    assert banques._texte("é".encode("utf-8-sig")) == "é" and banques._texte("é".encode("cp1252")) == "é"
