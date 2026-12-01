# App/forms/poisson_aliment_form.py
from django import forms
from ..models.poisson_aliment import PoissonAliment

class PoissonAlimentForm(forms.ModelForm):
    class Meta:
        model = PoissonAliment
        fields = ['id_poisson', 'id_aliment', 'id_type']
        widgets = {
            'id_poisson': forms.Select(attrs={'class': 'form-control'}),
            'id_aliment': forms.Select(attrs={'class': 'form-control'}),
            'id_type': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'id_poisson': 'Poisson',
            'id_aliment': 'Aliment',
            'id_type': 'Type d\'Aliment'
        }