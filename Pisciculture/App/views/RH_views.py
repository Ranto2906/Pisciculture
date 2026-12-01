# App/views/hr_views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from ..forms import EmployeForm, PosteForm, HistoriqueSalaireForm, PrixVenteForm, PayerSalaireForm
from ..services import RHService
from ..models.poste import Poste
from ..models.employe import Employe
from ..models.historiques_salaire import HistoriquesSalaire
from ..models.prix_vente import PrixVente
from ..models.transactions import Transactions
from ..models.categories_budget import CategoriesBudget
from ..models import *
from ..decorators import admin_required
from django.http import JsonResponse

# Poste Views
@admin_required
def poste_create(request):
    if request.method == 'POST':
        form = PosteForm(request.POST)
        if form.is_valid():
            form.save()
            form = PosteForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'poste',
                'message': "Poste créé avec succès!"
            })
    else:
        form = PosteForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'poste'})

@admin_required
def poste_update(request, id):
    instance = get_object_or_404(Poste, id=id)
    if request.method == 'POST':
        form = PosteForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'poste',
                'message': "Poste mis à jour avec succès!"
            })
    else:
        form = PosteForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'poste'})

# Employe Views avec transaction
@admin_required
def employe_create(request):
    if request.method == 'POST':
        form = EmployeForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                employe = RHService.embaucher_employe(
                    nom=form.cleaned_data['nom'],
                    date_embauche=form.cleaned_data['date_embauche'],
                    poste_id=form.cleaned_data['poste_id'].id,
                    code=form.cleaned_data['code']
                )
                
                # Créer une transaction pour le salaire initial
                # Récupérer ou créer une catégorie pour les salaires
                try:
                    categorie_salaire = CategoriesBudget.objects.filter(type='depense').first()
                    if not categorie_salaire:
                        categorie_salaire = CategoriesBudget.objects.first()
                    
                    if categorie_salaire:
                        transaction_obj = Transactions.objects.create(
                            categorie_id=categorie_salaire,
                            montant=employe.poste_id.Salaire_base,
                            date=employe.date_embauche,
                            description=f"Salaire initial de {employe.nom}"
                        )
                except Exception as e:
                    print(f"Erreur lors de la création de la transaction: {e}")
                
                form = EmployeForm()
                return render(request, 'form_modern.html', {
                    'form': form,
                    'model_name': 'employe',
                    'message': f"Employé {employe.nom} embauché avec succès! Historique de salaire créé automatiquement."
                })
    else:
        form = EmployeForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'employe'})

@admin_required
def employe_update(request, id):
    instance = get_object_or_404(Employe, id=id)
    if request.method == 'POST':
        form = EmployeForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'employe',
                'message': "Employé mis à jour avec succès!"
            })
    else:
        form = EmployeForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'employe'})

# Historique Salaire Views
@admin_required
def historique_salaire_create(request):
    if request.method == 'POST':
        form = HistoriqueSalaireForm(request.POST)
        if form.is_valid():
            form.save()
            form = HistoriqueSalaireForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'historiquesalaire',
                'message': "Historique de salaire créé avec succès!"
            })
    else:
        form = HistoriqueSalaireForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'historiquesalaire'})

@admin_required
def historique_salaire_update(request, id):
    instance = get_object_or_404(HistoriquesSalaire, id=id)
    if request.method == 'POST':
        form = HistoriqueSalaireForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'historiquesalaire',
                'message': "Historique de salaire mis à jour avec succès!"
            })
    else:
        form = HistoriqueSalaireForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'historiquesalaire'})

# Vue pour modifier un salaire (utilise aussi le service)
@admin_required
def modifier_salaire(request):
    if request.method == 'POST':
        form = HistoriqueSalaireForm(request.POST)
        if form.is_valid():
            try:
                RHService.modifier_salaire(
                    employe_id=form.cleaned_data['employe_id'].id,
                    nouveau_salaire=form.cleaned_data['salaire'],
                    date_modification=form.cleaned_data['date_modification']
                )
                return render(request, 'form_modern.html', {
                    'form': HistoriqueSalaireForm(),
                    'model_name': 'historiquesalaire',
                    'message': "Salaire modifié avec succès!"
                })
            except Exception as e:
                messages.error(request, f"Erreur lors de la modification: {e}")
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
    else:
        form = HistoriqueSalaireForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'historiquesalaire'})

# Prix Vente Views
@admin_required
def prix_vente_create(request):
    if request.method == 'POST':
        form = PrixVenteForm(request.POST)
        if form.is_valid():
            form.save()
            form = PrixVenteForm()
            return render(request, 'form_modern.html', {
                'form': form,
                'model_name': 'prixvente',
                'message': "Prix de vente créé avec succès!"
            })
    else:
        form = PrixVenteForm()
    return render(request, 'form_modern.html', {'form': form, 'model_name': 'prixvente'})

@admin_required
def prix_vente_update(request, id):
    instance = get_object_or_404(PrixVente, id=id)
    if request.method == 'POST':
        form = PrixVenteForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            return render(request, 'form_modern.html', {
                'form': form,
                'object': instance,
                'model_name': 'prixvente',
                'message': "Prix de vente mis à jour avec succès!"
            })
    else:
        form = PrixVenteForm(instance=instance)
    return render(request, 'form_modern.html', {'form': form, 'object': instance, 'model_name': 'prixvente'})

@admin_required
def transaction_salaires_create(request):
    if request.method == 'POST':
        form = PayerSalaireForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            result = RHService.payer_salaire(
                employe_id=data['employe'].id,
                montant_verse=data['montant_verse'],
                date_paie=data['date_paie'],
                description=data.get('description'),
                categorie_salaire_id=data['categorie_salaire'].id if data.get('categorie_salaire') else None
            )
            messages.success(request, f"Salaire payé avec succès à {result['employe'].nom}.")
            form = PayerSalaireForm()  # réinitialiser le formulaire
    else:
        form = PayerSalaireForm()
    
    return render(request, 'payment_salaire_form.html', {'form': form})

@admin_required
def transaction_salaires_update(request, id):
    transaction_salaire = get_object_or_404(TransactionSalaire, id=id)
    
    if request.method == 'POST':
        form = PayerSalaireForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            RHService.modifier_transaction_salaire(
                id=transaction_salaire.id,
                employe_id=data['employe'].id,
                montant_verse=data['montant_verse'],
                date_paie=data['date_paie'],
                description=data.get('description'),
                categorie_salaire_id=data['categorie_salaire'].id if data.get('categorie_salaire') else None
            )
            messages.success(request, "Transaction de salaire mise à jour avec succès.")
            return redirect('TransactionSalaire_list')  # à adapter
    else:
        # Pré-remplir le formulaire
        initial_data = {
            'employe': transaction_salaire.id_employe,
            'montant_verse': transaction_salaire.salaire_verse,
            'date_paie': transaction_salaire.date,
            'description': transaction_salaire.id_transaction.description,
            'categorie_salaire': transaction_salaire.id_transaction.categorie_id,
        }
        form = PayerSalaireForm(initial=initial_data)
    
    return render(request, 'payment_salaire_form.html', {
        'form': form,
        'is_update': True,
        'transaction_salaire_id': transaction_salaire.id,
    })
    
@admin_required
def get_salaire_actuel_view(request, employe_id):
    salaire = RHService.get_salaire_actuel(employe_id)
    if salaire:
        return JsonResponse({'salaire': float(salaire.salaire)})
    else:
        return JsonResponse({'salaire': 0})
    
@admin_required
def transaction_salaires_delete(request, id):
    transaction_salaire = get_object_or_404(TransactionSalaire, id=id)

    RHService.supprimer_transaction_salaire(id)
    messages.success(request, f"Transaction de salaire supprimée avec succès.")
    return redirect('TransactionSalaire_list')  
