from django.db import models

class Parametre(models.Model):
    cle = models.CharField(max_length=100, unique=True)  # e.g., "fish_density"
    valeur = models.DecimalField(max_digits=10, decimal_places=2)  # e.g., 120.00 fish/m³
    description = models.CharField(max_length=255)

    class Meta:
        db_table = 'Parametre'

    def __str__(self):
        return f"{self.cle}: {self.valeur}" 