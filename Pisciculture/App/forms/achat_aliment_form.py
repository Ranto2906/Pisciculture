# App/forms/achat_aliment_form.py
from django import forms
from django.forms import formset_factory
from ..models.aliment import Aliment
from ..models.employe import Employe

class AchatAlimentItemForm(forms.Form):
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
    prix_total = forms.DecimalField(
        label="Prix total",
        max_digits=12,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['aliment'].label_from_instance = lambda obj: f"{obj.libelle} (Seuil: {obj.seuil_kg} kg)"

class AchatAlimentForm(forms.Form):
    code_employe = forms.CharField(
        label="Code Employé",
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    date_achat = forms.DateField(
        label="Date d'achat",
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )

# Créer un formset pour gérer plusieurs aliments
AchatAlimentFormSet = formset_factory(AchatAlimentItemForm, extra=0, min_num=1, validate_min=True)