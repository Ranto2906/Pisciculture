#!/usr/bin/env python3
"""
Script pour mettre à jour automatiquement tous les templates de formulaire avec la sidebar moderne
"""

import os
import re
from pathlib import Path

def update_form_templates():
    """Met à jour tous les templates de formulaire pour utiliser form_modern.html"""
    
    # Fichiers à mettre à jour
    files_to_update = [
        'Pisciculture/App/views/CRUD_Base.py',
        'Pisciculture/App/views/RH_views.py',
    ]
    
    for file_path in files_to_update:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remplacer 'form.html' par 'form_modern.html'
            new_content = content.replace("'form.html'", "'form_modern.html'")
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"✅ {file_path} - Mis à jour")
        else:
            print(f"❌ {file_path} - Fichier non trouvé")

def main():
    """Fonction principale"""
    print("🔄 Mise à jour des templates de formulaire...")
    print("=" * 50)
    
    update_form_templates()
    
    print("=" * 50)
    print("✅ Mise à jour terminée!")
    print("\n📋 Templates mis à jour:")
    print("- form.html → form_modern.html")
    print("- Toutes les vues de formulaire utilisent maintenant la sidebar")

if __name__ == "__main__":
    main() 