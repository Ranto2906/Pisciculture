from django.db import models

class Poste(models.Model):
    id = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=100)  # Ex: "Technicien aquacole", "Responsable production"
    description = models.CharField(max_length=100)
    Salaire_base = models.DecimalField(max_digits=12, decimal_places=2)
    
    def __str__(self):
        return self.libelle

    class Meta:
        db_table = 'Poste'