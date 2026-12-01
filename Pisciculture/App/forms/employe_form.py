# App/forms/employe_form.py
from django import forms
from ..models.employe import Employe
from ..models.poste import Poste

class EmployeForm(forms.ModelForm):
    class Meta:
        model = Employe
        fields = ['nom', 'date_embauche', 'poste_id', 'code']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'date_embauche': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'poste_id': forms.Select(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'nom': 'Nom de l\'employé',
            'date_embauche': 'Date d\'embauche',
            'poste_id': 'Poste',
            'code': 'Code employé'
        }