from django import forms
from ..models.bassin_poisson import BassinPoisson
from ..models.lot_poisson import LotPoisson
from ..models.bassin import Bassin
from ..models.parametre import Parametre
import logging

logger = logging.getLogger(__name__)

class BassinPoissonForm(forms.ModelForm):
    # Nouveau champ pour le type d'opération
    TYPE_OPERATION_CHOICES = [
        ('assignation', 'Assignation de poissons'),
        ('transfert', 'Transfert de poissons')
    ]
    
    type_operation = forms.ChoiceField(
        choices=TYPE_OPERATION_CHOICES,
        label="Type d'opération",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'onchange': 'updateLotChoices()'
        }),
        initial='assignation'
    )
    
    id_lot_poisson = forms.ModelChoiceField(
        queryset=LotPoisson.objects.filter(
            # Par défaut, on affiche les lots non assignés
            bassinpoisson__isnull=True
        ),
        label="Lot de Poissons",
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Sélectionnez un lot de poissons"
    )
    
    id_bassin = forms.ModelChoiceField(
        queryset=Bassin.objects.none(),  # Sera mis à jour dans __init__
        label="Bassin",
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Sélectionnez un bassin"
    )
    
    date_debut = forms.DateField(
        label="Date de début",
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    date_fin = forms.DateField(
        label="Date de fin",
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    statut = forms.ChoiceField(
        choices=BassinPoisson._meta.get_field('statut').choices,
        label="Statut",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personnalisation des labels
        self.fields['id_lot_poisson'].label_from_instance = lambda obj: f"{obj.id_poisson.nom_commun} - {obj.quantite_initiale} poissons - {obj.date_creation.strftime('%d/%m/%Y')}"
        self.fields['id_bassin'].label_from_instance = lambda obj: f"Bassin {obj.id} - {obj.capacite} m³ ({obj.id_type.libelle})"
        
        # Mise à jour initiale des choix selon le type d'opération
        self.update_lot_choices()
        self.update_bassin_choices()

    def update_lot_choices(self):
        """Met à jour les choix de lots selon le type d'opération"""
        type_operation = self.data.get('type_operation', 'assignation') if self.data else 'assignation'
        
        if type_operation == 'assignation':
            # Pour l'assignation : lots non assignés (pas encore dans un bassin)
            queryset = LotPoisson.objects.filter(
                bassinpoisson__isnull=True
            ).distinct()
        else:
            # Pour le transfert : lots déjà assignés (avec une association active)
            queryset = LotPoisson.objects.filter(
                bassinpoisson__statut='actif',
                bassinpoisson__date_fin__isnull=True
            ).distinct()
        
        self.fields['id_lot_poisson'].queryset = queryset

    def update_bassin_choices(self):
        """Met à jour les choix de bassins selon le type d'opération"""
        type_operation = self.data.get('type_operation', 'assignation') if self.data else 'assignation'
        
        if type_operation == 'assignation':
            # Pour l'assignation : bassins disponibles (non occupés)
            # Récupérer les bassins occupés (avec des poissons actifs)
            bassins_occupes = BassinPoisson.objects.filter(
                statut='actif', 
                date_fin__isnull=True
            ).values_list('id_bassin', flat=True).distinct()
            
            # Bassins disponibles (non occupés)
            queryset = Bassin.objects.exclude(id__in=bassins_occupes)
        else:
            # Pour le transfert : bassins disponibles + le bassin actuel du lot
            lot_id = self.data.get('id_lot_poisson') if self.data else None
            
            if lot_id:
                # Récupérer le bassin actuel du lot
                bassin_actuel = BassinPoisson.objects.filter(
                    id_lot_poisson=lot_id,
                    statut='actif',
                    date_fin__isnull=True
                ).values_list('id_bassin', flat=True).first()
                
                # Pour le transfert, on veut tous les bassins disponibles
                # + le bassin actuel du lot (pour permettre de le garder au même endroit)
                bassins_occupes = BassinPoisson.objects.filter(
                    statut='actif', 
                    date_fin__isnull=True
                ).values_list('id_bassin', flat=True).distinct()
                
                # Créer la liste des bassins disponibles
                bassins_disponibles = []
                
                # Ajouter tous les bassins non occupés
                for bassin in Bassin.objects.all():
                    if bassin.id not in bassins_occupes:
                        bassins_disponibles.append(bassin.id)
                
                # Ajouter le bassin actuel du lot (s'il existe)
                if bassin_actuel:
                    bassins_disponibles.append(bassin_actuel)
                
                queryset = Bassin.objects.filter(id__in=bassins_disponibles)
            else:
                # Si aucun lot sélectionné, afficher tous les bassins
                queryset = Bassin.objects.all()
        
        self.fields['id_bassin'].queryset = queryset

    def clean(self):
        cleaned_data = super().clean()
        type_operation = cleaned_data.get('type_operation')
        id_lot_poisson = cleaned_data.get('id_lot_poisson')
        id_bassin = cleaned_data.get('id_bassin')
        
        # Mettre à jour les choix avant la validation
        if self.data:
            self.update_lot_choices()
            self.update_bassin_choices()
        
        # Validation spécifique selon le type d'opération
        if type_operation == 'assignation':
            # Pour l'assignation : vérifier que le lot n'est pas déjà assigné
            if id_lot_poisson and BassinPoisson.objects.filter(id_lot_poisson=id_lot_poisson, date_fin__isnull=True).exists():
                self.add_error('id_lot_poisson', "Ce lot est déjà assigné à un bassin.")
            
            # Vérifier que le bassin est disponible
            if id_bassin and BassinPoisson.objects.filter(id_bassin=id_bassin, statut='actif', date_fin__isnull=True).exists():
                self.add_error('id_bassin', "Ce bassin est déjà occupé par un autre lot.")
        
        elif type_operation == 'transfert':
            # Pour le transfert : vérifier que le lot est bien assigné
            if id_lot_poisson and not BassinPoisson.objects.filter(id_lot_poisson=id_lot_poisson, date_fin__isnull=True).exists():
                self.add_error('id_lot_poisson', "Ce lot n'est pas actuellement assigné à un bassin.")
            
            # Vérifier que le bassin de destination est disponible (sauf si c'est le même bassin)
            if id_lot_poisson and id_bassin:
                bassin_actuel = BassinPoisson.objects.filter(id_lot_poisson=id_lot_poisson, date_fin__isnull=True).first()
                if bassin_actuel and bassin_actuel.id_bassin != id_bassin:
                    # Vérifier que le nouveau bassin est disponible
                    if BassinPoisson.objects.filter(id_bassin=id_bassin, statut='actif', date_fin__isnull=True).exists():
                        self.add_error('id_bassin', "Ce bassin est déjà occupé par un autre lot.")
        
        # Validation de l'espace (pour les deux types)
        if id_lot_poisson and id_bassin:
            # Utiliser la même méthode que le service de suggestion
            try:
                fish_density_param = Parametre.objects.get(cle='fish_density')
                fish_density = float(fish_density_param.valeur)
            except Parametre.DoesNotExist:
                # Valeur par défaut si le paramètre n'existe pas
                fish_density = 120.0  # 120 poissons par m³ par défaut
            
            # Calculer l'espace requis basé sur la densité de poissons
            espace_requis = float(id_lot_poisson.quantite_initiale) / fish_density
            if espace_requis > float(id_bassin.capacite):
                self.add_error('id_bassin', f"La capacité du bassin ({id_bassin.capacite} m³) est insuffisante pour ce lot. Espace requis: {espace_requis:.2f} m³ (densité: {fish_density} poissons/m³)")
        
        return cleaned_data

    class Meta:
        model = BassinPoisson
        fields = ['type_operation', 'id_lot_poisson', 'id_bassin', 'date_debut', 'date_fin', 'statut']