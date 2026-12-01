from django.db import models
from .lot_poisson import LotPoisson
from .bassin import Bassin

class BassinPoisson(models.Model):
    id = models.AutoField(primary_key=True)
    id_lot_poisson = models.ForeignKey(LotPoisson, on_delete=models.CASCADE, db_column='id_lot_poisson')
    id_bassin = models.ForeignKey(Bassin, on_delete=models.CASCADE, db_column='id_bassin')
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=[
        ('actif', 'Actif'),
        ('stocke', 'Stocké'),
        ('vendu', 'Vendu'),
        ('partiellement_vendu', 'Partiellement Vendu'),
        ('transferer', 'Transféré')
    ])
    
    def __str__(self):
        return f"Bassin {self.id_bassin.id} - {self.id_lot_poisson.quantite_actuelle} - {self.id_lot_poisson.id_poisson.nom_commun} ({self.statut})  "

    def calculer_poids_disponible(self):
        """Calcule le poids disponible pour le stockage"""
        # Poids total du lot
        poids_total_lot = self.id_lot_poisson.quantite_actuelle * self.id_lot_poisson.poids_unitaire_initial / 1000  # Conversion en kg
        
        # Poids déjà stocké
        from .stock_poisson import StockPoisson
        from django.db import models
        poids_stocke = StockPoisson.objects.filter(id_bassin_poisson=self).aggregate(
            total=models.Sum('poids_total')
        )['total'] or 0
        
        # Poids vendu directement (si applicable)
        poids_vendu_direct = 0  # À implémenter si nécessaire
        
        return max(0, poids_total_lot - poids_stocke - poids_vendu_direct)
    
    def mettre_a_jour_statut(self):
        """Met à jour le statut du bassin selon les stocks"""
        poids_disponible = self.calculer_poids_disponible()
        poids_total_lot = self.id_lot_poisson.quantite_actuelle * self.id_lot_poisson.poids_unitaire_initial / 1000
        
        if poids_disponible == 0:
            self.statut = 'stocke'
        elif poids_disponible < poids_total_lot:
            self.statut = 'partiellement_vendu'
        else:
            self.statut = 'actif'
        
        self.save()
    
    def __str__(self):
        return f"Bassin {self.id_bassin.id} - {self.id_lot_poisson.id_poisson.nom_commun}"

    class Meta:
        db_table = 'Bassin_Poisson'