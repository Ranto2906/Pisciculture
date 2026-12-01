from django import forms
from ..models import Employe, CategoriesBudget
from django.utils import timezone

class PayerSalaireForm(forms.Form):
    employe = forms.ModelChoiceField(queryset=Employe.objects.filter(actif=True), label="Employé")
    montant_verse = forms.DecimalField(max_digits=12, decimal_places=2, label="Montant versé")
    date_paie = forms.DateField(label="Date de paie", initial=timezone.now().date(), widget=forms.DateInput(attrs={'type': 'date'}))
    description = forms.CharField(required=False, label="Description", widget=forms.TextInput(attrs={'placeholder': 'Ex: Paie juin'}))
    
