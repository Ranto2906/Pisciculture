import logging
from django.db import transaction
from django.utils import timezone
from ..models.lot_poisson import LotPoisson
from ..models.transactions import Transactions
from ..models.categories_budget import CategoriesBudget
from ..models.poisson import Poisson
from ..models.bassin import Bassin
from ..models.bassin_poisson import BassinPoisson
from ..models.parametre import Parametre

logger = logging.getLogger(__name__)

class AchatPoissonService:
    @staticmethod
    @transaction.atomic
    def acheter_poisson(
        poisson_id,
        quantite_initiale,
        poids_unitaire_initial,
        prix_achat_total,
        date_achat=None,
        description="Achat de poissons"
    ):
        if date_achat is None:
            date_achat = timezone.now().date()

        # Récupérer ou créer la catégorie de budget pour l'achat de poissons
        categorie_achat, created = CategoriesBudget.objects.get_or_create(
            libelle="Achat poissons",
            defaults={'type': 'depense'}
        )

        # Créer la transaction
        transaction = Transactions.objects.create(
            categorie_id=categorie_achat,
            montant=prix_achat_total,
            date=date_achat,
            description=description
        )

        # Récupérer l'objet Poisson
        poisson = Poisson.objects.get(id=poisson_id)

        # Créer le lot de poissons
        lot_poisson = LotPoisson.objects.create(
            id_poisson=poisson,
            quantite_initiale=quantite_initiale,
            quantite_vendue_directe=0,
            quantite_actuelle=quantite_initiale,
            poids_unitaire_initial=poids_unitaire_initial,
            poids_unitaire_actuel=poids_unitaire_initial,
            date_creation=date_achat,
            prix_achat_total=prix_achat_total,
            id_transaction=transaction
        )

        return lot_poisson

    @staticmethod
    def get_categorie_achat_poissons():
        categorie, created = CategoriesBudget.objects.get_or_create(
            libelle="Achat poissons",
            defaults={'type': 'depense'}
        )
        return categorie
    
    @staticmethod
    def suggest_bassins(lot_id, mode='single'):
        
        try:
            # Retrieve the lot
            lot = LotPoisson.objects.get(id=lot_id)
            
            # Get fish density parameter (poissons par m³)
            try:
                fish_density_param = Parametre.objects.get(cle='fish_density')
                fish_density = float(fish_density_param.valeur)
            except Parametre.DoesNotExist:
                # Valeur par défaut si le paramètre n'existe pas
                fish_density = 120.0  # 120 poissons par m³ par défaut
                logger.warning("Paramètre 'fish_density' non trouvé, utilisation de la valeur par défaut: 120 poissons/m³")
            
            # Calculate required space based on fish density
            espace_requis = float(lot.quantite_initiale) / fish_density
            logger.info(f"Espace requis: {espace_requis} m³ (quantite_initiale={lot.quantite_initiale}, fish_density={fish_density} poissons/m³)")
            
            # Find occupied bassins
            occupied_bassins = BassinPoisson.objects.filter(statut='actif', date_fin__isnull=True).values_list('id_bassin', flat=True)
            
            # Get available bassins
            available_bassins = Bassin.objects.exclude(id__in=occupied_bassins)
            
            # Evaluate bassins
            suggestions = []
            for bassin in available_bassins:
                # Convertir les Decimal en float pour éviter les conflits de types
                capacite_bassin = float(bassin.capacite)
                espace_restant = capacite_bassin - espace_requis
                is_sufficient = espace_restant >= 0
                
                # Calculer le score d'optimisation (plus le score est bas, mieux c'est)
                if is_sufficient:
                    # Pour les bassins suffisants, prioriser ceux avec le moins d'espace perdu
                    score = espace_restant
                    # Bonus pour les bassins avec une capacité proche de l'espace requis
                    if espace_restant <= capacite_bassin * 0.1:  # Moins de 10% d'espace perdu
                        score *= 0.5
                else:
                    # Pour les bassins insuffisants, pénaliser fortement
                    score = 999999.0  # Utiliser une grande valeur au lieu de infinity
                
                suggestions.append({
                    'id': bassin.id,
                    'name': f"Bassin {bassin.id} - {bassin.capacite} m³ ({bassin.id_type.libelle})",
                    'capacite': capacite_bassin,
                    'espace_requis': espace_requis,
                    'espace_restant': espace_restant if is_sufficient else None,
                    'is_sufficient': is_sufficient,
                    'fish_density_used': fish_density,
                    'score': score,
                    'type_bassin': bassin.id_type.libelle,
                    'pourcentage_utilisation': (espace_requis / capacite_bassin) * 100 if is_sufficient else None
                })
            
            # Trier par score (ascending) pour optimiser l'utilisation
            # Grouper d'abord par suffisance, puis par score
            suggestions = sorted(suggestions, key=lambda x: (not x['is_sufficient'], x['score']))
            
            # Marquer le bassin optimal
            if suggestions and suggestions[0]['is_sufficient']:
                suggestions[0]['is_optimal'] = True
            
            # Return based on mode
            if mode == 'list':
                # Retourner les 5 meilleurs bassins
                return suggestions[:5]
            else:
                # Retourner seulement le bassin optimal
                return suggestions[:1] if suggestions and suggestions[0]['is_sufficient'] else []

        except LotPoisson.DoesNotExist:
            raise
        except Exception as e:
            raise