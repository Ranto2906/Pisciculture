# App/forms/sortie_aliment_form.py
from django import forms
from django.forms import formset_factory
from ..models.aliment import Aliment
from ..models.employe import Employe
from ..models.bassin_poisson import BassinPoisson
from ..services.sortie_aliment_service import SortieAlimentService

class SortieAlimentItemForm(forms.Form):
    aliment = forms.ModelChoiceField(
        queryset=Aliment.objects.all(),
        label="Aliment",
        widget=forms.Select(attrs={'class': 'form-control'}),
        to_field_name='id'
    )
    quantite_aliment = forms.DecimalField(
        label="Quantité (kg)",
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['aliment'].label_from_instance = lambda obj: f"{obj.libelle} (Stock: {SortieAlimentService.get_stock_aliment(obj.id)['stock_total']} kg)"

class SortieAlimentForm(forms.Form):
    code_employe = forms.CharField(
        label="Code Employé",
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    date_sortie = forms.DateField(
        label="Date de sortie",
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    bassin_poisson = forms.ModelChoiceField(
        queryset=BassinPoisson.objects.filter(statut='actif'),
        label="Bassin - Poisson",
        widget=forms.Select(attrs={'class': 'form-control'}),
        to_field_name='id'
    )

SortieAlimentFormSet = formset_factory(SortieAlimentItemForm, extra=0, min_num=1, validate_min=True)