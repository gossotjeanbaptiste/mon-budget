# -*- mode: python ; coding: utf-8 -*-
# Compilation de Tresora.exe (dossier dist/Tresora/) :
#     python -m PyInstaller installeur/Tresora.spec --noconfirm
# Le .msi est ensuite fabriqué à partir de ce dossier par WiX (installeur/Tresora.wxs).
from pathlib import Path

RACINE = Path(SPECPATH).resolve().parent

a = Analysis(
    [str(RACINE / "installeur" / "lancer.py")],
    pathex=[str(RACINE)],
    datas=[(str(RACINE / "web" / "templates"), "web/templates"),
           (str(RACINE / "web" / "static"), "web/static"),
           (str(RACINE / "licences"), "licences")],
    hiddenimports=["tresora.__main__"],
    excludes=["tkinter", "pytest", "IPython"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="Tresora",
    icon=str(RACINE / "installeur" / "tresora.ico"),
    console=False,         # pas de fenêtre noire : Trésora s'ouvre dans le navigateur, « Quitter » l'arrête
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="Tresora", upx=False)
