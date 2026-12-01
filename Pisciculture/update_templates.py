#!/usr/bin/env python3
"""
Script pour mettre à jour automatiquement tous les templates avec la sidebar moderne
"""

import os
import re
from pathlib import Path

def update_template_file(file_path):
    """Met à jour un template pour utiliser base_modern.html"""
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Vérifier si le template utilise déjà base_modern.html
    if 'base_modern.html' in content:
        print(f"✓ {file_path} - Déjà moderne")
        return False
    
    # Vérifier si c'est un template complet (avec <!DOCTYPE html>)
    if '<!DOCTYPE html>' in content:
        print(f"⚠ {file_path} - Template complet, conversion manuelle nécessaire")
        return False
    
    # Remplacer base.html par base_modern.html
    if 'base.html' in content:
        new_content = content.replace('base.html', 'base_modern.html')
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"✓ {file_path} - Mis à jour")
        return True
    
    print(f"⚠ {file_path} - Pas de base.html trouvé")
    return False

def find_template_files():
    """Trouve tous les fichiers de template"""
    templates_dir = Path('templates')
    template_files = []
    
    for file_path in templates_dir.rglob('*.html'):
        if file_path.name not in ['base.html', 'base_modern.html', 'home.html', 'home_modern.html']:
            template_files.append(file_path)
    
    return template_files

def main():
    """Fonction principale"""
    print("🔄 Mise à jour des templates avec la sidebar moderne...")
    print("=" * 60)
    
    template_files = find_template_files()
    updated_count = 0
    
    for file_path in template_files:
        try:
            if update_template_file(file_path):
                updated_count += 1
        except Exception as e:
            print(f"❌ Erreur avec {file_path}: {e}")
    
    print("=" * 60)
    print(f"✅ Mise à jour terminée: {updated_count} fichiers mis à jour")
    print("\n📋 Templates qui nécessitent une attention manuelle:")
    print("- Templates avec <!DOCTYPE html> (templates complets)")
    print("- Templates sans {% extends 'base.html' %}")
    print("- Templates spéciaux (login, inscription, etc.)")

if __name__ == "__main__":
    main() 