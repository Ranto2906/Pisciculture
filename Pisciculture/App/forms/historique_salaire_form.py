# App/forms/historique_salaire_form.py
from django import forms
from ..models.historiques_salaire import HistoriquesSalaire
from ..models.employe import Employe

class HistoriqueSalaireForm(forms.ModelForm):
    class Meta:
        model = HistoriquesSalaire
        fields = ['employe_id', 'date', 'salaire']
        widgets = {
            'employe_id': forms.Select(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'salaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
        labels = {
            'employe_id': 'Employé',
            'date': 'Date',
            'salaire': 'Salaire'
        }