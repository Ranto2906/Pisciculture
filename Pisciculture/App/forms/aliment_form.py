# App/forms/aliment_form.py
from django import forms
from ..models.aliment import Aliment

class AlimentForm(forms.ModelForm):
    class Meta:
        model = Aliment
        fields = ['libelle']
        fields = ['libelle', 'seuil_kg']
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Granulés croissance 3mm'}),
            'seuil_kg': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Seuil en kg'})
        }