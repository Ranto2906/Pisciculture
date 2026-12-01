from django.db import models
from .type_bassin import TypeBassin

class Bassin(models.Model):
    id = models.AutoField(primary_key=True)
    capacite = models.DecimalField(max_digits=10, decimal_places=2)  # Capacité en litres ou m³
    id_type = models.ForeignKey(TypeBassin, on_delete=models.CASCADE, db_column='id_type')
    date_creation = models.DateField()
    
    def __str__(self):
        return f"Bassin {self.id} - {self.capacite} m³ ({self.id_type.libelle})"

    class Meta:
        db_table = 'Bassin'