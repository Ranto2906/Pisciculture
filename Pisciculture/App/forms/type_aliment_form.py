# App/forms/type_aliment_form.py
from django import forms
from ..models.type_aliment import TypeAliment

class TypeAlimentForm(forms.ModelForm):
    class Meta:
        model = TypeAliment
        fields = ['libelle']
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Granulés, Aliment vivant'})
        }