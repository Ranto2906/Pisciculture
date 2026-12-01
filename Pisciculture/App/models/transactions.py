from django.db import models
from .categories_budget import CategoriesBudget

class Transactions(models.Model):
    id = models.AutoField(primary_key=True)
    categorie_id = models.ForeignKey(CategoriesBudget, on_delete=models.CASCADE, db_column='categorie_id')  # Catégorie de la transaction
    montant = models.DecimalField(max_digits=12, decimal_places=2)  # Montant de la transaction
    date = models.DateField()  # Date de la transaction
    description = models.CharField(max_length=255)  # Description libre

    class Meta:
        db_table = 'Transactions'
        verbose_name = "Transaction"
        verbose_name_plural = "Transactions"
        ordering = ['-date', '-id']
    
    def __str__(self):
        return f"{self.date} - {self.categorie.libelle} - {self.montant}€"
    
    @property
    def is_gain(self):
        return self.categorie.type == 'gain'
    
    @property
    def is_depense(self):
        return self.categorie.type == 'depense'