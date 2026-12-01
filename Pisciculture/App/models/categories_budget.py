from django.db import models

class CategoriesBudget(models.Model):
    id = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=100)  # Ex: "Aliments", "Matériel", "Salaires", "Vente poissons"
    type = models.CharField(max_length=10, choices=[('gain', 'Gain'), ('depense', 'Dépense')])  # Classification gain/dépense

    class Meta:
        db_table = 'categories_budget'