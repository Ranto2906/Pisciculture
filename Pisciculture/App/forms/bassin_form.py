# App/forms/bassin_form.py
from django import forms

from ..models.type_bassin import TypeBassin
from ..models.bassin import Bassin

class BassinForm(forms.ModelForm):
    class Meta:
        model = Bassin
        fields = ['capacite', 'id_type', 'date_creation']
        widgets = {
            'capacite': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Capacité en m3'}),
            'id_type': forms.Select(attrs={'class': 'form-control'}),
            'date_creation': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
        }
        labels = {
            'id_type': 'Type de Bassin'
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personnaliser le queryset si nécessaire
        self.fields['id_type'].queryset = TypeBassin.objects.all().order_by('libelle')