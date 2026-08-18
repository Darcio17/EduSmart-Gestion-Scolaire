# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec — EduSmart Université v3.0
# Généré pour Windows 64-bit

import os
from PyInstaller.utils.hooks import collect_all, collect_data_files

block_cipher = None

# Collecter tous les fichiers de customtkinter (thèmes, icônes)
ctk_datas, ctk_binaries, ctk_hiddenimports = collect_all('customtkinter')

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=ctk_binaries,
    datas=[
        # Fichiers de données de l'application
        # (edusmart.db N'EST PAS embarqué : il est créé au premier
        #  lancement dans %LOCALAPPDATA% par config.py, un dossier
        #  accessible en écriture, contrairement à Program Files)
        ('assets',         'assets'),
        ('database',       'database'),
        ('models',         'models'),
        ('views',          'views'),
        ('ai_module',      'ai_module'),
        ('utils',          'utils'),
        ('config.py',      '.'),
        ('README.md',      '.'),
        ('LICENSE.txt',    '.'),
        # Données customtkinter
        *ctk_datas,
    ],
    hiddenimports=[
        'customtkinter',
        'PIL',
        'PIL.Image',
        'PIL.ImageTk',
        'numpy',
        'reportlab',
        'reportlab.pdfgen',
        'reportlab.lib',
        'reportlab.lib.pagesizes',
        'reportlab.lib.units',
        'reportlab.lib.styles',
        'reportlab.lib.colors',
        'reportlab.platypus',
        'sqlite3',
        'threading',
        'hashlib',
        'datetime',
        'json',
        'os',
        'sys',
        *ctk_hiddenimports,
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'scipy',
        'pandas',
        'IPython',
        'jupyter',
        'tkinter.test',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='EduSmart',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,                          # Pas de fenêtre console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets\\edusmart.ico',            # Icône de l'application
    version='version_info.txt',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='EduSmart',
)
