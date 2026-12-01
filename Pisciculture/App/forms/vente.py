from django import forms
from ..models.vente import Vente
from ..models.bassin_poisson import BassinPoisson
from ..models.lot_poisson import LotPoisson
from ..models.poisson import Poisson

class VenteForm(forms.ModelForm):
    bassin_poisson = forms.ChoiceField(
        choices=[],
        required=False,
        label="Bassin - Poisson (le plus ancien)"
    )

    poids_utilise = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        label="Poids vendu (en kg)"
    )
    quantite_vendue = forms.IntegerField(
        required=False,
        min_value=1,
        label="Quantité vendue"
    )

    

    class Meta:
        model = Vente
        fields = [
            'client_nom',
            'client_telephone',
            'client_adresse',
            'date_vente',
            'poids_total_vendu',
            'prix_total',
            'type_vente',
        ]
        widgets = {
            'date_vente': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super(VenteForm, self).__init__(*args, **kwargs)

        choix = []

        from collections import defaultdict
        bassin_lots = defaultdict(list)

        bp_qs = BassinPoisson.objects.select_related(
            'id_lot_poisson__id_poisson',
            'id_bassin'
        ).all()

        for bp in bp_qs:
            bassin_id = bp.id_bassin_id
            bassin_lots[bassin_id].append(bp)

        for bassin_id, liste_bp in bassin_lots.items():
            # Trier les bp par date_debut pour prendre le plus ancien
            plus_ancien_bp = sorted(
                liste_bp,
                key=lambda x: x.date_debut if x.date_debut else x.id
            )[0]

            poisson = plus_ancien_bp.id_lot_poisson.id_poisson
            nom_poisson = poisson.nom_commun if poisson else "Inconnu"
            nom_affiche = f"Bassin {bassin_id} - {nom_poisson}"

            # Ajouter à la liste des choix (valeur = id du BassinPoisson)
            choix.append((plus_ancien_bp.id, nom_affiche))

        self.fields['bassin_poisson'].choices = choix
