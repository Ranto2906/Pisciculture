from django import forms
from ..models.parametre import Parametre

class ParametreForm(forms.ModelForm):
    class Meta:
        model = Parametre
        fields = ['cle', 'valeur', 'description']
        widgets = {
            'cle': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: fish_density'
            }),
            'valeur': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Ex: 120.00'
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Nombre de poissons par m³'
            })
        }
        labels = {
            'cle': 'Clé du paramètre',
            'valeur': 'Valeur',
            'description': 'Description'
        } 