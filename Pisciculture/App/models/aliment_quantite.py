from django.db import models
from .suivie_aliment import SuivieAliment
from .aliment import Aliment

class AlimentQuantite(models.Model):
    id = models.AutoField(primary_key=True)
    quantite_aliment = models.DecimalField(max_digits=10, decimal_places=2)
    id_aliment = models.ForeignKey(Aliment, on_delete=models.CASCADE, db_column='id_aliment')
    id_suivie_aliment = models.ForeignKey(SuivieAliment, on_delete=models.CASCADE, db_column='id_suivie_aliment')

    class Meta:
        db_table = 'Aliment_Quantite'