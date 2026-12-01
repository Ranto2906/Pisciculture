from django.db import models
from .vente import Vente
from .bassin_poisson import BassinPoisson

class VenteBassin(models.Model):
    id = models.AutoField(primary_key=True)
    id_vente = models.ForeignKey(Vente, on_delete=models.CASCADE, db_column='id_vente')
    id_bassin_poisson = models.ForeignKey(BassinPoisson, on_delete=models.CASCADE, db_column='id_bassin_poisson')
    quantite_vendue = models.IntegerField()
    poids_unitaire_vente = models.DecimalField(max_digits=10, decimal_places=2)
    poids_total_vendu = models.DecimalField(max_digits=10, decimal_places=2)
    prix_kg = models.DecimalField(max_digits=12, decimal_places=2)
    prix_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'Vente_Bassin'