from django.db import models
from .materiel import Materiel
from .transactions import Transactions

class MouvementStockMateriel(models.Model):
    id = models.AutoField(primary_key=True)
    id_materiel = models.ForeignKey(Materiel, on_delete=models.CASCADE, db_column='id_materiel')
    quantite = models.DecimalField(max_digits=10, decimal_places=2)
    prix_total = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    type_mouvement = models.CharField(max_length=10, choices=[('entree', 'Entrée'), ('sortie', 'Sortie')])
    id_transaction = models.ForeignKey(Transactions, on_delete=models.SET_NULL, null=True, db_column='id_transaction')

    class Meta:
        db_table = 'Mouvement_Stock_Materiel'