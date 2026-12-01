from django.db import models
from django.core.exceptions import ValidationError
from .bassin_poisson import BassinPoisson

class StockPoisson(models.Model):
    id = models.AutoField(primary_key=True)
    id_bassin_poisson = models.ForeignKey(BassinPoisson, on_delete=models.CASCADE, db_column='id_bassin_poisson')
    poids_total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Poids total (kg)")
    date_stockage = models.DateField(verbose_name="Date de stockage")
    taux_mortalite_final = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Taux de mortalité final (%)")
    
    def __str__(self):
        return f"Stock {self.id} - {self.id_bassin_poisson.id_lot_poisson.id_poisson.nom_commun} - {self.poids_total}kg"
    
    def calculer_poids_restant(self):
        """Calcule le poids restant après les ventes"""
        from .vente_detail import VenteDetail
        from django.db import models
        poids_vendu = VenteDetail.objects.filter(id_stock_poisson=self).aggregate(
            total=models.Sum('poids_utilise')
        )['total'] or 0
        return max(0, self.poids_total - poids_vendu)
    
    def calculer_statut(self):
        """Détermine le statut du stock"""
        poids_restant = self.calculer_poids_restant()
        if poids_restant == 0:
            return 'epuise'
        elif poids_restant < self.poids_total:
            return 'partiellement_vendu'
        else:
            return 'disponible'
    
    def calculer_anciennete(self):
        """Calcule l'ancienneté du stock en jours"""
        from django.utils import timezone
        return (timezone.now().date() - self.date_stockage).days
    
    def clean(self):
        """Validation personnalisée"""
        if self.poids_total <= 0:
            raise ValidationError("Le poids total doit être supérieur à 0")
        
        # Vérifier que le bassin a des poissons disponibles
        bassin_poisson = self.id_bassin_poisson
        poids_disponible = bassin_poisson.calculer_poids_disponible()
        
        if self.poids_total > poids_disponible:
            raise ValidationError(f"Poids demandé ({self.poids_total}kg) supérieur au disponible ({poids_disponible}kg)")
    
    class Meta:
        db_table = 'Stock_Poisson'
        ordering = ['date_stockage']  # FIFO par défaut