from django import forms
from ..models.poisson import Poisson
from ..models.lot_poisson import LotPoisson

class AchatPoissonForm(forms.ModelForm):
    poisson_id = forms.ModelChoiceField(
        queryset=Poisson.objects.all(),
        label="Type de poisson",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    quantite_initiale = forms.IntegerField(
        label="Quantité initiale",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 100'})
    )
    poids_unitaire_initial = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Poids unitaire initial (g)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 20'})
    )
    prix_achat_total = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        label="Prix d'achat total",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 5000.00'})
    )
    date_achat = forms.DateField(
        label="Date d'achat",
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    description = forms.CharField(
        label="Description",
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Achat de tilapias pour bassin principal'})
    )

    class Meta:
        model = LotPoisson
        fields = ['poisson_id', 'quantite_initiale', 'poids_unitaire_initial', 'prix_achat_total', 'date_achat', 'description']
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # Mapper poisson_id vers id_poisson
        instance.id_poisson = self.cleaned_data['poisson_id']
        
        # Initialiser les champs manquants
        instance.quantite_vendue_directe = 0  # Aucune vente directe au moment de l'achat
        instance.quantite_actuelle = self.cleaned_data['quantite_initiale']  # Même que la quantité initiale
        instance.poids_unitaire_actuel = self.cleaned_data['poids_unitaire_initial']  # Même que la quantité initiale
        instance.date_creation = self.cleaned_data['date_achat']
        
        if commit:
            instance.save()
        return instance