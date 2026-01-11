#!/bin/bash
# Script de démarrage rapide pour Linux/Mac

echo "========================================"
echo "Car Recognition System - Démarrage"
echo "========================================"
echo ""

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "ERREUR: Python 3 n'est pas installé"
    exit 1
fi

# Activer l'environnement virtuel s'il existe
if [ -d "venv" ]; then
    echo "Activation de l'environnement virtuel..."
    source venv/bin/activate
fi

# Vérifier si Streamlit est installé
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "Streamlit n'est pas installé. Installation en cours..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERREUR: Échec de l'installation des dépendances"
        exit 1
    fi
fi

# Vérifier si le dossier models existe
if [ ! -d "models" ]; then
    echo "Création du dossier models..."
    mkdir -p models
fi

# Lancer l'application Streamlit
echo ""
echo "Démarrage de l'application Streamlit..."
echo "L'application s'ouvrira dans votre navigateur à http://localhost:8501"
echo ""
streamlit run app/main.py











