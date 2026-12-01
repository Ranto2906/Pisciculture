from django.db import models
from .poisson import Poisson
from .transactions import Transactions

class LotPoisson(models.Model):
    id = models.AutoField(primary_key=True)
    id_poisson = models.ForeignKey(Poisson, on_delete=models.CASCADE, db_column='id_poisson')
    quantite_initiale = models.IntegerField()
    quantite_vendue_directe = models.IntegerField()
    quantite_actuelle = models.IntegerField()
    poids_unitaire_initial = models.DecimalField(max_digits=10, decimal_places=2)
    poids_unitaire_actuel = models.DecimalField(max_digits=10, decimal_places=2 ,default=0)
    date_creation = models.DateField()
    prix_achat_total = models.DecimalField(max_digits=12, decimal_places=2)
    id_transaction = models.ForeignKey(Transactions, on_delete=models.SET_NULL, null=True, db_column='id_transaction')

    def __str__(self):
        return f"{self.id_poisson.nom_commun} - {self.quantite_actuelle} poissons - {self.date_creation}"

    class Meta:
        db_table = 'Lot_Poisson'
        