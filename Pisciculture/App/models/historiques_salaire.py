from django.db import models
from .employe import Employe

class HistoriquesSalaire(models.Model):
    id = models.AutoField(primary_key=True)
    employe_id = models.ForeignKey(Employe, on_delete=models.CASCADE, db_column='employe_id')
    date = models.DateField()
    salaire = models.DecimalField(max_digits=12, decimal_places=2)  # Corrected from Decimal_places to decimal_places

    class Meta:
        db_table = 'historiques_salaire'