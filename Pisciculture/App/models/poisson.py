from django.db import models

class Poisson(models.Model):
    id = models.AutoField(primary_key=True)
    nom_scientifique = models.CharField(max_length=100)  # Ex: "Oreochromis niloticus"
    nom_commun = models.CharField(max_length=100)  # Ex: "Tilapia du Nil"
    temp_min = models.DecimalField(max_digits=5, decimal_places=2)  # Température minimale (°C)
    temp_max = models.DecimalField(max_digits=5, decimal_places=2)  # Température maximale (°C)
    ph_min = models.DecimalField(max_digits=4, decimal_places=2)  # pH minimal
    ph_max = models.DecimalField(max_digits=4, decimal_places=2)  # pH maximal
    oxy_min = models.DecimalField(max_digits=5, decimal_places=2)  # Oxygène minimal (mg/L)
    oxy_max = models.DecimalField(max_digits=5, decimal_places=2)  # Oxygène maximal (mg/L)
    croissance_moyenne_journaliere = models.DecimalField(max_digits=6, decimal_places=2)  # Taux de croissance moyen
    croissance_max = models.DecimalField(max_digits=6, decimal_places=2)  # Croissance maximale (finale)
    quantite_aliment = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Pourcentage du poids corporel requis en nourriture par jour (ex. : 3.00 pour 3 %)"
    )
    taux_mortalite_base = models.DecimalField(max_digits=5, decimal_places=2)  # Taux de mortalité de base (%)
    
    def __str__(self):
        return f"{self.nom_commun} ({self.nom_scientifique})"

    class Meta:
        db_table = 'Poisson'