# App/views.py
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.utils import timezone

from ..models.parametre import Parametre

from ..models.lot_poisson import LotPoisson
from ..models.transactions import Transactions
from ..services import AchatPoissonService
from ..forms import TypeBassinForm, BassinForm, PoissonForm, AlimentForm, TypeAlimentForm, AchatPoissonForm,BassinPoissonForm,PoissonAlimentForm, CategoriesBudgetForm, ParametreForm
from ..models.aliment import Aliment
from ..models.type_bassin import TypeBassin
from ..models.bassin import Bassin
from ..models.poisson import Poisson
from ..models.type_aliment import TypeAliment
from ..models.poisson_aliment import PoissonAliment
from ..models.categories_budget import CategoriesBudget
from ..models.bassin_poisson import BassinPoisson
from ..models.parametre import Parametre
from ..decorators import admin_required

def suggest_bassins_for_lot(lot):
    """Suggère des bassins appropriés pour un lot de poissons"""
    from ..models.bassin import Bassin
    from ..models.bassin_poisson import BassinPoisson
    
    # Récupérer les bassins disponibles (non occupés)
    bassins_occupes = BassinPoisson.objects.filter(
        date_fin__isnull=True
    ).values_list('id_bassin', flat=True)
    
    bassins_disponibles = Bassin.objects.exclude(id__in=bassins_occupes)
    
    suggestions = []
    for bassin in bassins_disponibles:
        # Calculer la compatibilité basée sur la capacité
        capacite_utilisee = 0
        if bassin.capacite > 0:
            capacite_utilisee = (lot.quantite_actuelle / bassin.capacite) * 100
        
        suggestions.append({
            'id': bassin.id,
            'nom': bassin.nom,
            'capacite': bassin.capacite,
            'capacite_utilisee': round(capacite_utilisee, 2),
            'type': bassin.id_type.libelle if bassin.id_type else 'Non défini'
        })
    
    # Trier par capacité d'utilisation (du plus approprié au moins)
    suggestions.sort(key=lambda x: x['capacite_utilisee'])
    
    return suggestions

def home(request):
    return render(request, 'home_modern.html')

# TypeBassin Views
@admin_required
def type_bassin_create(request):
    if request.method == 'POST':
        form = TypeBassinForm(request.POST)
        if form.is_valid():
            form.save()
            form = TypeBassinForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'typebassin',
                'message': "Type Bassin créé avec succès!"
            })
    else:
        form = TypeBassinForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'typebassin'})

@admin_required
def type_bassin_update(request, id):
    instance = get_object_or_404(TypeBassin, id=id)
    if request.method == 'POST':
        form = TypeBassinForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'typebassin',
                'message': "Type Bassin mis à jour avec succès!"
            })
    else:
        form = TypeBassinForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'typebassin'})

# Bassin Views
@admin_required
def bassin_create(request):
    if request.method == 'POST':
        form = BassinForm(request.POST)
        if form.is_valid():
            form.save()
            form = BassinForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'bassin',
                'message': "Bassin créé avec succès!"
            })
    else:
        form = BassinForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'bassin'})

@admin_required
def bassin_update(request, id):
    instance = get_object_or_404(Bassin, id=id)
    if request.method == 'POST':
        form = BassinForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'bassin',
                'message': "Bassin mis à jour avec succès!"
            })
    else:
        form = BassinForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'bassin'})

# Poisson Views
@admin_required
def poisson_create(request):
    if request.method == 'POST':
        form = PoissonForm(request.POST)
        if form.is_valid():
            form.save()
            form = PoissonForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'poisson',
                'message': "Poisson créé avec succès!"
            })
    else:
        form = PoissonForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'poisson'})

@admin_required
def poisson_update(request, id):
    instance = get_object_or_404(Poisson, id=id)
    if request.method == 'POST':
        form = PoissonForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'poisson',
                'message': "Poisson mis à jour avec succès!"
            })
    else:
        form = PoissonForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'poisson'})

# Aliment Views
@admin_required
def aliment_create(request):
    if request.method == 'POST':
        form = AlimentForm(request.POST)
        if form.is_valid():
            form.save()
            form = AlimentForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'aliment',
                'message': "Aliment créé avec succès!"
            })
    else:
        form = AlimentForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'aliment'})

@admin_required
def aliment_update(request, id):
    instance = get_object_or_404(Aliment, id=id)
    if request.method == 'POST':
        form = AlimentForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'aliment',
                'message': "Aliment mis à jour avec succès!"
            })
    else:
        form = AlimentForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'aliment'})

# TypeAliment Views
@admin_required
def type_aliment_create(request):
    if request.method == 'POST':
        form = TypeAlimentForm(request.POST)
        if form.is_valid():
            form.save()
            form = TypeAlimentForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'typealiment',
                'message': "Type Aliment créé avec succès!"
            })
    else:
        form = TypeAlimentForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'typealiment'})

@admin_required
def type_aliment_update(request, id):
    instance = get_object_or_404(TypeAliment, id=id)
    if request.method == 'POST':
        form = TypeAlimentForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'typealiment',
                'message': "Type Aliment mis à jour avec succès!"
            })
    else:
        form = TypeAlimentForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'typealiment'})

# PoissonAliment Views
@admin_required
def poisson_aliment_create(request):
    if request.method == 'POST':
        form = PoissonAlimentForm(request.POST)
        if form.is_valid():
            form.save()
            form = PoissonAlimentForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'poissonaliment',
                'message': "Association Poisson-Aliment créée avec succès!"
            })
    else:
        form = PoissonAlimentForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'poissonaliment'})

@admin_required
def poisson_aliment_update(request, id):
    instance = get_object_or_404(PoissonAliment, id=id)
    if request.method == 'POST':
        form = PoissonAlimentForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'poissonaliment',
                'message': "Association Poisson-Aliment mis à jour avec succès!"
            })
    else:
        form = PoissonAlimentForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'poissonaliment'})

# CategoriesBudget Views
@admin_required
def categories_budget_create(request):
    if request.method == 'POST':
        form = CategoriesBudgetForm(request.POST)
        if form.is_valid():
            form.save()
            form = CategoriesBudgetForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'categoriesbudget',
                'message': "Catégorie Budget créée avec succès!"
            })
    else:
        form = CategoriesBudgetForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'categoriesbudget'})

@admin_required
def categories_budget_update(request, id):
    instance = get_object_or_404(CategoriesBudget, id=id)
    if request.method == 'POST':
        form = CategoriesBudgetForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'categoriesbudget',
                'message': "Catégorie Budget mis à jour avec succès!"
            })
    else:
        form = CategoriesBudgetForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'categoriesbudget'})

# LotPoisson Views
@admin_required
def lot_poisson_create(request):
    if request.method == 'POST':
        form = AchatPoissonForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                lot_poisson = form.save()
                
                # Créer une transaction pour l'achat
                # Note: Il faudrait récupérer la catégorie appropriée pour les achats de poissons
                # Pour l'instant, on utilise la première catégorie disponible ou on crée sans catégorie
                try:
                    categorie_achat = CategoriesBudget.objects.filter(type='depense').first()
                    if not categorie_achat:
                        categorie_achat = CategoriesBudget.objects.first()
                    
                    transaction_obj = Transactions.objects.create(
                        categorie_id=categorie_achat,
                        montant=lot_poisson.prix_achat_total,
                        date=lot_poisson.date_creation,
                        description=f"Achat de {lot_poisson.quantite_initiale} poissons {lot_poisson.id_poisson.nom_commun}"
                    )
                    
                    # Lier la transaction au lot de poisson
                    lot_poisson.id_transaction = transaction_obj
                    lot_poisson.save()
                except Exception as e:
                    # Si pas de catégorie disponible, créer sans transaction pour l'instant
                    print(f"Erreur lors de la création de la transaction: {e}")
                
                form = AchatPoissonForm()
                return render(request, 'form_modern.html', {
                    'form': form,
                    'model_name': 'lotpoisson',
                    'message': "Lot de poisson créé avec succès!"
                })
    else:
        form = AchatPoissonForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'lotpoisson'})

@admin_required
def lot_poisson_update(request, id):
    instance = get_object_or_404(LotPoisson, id=id)
    if request.method == 'POST':
        form = AchatPoissonForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'lotpoisson',
                'message': "Lot de poisson mis à jour avec succès!"
            })
    else:
        form = AchatPoissonForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'lotpoisson'})

# BassinPoisson Views
@admin_required
def bassin_poisson_create(request):
    if request.method == 'POST':
        form = BassinPoissonForm(request.POST)
        if form.is_valid():
            operation = form.cleaned_data.get('operation')
            lot_poisson = form.cleaned_data.get('lot_poisson')
            
            if operation == 'transfert':
                # Pour un transfert, fermer l'ancienne association et créer une nouvelle
                try:
                    ancienne_association = BassinPoisson.objects.filter(
                        lot_poisson=lot_poisson,
                        date_fin__isnull=True
                    ).first()
                    
                    if ancienne_association:
                        ancienne_association.date_fin = timezone.now()
                        ancienne_association.save()
                        
                        # Créer la nouvelle association
                        nouvelle_association = form.save(commit=False)
                        nouvelle_association.date_debut = timezone.now()
                        nouvelle_association.save()
                        
                        messages.success(request, f"Transfert effectué avec succès du bassin {ancienne_association.bassin.nom} vers {nouvelle_association.bassin.nom}")
                    else:
                        messages.error(request, "Aucune association active trouvée pour ce lot.")
                        return render(request, 'bassin_poisson_form_modern.html', {'form': form, 'model_name': 'bassinpoisson'})
                except Exception as e:
                    messages.error(request, f"Erreur lors de la mise à jour de l'association: {e}")
                    return render(request, 'bassin_poisson_form_modern.html', {'form': form, 'model_name': 'bassinpoisson'})
            else:
                # Pour une assignation, créer une nouvelle association
                nouvelle_association = form.save(commit=False)
                nouvelle_association.date_debut = timezone.now()
                nouvelle_association.save()
                
                form = BassinPoissonForm()
                return render(request, 'bassin_poisson_form_modern.html', {
                    'form': form,
                    'model_name': 'bassinpoisson',
                    'message': "Association créée avec succès!"
                })
        else:
            messages.error(request, "Aucune association active trouvée pour ce lot.")
            return render(request, 'bassin_poisson_form_modern.html', {'form': form, 'model_name': 'bassinpoisson'})
    else:
        form = BassinPoissonForm()
    return render(request, 'bassin_poisson_form_modern.html', {'form': form, 'model_name': 'bassinpoisson'})

@admin_required
def bassin_poisson_update(request, id):
    instance = get_object_or_404(BassinPoisson, id=id)
    if request.method == 'POST':
        form = BassinPoissonForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'bassinpoisson',
                'message': "Association mise à jour avec succès!"
            })
    else:
        form = BassinPoissonForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'bassinpoisson'})

# Suggestion View for BassinPoisson
@admin_required
def bassin_suggest(request):
    lot_id = request.GET.get('lot_id')
    if lot_id:
        try:
            lot = LotPoisson.objects.get(id=lot_id)
            suggestions = suggest_bassins_for_lot(lot)
            return JsonResponse({'suggestions': suggestions})
        except LotPoisson.DoesNotExist:
            return JsonResponse({'error': 'Lot non trouvé'}, status=404)
    return JsonResponse({'error': 'ID du lot requis'}, status=400)

@admin_required
def get_lots_by_operation(request):
    operation = request.GET.get('operation')
    if operation == 'assignation':
        lots = LotPoisson.objects.filter(bassinpoisson__isnull=True).distinct()
    elif operation == 'transfert':
        lots = LotPoisson.objects.filter(bassinpoisson__date_fin__isnull=True).distinct()
    else:
        lots = LotPoisson.objects.all()
    
    lots_data = [{'id': lot.id, 'nom': lot.nom, 'quantite_initiale': lot.quantite_initiale} for lot in lots]
    return JsonResponse({'lots': lots_data})

# Parametre Views
@admin_required
def parametre_create(request):
    if request.method == 'POST':
        form = ParametreForm(request.POST)
        if form.is_valid():
            form.save()
            form = ParametreForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'parametre',
                'message': "Paramètre créé avec succès!"
            })
    else:
        form = ParametreForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'parametre'})

@admin_required
def parametre_update(request, id):
    instance = get_object_or_404(Parametre, id=id)
    if request.method == 'POST':
        form = ParametreForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'parametre',
                'message': "Paramètre mis à jour avec succès!"
            })
    else:
        form = ParametreForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'parametre'})

# Vue pour afficher les bassins disponibles
@admin_required
def bassins_disponibles(request):
    # Récupérer les bassins occupés (avec des poissons actifs)
    bassins_occupes = BassinPoisson.objects.filter(
        date_fin__isnull=True
    ).values_list('id_bassin', flat=True)
    
    # Récupérer tous les bassins non occupés
    bassins_disponibles = Bassin.objects.exclude(id__in=bassins_occupes)
    
    # Calculer les statistiques
    total_capacite = sum(bassin.capacite for bassin in bassins_disponibles)
    types_count = bassins_disponibles.values('id_type').distinct().count()
    
    context = {
        'objects': bassins_disponibles,
        'total_bassins': Bassin.objects.count(),
        'bassins_occupes': len(bassins_occupes),
        'bassins_libres': len(bassins_disponibles),
        'total_capacite': total_capacite,
        'types_count': types_count
    }
    
    return render(request, 'bassins_disponibles_modern.html', context)

@admin_required
def lots_non_assignes(request):
    # Récupérer les lots qui n'ont pas d'assignation active
    lots_non_assignes = LotPoisson.objects.filter(
        bassinpoisson__isnull=True
    ).distinct()
    
    # Calculer les statistiques
    total_poissons = sum(lot.quantite_actuelle for lot in lots_non_assignes)
    valeur_totale = sum(lot.prix_achat_total for lot in lots_non_assignes)
    
    context = {
        'objects': lots_non_assignes,
        'total_lots': LotPoisson.objects.count(),
        'lots_assignes': LotPoisson.objects.filter(bassinpoisson__isnull=False).distinct().count(),
        'lots_non_assignes_count': len(lots_non_assignes),
        'total_poissons': total_poissons,
        'valeur_totale': valeur_totale
    }
    
    return render(request, 'lots_non_assignes_modern.html', context)