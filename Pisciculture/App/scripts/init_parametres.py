#!/usr/bin/env python
"""
Script pour initialiser les paramètres par défaut du système de pisciculture
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Pisciculture.settings')
django.setup()

from App.models.parametre import Parametre

def init_parametres():
    """Initialise les paramètres par défaut du système"""
    
    parametres_defaut = [
        {
            'cle': 'fish_density',
            'valeur': 120.00,
            'description': 'Nombre de poissons par m³ (densité d\'élevage)'
        },
        {
            'cle': 'temp_opt_min',
            'valeur': 25.00,
            'description': 'Température optimale minimale en °C'
        },
        {
            'cle': 'temp_opt_max',
            'valeur': 30.00,
            'description': 'Température optimale maximale en °C'
        },
        {
            'cle': 'ph_min',
            'valeur': 6.50,
            'description': 'pH minimum acceptable'
        },
        {
            'cle': 'ph_max',
            'valeur': 8.50,
            'description': 'pH maximum acceptable'
        },
        {
            'cle': 'oxy_min',
            'valeur': 5.00,
            'description': 'Oxygène minimum en mg/L'
        },
        {
            'cle': 'alimentation_freq',
            'valeur': 2.00,
            'description': 'Fréquence d\'alimentation par jour'
        },
        {
            'cle': 'croissance_jour',
            'valeur': 0.05,
            'description': 'Croissance moyenne par jour en grammes'
        }
    ]
    
    for param in parametres_defaut:
        parametre, created = Parametre.objects.get_or_create(
            cle=param['cle'],
            defaults={
                'valeur': param['valeur'],
                'description': param['description']
            }
        )
        
        if created:
            print(f"✅ Paramètre créé: {param['cle']} = {param['valeur']}")
        else:
            print(f"ℹ️  Paramètre existant: {param['cle']} = {parametre.valeur}")
    
    print("\n🎯 Initialisation des paramètres terminée !")
    print("Vous pouvez maintenant configurer ces paramètres selon vos besoins d'élevage.")

if __name__ == '__main__':
    init_parametres() 