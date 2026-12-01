from django.db import models
from .bassin_poisson import BassinPoisson
from .mouvement_stock_aliment import MouvementStockAliment
from .employe import Employe

class SuivieAliment(models.Model):
    id = models.AutoField(primary_key=True)
    id_bassin_poisson = models.ForeignKey(BassinPoisson, on_delete=models.CASCADE, db_column='id_bassin_poisson')
    date = models.DateField()
    id_mouvement_stock_aliment = models.ForeignKey(MouvementStockAliment, on_delete=models.SET_NULL, null=True, db_column='id_mouvement_stock_aliment')
    id_employe = models.ForeignKey(Employe, on_delete=models.CASCADE,null=True, db_column='id_employe')

    class Meta:
        db_table = 'Suivie_Aliment'