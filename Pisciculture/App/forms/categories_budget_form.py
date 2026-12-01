# App/forms/categories_budget_form.py
from django import forms
from ..models.categories_budget import CategoriesBudget

class CategoriesBudgetForm(forms.ModelForm):
    class Meta:
        model = CategoriesBudget
        fields = ['libelle', 'type']
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Aliments, Matériel...'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'libelle': 'Libellé',
            'type': 'Type'
        }
        
        