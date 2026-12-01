# App/services/hr_service.py
from django.db import transaction
from django.utils import timezone
from ..models.employe import Employe
from ..models.historiques_salaire import HistoriquesSalaire
from ..models.poste import Poste
from ..models.transactions import Transactions
from ..models.transaction_salaire import TransactionSalaire
from ..models.categories_budget import CategoriesBudget

class RHService:
    
    @staticmethod
    @transaction.atomic
    def embaucher_employe(nom, date_embauche, poste_id, code=None):
        """Embauche un employé et crée automatiquement son historique de salaire initial"""
        
        # 1. Récupérer le poste pour obtenir le salaire de base
        poste = Poste.objects.get(id=poste_id)
        
        # 2. Créer l'employé
        employe = Employe.objects.create(
            nom=nom,
            date_embauche=date_embauche,
            poste_id=poste,
            code=code,
            actif=True
        )
        
        # 3. Créer automatiquement l'historique de salaire initial
        HistoriquesSalaire.objects.create(
            employe_id=employe,
            date=date_embauche,
            salaire=poste.Salaire_base
        )
        
        return employe
    
    @staticmethod
    @transaction.atomic
    def modifier_salaire(employe_id, nouveau_salaire, date_modification=None):
        """Modifie le salaire d'un employé en créant un nouvel historique"""
        
        if date_modification is None:
            date_modification = timezone.now().date()
        
        employe = Employe.objects.get(id=employe_id)
        
        # Créer le nouvel historique de salaire
        HistoriquesSalaire.objects.create(
            employe_id=employe,
            date=date_modification,
            salaire=nouveau_salaire
        )
        
        return employe
    
    @staticmethod
    def get_salaire_actuel(employe_id):
        """Récupère le salaire actuel d'un employé"""
        return HistoriquesSalaire.objects.filter(
            employe_id=employe_id
        ).order_by('-date').first()
    
    @staticmethod
    def desactiver_employe(employe_id):
        """Désactive un employé"""
        employe = Employe.objects.get(id=employe_id)
        employe.actif = False
        employe.save()
        return employe
    
    @staticmethod
    @transaction.atomic
    def payer_salaire(employe_id, montant_verse, date_paie=None, description=None, categorie_salaire_id=None):
        """
        Effectue le paiement d'un salaire à un employé
        
        Args:
            employe_id: ID de l'employé
            montant_verse: Montant versé à l'employé
            date_paie: Date de la paie (défaut: aujourd'hui)
            description: Description de la transaction (optionnel)
            categorie_salaire_id: ID de la catégorie budget pour salaires (optionnel)
        
        Returns:
            dict: Contient la transaction et le détail de salaire créés
        """
        
        if date_paie is None:
            date_paie = timezone.now().date()
        
        # Vérifier que l'employé existe et est actif
        employe = Employe.objects.get(id=employe_id, actif=True)
        
        # Récupérer ou créer la catégorie budget pour salaires
        if categorie_salaire_id:
            categorie = CategoriesBudget.objects.get(id=categorie_salaire_id)
        else:
            # Essayer de trouver une catégorie "Salaires" existante
            categorie, created = CategoriesBudget.objects.get_or_create(
                libelle='Salaires',
                defaults={'type': 'depense'}
            )
        
        # Générer une description par défaut si non fournie
        if description is None:
            description = f"Paiement salaire - {employe.nom} - {date_paie.strftime('%B %Y')}"
        
        # 1. Créer la transaction principale
        transaction_principale = Transactions.objects.create(
            categorie_id=categorie,
            montant=montant_verse,
            date=date_paie,
            description=description
        )
        
        # 2. Créer le détail de salaire
        detail_salaire = TransactionSalaire.objects.create(
            id_transaction=transaction_principale,
            id_employe=employe,
            salaire_verse=montant_verse,
            date=date_paie
        )
        
        return {
            'transaction': transaction_principale,
            'detail_salaire': detail_salaire,
            'employe': employe
        }
    
    @staticmethod
    @transaction.atomic
    def payer_salaires_multiples(paiements_data, date_paie=None, description=None, categorie_salaire_id=None):
        """
        Effectue le paiement de salaires à plusieurs employés en une seule transaction
        
        Args:
            paiements_data: Liste de dictionnaires [{'employe_id': 1, 'montant': 1000}, ...]
            date_paie: Date de la paie (défaut: aujourd'hui)
            description: Description de la transaction (optionnel)
            categorie_salaire_id: ID de la catégorie budget pour salaires (optionnel)
        
        Returns:
            dict: Contient la transaction et la liste des détails de salaire créés
        """
        
        if date_paie is None:
            date_paie = timezone.now().date()
        
        # Calculer le montant total
        montant_total = sum(item['montant'] for item in paiements_data)
        
        # Récupérer ou créer la catégorie budget pour salaires
        if categorie_salaire_id:
            categorie = CategoriesBudget.objects.get(id=categorie_salaire_id)
        else:
            categorie, created = CategoriesBudget.objects.get_or_create(
                libelle='Salaires',
                defaults={'type': 'depense'}
            )
        
        # Générer une description par défaut si non fournie
        if description is None:
            description = f"Paiement salaires - {len(paiements_data)} employés - {date_paie.strftime('%B %Y')}"
        
        # 1. Créer la transaction principale
        transaction_principale = Transactions.objects.create(
            categorie_id=categorie,
            montant=montant_total,
            date=date_paie,
            description=description
        )
        
        # 2. Créer les détails de salaire pour chaque employé
        details_salaires = []
        for paiement in paiements_data:
            employe = Employe.objects.get(id=paiement['employe_id'], actif=True)
            
            detail_salaire = TransactionSalaire.objects.create(
                id_transaction=transaction_principale,
                id_employe=employe,
                salaire_verse=paiement['montant'],
                date=date_paie
            )
            details_salaires.append(detail_salaire)
        
        return {
            'transaction': transaction_principale,
            'details_salaires': details_salaires,
            'montant_total': montant_total,
            'nombre_employes': len(paiements_data)
        }
        
    @staticmethod
    @transaction.atomic
    def modifier_transaction_salaire(id, employe_id, montant_verse, date_paie, description=None, categorie_salaire_id=None):
        """
        Met à jour une transaction de salaire et sa transaction globale liée
        """
        transaction_salaire = TransactionSalaire.objects.get(id=id)
        
        # Mise à jour de la transaction principale
        transaction = transaction_salaire.id_transaction
        transaction.montant = montant_verse
        transaction.date = date_paie
        transaction.description = description or transaction.description
        
        if categorie_salaire_id:
            transaction.categorie_id = CategoriesBudget.objects.get(id=categorie_salaire_id)
        
        transaction.save()

        # Mise à jour du détail de salaire
        transaction_salaire.id_employe_id = employe_id
        transaction_salaire.salaire_verse = montant_verse
        transaction_salaire.date = date_paie
        transaction_salaire.save()

        return transaction_salaire
    
    @staticmethod
    @transaction.atomic
    def supprimer_transaction_salaire(id):
        """
        Supprime une transaction de salaire et sa transaction globale liée.
        """
        transaction_salaire = TransactionSalaire.objects.get(id=id)
        transaction = transaction_salaire.id_transaction

        # Supprimer d'abord le détail, puis la transaction liée
        transaction_salaire.delete()
        transaction.delete()
