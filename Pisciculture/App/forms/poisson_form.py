# App/forms/poisson_form.py
from django import forms
from ..models.poisson import Poisson

class PoissonForm(forms.ModelForm):
    class Meta:
        model = Poisson
        fields = [
            'nom_scientifique', 'nom_commun', 'temp_min', 'temp_max',
            'ph_min', 'ph_max', 'oxy_min', 'oxy_max',
            'croissance_moyenne_journaliere', 'croissance_max',
            'quantite_aliment', 'taux_mortalite_base'
        ]
        widgets = {
            'nom_scientifique': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Oreochromis niloticus'}),
            'nom_commun': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Tilapia du Nil'}),
            'temp_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '°C'}),
            'temp_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '°C'}),
            'ph_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'pH minimal'}),
            'ph_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'pH maximal'}),
            'oxy_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'mg/L'}),
            'oxy_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'mg/L'}),
            'croissance_moyenne_journaliere': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'placeholder': 'g/jour'}),
            'croissance_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01','placeholder': 'g'}),
            'quantite_aliment': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'placeholder': '% par rapport poids'}),
            'taux_mortalite_base': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '%'})
        }