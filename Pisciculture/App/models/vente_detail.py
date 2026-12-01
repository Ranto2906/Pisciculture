from django.db import models
from .vente import Vente
from .stock_poisson import StockPoisson

class VenteDetail(models.Model):
    id = models.AutoField(primary_key=True)
    id_vente = models.ForeignKey(Vente, on_delete=models.CASCADE, db_column='id_vente')
    id_stock_poisson = models.ForeignKey(StockPoisson, on_delete=models.SET_NULL, null=True, db_column='id_stock_poisson')
    poids_utilise = models.DecimalField(max_digits=10, decimal_places=2)
    prix_kg = models.DecimalField(max_digits=12, decimal_places=2)
    prix_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'Vente_Detail'