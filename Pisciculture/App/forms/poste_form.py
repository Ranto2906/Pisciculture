# App/forms/poste_form.py
from django import forms
from ..models.poste import Poste

class PosteForm(forms.ModelForm):
    class Meta:
        model = Poste
        fields = ['libelle', 'description', 'Salaire_base']
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'Salaire_base': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
        labels = {
            'libelle': 'Libellé du poste',
            'description': 'Description',
            'Salaire_base': 'Salaire de base'
        }