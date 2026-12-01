from django.db import models
from .transactions import Transactions
from .employe import Employe

class Vente(models.Model):
    id = models.AutoField(primary_key=True)
    client_nom = models.CharField(max_length=100)  # Nom du client
    client_telephone = models.CharField(max_length=20)  # Téléphone du client
    client_adresse = models.CharField(max_length=255)  # Adresse du client
    date_vente = models.DateField()  # Date de la vente
    poids_total_vendu = models.DecimalField(max_digits=10, decimal_places=2)  # Poids total vendu (en g)
    prix_total = models.DecimalField(max_digits=12, decimal_places=2)  # Prix total de la vente
    type_vente = models.CharField(max_length=10, choices=[('stock', 'Stock'), ('bassin', 'Bassin')])  # Type de vente
    id_transaction = models.ForeignKey(Transactions, on_delete=models.SET_NULL, null=True, db_column='id_transaction')  # Lien vers transaction financière

    class Meta:
        db_table = 'Vente'