from django.db import models
from .transactions import Transactions
from .employe import Employe

class TransactionSalaire(models.Model):
    id = models.AutoField(primary_key=True)
    id_transaction = models.ForeignKey(Transactions, on_delete=models.CASCADE, db_column='id_transaction')  # Référence vers transaction globale
    id_employe = models.ForeignKey(Employe, on_delete=models.CASCADE, db_column='id_employe')  # Employé payé
    salaire_verse = models.DecimalField(max_digits=12, decimal_places=2)  # Montant versé à cet employé
    date = models.DateField()  # Début de période de paie

    class Meta:
        db_table = 'Transaction_Salaire'