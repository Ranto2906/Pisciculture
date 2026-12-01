from django.db import models

class TypeBassin(models.Model):
    id = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=100)  # Ex: "Bassin d'alevinage", "Bassin de grossissement"
    description = models.CharField(max_length=100)  # Description détaillée du type
    
    def __str__(self):
        return self.libelle

    class Meta:
        db_table = 'Type_Bassin'