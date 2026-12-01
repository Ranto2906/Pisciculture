# App/forms/type_bassin_form.py
from django import forms
from ..models.type_bassin import TypeBassin

class TypeBassinForm(forms.ModelForm):
    class Meta:
        model = TypeBassin
        fields = ['libelle', 'description']  # Correct fields, excluding 'nom'