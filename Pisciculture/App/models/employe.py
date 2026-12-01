from django.db import models
from .poste import Poste

class Employe(models.Model):
    id = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    date_embauche = models.DateField()
    poste_id = models.ForeignKey(Poste, on_delete=models.CASCADE, db_column='poste_id')
    actif = models.BooleanField(default=True)
    code= models.CharField(max_length=20, unique=True, null=True, blank=True)
    
    def __str__(self):
        return f"{self.nom} - {self.poste_id.libelle} ({'Actif' if self.actif else 'Inactif'})"

    def get_full_info(self):
        return f"Employe: {self.nom}, Poste: {self.poste_id.libelle}, Actif: {'Yes' if self.actif else 'No'}, Code: {self.code}"

    class Meta:
        db_table = 'Employe'