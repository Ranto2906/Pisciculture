from django.db import models

class TypeAliment(models.Model):
    id = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=100)  # Ex: "Granulés", "Aliment vivant", "Complément"
    
    def __str__(self):
        return self.libelle

    class Meta:
        db_table = 'Type_Aliment'