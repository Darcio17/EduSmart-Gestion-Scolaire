@echo off
title EduSmart IA v3
color 0F

echo.
echo  ╔═══════════════════════════════════════════════════╗
echo  ║          EduSmart IA  —  v3.0                    ║
echo  ║    Gestion Académique Universitaire Intelligente  ║
echo  ╚═══════════════════════════════════════════════════╝
echo.

:: Vérifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERREUR] Python introuvable.
    echo  Téléchargez Python 3.10+ sur : https://www.python.org/downloads/
    echo  Cochez bien "Add Python to PATH" lors de l'installation.
    pause & exit /b 1
)

:: Environnement virtuel
if not exist ".venv" (
    echo  [1/3] Création de l'environnement virtuel...
    python -m venv .venv
)

:: Activer + installer
echo  [2/3] Installation des dépendances...
call .venv\Scripts\activate.bat
pip install customtkinter reportlab numpy pillow --quiet --upgrade

:: Lancement
echo  [3/3] Démarrage de EduSmart IA...
echo.
echo  ┌─────────────────────────────────────────┐
echo  │  Compte administrateur par défaut :     │
echo  │    Email    :  admin@edusmart.cd        │
echo  │    Password :  admin123                 │
echo  └─────────────────────────────────────────┘
echo.

python main.py
pause
