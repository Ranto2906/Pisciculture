from django.db import models
from .bassin_poisson import BassinPoisson
from .employe import Employe

class SuivieBassin(models.Model):
    id = models.AutoField(primary_key=True)
    id_bassin_poisson = models.ForeignKey(BassinPoisson, on_delete=models.CASCADE, db_column='id_bassin_poisson')
    temp = models.DecimalField(max_digits=5, decimal_places=2)
    ph = models.DecimalField(max_digits=4, decimal_places=2)
    oxygene = models.DecimalField(max_digits=5, decimal_places=2)
    date = models.DateField()
    poids_unitaire_reel = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    poids_unitaire_estime = models.DecimalField(max_digits=10, decimal_places=2)
    nombre_mort = models.DecimalField(max_digits=6, decimal_places=2, default=0, verbose_name="Nombre de poissons morts")
    id_employe = models.ForeignKey(Employe, on_delete=models.CASCADE, null=True, blank=True, db_column='id_employe')

    def calculer_taux_mortalite(self):
        """Calcule le taux de mortalité basé sur la quantité initiale et actuelle"""
        if self.id_bassin_poisson.id_lot_poisson.quantite_initiale > 0:
            return ((self.id_bassin_poisson.id_lot_poisson.quantite_initiale - self.id_bassin_poisson.id_lot_poisson.quantite_actuelle) / self.id_bassin_poisson.id_lot_poisson.quantite_initiale) * 100
        return 0
    
    def __str__(self):
        return f"Suivi Bassin {self.id_bassin_poisson.id_bassin.id} - {self.date}"

    class Meta:
        db_table = 'Suivie_Bassin'
        