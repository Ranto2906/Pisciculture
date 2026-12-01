# App/services/sortie_aliment_service.py
import logging
from django.db import transaction
from django.utils import timezone
from ..models.mouvement_stock_aliment import MouvementStockAliment
from ..models.aliment import Aliment
from ..models.employe import Employe
from ..models.bassin_poisson import BassinPoisson
from ..models.transactions import Transactions
from ..models.categories_budget import CategoriesBudget
from ..models.suivie_aliment import SuivieAliment
from ..models.aliment_quantite import AlimentQuantite

logger = logging.getLogger(__name__)

class SortieAlimentService:
    @staticmethod
    def get_stock_aliment(aliment_id):
        """
        Récupère le stock total et l'état du seuil pour un aliment donné.
        """
        try:
            aliment = Aliment.objects.get(id=aliment_id)
            mouvements = MouvementStockAliment.objects.filter(
                aliment_id=aliment_id,
                statut='valide'
            )
            stock_total = sum(
                m.quantite_aliment if m.type_mouvement == 'entree' else -m.quantite_aliment
                for m in mouvements
            )
            stock_total = max(stock_total, 0)
            return {
                'aliment': aliment.libelle,
                'stock_total': stock_total,
                'seuil_kg': aliment.seuil_kg,
                'alerte_seuil': stock_total < aliment.seuil_kg
            }
        except Aliment.DoesNotExist:
            raise ValueError("Aliment non trouvé")

    @staticmethod
    @transaction.atomic
    def demander_sortie_aliment(aliment_id, quantite_aliment, code_employe, bassin_poisson_id, date_sortie=None, description="Sortie pour nourrissage"):
        """
        Crée une demande de sortie d'aliment en attente de validation.
        Stocke l'ID du bassin dans les métadonnées de la transaction.
        """
        if date_sortie is None:
            date_sortie = timezone.now().date()

        try:
            aliment = Aliment.objects.get(id=aliment_id)
            employe = Employe.objects.get(code=code_employe)
            bassin_poisson = BassinPoisson.objects.get(id=bassin_poisson_id)
        except Aliment.DoesNotExist:
            raise ValueError("Aliment non trouvé")
        except Employe.DoesNotExist:
            raise ValueError("Code employé invalide")
        except BassinPoisson.DoesNotExist:
            raise ValueError("Bassin non trouvé")

        if quantite_aliment <= 0:
            raise ValueError("La quantité doit être positive")

        stock_info = SortieAlimentService.get_stock_aliment(aliment_id)
        if stock_info['stock_total'] < quantite_aliment:
            raise ValueError(f"Stock insuffisant pour {aliment.libelle} (disponible: {stock_info['stock_total']} kg)")

        categorie_depense, created = CategoriesBudget.objects.get_or_create(
            libelle="Aliments",
            defaults={'type': 'depense'}
        )
        transaction_obj = Transactions.objects.create(
            categorie_id=categorie_depense,
            montant=0,
            date=date_sortie,
            description=f"{description} - Bassin ID: {bassin_poisson_id}"
        )

        mouvement = MouvementStockAliment.objects.create(
            aliment_id=aliment_id,
            quantite_aliment=quantite_aliment,
            date=date_sortie,
            type_mouvement='sortie',
            prix_total=0,
            transaction=transaction_obj,
            statut='en_attente',
            employe_demandeur=employe,
            date_demande=timezone.now()
        )

        logger.info(f"Demande de sortie enregistrée pour {quantite_aliment} kg de {aliment.libelle} pour le bassin {bassin_poisson.id}")
        return mouvement

    @staticmethod
    @transaction.atomic
    def valider_sortie_aliment(mouvement_id):
        """
        Valide une sortie d'aliment et crée un enregistrement Suivie_Aliment et Aliment_Quantite.
        """
        try:
            mouvement = MouvementStockAliment.objects.get(id=mouvement_id, statut='en_attente')
        except MouvementStockAliment.DoesNotExist:
            raise ValueError("Mouvement non trouvé ou déjà traité")

        # Extraire l'ID du bassin depuis la description de la transaction
        bassin_id = None
        if mouvement.transaction and mouvement.transaction.description:
            import re
            match = re.search(r'Bassin ID: (\d+)', mouvement.transaction.description)
            if match:
                bassin_id = int(match.group(1))
        
        if not bassin_id:
            raise ValueError("Bassin non trouvé dans la demande")

        try:
            bassin_poisson = BassinPoisson.objects.get(id=bassin_id)
        except BassinPoisson.DoesNotExist:
            raise ValueError("Bassin non trouvé")

        stock_info = SortieAlimentService.get_stock_aliment(mouvement.aliment_id)
        if stock_info['stock_total'] < mouvement.quantite_aliment:
            raise ValueError(f"Stock insuffisant pour {mouvement.aliment.libelle} (disponible: {stock_info['stock_total']} kg)")

        mouvement.statut = 'valide'
        mouvement.date_validation = timezone.now()
        mouvement.save()

        # Créer un enregistrement Suivie_Aliment (sans validateur spécifique)
        suivie_aliment = SuivieAliment.objects.create(
            id_bassin_poisson=bassin_poisson,
            date=mouvement.date,
            id_mouvement_stock_aliment=mouvement,
            id_employe=None
        )

        # Créer un enregistrement Aliment_Quantite
        AlimentQuantite.objects.create(
            quantite_aliment=mouvement.quantite_aliment,
            id_aliment=mouvement.aliment,
            id_suivie_aliment=suivie_aliment
        )

        logger.info(f"Sortie de {mouvement.quantite_aliment} kg de {mouvement.aliment.libelle} validée pour le bassin {bassin_poisson.id}")
        return {
            'mouvement': mouvement,
            'stock_total': stock_info['stock_total'] - mouvement.quantite_aliment,
            'seuil_kg': stock_info['seuil_kg'],
            'alerte_seuil': (stock_info['stock_total'] - mouvement.quantite_aliment) < stock_info['seuil_kg']
        }

    @staticmethod
    @transaction.atomic
    def rejeter_sortie_aliment(mouvement_id):
        """
        Rejette une sortie d'aliment par un admin.
        """
        try:
            mouvement = MouvementStockAliment.objects.get(id=mouvement_id, statut='en_attente')
        except MouvementStockAliment.DoesNotExist:
            raise ValueError("Mouvement non trouvé ou déjà traité")

        mouvement.statut = 'rejete'
        mouvement.date_validation = timezone.now()
        mouvement.save()

        logger.info(f"Sortie de {mouvement.quantite_aliment} kg de {mouvement.aliment.libelle} rejetée")
        return mouvement