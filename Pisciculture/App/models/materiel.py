from django.db import models

class Materiel(models.Model):
    id = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=100)  # Ex: "Pompe à air 50L/min", "Filtre UV 36W"
    description = models.CharField(max_length=255)
    unite = models.CharField(max_length=20)  # Unité de mesure: "pièce", "mètre", "kg"
    stock_min = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'Materiel'