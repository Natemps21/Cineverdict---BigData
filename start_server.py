#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de démarrage du serveur Flask pour la démo
"""

import os
import sys

# Ajouter le dossier Application au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'Application'))

# Changer vers le dossier Application pour les templates
os.chdir(os.path.join(os.path.dirname(__file__), 'Application'))

# Importer et lancer l'application
from main import app

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 DÉMARRAGE DU SERVEUR FLASK")
    print("="*60)
    print("\n🌐 L'application sera accessible sur: http://127.0.0.1:5000")
    print("📋 Pages disponibles:")
    print("   - Accueil:        http://127.0.0.1:5000/")
    print("   - Films:          http://127.0.0.1:5000/films")
    print("   - Recherche:      http://127.0.0.1:5000/recherche")
    print("   - Statistiques:   http://127.0.0.1:5000/statistiques")
    print("\n" + "="*60)
    print("🎥 Serveur prêt pour votre démo !")
    print("="*60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)


