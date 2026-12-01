from django.db import models
from .poisson import Poisson
from .aliment import Aliment
from .type_aliment import TypeAliment

class PoissonAliment(models.Model):
    id = models.AutoField(primary_key=True)
    id_poisson = models.ForeignKey(Poisson, on_delete=models.CASCADE, db_column='id_poisson')
    id_aliment = models.ForeignKey(Aliment, on_delete=models.CASCADE, db_column='id_aliment')
    id_type = models.ForeignKey(TypeAliment, on_delete=models.CASCADE, db_column='id_type')

    class Meta:
        db_table = 'Poisson_Aliment'