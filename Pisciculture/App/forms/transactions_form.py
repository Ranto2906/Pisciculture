from django import forms
from ..models.transactions import Transactions

class TransactionsForm(forms.ModelForm):
    class Meta:
        model = Transactions
        fields = ['categorie_id', 'montant', 'date', 'description']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'montant': forms.NumberInput(attrs={'step': '0.01'}),
            'description': forms.TextInput(attrs={'placeholder': 'Description...'}),
        }
        labels = {
            'categorie_id': 'Catégorie',
            'montant': 'Montant',
            'date': 'Date',
            'description': 'Description',
        }
