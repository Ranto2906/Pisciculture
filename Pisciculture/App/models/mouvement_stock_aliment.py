from django.db import models
from .aliment import Aliment
from .transactions import Transactions
from .employe import Employe

class MouvementStockAliment(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('valide', 'Validé'),
        ('rejete', 'Rejeté')
    ]
    TYPE_MOUVEMENT_CHOICES = [
        ('entree', 'Entrée'),
        ('sortie', 'Sortie')
    ]

    id = models.AutoField(primary_key=True)  # Inutile, Django crée automatiquement un ID
    aliment = models.ForeignKey(
        Aliment,
        on_delete=models.CASCADE,
        related_name='mouvements_stock',
        help_text="Aliment concerné par le mouvement"
    )
    quantite_aliment = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Quantité d'aliment en mouvement (en kg)"
    )
    date = models.DateField(
        help_text="Date du mouvement de stock"
    )
    type_mouvement = models.CharField(  # Renommé pour respecter PEP 8
        max_length=10,
        choices=TYPE_MOUVEMENT_CHOICES,
        help_text="Type de mouvement : entrée (achat) ou sortie (consommation)"
    )
    prix_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Prix total du mouvement"
    )
    transaction = models.ForeignKey(
        Transactions,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mouvements_stock',
        help_text="Transaction financière associée (optionnelle)"
    )
    statut = models.CharField(
        max_length=10,
        choices=STATUT_CHOICES,
        default='en_attente',
        help_text="Statut de validation du mouvement"
    )
    employe_demandeur = models.ForeignKey(
        Employe,
        on_delete=models.PROTECT,
        related_name='mouvements_demandes',
        help_text="Employé ayant initié la demande"
    )
    date_demande = models.DateTimeField(
        auto_now_add=True,
        help_text="Date et heure de la demande"
    )
    date_validation = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date et heure de validation (optionnelle)"
    )

    class Meta:
        db_table = 'mouvement_stock_aliment'  # Table en minuscules pour convention
        verbose_name = "Mouvement de stock d'aliment"
        verbose_name_plural = "Mouvements de stock d'aliments"

    def __str__(self):
        return f"{self.type_mouvement} - {self.aliment.libelle} - {self.quantite_aliment} kg - {self.date}"
