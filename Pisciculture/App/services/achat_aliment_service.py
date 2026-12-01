# App/services/achat_aliment_service.py
import logging
from django.db import transaction
from django.utils import timezone
from django.db.models import Sum, Q
from ..models.aliment import Aliment
from ..models.mouvement_stock_aliment import MouvementStockAliment
from ..models.transactions import Transactions
from ..models.categories_budget import CategoriesBudget
from ..models.employe import Employe
from ..models.utilisateur import Utilisateur

logger = logging.getLogger(__name__)

class AchatAlimentService:
    @staticmethod
    @transaction.atomic
    def acheter_aliment(
        aliment_id,
        quantite_aliment,
        prix_total,
        code_employe,
        date_achat=None,
        description="Achat d'aliments"
    ):
    
        if date_achat is None:
            date_achat = timezone.now().date()

        # Vérifications
        if quantite_aliment <= 0:
            raise ValueError("La quantité doit être positive")
        if prix_total < 0:
            raise ValueError("Le prix total ne peut pas être négatif")

        try:
            aliment = Aliment.objects.get(id=aliment_id)
            employe_demandeur = Employe.objects.get(code=code_employe)
        except Aliment.DoesNotExist:
            raise ValueError("L'aliment spécifié n'existe pas")
        except Employe.DoesNotExist:
            raise ValueError("Code employé invalide")

        # Récupérer la catégorie de budget pour l'achat d'aliments
        categorie_achat, created = CategoriesBudget.objects.get_or_create(
            libelle="Aliments",
            defaults={'type': 'depense'}
        )

        # Créer la transaction financière
        transaction = Transactions.objects.create(
            categorie_id=categorie_achat,
            montant=prix_total,
            date=date_achat,
            description=description
        )

        # Créer le mouvement de stock
        mouvement = MouvementStockAliment.objects.create(
            aliment=aliment,
            quantite_aliment=quantite_aliment,
            date=date_achat,
            type_mouvement='entree',
            prix_total=prix_total,
            transaction=transaction,
            statut='en_attente',
            employe_demandeur=employe_demandeur,
            date_demande=timezone.now()
        )

        logger.info(f"Achat d'aliment créé : {quantite_aliment} kg de {aliment.libelle} (ID: {mouvement.id})")
        return mouvement

    @staticmethod
    @transaction.atomic
    def valider_achat_aliment(mouvement_id, validateur_username):
        
        try:
            mouvement = MouvementStockAliment.objects.get(id=mouvement_id)
            validateur = Utilisateur.objects.get(username=validateur_username, role='admin')
        except MouvementStockAliment.DoesNotExist:
            raise ValueError("Le mouvement de stock n'existe pas")
        except Utilisateur.DoesNotExist:
            raise ValueError("Seul un admin peut valider l'achat")

        if mouvement.statut != 'en_attente':
            raise ValueError("Ce mouvement a déjà été validé ou rejeté")

        mouvement.statut = 'valide'
        mouvement.date_validation = timezone.now()
        mouvement.id_utilisateur_validateur = validateur
        mouvement.save()

        # Vérifier le stock total après validation
        stock_info = AchatAlimentService.get_stock_aliment(mouvement.aliment.id)
        alerte_seuil = stock_info['stock_total'] < mouvement.aliment.seuil_kg

        logger.info(f"Achat d'aliment validé : ID {mouvement_id} par admin {validateur.username}")
        return {
            'mouvement': mouvement,
            'stock_total': stock_info['stock_total'],
            'seuil_kg': mouvement.aliment.seuil_kg,
            'alerte_seuil': alerte_seuil
        }

    @staticmethod
    @transaction.atomic
    def rejeter_achat_aliment(mouvement_id, validateur_username, raison_rejet=""):

        try:
            mouvement = MouvementStockAliment.objects.get(id=mouvement_id)
            validateur = Utilisateur.objects.get(username=validateur_username, role='admin')
        except MouvementStockAliment.DoesNotExist:
            raise ValueError("Le mouvement de stock n'existe pas")
        except Utilisateur.DoesNotExist:
            raise ValueError("Seul un admin peut valider ou rejeter l'achat")

        if mouvement.statut != 'en_attente':
            raise ValueError("Ce mouvement a déjà été validé ou rejeté")

        mouvement.statut = 'rejete'
        mouvement.date_validation = timezone.now()
        mouvement.id_utilisateur_validateur = validateur
        mouvement.description = f"Rejeté : {raison_rejet}" if raison_rejet else "Rejeté"
        mouvement.save()

        logger.info(f"Achat d'aliment rejeté : ID {mouvement_id} par admin {validateur.username}")
        return mouvement

    @staticmethod
    def get_stock_aliment(aliment_id):

        try:
            aliment = Aliment.objects.get(id=aliment_id)
        except Aliment.DoesNotExist:
            raise ValueError("L'aliment spécifié n'existe pas")

        # Calculer le stock : somme des entrées validées - somme des sorties
        entrees = MouvementStockAliment.objects.filter(
            aliment_id=aliment_id,
            type_mouvement='entree',
            statut='valide'
        ).aggregate(total_entrees=Sum('quantite_aliment'))['total_entrees'] or 0

        sorties = MouvementStockAliment.objects.filter(
            aliment_id=aliment_id,
            type_mouvement='sortie'
        ).aggregate(total_sorties=Sum('quantite_aliment'))['total_sorties'] or 0

        stock_total = entrees - sorties

        return {
            'aliment': aliment.libelle,
            'stock_total': stock_total,
            'seuil_kg': aliment.seuil_kg,
            'alerte_seuil': stock_total < aliment.seuil_kg
        }