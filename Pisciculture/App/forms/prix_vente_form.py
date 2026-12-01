# App/forms/prix_vente_form.py
from django import forms
from ..models.prix_vente import PrixVente

class PrixVenteForm(forms.ModelForm):
    class Meta:
        model = PrixVente
        fields = ['id_poisson', 'prix_kg', 'date_debut', 'date_fin']
        widgets = {
            'id_poisson': forms.Select(attrs={'class': 'form-control'}),
            'prix_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'date_debut': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'id_poisson': 'Poisson',
            'prix_kg': 'Prix par kg',
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin'
        }