@echo off
REM Script de démarrage rapide pour Windows

echo ========================================
echo Car Recognition System - Démarrage
echo ========================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installé ou n'est pas dans le PATH
    pause
    exit /b 1
)

REM Activer l'environnement virtuel s'il existe
if exist "venv\Scripts\activate.bat" (
    echo Activation de l'environnement virtuel...
    call venv\Scripts\activate.bat
)

REM Vérifier si Streamlit est installé
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo Streamlit n'est pas installé. Installation en cours...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERREUR: Échec de l'installation des dépendances
        pause
        exit /b 1
    )
)

REM Vérifier si le dossier models existe
if not exist "models" (
    echo Création du dossier models...
    mkdir models
)

REM Lancer l'application Streamlit
echo.
echo Démarrage de l'application Streamlit...
echo L'application s'ouvrira dans votre navigateur à http://localhost:8501
echo.
streamlit run app/main.py

pause









