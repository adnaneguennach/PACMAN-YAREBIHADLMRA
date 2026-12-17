# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec: builds dist/pacman/ (one folder, so highscores persist).
# Build with:  make package

a = Analysis(
    ["pac-man.py"],
    pathex=["."],
    datas=[("assets", "assets"), ("config.json", ".")],
    hiddenimports=["mazegenerator"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pacman",
    console=True,
)
coll = COLLECT(exe, a.binaries, a.datas, name="pacman")
