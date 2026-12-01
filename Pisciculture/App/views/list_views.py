from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from ..models.type_bassin import TypeBassin
from ..models.bassin import Bassin
from ..models.poisson import Poisson
from ..models.aliment import Aliment
from ..models.type_aliment import TypeAliment
from ..models.poisson_aliment import PoissonAliment
from ..models.categories_budget import CategoriesBudget
from ..models.poste import Poste
from ..models.employe import Employe
from ..models.historiques_salaire import HistoriquesSalaire
from ..models.prix_vente import PrixVente
from ..models.lot_poisson import LotPoisson
from ..models.bassin_poisson import BassinPoisson
from ..models.transactions import Transactions
from ..models.parametre import Parametre
from ..models import *
from django.contrib.auth.decorators import login_required

@login_required
# Generic list view helper function
def generic_list(request, model, model_name, fields):
    objects = model.objects.all()
    # Prepare display fields for each object
    for obj in objects:
        obj.display_fields = {}
        for field in fields:
            try:
                value = getattr(obj, field)
                if field in ['id_type', 'id_poisson', 'id_aliment', 'poste_id', 'employe_id', 'categorie_id']:
                    value = str(getattr(obj, field)) if value else 'N/A'
                obj.display_fields[field] = value
            except AttributeError:
                obj.display_fields[field] = 'N/A'  # Fallback for missing fields
    return render(request, 'list_modern.html', {
        'objects': objects,
        'model_name': model_name,
        'fields': fields,
    })

@login_required
# Generic delete view helper function
def generic_delete(request, model, model_name, id):
    obj = get_object_or_404(model, id=id)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, f"{model_name.title()} supprimé avec succès !")
        return redirect(f'{model_name}_list')
    return render(request, 'list_modern.html', {
        'objects': model.objects.all(),
        'model_name': model_name,
        'fields': [f.name for f in model._meta.fields if f.name != 'id'],
        'message': f"Êtes-vous sûr de vouloir supprimer ce {model_name} ?"
    })

# TypeBassin List and Delete
def type_bassin_list(request):
    return generic_list(request, TypeBassin, 'typebassin', ['libelle'])

def type_bassin_delete(request, id):
    return generic_delete(request, TypeBassin, 'typebassin', id)

# Bassin List and Delete
def bassin_list(request):
    return generic_list(request, Bassin, 'bassin', ['capacite', 'id_type', 'date_creation'])

def bassin_delete(request, id):
    return generic_delete(request, Bassin, 'bassin', id)

# Poisson List and Delete
def poisson_list(request):
    return generic_list(request, Poisson, 'poisson', ['nom_commun','croissance_moyenne_journaliere','croissance_max'])

def poisson_delete(request, id):
    return generic_delete(request, Poisson, 'poisson', id)

# Aliment List and Delete
def aliment_list(request):
    return generic_list(request, Aliment, 'aliment', ['libelle','seuil_kg'])

def aliment_delete(request, id):
    return generic_delete(request, Aliment, 'aliment', id)

# TypeAliment List and Delete
def type_aliment_list(request):
    return generic_list(request, TypeAliment, 'typealiment', ['libelle'])

def type_aliment_delete(request, id):
    return generic_delete(request, TypeAliment, 'typealiment', id)

# PoissonAliment List and Delete
def poisson_aliment_list(request):
    return generic_list(request, PoissonAliment, 'poissonaliment', ['id_poisson', 'id_aliment', 'id_type'])

def poisson_aliment_delete(request, id):
    return generic_delete(request, PoissonAliment, 'poissonaliment', id)

# CategoriesBudget List and Delete
def categories_budget_list(request):
    return generic_list(request, CategoriesBudget, 'categoriesbudget', ['libelle', 'type'])

def categories_budget_delete(request, id):
    return generic_delete(request, CategoriesBudget, 'categoriesbudget', id)

# Poste List and Delete
def poste_list(request):
    return generic_list(request, Poste, 'poste', ['libelle', 'description'])

def poste_delete(request, id):
    return generic_delete(request, Poste, 'poste', id)

# Employe List and Delete
def employe_list(request):
    return generic_list(request, Employe, 'employe', ['nom', 'date_embauche', 'poste_id', 'code'])

def employe_delete(request, id):
    return generic_delete(request, Employe, 'employe', id)

# HistoriqueSalaire List and Delete
def HistoriqueSalaire_list(request):
    return generic_list(request, HistoriquesSalaire, 'historiquesalaire', ['employe_id', 'salaire', 'date'])

def HistoriqueSalaire_delete(request, id):
    return generic_delete(request, HistoriquesSalaire, 'historiquesalaire', id)

# PrixVente List and Delete
def prix_vente_list(request):
    return generic_list(request, PrixVente, 'prixvente', ['id_poisson', 'prix_kg', 'date_debut'])

def prix_vente_delete(request, id):
    return generic_delete(request, PrixVente, 'prixvente', id)

# LotPoisson List and Delete
def lot_poisson_list(request):
    return generic_list(request, LotPoisson, 'lotpoisson', ['id_poisson', 'quantite_initiale', 'poids_unitaire_initial', 'date_creation'])

def lot_poisson_delete(request, id):
    return generic_delete(request, LotPoisson, 'lotpoisson', id)

# BassinPoisson List and Delete
def bassin_poisson_list(request):
    return generic_list(request, BassinPoisson, 'bassinpoisson', ['id_lot_poisson', 'id_bassin', 'date_debut', 'statut'])

def bassin_poisson_delete(request, id):
    return generic_delete(request, BassinPoisson, 'bassinpoisson', id)

# Parametre List and Delete
def parametre_list(request):
    return generic_list(request, Parametre, 'parametre', ['cle', 'valeur', 'description'])


def parametre_delete(request, id):
    return generic_delete(request, Parametre, 'parametre', id)

def TransactionSalaire_list(request):
    return generic_list(request, TransactionSalaire, 'TransactionSalaire', ['id_employe', 'salaire_verse', 'date'])
