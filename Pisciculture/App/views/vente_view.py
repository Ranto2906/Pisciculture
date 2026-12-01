# views.py
from django.shortcuts import render, redirect
from ..forms import VenteForm
from ..services import venteService
from django.db import transaction
from django.db.models import Sum
from ..models.vente import Vente
from ..models.vente_detail import VenteDetail
from ..models.vente_bassin import VenteBassin
from ..models.bassin_poisson import BassinPoisson
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required

@login_required
def creer_vente(request):
    if request.method == 'POST':
        form = VenteForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    vente = venteService.ajouter_vente(form.cleaned_data)
                    prix_total = form.cleaned_data['prix_total']

                    if form.cleaned_data['type_vente'] == 'bassin':
                        venteService.ajouter_vente_bassin(vente, form.cleaned_data['bassin_poisson'], form.cleaned_data['quantite_vendue'], prix_total)
                    else:
                        venteService.ajouter_vente_detail(vente, form.cleaned_data['bassin_poisson'], form.cleaned_data['poids_utilise'] , prix_total)
    
            except Exception as e:
                form.add_error(None, f"Erreur lors de l'enregistrement : {e}")
                return render(request, 'vente_form.html', {'form': form})
            
    else:
        form = VenteForm()

    return render(request, 'vente_form.html', {'form': form})




def ventes_avec_details_et_benefice(ventes):
    """Enrichit les objets Vente avec leurs détails et informations de bénéfice/perte."""
    ventes_details = VenteDetail.objects.select_related(
        'id_stock_poisson__id_bassin_poisson__id_lot_poisson__id_poisson'
    )
    ventes_bassin = VenteBassin.objects.select_related(
        'id_bassin_poisson__id_lot_poisson__id_poisson'
    )

    for vente in ventes:
        # Associer les détails de vente (stock et bassin)
        vente.details = [d for d in ventes_details if d.id_vente_id == vente.id]
        vente.ventes_bassin = [v for v in ventes_bassin if v.id_vente_id == vente.id]
        # Ajouter les informations de bénéfice/perte
        try:
            vente.benefice_info = venteService.calculer_benefice_perte(vente.id)
        except Exception as e:
            # En cas d'erreur, définir des valeurs par défaut pour éviter de bloquer l'affichage
            vente.benefice_info = {
                'montant_vente': vente.prix_total,
                'cout_lot': 0,
                'cout_aliments': 0,
                'benefice_perte': vente.prix_total  # Considérer le prix total comme bénéfice si erreur
            }
            
    return ventes


@login_required
def liste_ventes(request):
    """Affiche la liste des ventes avec leurs détails et informations de bénéfice/perte."""
    ventes = Vente.objects.all()
    ventes_enrichies = ventes_avec_details_et_benefice(ventes)
    resume = ventes.aggregate(
        poids_total=Sum('poids_total_vendu'),
        chiffre_affaires=Sum('prix_total'),
    )
    return render(request, 'listes_ventes.html', {
        'ventes': ventes_enrichies,
        'resume': resume,
    })