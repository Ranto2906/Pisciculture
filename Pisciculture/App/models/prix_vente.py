from django.db import models
from .poisson import Poisson

class PrixVente(models.Model):
    id = models.AutoField(primary_key=True)
    id_poisson = models.ForeignKey(Poisson, on_delete=models.CASCADE, db_column='id_poisson')
    prix_kg = models.DecimalField(max_digits=12, decimal_places=2)
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'Prix_Vente'