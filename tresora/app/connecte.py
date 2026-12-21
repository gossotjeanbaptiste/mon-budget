from flask import session


def connecte():
    return session.get("connecte") is True
