@echo off
chcp 65001 > nul
title EduSmart — Construction de l'installateur

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║     EDUSMART UNIVERSITÉ — Construction Installateur   ║
echo  ║              Darcy Massengo.inc  v3.0                 ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

:: ── Vérification Python ───────────────────────────────────────
python --version > nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH.
    echo Installez Python 3.10+ depuis https://python.org
    pause & exit /b 1
)
for /f "tokens=*" %%v in ('python --version') do echo [OK] %%v

:: ── Vérification PyInstaller ─────────────────────────────────
python -m PyInstaller --version > nul 2>&1
if errorlevel 1 (
    echo [INFO] Installation de PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [ERREUR] Impossible d'installer PyInstaller.
        pause & exit /b 1
    )
)
for /f "tokens=*" %%v in ('python -m PyInstaller --version') do echo [OK] PyInstaller %%v

:: ── Vérification des dépendances ─────────────────────────────
echo.
echo [ETAPE 1] Installation des dependances...
pip install customtkinter numpy reportlab Pillow --quiet
if errorlevel 1 (
    echo [ERREUR] Impossible d'installer les dependances.
    pause & exit /b 1
)
echo [OK] Dependances installees.

:: ── Conversion icône PNG → ICO ────────────────────────────────
echo.
echo [ETAPE 2] Preparation de l'icone...
if not exist "assets\edusmart.ico" (
    python -c "from PIL import Image; img=Image.open('assets\edusmart_icon.png'); img.save('assets\edusmart.ico',format='ICO',sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]); print('ICO cree')"
    if errorlevel 1 (
        echo [ATTENTION] Impossible de creer l'ICO, poursuite sans icone.
    )
) else (
    echo [OK] Icone deja disponible.
)

:: ── Nettoyage des anciens builds ─────────────────────────────
echo.
echo [ETAPE 3] Nettoyage...
if exist "dist\EduSmart"   rmdir /s /q "dist\EduSmart"
if exist "build\EduSmart"  rmdir /s /q "build\EduSmart"
echo [OK] Nettoyage termine.

:: ── Compilation avec PyInstaller ─────────────────────────────
echo.
echo [ETAPE 4] Compilation de l'application (peut prendre 2-5 minutes)...
echo.
python -m PyInstaller edusmart.spec --clean --noconfirm
if errorlevel 1 (
    echo.
    echo [ERREUR] La compilation PyInstaller a echoue.
    echo Verifiez les erreurs ci-dessus.
    pause & exit /b 1
)
echo.
echo [OK] Application compilee dans dist\EduSmart\

:: ── Création du dossier de sortie ────────────────────────────
if not exist "..\Output" mkdir "..\Output"

:: ── Vérification Inno Setup ──────────────────────────────────
echo.
echo [ETAPE 5] Construction de l'installateur...
set INNO_PATH=
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set INNO_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
if exist "C:\Program Files\Inno Setup 6\ISCC.exe"       set INNO_PATH=C:\Program Files\Inno Setup 6\ISCC.exe

if "%INNO_PATH%"=="" (
    echo.
    echo [ATTENTION] Inno Setup n'est pas installe.
    echo.
    echo Pour creer l'installateur .exe final :
    echo  1. Telecharger Inno Setup depuis : https://jrsoftware.org/isdl.php
    echo  2. Installer Inno Setup 6
    echo  3. Relancer ce script BUILD_INSTALLER.bat
    echo.
    echo L'application compilee est disponible dans : dist\EduSmart\
    echo Vous pouvez la lancer directement avec : dist\EduSmart\EduSmart.exe
    echo.
    pause & exit /b 0
)

:: Inno Setup disponible — créer l'installateur
"%INNO_PATH%" setup_edusmart.iss
if errorlevel 1 (
    echo [ERREUR] La creation de l'installateur a echoue.
    pause & exit /b 1
)

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║         INSTALLATION CREE AVEC SUCCES !               ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  Fichier cree : ..\Output\EduSmart_Setup_v3.0.exe
echo.
echo  Ce fichier est l'installateur complet que vous pouvez
echo  distribuer sur n'importe quel PC Windows.
echo.

:: Ouvrir le dossier de sortie
explorer "..\Output"

pause
