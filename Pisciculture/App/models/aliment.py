from django.db import models

class Aliment(models.Model):
    id = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=100)  # Ex: "Granulés croissance 3mm", "Artémias séchées"
    seuil_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Seuil minimum de stock en kg pour alerte"
    )
    def __str__(self):
        return self.libelle

    class Meta:
        db_table = 'Aliment'