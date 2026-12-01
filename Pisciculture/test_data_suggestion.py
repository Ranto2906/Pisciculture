#!/usr/bin/env python
"""
Script pour générer des données de test pour le système de suggestion de nourriture amélioré
"""

import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal

# Configuration Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Pisciculture.settings')
django.setup()

from App.models import *
from django.utils import timezone
from django.contrib.auth.hashers import make_password

def creer_donnees_test():
    """Créer toutes les données de test nécessaires"""
    print("Création des données de test pour le système de suggestion de nourriture...")
    
    # 1. Créer les types d'aliments
    print("1. Création des types d'aliments...")
    type_granules = TypeAliment.objects.create(libelle="Granulés")
    type_paillettes = TypeAliment.objects.create(libelle="Paillettes")
    type_naturel = TypeAliment.objects.create(libelle="Nourriture naturelle")
    
    # 2. Créer les aliments avec informations nutritionnelles
    print("2. Création des aliments...")
    aliments = [
        {
            'libelle': 'Granulés croissance 2mm',
            'seuil_kg': 50.0,
            'proteine_pct': 35.0,
            'lipide_pct': 8.0,
            'energie_kj': 12500.0,
            'type': type_granules
        },
        {
            'libelle': 'Granulés croissance 3mm',
            'seuil_kg': 40.0,
            'proteine_pct': 32.0,
            'lipide_pct': 6.0,
            'energie_kj': 11800.0,
            'type': type_granules
        },
        {
            'libelle': 'Paillettes premium',
            'seuil_kg': 30.0,
            'proteine_pct': 40.0,
            'lipide_pct': 12.0,
            'energie_kj': 14200.0,
            'type': type_paillettes
        },
        {
            'libelle': 'Artémias séchées',
            'seuil_kg': 20.0,
            'proteine_pct': 45.0,
            'lipide_pct': 15.0,
            'energie_kj': 15800.0,
            'type': type_naturel
        },
        {
            'libelle': 'Vers de vase',
            'seuil_kg': 15.0,
            'proteine_pct': 50.0,
            'lipide_pct': 18.0,
            'energie_kj': 16500.0,
            'type': type_naturel
        }
    ]
    
    for data in aliments:
        Aliment.objects.create(**data)
    
    # 3. Créer les poissons avec paramètres de croissance
    print("3. Création des poissons...")
    poissons = [
        {
            'nom_scientifique': 'Oreochromis niloticus',
            'nom_commun': 'Tilapia du Nil',
            'temp_min': 22.0,
            'temp_max': 30.0,
            'ph_min': 6.5,
            'ph_max': 8.5,
            'oxy_min': 4.0,
            'oxy_max': 8.0,
            'croissance_moyenne_journaliere': 0.05,
            'croissance_max': 2.5,
            'quantite_aliment': 0.03,
            'taux_mortalite_base': 2.0,
            'taux_croissance_jour': 0.08,
            'pct_poids_corps_max': 3.5
        },
        {
            'nom_scientifique': 'Cyprinus carpio',
            'nom_commun': 'Carpe commune',
            'temp_min': 18.0,
            'temp_max': 28.0,
            'ph_min': 6.0,
            'ph_max': 9.0,
            'oxy_min': 3.0,
            'oxy_max': 7.0,
            'croissance_moyenne_journaliere': 0.03,
            'croissance_max': 3.0,
            'quantite_aliment': 0.025,
            'taux_mortalite_base': 1.5,
            'taux_croissance_jour': 0.05,
            'pct_poids_corps_max': 2.8
        },
        {
            'nom_scientifique': 'Clarias gariepinus',
            'nom_commun': 'Poisson-chat africain',
            'temp_min': 20.0,
            'temp_max': 32.0,
            'ph_min': 6.5,
            'ph_max': 8.0,
            'oxy_min': 2.0,
            'oxy_max': 6.0,
            'croissance_moyenne_journaliere': 0.07,
            'croissance_max': 2.0,
            'quantite_aliment': 0.035,
            'taux_mortalite_base': 3.0,
            'taux_croissance_jour': 0.10,
            'pct_poids_corps_max': 4.0
        }
    ]
    
    for data in poissons:
        Poisson.objects.create(**data)
    
    # 4. Créer les associations poisson-aliment
    print("4. Création des associations poisson-aliment...")
    tilapia = Poisson.objects.get(nom_commun='Tilapia du Nil')
    carpe = Poisson.objects.get(nom_commun='Carpe commune')
    poisson_chat = Poisson.objects.get(nom_commun='Poisson-chat africain')
    
    granules_2mm = Aliment.objects.get(libelle='Granulés croissance 2mm')
    granules_3mm = Aliment.objects.get(libelle='Granulés croissance 3mm')
    paillettes = Aliment.objects.get(libelle='Paillettes premium')
    artemias = Aliment.objects.get(libelle='Artémias séchées')
    vers_vase = Aliment.objects.get(libelle='Vers de vase')
    
    associations = [
        # Tilapia
        {'id_poisson': tilapia, 'id_aliment': granules_2mm, 'id_type': type_granules, 'pourcentage': 60, 'frequence': 2},
        {'id_poisson': tilapia, 'id_aliment': granules_3mm, 'id_type': type_granules, 'pourcentage': 30, 'frequence': 2},
        {'id_poisson': tilapia, 'id_aliment': artemias, 'id_type': type_naturel, 'pourcentage': 10, 'frequence': 1},
        
        # Carpe
        {'id_poisson': carpe, 'id_aliment': granules_3mm, 'id_type': type_granules, 'pourcentage': 70, 'frequence': 2},
        {'id_poisson': carpe, 'id_aliment': paillettes, 'id_type': type_paillettes, 'pourcentage': 20, 'frequence': 2},
        {'id_poisson': carpe, 'id_aliment': vers_vase, 'id_type': type_naturel, 'pourcentage': 10, 'frequence': 1},
        
        # Poisson-chat
        {'id_poisson': poisson_chat, 'id_aliment': granules_3mm, 'id_type': type_granules, 'pourcentage': 50, 'frequence': 3},
        {'id_poisson': poisson_chat, 'id_aliment': artemias, 'id_type': type_naturel, 'pourcentage': 30, 'frequence': 2},
        {'id_poisson': poisson_chat, 'id_aliment': vers_vase, 'id_type': type_naturel, 'pourcentage': 20, 'frequence': 1}
    ]
    
    for data in associations:
        PoissonAliment.objects.create(**data)
    
    # 5. Créer les bassins
    print("5. Création des bassins...")
    bassins = [
        {'nom': 'Bassin A1', 'capacite': 1000.0, 'profondeur': 1.5, 'type': 'Béton'},
        {'nom': 'Bassin A2', 'capacite': 1200.0, 'profondeur': 1.8, 'type': 'Béton'},
        {'nom': 'Bassin B1', 'capacite': 800.0, 'profondeur': 1.2, 'type': 'Terre'},
        {'nom': 'Bassin B2', 'capacite': 900.0, 'profondeur': 1.4, 'type': 'Terre'}
    ]
    
    for data in bassins:
        Bassin.objects.create(**data)
    
    # 6. Créer les lots de poissons
    print("6. Création des lots de poissons...")
    lots = [
        {
            'id_poisson': tilapia,
            'quantite_actuelle': 500,
            'poids_unitaire_initial': 0.05,
            'date_introduction': timezone.now().date() - timedelta(days=30)
        },
        {
            'id_poisson': carpe,
            'quantite_actuelle': 300,
            'poids_unitaire_initial': 0.08,
            'date_introduction': timezone.now().date() - timedelta(days=45)
        },
        {
            'id_poisson': poisson_chat,
            'quantite_actuelle': 200,
            'poids_unitaire_initial': 0.03,
            'date_introduction': timezone.now().date() - timedelta(days=20)
        }
    ]
    
    for data in lots:
        LotPoisson.objects.create(**data)
    
    # 7. Créer les associations bassin-poisson
    print("7. Création des associations bassin-poisson...")
    bassin_a1 = Bassin.objects.get(nom='Bassin A1')
    bassin_a2 = Bassin.objects.get(nom='Bassin A2')
    bassin_b1 = Bassin.objects.get(nom='Bassin B1')
    
    lot_tilapia = LotPoisson.objects.get(id_poisson=tilapia)
    lot_carpe = LotPoisson.objects.get(id_poisson=carpe)
    lot_poisson_chat = LotPoisson.objects.get(id_poisson=poisson_chat)
    
    associations_bp = [
        {
            'id_bassin': bassin_a1,
            'id_lot_poisson': lot_tilapia,
            'date_debut': timezone.now().date() - timedelta(days=30),
            'statut': 'actif'
        },
        {
            'id_bassin': bassin_a2,
            'id_lot_poisson': lot_carpe,
            'date_debut': timezone.now().date() - timedelta(days=45),
            'statut': 'actif'
        },
        {
            'id_bassin': bassin_b1,
            'id_lot_poisson': lot_poisson_chat,
            'date_debut': timezone.now().date() - timedelta(days=20),
            'statut': 'actif'
        }
    ]
    
    for data in associations_bp:
        BassinPoisson.objects.create(**data)
    
    # 8. Créer des données de suivi de bassin
    print("8. Création des données de suivi...")
    bassin_poissons = BassinPoisson.objects.all()
    
    for bp in bassin_poissons:
        # Créer plusieurs mesures de suivi
        for i in range(5):
            date_mesure = timezone.now().date() - timedelta(days=i)
            SuivieBassin.objects.create(
                id_bassin_poisson=bp,
                date=date_mesure,
                heure=timezone.now().time(),
                temperature=25.0 + (i * 0.5),  # Température variable
                ph=7.2 + (i * 0.1),  # pH variable
                oxygene=6.0 + (i * 0.2),  # Oxygène variable
                poids_unitaire_estime=0.05 + (i * 0.01),  # Croissance
                nombre_mort=i,  # Quelques morts
                observations=f"Mesure de routine #{i+1}"
            )
    
    # 9. Créer des mouvements de stock d'aliments
    print("9. Création des mouvements de stock...")
    aliments = Aliment.objects.all()
    
    for aliment in aliments:
        # Entrées de stock
        AlimentQuantite.objects.create(
            aliment_id=aliment,
            quantite=100.0,  # 100kg d'entrée
            date=timezone.now().date() - timedelta(days=10),
            type='entree',
            description='Stock initial'
        )
        
        # Quelques sorties
        AlimentQuantite.objects.create(
            aliment_id=aliment,
            quantite=20.0,  # 20kg de sortie
            date=timezone.now().date() - timedelta(days=5),
            type='sortie',
            description='Distribution test'
        )
    
    # 10. Créer quelques distributions d'aliments
    print("10. Création des distributions d'aliments...")
    for bp in bassin_poissons:
        for i in range(3):
            date_distribution = timezone.now().date() - timedelta(days=i)
            aliment = aliments[i % len(aliments)]
            
            SuivieAliment.objects.create(
                id_bassin_poisson=bp,
                id_aliment=aliment,
                quantite_utilisee=2.5,  # 2.5kg
                date=date_distribution,
                heure=timezone.now().time(),
                observations=f'Distribution automatique #{i+1}'
            )
    
    print("✅ Données de test créées avec succès!")
    print("\n📊 Résumé des données créées:")
    print(f"- {TypeAliment.objects.count()} types d'aliments")
    print(f"- {Aliment.objects.count()} aliments")
    print(f"- {Poisson.objects.count()} espèces de poissons")
    print(f"- {PoissonAliment.objects.count()} associations poisson-aliment")
    print(f"- {Bassin.objects.count()} bassins")
    print(f"- {LotPoisson.objects.count()} lots de poissons")
    print(f"- {BassinPoisson.objects.count()} associations bassin-poisson")
    print(f"- {SuivieBassin.objects.count()} mesures de suivi")
    print(f"- {AlimentQuantite.objects.count()} mouvements de stock")
    print(f"- {SuivieAliment.objects.count()} distributions d'aliments")

if __name__ == '__main__':
    try:
        creer_donnees_test()
    except Exception as e:
        print(f"❌ Erreur lors de la création des données de test: {str(e)}")
        import traceback
        traceback.print_exc()